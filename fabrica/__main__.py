"""Uso:
  python -m fabrica analisar [--arquivo resumo.json]   # também guarda a foto diária das views e mede
  python -m fabrica medir                              # Shorts novos x base (estado/experimento.json)
  python -m fabrica produzir --canal tiny-big-facts --data amanha [--rascunho]
  python -m fabrica publicar --canal tiny-big-facts --data amanha --plataforma youtube [--real]
  python -m fabrica aprovar  --canal clean-gateway --data 2026-12-20
  python -m fabrica ciclo    --data amanha [--real]       # analisar + produzir + agendar YouTube
  python -m fabrica piloto   --canal scale-shock --data 2026-12-01   # canal novo: vídeo piloto, nunca publica
  python -m fabrica julgar-video --canal price-time-machine --video v.mp4 --roteiro r.json   # vídeo feito fora (maquete)
  python -m fabrica longo    --canal living-legend-tales [--real]    # vídeo longo da semana (fabrica/longo.py)
Sem --real nada sai do computador: o envio vira ensaio e mostra o que seria mandado.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import traceback
from datetime import timedelta
from pathlib import Path

from . import analise, central, config, corte, efeitos, estado, gancho, juiz, maquete, medir, oficina, orbita_fatos, pauta, roteiro, skills
from .alerta import alertar
from .config import ErroFabrica, canais_ativos, canais_cadastrados, canal_completo, grupo_canal, irmaos, versao_tiktok, carregar_canal, data_alvo, horario_canal, pasta_video, pode_publicar, todos_canais
from .qualidade import checar_video, minimo_do_canal, nota_retencao
from .serie import SemEpisodio
from .render import capa, lottie_do_emoji, montar_props, renderizar
from .voz import narrar
from . import limite, pendente, prazo
from .plano import FINAIS, MAX_TENTATIVAS_CICLO, dia_do_canal, precisa_rodar

NOTA_MINIMA = 6.0  # nota de retenção calculada em código (portão barato antes do render)
INTERVALO_MIN_H = 4  # horas mínimas entre dois Shorts do mesmo canal
ITERACOES = max(1, min(9, int(os.environ.get("FABRICA_ITERACOES", "6"))))  # pedido dele (22/12): mais voltas (era 3)
PRANCHETAS = max(1, int(os.environ.get("FABRICA_PRANCHETAS", "5")))  # tentativas de prancheta por volta, julgadas em quadros parados (01/01: a 1ª inteira, as outras são retoques olhando a imagem)
SO_QUADROS = bool(os.environ.get("FABRICA_SO_QUADROS"))  # ensaio barato: roteiro e quadros parados, sem render do vídeo
SEM_MELHORAR = 2  # retoques seguidos sem subir a nota: para de gastar nesta volta
UMA_JULGADA = bool(os.environ.get("FABRICA_UMA_JULGADA"))  # prova da rotina de melhoria: para no primeiro vídeo julgado
VOLTAS_SEM_VIDEO = 3  # 01/01: canal com etapas que não fechou vídeo em 3 voltas para (eram 6, e cada uma custa ~US$ 5 de uso)
PACIENCIA = 2  # 24/12: voltas julgadas seguidas sem superar a melhor nota antes de parar cedo


def log(msg: str) -> None:
    print(msg, flush=True)


def cmd_analisar(args) -> int:
    if args.arquivo:
        dados = json.loads(open(args.arquivo, encoding="utf-8").read())
    else:
        from .central import resumo

        dados = resumo()
    if not args.arquivo:  # foto diária das views para medir o experimento (não grava ao reler um arquivo)
        n = medir.guardar_fotos(dados)
        log(f"[medir] {n} foto(s) de Shorts guardada(s)" + ("" if n else " -- [aviso] nenhuma: a central mudou os campos?"))
    _log_medicao(medir.medir())
    for slug in canais_ativos():
        _analisar_um(slug, dados)
    # regra de corte (19/12): só contagens no log, o repositório é público
    for slug, s in corte.conferir(canais_ativos()).items():
        log(f"[corte] {slug}: {s['videos']} de {corte.MIN_VIDEOS} Shorts com 40 h, {s['dias']} de {corte.MIN_DIAS} "
            "dias no ar" + (" -> regra de corte atingida" if s["corta"] else ""))
    return 0


def _log_medicao(m: dict) -> None:
    for slug, c in (m or {}).get("canais", {}).items():
        if c.get("n"):
            log(f"[medir] {slug}: {c['n']} Short(s) novo(s), mediana {c['mediana_views_40h']} views em ~40 h "
                f"(base queda {c['base_queda']}, antes {c['base_antes']}) -> {c['veredito']}")
        else:
            log(f"[medir] {slug}: {c['veredito']}")
    ab = (m or {}).get("ab")
    if ab:
        b = ab["bracos"]
        log(f"[medir] teste A/B do gancho: A n={b['A']['n']} rel={b['A']['mediana_rel']} pct={b['A']['pct_mediano']} | "
            f"B n={b['B']['n']} rel={b['B']['mediana_rel']} pct={b['B']['pct_mediano']} -> {ab['veredito']}")


def cmd_medir(args) -> int:
    _log_medicao(medir.medir())
    return 0


def _analisar_um(slug: str, dados: dict) -> None:
    analise.atualizar_tendencias(carregar_canal(slug))  # 1x por semana; sem token, segue sem
    a = analise.analisar_canal(dados, slug)
    novas = analise.salvar(a)
    log(f"[analise] {slug}: " + (" | ".join(a["linhas"]) if a["linhas"] else "sem dados ainda"))
    if novas:
        log(f"[evolucao] {slug}: {len(novas)} linha(s) nova(s) no brief de dados")
    for av in a.get("avisos", []):
        log(f"[aviso] {slug}: {av}")


def _avisar_central(slug: str, dia, status: str, motivo: str = "") -> None:
    try:
        central.marcar_roteiro(slug, dia.isoformat(), status, motivo)
    except ErroFabrica as e:
        log(f"[central] não consegui marcar o roteiro como {status}: {e}")


def tem_erro_de_fato(dados: dict) -> bool:
    return bool((dados.get("juiz") or {}).get("erro_de_fato"))


def melhor_que(nota: float, erro: bool, melhor) -> bool:
    """Volta sem erro de fato sempre ganha de volta com erro; entre iguais, vale a nota do juiz."""
    return melhor is None or (not erro, nota) > (not tem_erro_de_fato(melhor[1]), melhor[0])


def parar_cedo(sem_subir: int, melhor) -> bool:
    """24/12: o corte do juiz quase nunca é atingido e todo vídeo gastava o máximo de voltas. Depois de PACIENCIA
    voltas julgadas seguidas sem superar a melhor nota, fica a melhor (são no mínimo 3 julgadas: a melhor e mais
    PACIENCIA). Volta sem nota do juiz não conta. Enquanto toda volta julgada tiver erro de fato, não para cedo."""
    return sem_subir >= PACIENCIA and melhor is not None and not tem_erro_de_fato(melhor[1])


# Portas de etapa (texto e quadros parados): decidem só se vale gastar o render. Publicar continua exigindo
# juiz.NOTA_APROVA no vídeo pronto. 28/12: com a porta em 8,5 os roteiros paravam em 8,2-8,3 e nada era renderizado.
# Dono, 28/12: roteiro passa à prancheta com 8,0 (no texto, 4 dos 5 Shorts fortes de referência ficam abaixo de 8,5; o de
# 10 M de views tira 8,0). Prancheta e vídeo pronto seguem em 8,5 (juiz.NOTA_APROVA). Uma etapa por vez.
NOTA_ROTEIRO = float(os.environ.get("FABRICA_NOTA_ROTEIRO", "8.0"))
# 01/01/2027: as portas foram medidas com os três vídeos que o juiz aprovou prontos (8,4, 8,1 e 8,5). O texto deles tira 8,2, 7,4 e 8,3, e
# os quadros parados 7,5, 7,7 e 7,9: quadro parado perde movimento, som e ritmo. Com 8,5 nos quadros, nenhum dos três teria existido.
# A porta mira o alto e, no fim das tentativas, deixa passar o que esses vídeos tiraram. Ir ao ar continua com a nota do vídeo pronto.
PISO_ROTEIRO = float(os.environ.get("FABRICA_PISO_ROTEIRO", "7.5"))       # depois de VOLTAS_ROTEIRO, segue a melhor versão a partir daqui
VOLTAS_ROTEIRO = 2
NOTA_PRANCHETA = float(os.environ.get("FABRICA_NOTA_PRANCHETA", "7.8"))
PISO_PRANCHETA = float(os.environ.get("FABRICA_PISO_PRANCHETA", "7.3"))   # na última tentativa da volta


class _CanalNovoPara(ErroFabrica):
    """Canal novo sem vídeo que já gastou a parte dele do uso do Claude: a tentativa do dia conta, para não recomeçar do zero em cada rodada."""


def _canal_novo_para(slug: str, volta: int, conta_volta: bool = True) -> None:
    """01/01: dois ensaios levaram a janela de 5 h de 47% a 100% porque a conta só era feita antes do vídeo ou depois da 1ª volta julgada."""
    if conta_volta and volta > VOLTAS_SEM_VIDEO:
        raise _CanalNovoPara(f"{VOLTAS_SEM_VIDEO} voltas sem fechar vídeo")
    if grupo_canal(slug) == "novos" and (falta := limite.motivo(True)):
        raise _CanalNovoPara(falta)


class _PranchetaReprovada(Exception):
    """A porta da prancheta gastou as tentativas: nada é renderizado e a próxima volta refaz só a prancheta."""
    def __init__(self, pr, msg):
        super().__init__(msg); self.pr = pr


CONSERTOS = 2  # 30/12: vezes que a prancheta volta por defeito medido antes do render


def sem_defeito(motor, pr, p25: dict, pasta: Path, refaz) -> tuple:
    """30/12: a massinha mede cada plano em segundos (mão que não toca, rosto tapado, coisa flutuando ou fora do quadro). Sem isto o
    defeito só aparecia depois de 25 min de render. refaz(feedback, prancheta) -> (prancheta, props). Fica a versão com menos defeitos;
    se a medida ou o conserto falhar, segue com a que tem."""
    if not hasattr(motor, "conferir"):
        return pr, p25
    melhor, atual = None, (pr, p25)
    for n in range(CONSERTOS + 1):
        try:
            ruins = motor.conferir(atual[1], pasta)
        except ErroFabrica as e:
            log(f"[conferência] não deu para medir ({str(e)[:200]})")
            break
        log(f"[conferência] {len(ruins)} defeito(s)" + (": " + "; ".join(f"plano {q['plano']}: {q['o']}" for q in ruins[:8]) if ruins else ""))
        if melhor is None or len(ruins) < melhor[0]:
            melhor = (len(ruins), atual)
        if not ruins or n == CONSERTOS:
            break
        try:
            atual = refaz("a medida automática achou defeitos nestes planos; conserte só eles e mantenha o resto igual: "
                          + "; ".join(f"plano {q['plano']}: {q['o']}" for q in ruins[:14]), atual[0])
        except ErroFabrica as e:  # inclui o objeto principal que não saiu: a versão anterior já tinha ele
            log(f"[conferência] sem conserto ({str(e)[:200]})")
            break
    return melhor[1] if melhor else atual


def produzir(slug: str, dia, rascunho: bool = False, versao: str = "curta", pauta_forcada: str | None = None,
             roteiro_piloto: dict | None = None) -> dict:
    """versao 'curta' serve YouTube e TikTok; 'completa' (62-80 s) é só do TikTok, quando a conta de lá
    passou de 10 mil seguidores (regra dele de 19/12). A completa fica em <pasta>/completa e no estado
    em reg['completa']."""
    canal = carregar_canal(slug)
    completa = versao == "completa"
    if completa:
        canal = canal_completo(canal)
    medido = estado.ritmo_voz(slug)
    if medido:
        canal = {**canal, "pps_medido": medido}
    reg_dia = estado.registro(slug, dia.isoformat())
    reg = reg_dia.get("completa", {}) if completa else reg_dia
    pasta = pasta_video(slug, dia)
    if completa:
        pasta = pasta / "completa"
        pasta.mkdir(parents=True, exist_ok=True)
    video = pasta / "video.mp4"
    if reg.get("status") in ("pronto", "aguardando_aprovacao", "aprovado") and video.exists() and not rascunho:
        log(f"[produzir] {slug} {dia} {versao}: já pronto, pulando")
        return reg
    if not rascunho and not reg.get("status") and video.exists() and (pasta / "meta.json").exists():
        # vídeo de uma rodada anterior (baixado do artefato) cujo estado não chegou ao repositório
        meta = json.loads((pasta / "meta.json").read_text(encoding="utf-8"))
        if not pauta_forcada or meta.get("pauta") == pauta_forcada:
            abaixo = canal.get("so_com_nota") and not (isinstance(meta.get("nota_juiz"), (int, float))
                                                       and meta["nota_juiz"] >= juiz.minimo_para_ir_ao_ar(canal))
            campos = dict(pauta=meta.get("pauta"), status="bloqueado_fato" if tem_erro_de_fato(meta)
                          else pendente.AGUARDA if meta.get("nota_juiz") is None and not completa
                          else "abaixo_da_nota" if abaixo else "pronto",
                          titulo=meta.get("titulo"),
                          nota=meta.get("nota_retencao"), nota_juiz=meta.get("nota_juiz"), juiz_versao=meta.get("juiz_versao"), duracao=meta.get("duracao"),
                          roteiro_por=meta.get("roteiro_por"), estrutura=meta.get("estrutura"), braco=meta.get("braco", ""),
                          cenas_tipos=[c.get("tipo") for c in meta.get("cenas", [])], recuperado_do_artefato=True)
            log(f"[produzir] {slug} {dia} {versao}: vídeo pronto de rodada anterior, estado recuperado do meta.json")
            if completa:
                return estado.atualizar(slug, dia.isoformat(), completa=campos)["completa"]
            return estado.atualizar(slug, dia.isoformat(), **campos)
    pronto = None
    if roteiro_piloto:  # vídeo piloto de canal novo: roteiro pronto em pilotos/<slug>.json (não passa pela central)
        pronto = {"pauta": roteiro_piloto["pauta"], "roteiro": roteiro_piloto["roteiro"]}
        pauta_forcada = roteiro_piloto["pauta"]
        log(f"[produzir] {slug} {dia}: piloto com roteiro de pilotos/{slug}.json")
    elif pauta_forcada:
        log(f"[produzir] {slug} {dia}: pauta pedida no lote, sem roteiro da central")
    elif not completa:  # os roteiros da central são da duração curta
        try:
            pronto = central.roteiro_pronto(slug, dia.isoformat())
        except ErroFabrica as e:
            log(f"[central] sem roteiro pronto ({e}); escrevo aqui")
    if pronto and pauta.repete_tema(pronto.get("pauta", ""), pauta._temas_dos_outros(slug), pauta.palavras_dos_outros(slug)):
        log(f"[produzir] {slug} {dia}: o roteiro da central repete tema de outro canal da conta; escolho outra pauta")
        pronto = None
    foco = None
    if not pauta_forcada and not completa and not reg.get("pauta") and not reg_dia.get("pauta"):
        foco = pauta.foco_do_dia(canal, dia)  # 29/12: dia de foco de pauta (pauta_foco no yaml)
        if foco:
            log(f"[produzir] {slug} {dia}: dia do foco '{foco[0]}'; não uso o roteiro da central")
            pronto = None
            estado.atualizar(slug, dia.isoformat(), foco=foco[0])
    tema = (pauta_forcada or (foco or (None, None))[1] or (pronto or {}).get("pauta") or reg.get("pauta")
            or reg_dia.get("pauta") or pauta.escolher(canal))
    log(f"[produzir] {slug} {dia}: pauta = {tema}")
    # 1º passo do ciclo: analisar os dados antes de escrever (refaz se a análise tiver mais de 20 h)
    if not analise.recente(slug):
        try:
            from .central import resumo

            _analisar_um(slug, resumo())
        except ErroFabrica as e:
            log(f"[analise] {slug}: não consegui atualizar ({e}); uso a última análise")
    animacao = None
    if not completa:
        # animação que se ajusta sozinha pelas métricas (fabrica/ajuste.py)
        from . import ajuste

        try:
            log("[animacao] " + ajuste.atualizar(slug, canal))
        except Exception as e:  # nunca segura o vídeo do dia
            log(f"[animacao] sem ajuste hoje ({e})")
        vis, animacao = ajuste.visual_do_dia(slug, canal, dia)
        canal = {**canal, "visual": vis}
        log(f"[animacao] {animacao['botao']} {animacao['braco']} = {animacao['valor']}")
    contexto = analise.brief(slug)
    recentes = pauta.titulos_recentes(slug, dia.isoformat())
    seq_ant = pauta.sequencia_anterior(slug, dia.isoformat())
    estrutura = pauta.estrutura_do_dia(canal, dia)
    braco = "" if completa else pauta.braco_do_dia(canal, dia)
    extra = []
    if estrutura:
        extra.append(f"Estrutura de hoje (siga): {estrutura}")
    if braco == "B":
        extra.append("Teste A/B do gancho, braço B: abra com um cenário na 2ª pessoa ('Se você...'/'Quando você...'/"
                     "'If you...'/'When you...'), mecanismo_gancho 'cenario_voce'. O resto do vídeo segue as regras.")
    elif braco == "A":
        extra.append("Teste A/B do gancho, braço A: abra com contradição ou número (não comece com 'Se você'/"
                     "'Quando você'/'If you'/'When you').")
    if recentes:
        extra.append("Títulos mais recentes do canal (não comece igual nem use o mesmo molde): " + " | ".join(recentes))
    if seq_ant:
        extra.append("Sequência de cenas do último vídeo (não repita): " + " > ".join(seq_ant))
    if completa:
        extra.append("Versão completa só para o TikTok (a conta de lá passou de 10 mil seguidores): mesmo tema "
                     "do Short do dia, mas com mais escalada e mais um exemplo; o gancho e o loop valem igual.")
    if extra:
        contexto = (contexto + "\n" if contexto else "") + "\n".join(extra)
    skills_roteiro = skills.carregar(canal, "roteiro")
    skills_juiz = skills.carregar(canal, "julgamento")
    faltando = sorted(set(skills_roteiro.faltando + skills_juiz.faltando))
    log(f"[skills] roteiro: {', '.join(skills_roteiro.usadas) or 'nenhuma'} | julgamento: "
        f"{', '.join(skills_juiz.usadas) or 'nenhuma'}" + (f" | FALTANDO: {', '.join(faltando)}" if faltando else ""))

    # motor 2.5D do canal (22/12): prancheta de planos no estilo Órbita em vez dos tipos de cena fixos do Short
    motor_25d = bool((canal.get("motor_25d") or {}).get("ligado")) and not completa
    # motor maquete (28/12): a mesma prancheta, renderizada em 3D pelo fframes (fabrica/maquete.py)
    em_maquete = motor_25d and orbita_fatos.em_3d(canal)
    motor3d = orbita_fatos.motor_3d(canal) if em_maquete else maquete  # maquete ou massinha (30/12): a mesma prancheta e as mesmas portas
    nome3d = motor3d.__name__.rsplit(".", 1)[-1]
    prancheta, feedback_visual, dr25 = None, "", orbita_fatos.direcao(dia) if motor_25d else None
    if dr25:
        dr25["evita"] = pauta.cenarios_de_abertura(slug, dia.isoformat())
    if motor_25d:
        log(f"[2.5D] motor do canal ligado: cenários {', '.join(orbita_fatos.cenarios(canal))}")

    # ciclo fazer -> julgar -> identificar -> melhorar, até ITERACOES voltas
    feedback, origem = "", ""
    melhor = None      # (nota_juiz, dados) da melhor volta que passou em todas as regras de código
    sem_subir = 0      # voltas julgadas seguidas que não superaram a melhor (ver parar_cedo)
    historico = []
    reserva = None     # roteiro que só falhou em regras leves: usado se o escritor sair do ar
    avisos_leves = []
    # dono, 28/12: roteiro e prancheta são julgados antes de renderizar; nota baixa refaz só aquela etapa (canal com `etapas: true`)
    em_etapas = roteiro.regras_novas(canal) and em_maquete and not rascunho and not os.environ.get("FABRICA_SEM_ETAPAS")
    if em_etapas and nome3d == "maquete":
        maquete._ffmaquete()  # 01/01: sem o motor 3D na máquina, para aqui, antes de gastar uso do Claude (o canal novo não sai no visual antigo)
    regras_novas = roteiro.regras_novas(canal) or bool(config.escrita_nova(canal))  # os outros canais seguem o ciclo de sempre
    juiz_local = bool(os.environ.get("FABRICA_JUIZ_LOCAL"))
    guardado = None    # (rot, origem, cenas, palavras, duracao, nota, motivos) do roteiro já aprovado: a volta refaz só a prancheta
    notas_etapas = []
    melhor_escrito = None  # (nota do juiz, (rot, origem, cenas, palavras, duracao, nota, motivos)) da melhor versão sem erro de fato, com a narração guardada
    melhor_roteiro = None  # (nota, texto da versão, problemas, correções): a reescrita parte da melhor versão, não da última
    contexto_escritor, texto_ok = contexto, ""
    if em_etapas:
        g = gancho.escolher(canal, tema, contexto, pasta, juiz_local, log)
        if g:
            notas_etapas.append({"etapa": "gancho", "nota": g[1], "fala": g[0].fala, "texto": g[0].texto, "objeto": g[0].objeto})
            contexto_escritor, texto_ok = contexto + gancho.como_contexto(*g), g[0].texto
            pronto = None  # o roteiro pronto do dia não foi escrito para este gancho
    t_voltas = __import__("time").time()
    for volta in range(1, ITERACOES + 1):
        ultima = volta == ITERACOES
        media_volta = (__import__("time").time() - t_voltas) / (volta - 1) if volta > 1 else 0.0
        if volta > 1 and melhor is not None and _passou_do_prazo(media_volta):
            log(f"[volta {volta}] mais uma volta passaria do tempo deste canal na rodada; fico com a melhor volta")
            break
        if volta > 1 and melhor is not None and (falta := limite.motivo(grupo_canal(slug) == "novos")):
            log(f"[volta {volta}] {falta}; fico com a melhor volta")
            break
        if em_etapas and volta > 1 and melhor is None:
            _canal_novo_para(slug, volta)
        if guardado is not None:
            rot, origem, cenas, palavras, duracao, nota, motivos = guardado
            erros, feedback = [], ""
            log(f"[volta {volta}/{ITERACOES}] roteiro aprovado mantido; refaço só a prancheta")
        else:
            try:
                rot, origem = roteiro.gerar_roteiro(canal, tema, contexto_escritor, feedback, (pronto or {}).get("roteiro"))
            except ErroFabrica as e:
                # ex.: cota do Claude Code acabou no meio das voltas. Se já há uma volta boa, fica com ela.
                log(f"[volta {volta}] sem roteiro novo ({e})")
                historico.append({"volta": volta, "sem_roteiro": str(e)[:200]})
                if melhor is not None:
                    break
                if reserva is None or isinstance(e, limite.LimiteClaude):
                    raise
                rot, origem = reserva
                ultima = True
                log(f"[volta {volta}] uso o roteiro de {origem} que só falhou em regras leves")
            else:
                if roteiro_piloto and origem == "central":
                    origem = "piloto"  # não marca nada na central: o roteiro veio do arquivo do piloto
                log(f"[volta {volta}/{ITERACOES}] roteiro escrito por {origem}")
            if regras_novas:
                roteiro.consertar_gancho(rot, texto_ok)
            erros = roteiro.validar_roteiro(rot, canal, recentes, seq_ant, braco, **({"texto_ok": texto_ok} if texto_ok else {}))
            for extra in (1, 2) if regras_novas else ():
                # 28/12: regra de código não gasta volta do juiz (na fila 3 o Mind Bugs perdeu as 5 voltas assim)
                if not erros:
                    break
                log(f"[volta {volta}] reescrita {extra} sem gastar a volta: {'; '.join(erros)[:300]}")
                try:
                    rot2, origem = roteiro.gerar_roteiro(
                        canal, tema, contexto_escritor, "; ".join(erros) + "\nVersão reprovada (edite esta: corte, troque ou junte "
                        "cenas; mantenha o que já está certo):\n" + roteiro.versao_anterior(rot)
                        + (("\nO juiz também cobrou antes:\n" + feedback[:3000]) if "juiz" in feedback else ""), None)
                except ErroFabrica:
                    break
                rot = rot2
                roteiro.consertar_gancho(rot, texto_ok)
                erros = roteiro.validar_roteiro(rot, canal, recentes, seq_ant, braco, **({"texto_ok": texto_ok} if texto_ok else {}))
            if erros and not roteiro.erros_duros(erros):
                reserva = (rot, origem)
                # 28/12 (regras novas): regra leve que sobra depois das 2 reescritas vira aviso; antes segurava a volta e o juiz nem via o vídeo
                if ultima or regras_novas:
                    log(f"[volta {volta}] segue com avisos leves: {'; '.join(erros)}")
                    avisos_leves = erros
                    erros = []
        if erros:
            feedback = ("; ".join(erros) + "\nVersão reprovada (edite esta: corte, troque ou junte cenas; mantenha o "
                        "que já está certo):\n" + roteiro.versao_anterior(rot))
        else:
            if guardado is None:
                cenas, palavras, duracao = narrar([c.model_dump() for c in rot.cenas], canal, pasta / "narracao.wav")
                nota, motivos = nota_retencao(rot.model_dump(), cenas, duracao, canal["duracao_alvo"], *([5.7] if config.escrita_nova(canal) else []))
                log(f"[volta {volta}] retenção (código) {nota}/10" + (f" ({'; '.join(motivos)})" if motivos else ""))
                lo, hi = canal["duracao_alvo"]
                n_pal = sum(roteiro._palavras(c.fala) for c in rot.cenas)
                fala_s = duracao - 0.18 * max(0, len(rot.cenas) - 1) - 0.35
                if n_pal and fala_s > 3:
                    # aprende o ritmo real da voz: a estimativa da próxima volta usa o medido
                    canal = {**canal, "pps_medido": estado.guardar_ritmo_voz(slug, n_pal / fala_s)}
            # 22/12: o juiz cobrou 2 Clean de 58 s com alvo até 55 s; a folga para cima caiu de 15% para 5%
            if duracao < minimo_do_canal(canal) or not lo * 0.85 <= duracao <= hi * 1.05:
                orc = roteiro.orcamento(canal)
                feedback = (f"a fala narrada ficou com {duracao:.0f} s com {n_pal} palavras (a voz faz "
                            f"{n_pal / max(fala_s, 1):.1f} palavras/s); o alvo é {lo} a {hi} s, ou seja, "
                            f"{orc['min']} a {orc['max']} palavras. "
                            + (f"Corte {max(1, n_pal - orc['max'])} palavras ou mais." if duracao > hi
                               else f"Escreva mais {max(1, orc['min'] - n_pal)} palavras.")
                            + "\nVersão reprovada (edite esta):\n" + roteiro.versao_anterior(rot))
            elif nota < NOTA_MINIMA:
                feedback = "nota de retenção baixa: " + "; ".join(motivos)
            else:
                segue = True
                if em_etapas and guardado is None:
                    try:
                        vr = juiz.julgar_roteiro(canal, rot.model_dump(), cenas, duracao, pasta, contexto, local=juiz_local)
                    except limite.LimiteClaude:
                        if melhor is None:
                            raise
                        break
                    except ErroFabrica as e:
                        log(f"[volta {volta}] juiz do roteiro indisponível ({e}); sigo sem essa porta")
                    else:
                        log(f"[volta {volta}] etapa roteiro: juiz {vr.nota}/10" + (f" ({'; '.join(vr.problemas)})" if vr.problemas else ""))
                        notas_etapas.append({"volta": volta, "etapa": "roteiro", "nota": vr.nota, "problemas": vr.problemas})
                        if vr.nota < NOTA_ROTEIRO or vr.erro_de_fato:
                            segue = False
                            fato = f"ERRO DE FATO: {vr.erro_de_fato_qual}. " if vr.erro_de_fato else ""
                            atual = (vr.nota, roteiro.versao_anterior(rot), vr.problemas, vr.correcoes)
                            if melhor_roteiro is None or (vr.nota >= melhor_roteiro[0] and not vr.erro_de_fato):
                                melhor_roteiro, piorou = atual, ""
                            else:
                                piorou = (f"A última reescrita caiu para {vr.nota} porque: {'; '.join(vr.problemas[:3])}. "
                                          "Não repita isso. Volte à melhor versão (abaixo) e mude só o que o juiz apontou nela.\n")
                            if not vr.erro_de_fato and (melhor_escrito is None or vr.nota >= melhor_escrito[0]):
                                shutil.copy(pasta / "narracao.wav", pasta / "narracao-melhor.wav")
                                melhor_escrito = (vr.nota, (rot, origem, cenas, palavras, duracao, nota, motivos))
                            b = melhor_roteiro
                            feedback = (f"{fato}etapa roteiro: nota do juiz {b[0]}/10 (mínimo {NOTA_ROTEIRO} nesta porta; nada foi renderizado). {piorou}"
                                        f"Problemas: {'; '.join(b[2])}. Corrija: {b[3]}"
                                        "\nMelhor versão até agora (edite esta, mantenha o que o juiz não criticou e continue dentro do "
                                        "orçamento de palavras):\n" + b[1])
                            if volta >= VOLTAS_ROTEIRO and melhor_escrito and melhor_escrito[0] >= PISO_ROTEIRO:
                                shutil.copy(pasta / "narracao-melhor.wav", pasta / "narracao.wav")
                                rot, origem, cenas, palavras, duracao, nota, motivos = melhor_escrito[1]
                                segue, feedback = True, ""
                                log(f"[volta {volta}] sigo com o melhor roteiro até aqui (juiz {melhor_escrito[0]}); quem decide se vai ao ar é a nota do vídeo")
                if segue:
                    pr25, cenas_vis, reprovou_prancheta = None, cenas, ""
                    if motor_25d:  # motor 2.5D do canal (fabrica/orbita_fatos.py); se falhar, o visual antigo com o mesmo roteiro
                        try:
                            olhadas = pasta / "juiz-prancheta-melhor"  # os quadros da melhor prancheta até aqui
                            def _refazer(fb, pr):
                                """retoque olhando os quadros; sem eles (ou se a conferência recusar), a prancheta inteira de novo"""
                                if em_etapas and nome3d == "maquete" and pr is not None and olhadas.exists():
                                    try:
                                        return orbita_fatos.retocar(canal, rot.model_dump(), cenas, pr, fb, olhadas, dr25)
                                    except limite.LimiteClaude:
                                        raise
                                    except ErroFabrica as e:
                                        log(f"[volta {volta}] {str(e)[:300]}; refaço a prancheta inteira")
                                return orbita_fatos.montar(canal, rot.model_dump(), cenas, fb, pr, dr25)
                            if guardado is None:
                                shutil.rmtree(olhadas, ignore_errors=True)  # roteiro novo: os quadros eram de outra história
                            pr25 = _refazer(feedback_visual, prancheta)
                            p25 = orbita_fatos.props(pr25, canal, rot.model_dump(), cenas, palavras, duracao, pasta / "narracao.wav", dr25)
                            log(f"[2.5D] prancheta: {orbita_fatos.ritmo(p25['planos'])}")
                            if em_maquete and not em_etapas:  # com etapas, o juiz da prancheta já recebe a medida
                                def _refaz(fb, pr):
                                    n = orbita_fatos.montar(canal, rot.model_dump(), cenas, fb, pr, dr25)
                                    return n, orbita_fatos.props(n, canal, rot.model_dump(), cenas, palavras, duracao, pasta / "narracao.wav", dr25)
                                pr25, p25 = sem_defeito(motor3d, pr25, p25, pasta, _refaz)
                            sem_subir_pr = 0
                            melhor_pr = None  # 01/01: (nota, prancheta, props, correções): a próxima tentativa parte da melhor, não da última
                            for tent in range(1, PRANCHETAS + 1) if em_etapas else ():
                                info = motor3d.parados(p25, pasta)
                                for q in info:
                                    q["trecho"] = pr25.planos[q["plano"] - 1].trecho
                                try:
                                    vp = juiz.julgar_prancheta(canal, rot.model_dump(), info, pasta / "juiz-prancheta", duracao,
                                                               contexto + "\n" + motor3d.CONTEXTO_JUIZ, local=juiz_local)
                                except limite.LimiteClaude:
                                    raise
                                except ErroFabrica as e:
                                    log(f"[volta {volta}] juiz da prancheta indisponível ({e}); sigo sem essa porta")
                                    break
                                log(f"[volta {volta}] etapa prancheta {tent}/{PRANCHETAS}: juiz {vp.nota}/10"
                                    + (f" ({'; '.join(vp.problemas)})" if vp.problemas else ""))
                                notas_etapas.append({"volta": volta, "etapa": "prancheta", "nota": vp.nota, "problemas": vp.problemas})
                                if SO_QUADROS:  # fica tudo guardado para olhar e, se valer, terminar à mão
                                    alvo_q = pasta / f"quadros-{volta}-{tent}-{vp.nota}"; shutil.rmtree(alvo_q, ignore_errors=True)
                                    if (pasta / "juiz-prancheta").exists():
                                        shutil.copytree(pasta / "juiz-prancheta", alvo_q)
                                    alvo_q.mkdir(exist_ok=True)
                                    for nome_q, txt_q in (("prancheta", pr25.model_dump_json(indent=1, exclude_defaults=True)), ("roteiro", rot.model_dump_json(indent=1)), ("juiz", vp.model_dump_json(indent=1))):
                                        (alvo_q / f"{nome_q}.json").write_text(txt_q, encoding="utf-8")
                                if vp.nota >= NOTA_PRANCHETA:
                                    break
                                if melhor_pr is None or vp.nota >= melhor_pr[0]:
                                    sem_subir_pr = 0 if melhor_pr is None or vp.nota > melhor_pr[0] else sem_subir_pr + 1
                                    melhor_pr, caiu = (vp.nota, pr25, p25, vp.problemas, vp.correcoes), ""
                                    shutil.rmtree(olhadas, ignore_errors=True)
                                    if (pasta / "juiz-prancheta").exists():
                                        shutil.copytree(pasta / "juiz-prancheta", olhadas)
                                else:
                                    sem_subir_pr += 1
                                    caiu = f" A última tentativa caiu para {vp.nota} porque: {'; '.join(vp.problemas[:3])}. Não repita isso: parta da prancheta abaixo."
                                feedback_visual = (f"etapa prancheta: o juiz viu um quadro parado por plano e deu {melhor_pr[0]}/10 (mínimo "
                                                   f"{NOTA_PRANCHETA}). Problemas: {'; '.join(melhor_pr[3])}. Corrija: {melhor_pr[4]}{caiu}")
                                if tent == PRANCHETAS or sem_subir_pr >= SEM_MELHORAR:
                                    if melhor_pr[0] >= PISO_PRANCHETA:
                                        pr25, p25 = melhor_pr[1:3]
                                        break
                                    if SO_QUADROS:
                                        raise _CanalNovoPara(f"ensaio só de quadros: a prancheta parou em {melhor_pr[0]}")
                                    raise _PranchetaReprovada(melhor_pr[1], feedback_visual)
                                if melhor is None:
                                    _canal_novo_para(slug, volta, conta_volta=False)
                                pr25 = _refazer(feedback_visual, melhor_pr[1])
                                p25 = orbita_fatos.props(pr25, canal, rot.model_dump(), cenas, palavras, duracao, pasta / "narracao.wav", dr25)
                            if SO_QUADROS:
                                raise _CanalNovoPara(f"ensaio só de quadros: parei na volta {volta} antes do vídeo")
                            if em_maquete:
                                motor3d.renderizar(p25, pasta / "narracao.wav", video, rascunho=rascunho)
                            else:
                                renderizar(p25, pasta / "narracao.wav", video, rascunho=rascunho, composicao="Orbita")
                            prancheta, cenas_vis = pr25, orbita_fatos.cenas_juiz(pr25, p25["planos"])
                        except _PranchetaReprovada as e:
                            # só a prancheta é refeita na próxima volta: roteiro e narração ficam; nada foi renderizado
                            guardado, prancheta, pr25 = (rot, origem, cenas, palavras, duracao, nota, motivos), e.pr, None
                            reprovou_prancheta = str(e)
                        except oficina.PecaPrincipal as e:  # objeto do gancho que não saiu: volta reprovada, nada de caixa de papelão nem visual antigo
                            log(f"[volta {volta}] {e}")
                            guardado, pr25 = (rot, origem, cenas, palavras, duracao, nota, motivos), None
                            reprovou_prancheta = feedback_visual = str(e)
                        except limite.LimiteClaude as e:  # 01/01: sem uso do Claude não troca de visual: fica a melhor volta ou a próxima rodada
                            if melhor is None:
                                raise
                            log(f"[volta {volta}] {e}; fico com a melhor volta")
                            break
                        except _CanalNovoPara:
                            raise
                        except ErroFabrica as e:
                            pr25 = None
                            if em_etapas:  # 01/01: canal novo só vai ao ar no visual dele; motor que falhou refaz a prancheta na volta seguinte
                                log(f"[volta {volta}] o motor 3D falhou ({str(e)[:400]}); nada de visual antigo")
                                guardado = (rot, origem, cenas, palavras, duracao, nota, motivos)
                                reprovou_prancheta = feedback_visual = f"o motor 3D recusou a prancheta: {str(e)[:400]}"
                            else:
                                log(f"[2.5D] sem o motor nesta volta ({str(e)[:400]}); uso o visual antigo")
                    if pr25 is None and not reprovou_prancheta:
                        props = montar_props(canal, cenas, palavras, "narracao.wav", duracao)
                        renderizar(props, pasta / "narracao.wav", video, rascunho=rascunho)
                    problemas = [] if rascunho else checar_video(video, duracao, canal["duracao_alvo"], minimo_do_canal(canal), voz=pasta / "narracao.wav") if not reprovou_prancheta else []
                    if reprovou_prancheta:
                        feedback = reprovou_prancheta + " (nada foi renderizado; a próxima volta refaz só a prancheta)"
                    elif problemas:
                        feedback = "vídeo reprovado na checagem: " + "; ".join(problemas)
                    elif rascunho:
                        melhor = (None, dict(rot=rot, cenas=cenas, duracao=duracao, nota=nota, motivos=motivos, juiz=None, metodo=(nome3d if em_maquete else "orbita-25d") if pr25 else "short", creditos=orbita_fatos.creditos(pr25), abre=pr25.planos[0].fundo if pr25 else None))
                        break
                    else:
                        try:
                            na_maquete = bool(pr25) and em_maquete
                            ver, _ = juiz.julgar(canal, rot.model_dump(), cenas_vis, video, duracao,
                                                 contexto + ("\n" + (motor3d.CONTEXTO_JUIZ if na_maquete else orbita_fatos.CONTEXTO_JUIZ) if pr25 else ""),
                                                 motor="maquete" if na_maquete else "short", local=bool(os.environ.get("FABRICA_JUIZ_LOCAL")))
                        except ErroFabrica as e:
                            log(f"[volta {volta}] juiz indisponível ({e}); o vídeo fica guardado até ele responder")
                            if melhor is None:  # sem juiz não dá para comparar: fica a melhor já julgada, se houver
                                melhor = (-1.0, dict(rot=rot, cenas=cenas, duracao=duracao, nota=nota, motivos=motivos, juiz=None, metodo=(nome3d if em_maquete else "orbita-25d") if pr25 else "short", creditos=orbita_fatos.creditos(pr25), abre=pr25.planos[0].fundo if pr25 else None))
                            historico.append({"volta": volta, "juiz": "indisponivel"})
                            break
                        log(f"[volta {volta}] juiz {ver.nota}/10" + (f" ({'; '.join(ver.problemas)})" if ver.problemas else ""))
                        historico.append({"volta": volta, "nota_juiz": ver.nota, "problemas": ver.problemas})
                        dados = dict(rot=rot, cenas=cenas, duracao=duracao, nota=nota, motivos=motivos, juiz=ver.model_dump(),
                                     metodo=(nome3d if em_maquete else "orbita-25d") if pr25 else "short", creditos=orbita_fatos.creditos(pr25), abre=pr25.planos[0].fundo if pr25 else None)
                        if melhor_que(ver.nota, ver.erro_de_fato, melhor):
                            melhor, sem_subir = (ver.nota, dados), 0
                            shutil.copy(video, pasta / "melhor.mp4")
                            for de, para in (("props.json", "melhor-props.json"), ("narracao.wav", "melhor-som.wav")):  # 01/01: o som novo entra no fim, sobre a volta escolhida
                                if (pasta / de).exists():
                                    shutil.copy(pasta / de, pasta / para)
                            if pr25:
                                (pasta / "prancheta.json").write_text(pr25.model_dump_json(indent=1, exclude_defaults=True), encoding="utf-8")
                        else:
                            sem_subir += 1
                        if UMA_JULGADA:
                            break
                        if pr25:  # a próxima prancheta corrige o que o juiz viu no visual
                            feedback_visual = f"o juiz deu {ver.nota}/10. Problemas: {'; '.join(ver.problemas)}. Corrija: {ver.correcoes}"
                        if ver.nota >= juiz.NOTA_APROVA and not ver.erro_de_fato:
                            break
                        fato = f"ERRO DE FATO: {ver.erro_de_fato_qual}. " if ver.erro_de_fato else ""
                        feedback = (f"{fato}nota do juiz {ver.nota}/10. Problemas: {'; '.join(ver.problemas)}. Corrija: {ver.correcoes}"
                                    "\nVersão julgada (edite esta e continue dentro do orçamento de palavras):\n"
                                    + roteiro.versao_anterior(rot))
                        # a causa está na imagem: a próxima volta mantém o roteiro aprovado e refaz só a prancheta
                        guardado = ((rot, origem, cenas, palavras, duracao, nota, motivos)
                                    if em_etapas and pr25 and getattr(ver, "etapa", "") in ("prancheta", "motor") and not ver.erro_de_fato else None)
        if feedback and origem == "central" and volta == 1:
            _avisar_central(slug, dia, "reprovado", feedback[:500])
        if feedback:
            log(f"[volta {volta}] reprovada: {feedback}")
            historico.append({"volta": volta, "reprovado": feedback[:300]})
        if melhor and melhor[0] is not None and melhor[0] >= juiz.NOTA_APROVA and not tem_erro_de_fato(melhor[1]):
            break
        if ultima:
            break
        if parar_cedo(sem_subir, melhor):
            log(f"[volta {volta}] parei cedo: {PACIENCIA} voltas julgadas seguidas não superaram a melhor nota "
                f"({melhor[0]}); sigo com a melhor volta")
            break
    if melhor is None:
        raise ErroFabrica(f"nenhuma das {ITERACOES} voltas passou nas regras: {feedback}")
    nota_juiz, d = melhor
    nota_juiz = None if nota_juiz is not None and nota_juiz < 0 else nota_juiz  # -1 = juiz indisponível
    if (pasta / "melhor.mp4").exists():
        shutil.move(pasta / "melhor.mp4", video)  # o vídeo final é o da melhor volta, não o da última
        som = efeitos.aplicar(canal, pasta, video)  # `som: novo` no canal; se falhar, fica o som antigo
    else:
        som = None
    rot, cenas, duracao, nota, motivos = d["rot"], d["cenas"], d["duracao"], d["nota"], d["motivos"]
    aprovado_juiz = nota_juiz is not None and nota_juiz >= juiz.NOTA_APROVA
    capa(video, min(1.2, duracao / 2), pasta / "capa.jpg")
    meta = {**rot.model_dump(), "pauta": tema, "roteiro_por": origem, "nota_retencao": nota, "motivos": motivos,
            "duracao": duracao, "nota_juiz": nota_juiz, "juiz_versao": juiz.versao_ativa(), "juiz": d["juiz"], "voltas": historico,
            "brief_dados": contexto, "estrutura": estrutura, "braco": braco, "skills_roteiro": skills_roteiro.usadas, "skills_julgamento": skills_juiz.usadas, "skills_faltando": faltando, "avisos_leves": avisos_leves,
            **({"escrita": "nova"} if config.escrita_nova(canal) else {}),
            **({"som": som} if som else {}),
            **({"etapas": notas_etapas} if em_etapas else {}),
            "emoji_animado": any(lottie_do_emoji(c.icone) for c in rot.cenas), "metodo": d.get("metodo", "short"),
            **({"creditos": d["creditos"]} if d.get("creditos") else {})}
    (pasta / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    # pedido dele (19/12): nota baixa ou skill faltando não seguram o vídeo; segue o melhor. Juiz fora do ar segura (01/01)
    # e fica registrado no meta.json. Só o canal com aprovacao_humana (casos reais) espera o ok.
    if not aprovado_juiz:
        log(f"[aviso] {slug} {dia}: nenhuma volta chegou à nota {juiz.NOTA_APROVA}; fica o melhor vídeo (juiz {nota_juiz})")
    precisa_ok = bool(canal.get("aprovacao_humana"))
    status = "rascunho" if rascunho else ("aguardando_aprovacao" if precisa_ok else "pronto")
    sem_nota = not rascunho and nota_juiz is None and not completa
    if sem_nota:  # dono, 01/01: "concerte isso": vídeo sem nota não vai ao ar; a próxima rodada pede só a nota
        status = pendente.AGUARDA
    minimo = juiz.minimo_para_ir_ao_ar(canal)
    if not rascunho and not sem_nota and (nota_juiz or 0) < minimo and canal.get("so_com_nota") and status in ("pronto", "aguardando_aprovacao"):
        # 27/12 (canais novos, pedido de qualidade exemplar): abaixo da nota mínima não vai ao ar; o dia fica sem post
        status = "abaixo_da_nota"
        alertar(f"{slug} {dia}: dia sem post, a melhor volta ficou com juiz {nota_juiz} (mínimo {minimo})")
    if not rascunho and tem_erro_de_fato(d):
        status = "bloqueado_fato"  # pedido dele (19/12): erro de fato não publica; o dia é pulado
        log(f"[bloqueado] {slug} {dia}: erro de fato em todas as voltas julgadas: {d['juiz'].get('erro_de_fato_qual', '')}")
        alertar(f"{slug} {dia}: dia pulado, erro de fato em todas as voltas julgadas (o vídeo não foi publicado)")
    if not rascunho and origem == "central" and not completa:
        _avisar_central(slug, dia, "reprovado" if status == "bloqueado_fato" else "usado")
    log(f"[produzir] {slug} {dia} {versao}: {status}, {duracao:.1f} s, retenção {nota}, juiz {nota_juiz}, título \"{rot.titulo}\"")
    if rascunho:
        return {"status": status}
    campos = dict(pauta=tema, status=status, titulo=rot.titulo, nota=nota,
                  nota_juiz=nota_juiz, juiz_versao=juiz.versao_ativa(), voltas=volta, juiz_problemas=((d["juiz"] or {}).get("problemas") or [])[:3],
                  duracao=duracao, roteiro_por=origem, skills_faltando=faltando,
                  estrutura=estrutura, cenas_tipos=[c.tipo for c in rot.cenas], braco=braco,
                  mecanismo_gancho=rot.mecanismo_gancho, palavra_chave=rot.palavra_chave)
    if not completa:
        campos["guardado"] = pendente.onde() if sem_nota else None
    if animacao:
        campos["animacao"] = animacao
    if som:
        campos["som"] = "antigo (falhou)" if som.get("erro") else "novo"  # 01/01: a leitura dos 10 vídeos precisa saber qual som cada um levou
    if d.get("abre"):
        campos["abre_em"] = d["abre"]  # cenário do quadro 0: os próximos 2 vídeos do canal abrem em outro
    if completa:
        return estado.atualizar(slug, dia.isoformat(), completa=campos)["completa"]
    return estado.atualizar(slug, dia.isoformat(), **campos)


def produzir_dia(slug: str, dia, rascunho: bool = False, pauta_forcada: str | None = None) -> dict:
    """A curta sempre; a completa do TikTok só quando a conta de lá tem 10 mil+ seguidores. Vídeo que já está pronto e só
    espera a nota não é refeito: pede a nota. Sem a nota, EsperaNota: o dia fica para a próxima rodada, sem contar falha."""
    if not rascunho and pendente.espera(estado.registro(slug, dia.isoformat())):
        reg = pendente.julgar(slug, dia)
        if reg.get("status") != "refazer":
            return reg
    reg = _produzir_dia(slug, dia, rascunho, pauta_forcada)
    if not rascunho and reg.get("status") == pendente.AGUARDA:
        raise limite.EsperaNota(f"{slug} {dia}: vídeo pronto e guardado; falta só a nota do juiz")
    return reg


def _produzir_dia(slug: str, dia, rascunho: bool = False, pauta_forcada: str | None = None) -> dict:
    if carregar_canal(slug).get("metodo") == "serie":  # Os Sem-Manual: fabrica/serie.py
        from . import serie

        return serie.produzir(slug, dia, rascunho=rascunho)
    if carregar_canal(slug).get("metodo") == "orbita-2d":  # Lenda Viva / Living Legend Tales: fabrica/lenda.py
        from . import lenda

        return lenda.produzir(slug, dia, rascunho=rascunho, pauta_forcada=pauta_forcada)
    reg = produzir(slug, dia, rascunho=rascunho, pauta_forcada=pauta_forcada)
    canal = carregar_canal(slug)
    if versao_tiktok(canal, analise.carregar(slug).get("plataformas")) == "completa":
        try:
            produzir(slug, dia, rascunho=rascunho, versao="completa", pauta_forcada=pauta_forcada or reg.get("pauta"))
        except ErroFabrica as e:
            log(f"[aviso] {slug} {dia}: versão completa do TikTok não saiu ({e}); o TikTok fica com a curta")
    return reg


def publicar(slug: str, dia, plataforma: str, real: bool) -> dict:
    canal = carregar_canal(slug)
    if not canal.get(plataforma):
        log(f"[publicar] {slug} {plataforma}: canal sem conta nessa plataforma, pulando")
        return {}
    reg = estado.registro(slug, dia.isoformat())
    pasta = pasta_video(slug, dia)
    video, arq_meta = pasta / "video.mp4", pasta / "meta.json"
    comp = reg.get("completa") or {}
    if plataforma == "tiktok" and comp.get("status") in ("pronto", "aprovado") and (pasta / "completa" / "video.mp4").exists():
        # conta do TikTok com 10 mil+ seguidores: vai a versão completa (o YouTube segue com a curta)
        video, arq_meta = pasta / "completa" / "video.mp4", pasta / "completa" / "meta.json"
        log(f"[publicar] {slug} {dia} tiktok: versão completa ({comp.get('duracao', 0):.0f} s)")
    if reg.get(plataforma, {}).get("ok"):
        log(f"[publicar] {slug} {dia} {plataforma}: já enviado")
        return reg
    tema_dia = (reg.get("pauta") or "").strip().lower()
    do_canal = [(s, d, r) for s in irmaos(slug) for d, r in estado.ler().get(s, {}).items() if (s, d) != (slug, dia.isoformat())]
    for _, outro_dia, r in do_canal:   # com a fila do segundo vídeo do dia, se o canal tem uma
        if tema_dia and (r.get("pauta") or "").strip().lower() == tema_dia \
                and (r.get(plataforma) or {}).get("ok"):
            raise ErroFabrica(f"{slug} {dia}: pauta repetida (já enviada em {outro_dia}): não publico duas vezes")
    if reg.get("status") == "aguardando_aprovacao":
        raise ErroFabrica(f"{slug} {dia}: esperando sua aprovação (python -m fabrica aprovar ...)")
    if reg.get("status") not in ("pronto", "aprovado") or not video.exists():
        raise ErroFabrica(f"{slug} {dia}: vídeo não está pronto")
    meta = json.loads(arq_meta.read_text(encoding="utf-8"))
    if plataforma == "youtube" and not isinstance(meta.get("nota_juiz"), (int, float)):
        raise limite.EsperaNota(f"{slug} {dia}: vídeo sem nota do juiz não é enviado")
    quando = horario_canal(canal, plataforma, dia)
    if plataforma == "youtube":
        from datetime import datetime as _agora_dt, timedelta as _td, timezone as _tz

        agora = _agora_dt.now(_tz.utc)
        if quando < agora + _td(minutes=10):
            # rodada atrasada ou reenvio no mesmo dia: o horário já passou; publica daqui a 15 min
            quando = (agora + _td(minutes=15)).replace(second=0, microsecond=0)
            log(f"[publicar] {slug} {dia}: horário do canal já passou; agendo para {quando.isoformat()}")
    pode, motivo = pode_publicar(canal, real)
    if not pode:
        log(f"[ensaio] {slug} {plataforma}: enviaria \"{meta['titulo']}\" para {quando.isoformat()} ({motivo})")
        return {"ensaio": True, "motivo": motivo}
    if plataforma == "youtube":
        from .publicar_youtube import enviar

        # 19/12: 8 Shorts do Corte saíram com ~2 min de intervalo e todos ficaram em 0. Nunca 2 no mesmo canal
        # com menos de INTERVALO_MIN_H horas.
        for _, outro_dia, r in do_canal:
            ag = (r.get("youtube") or {}).get("agendado_para")
            if ag:
                from datetime import datetime as _dt

                dif = abs((_dt.fromisoformat(ag.replace("Z", "+00:00")) - quando).total_seconds()) / 3600
                if dif < INTERVALO_MIN_H:
                    raise ErroFabrica(f"{slug}: já há Short agendado a {dif:.1f} h deste ({outro_dia}); mínimo {INTERVALO_MIN_H} h")

        res = enviar(canal, video, meta, quando)
        if res["ficou_sem_agendamento"]:
            log("[aviso] YouTube aceitou o vídeo mas ele ficou privado, sem horário de publicação: confira no Studio")
    else:
        from .publicar_tiktok import enviar

        res = enviar(canal, video, meta)
        if res.get("modo") != "direto":
            log(f"[tiktok] rascunho no app de {canal['tiktok'].get('handle')}: cole esta legenda ao publicar -> {res['legenda']}")
    log(f"[publicar] {slug} {plataforma}: {res}")
    return estado.atualizar(slug, dia.isoformat(), **{plataforma: {"ok": True, **res}})


def ler_lote(txt: str) -> list[tuple[str, object, str]]:
    """'slug@AAAA-MM-DD=pauta | slug@AAAA-MM-DD=pauta' -> [(slug, data, pauta)]. Só produz, nunca publica."""
    from datetime import date as _date

    itens = []
    for parte in (txt or "").split("|"):
        parte = parte.strip()
        if not parte:
            continue
        cab, sep, tema = parte.partition("=")
        slug, arroba, dia = cab.strip().partition("@")
        if not (sep and arroba and tema.strip()):
            raise ErroFabrica(f"item do lote inválido: {parte!r} (use canal@AAAA-MM-DD=pauta)")
        if slug not in canais_cadastrados():
            raise ErroFabrica(f"canal desconhecido no lote: {slug}")
        itens.append((slug, _date.fromisoformat(dia.strip()), tema.strip()))
    if not itens:
        raise ErroFabrica("lote vazio")
    return itens


def cmd_lote(args) -> int:
    falhas = 0
    for slug, dia, tema in ler_lote(args.itens):
        try:
            produzir_dia(slug, dia, pauta_forcada=tema)
        except ErroFabrica as e:
            falhas += 1
            log(f"[erro] {slug} {dia}: {e}")
    return 1 if falhas else 0


PILOTOS = Path(__file__).resolve().parent.parent / "pilotos"


def carregar_piloto(slug: str) -> dict:
    arq = PILOTOS / f"{slug}.json"
    if not arq.exists():
        raise ErroFabrica(f"sem roteiro de piloto em pilotos/{slug}.json")
    d = json.loads(arq.read_text(encoding="utf-8"))
    if not d.get("pauta") or not isinstance(d.get("roteiro"), dict):
        raise ErroFabrica(f"pilotos/{slug}.json precisa de 'pauta' e 'roteiro'")
    roteiro.Roteiro.model_validate(d["roteiro"])
    return d


def piloto(slug: str, dia) -> dict:
    """Vídeo piloto de um canal novo (22/12/2026): produz com o roteiro do arquivo, nunca publica, e grava uma
    prévia (8 quadros numa folha + resumo) em pilotos/previas/ para quem não consegue baixar o artefato."""
    import subprocess
    import tempfile

    reg = produzir(slug, dia, roteiro_piloto=carregar_piloto(slug))
    # 22/12: o 2º piloto levou nota menor porque o juiz viu o 1º como "título recente" e cobrou tema repetido.
    # Piloto não é vídeo do canal: status próprio, fora dos títulos recentes e da sequência anterior.
    reg = estado.atualizar(slug, dia.isoformat(), status="piloto", status_producao=reg.get("status"))
    pasta = pasta_video(slug, dia)
    video = pasta / "video.mp4"
    destino = PILOTOS / "previas"
    destino.mkdir(parents=True, exist_ok=True)
    meta = json.loads((pasta / "meta.json").read_text(encoding="utf-8")) if (pasta / "meta.json").exists() else {}
    if video.exists():
        with tempfile.TemporaryDirectory() as tmp:
            qs = juiz.quadros(video, Path(tmp), float(meta.get("duracao") or reg.get("duracao") or 30), n=8)
            entrada = []
            for q in qs:
                entrada += ["-i", str(q)]
            subprocess.run(["ffmpeg", "-y", "-v", "error", *entrada, "-filter_complex",
                            "".join(f"[{i}:v]scale=270:-2[q{i}];" for i in range(len(qs)))
                            + "".join(f"[q{i}]" for i in range(len(qs))) + f"hstack=inputs={len(qs)}",
                            "-q:v", "4", str(destino / f"{slug}.jpg")], check=True)
    resumo = {k: meta.get(k) for k in ("titulo", "pauta", "duracao", "nota_retencao", "motivos", "nota_juiz",
                                         "voltas", "avisos_leves", "roteiro_por")}
    resumo["status"] = reg.get("status_producao") or reg.get("status")
    # o roteiro final (a fábrica reescreve nas voltas): para conferir os fatos sem baixar o artefato
    resumo["cenas"] = [{k: c.get(k) for k in ("tipo", "fala", "texto") if c.get(k)} for c in meta.get("cenas", [])]
    resumo["fontes"] = meta.get("fontes", [])
    (destino / f"{slug}.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"[piloto] {slug}: {resumo['status']}, {resumo.get('duracao')} s, \"{resumo.get('titulo')}\"")
    return resumo


def julgar_video(slug: str, video: Path, arq_roteiro: Path, motor: str = "maquete") -> dict:
    """Vídeo feito fora do ciclo (a maquete 3D sai do Blender, no PC com placa de vídeo): passa pelas mesmas regras
    de código e pelo mesmo juiz, com o mesmo mínimo. Não produz, não muda estado e não publica. Grava
    <video>.juiz.json. roteiro.json: {titulo, palavra_chave, mecanismo_gancho, cenas: [{tipo, inicio, duracao,
    fala, texto}], fontes: [...]}."""
    canal = carregar_canal(slug)  # versão curta: é a que vai ao YouTube
    rot = json.loads(arq_roteiro.read_text(encoding="utf-8"))
    cenas = rot.get("cenas") or []
    if not cenas or any(not {"tipo", "inicio", "duracao"} <= set(c) for c in cenas):
        raise ErroFabrica("roteiro precisa de 'cenas' com tipo, inicio e duracao")
    duracao = max(c["inicio"] + c["duracao"] for c in cenas)
    erros = checar_video(video, duracao, canal["duracao_alvo"], minimo_do_canal(canal))
    if canal.get("checar_fatos") and len(rot.get("fontes") or []) < int(canal.get("fontes_minimas", 1)):
        erros.append(f"faltam fontes: o canal pede {canal.get('fontes_minimas', 1)}")
    ver, usadas = juiz.julgar(canal, rot, cenas, video, duracao, motor=motor, local=True, n_quadros=16)
    aprovado = not erros and ver.nota >= juiz.NOTA_APROVA and not ver.erro_de_fato
    saida = {"canal": slug, "motor": motor, "video": video.name, "duracao": duracao, "erros_codigo": erros,
             "juiz": ver.model_dump(), "skills_julgamento": usadas, "nota_minima": juiz.NOTA_APROVA, "aprovado": aprovado}
    video.with_suffix(".juiz.json").write_text(json.dumps(saida, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"[julgar-video] {slug} {video.name}: juiz {ver.nota}/10, {'APROVADO' if aprovado else 'reprovado'}"
        + (f" | código: {'; '.join(erros)}" if erros else ""))
    for pr in ver.problemas:
        log(f"  - {pr}")
    log(f"  correções: {ver.correcoes}")
    return saida


def _passou_do_prazo(media_volta_s: float = 0.0) -> bool:
    """Prazo da rodada e fatia do canal (fabrica/prazo.py, 29/12)."""
    return prazo.passou(media_volta_s)


def conferir(slug: str, dia, real: bool) -> str:
    """Conferência automática: o canal tem post neste dia? Se não, refaz o que faltar e registra o motivo."""
    reg = estado.registro(slug, dia.isoformat())
    if (reg.get("youtube") or {}).get("ok"):
        return "ok"
    if not carregar_canal(slug).get("youtube"):
        return "sem youtube"
    if not dia_do_canal(carregar_canal(slug), dia) and not pendente.espera(reg):
        return "não é dia de vídeo deste canal"
    motivo = reg.get("status") or "sem vídeo"
    tentativas = int((reg.get("conferencia") or {}).get("tentativas", 0)) + 1
    if tentativas > 3:
        return f"desisti depois de 3 conferências ({motivo})"
    for tentativa in range(2):
        try:
            produzir_dia(slug, dia)
            reg = estado.registro(slug, dia.isoformat())
            if reg.get("status") == "aguardando_aprovacao":
                return "pronto, esperando aprovação"
            publicar(slug, dia, "youtube", real)
            estado.atualizar(slug, dia.isoformat(), conferencia={"tentativas": tentativas, "motivo": motivo, "refeito": True})
            return f"refeito ({motivo})"
        except SemEpisodio as e:
            return str(e)
        except (limite.LimiteClaude, limite.EsperaNota):
            raise  # não é falha do vídeo: não gasta uma das 3 conferências
        except ErroFabrica as e:
            if "pauta repetida" in str(e) and tentativa == 0:
                # o tema já saiu em outro dia: guarda o antigo e faz outro vídeo com outra pauta
                r = estado.registro(slug, dia.isoformat())
                estado.atualizar(slug, dia.isoformat(), status="substituido", pauta=None,
                                 pauta_anterior=r.get("pauta"), titulo_anterior=r.get("titulo"))
                pasta = pasta_video(slug, dia)
                if (pasta / "video.mp4").exists():
                    (pasta / "video.mp4").rename(pasta / "video-substituido.mp4")
                continue
            estado.atualizar(slug, dia.isoformat(), conferencia={"tentativas": tentativas, "motivo": motivo,
                                                                  "erro": str(e)[:300]})
            raise
    return "sem saída"


def pular_ciclo(slug: str, dia) -> str:
    """Motivo para o ciclo não produzir este canal hoje, ou "" para produzir."""
    reg = estado.registro(slug, dia.isoformat())
    if (reg.get("youtube") or {}).get("ok"):
        return "já enviado ao YouTube, não refaço o vídeo"  # 29/12: refazia os 4 prontos (~2 h à toa)
    if int(reg.get("ciclo_tentativas", 0)) >= MAX_TENTATIVAS_CICLO:
        return f"já falhou {MAX_TENTATIVAS_CICLO} vezes neste dia; fica para a conferência"
    return ""


def _sem_folga(slug: str, dias: list) -> str:
    """01/01: com a janela do Claude no fim, não começa vídeo que gastaria o que é do juiz. Vídeo já pronto segue para o envio,
    e a minissérie também: ela só monta o episódio que já está escrito."""
    regs = [estado.registro(slug, d.isoformat()) for d in dias]
    if not dias or carregar_canal(slug).get("metodo") == "serie" or all(r.get("status") in ("pronto", "aprovado", pendente.AGUARDA) for r in regs):
        return ""
    return limite.motivo(grupo_canal(slug) == "novos")


def _contar_tentativa(args, slug: str, dia) -> None:
    if args.cmd == "ciclo" and not args.rascunho:
        n = int(estado.registro(slug, dia.isoformat()).get("ciclo_tentativas", 0)) + 1
        estado.atualizar(slug, dia.isoformat(), ciclo_tentativas=n)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="fabrica")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analisar")
    a.add_argument("--arquivo")
    sub.add_parser("medir")
    sub.add_parser("amostra")
    lo = sub.add_parser("lote")
    lo.add_argument("--itens", required=True)
    for nome in ("produzir", "publicar", "aprovar", "ciclo", "conferir", "piloto"):
        p = sub.add_parser(nome)
        p.add_argument("--canal", default="todos")
        p.add_argument("--data", default="amanha")
        p.add_argument("--real", action="store_true")
        p.add_argument("--rascunho", action="store_true")
        p.add_argument("--plataforma", choices=["youtube", "tiktok"], default="youtube")
    jv = sub.add_parser("julgar-video")
    jv.add_argument("--canal", required=True)
    jv.add_argument("--video", required=True)
    jv.add_argument("--roteiro", required=True)
    jv.add_argument("--motor", default="maquete", choices=["maquete", "short"])
    lg = sub.add_parser("longo")
    lg.add_argument("--canal", default="todos")  # todos = canais no ar com o bloco `longo` no yaml
    lg.add_argument("--data", default="")        # dia da publicação; vazio = o próximo dia de longo do canal
    lg.add_argument("--tema", default="")
    lg.add_argument("--real", action="store_true")
    lg.add_argument("--conferir", action="store_true")
    lg.add_argument("--so-data", action="store_true")  # só mostra o dia da publicação (o workflow usa no nome do artefato)
    cg = sub.add_parser("colagem")               # canais de colagem: 1 longo e 3 Shorts por semana (fabrica/colagem.py)
    cg.add_argument("--canal", required=True)
    cg.add_argument("--data", default="")        # dia do vídeo longo; vazio = o próximo
    cg.add_argument("--tema", default="")
    cg.add_argument("--real", action="store_true")
    cg.add_argument("--ate", default="", choices=["", "roteiro", "fotos", "prancheta", "narração", "juiz"])
    cg.add_argument("--so-data", action="store_true")
    cg.add_argument("--sem-espera", action="store_true")  # começa mesmo com a janela do Claude apertada (teste à mão)
    args = ap.parse_args(argv)
    if args.cmd == "colagem":
        from . import colagem

        return colagem.cmd(args)
    if args.cmd == "julgar-video":
        try:
            return 0 if julgar_video(args.canal, Path(args.video), Path(args.roteiro), args.motor)["aprovado"] else 1
        except ErroFabrica as e:
            log(f"[erro] julgar-video: {e}")
            return 2
    if args.cmd == "longo":
        from . import longo

        return longo.cmd(args)
    if args.cmd == "analisar":
        return cmd_analisar(args)
    if args.cmd == "medir":
        return cmd_medir(args)
    if args.cmd == "amostra":
        from .amostra import main as amostra

        return amostra()
    if args.cmd == "lote":
        return cmd_lote(args)
    dia = data_alvo(args.data)
    if args.canal in ("todos", "novos"):
        canais = todos_canais("principal" if args.canal == "todos" else "novos")
    else:
        canais = [c.strip() for c in args.canal.split(",") if c.strip()]
    desconhecidos = [c for c in canais if c not in canais_cadastrados()]
    if desconhecidos:
        log(f"[ERRO] canal desconhecido: {', '.join(desconhecidos)}")
        return 1
    falhas, esperam = 0, []
    dias_cmd = (dia, dia + timedelta(days=1)) if args.cmd == "conferir" else (dia,)

    def _pendente(s: str) -> bool:
        return any(precisa_rodar(s, d, args.cmd) for d in dias_cmd)

    if args.cmd in ("ciclo", "conferir") and not args.rascunho:
        # 01/01: a nota que faltou vem antes de qualquer vídeo novo, enquanto ainda há uso do Claude
        for slug in canais:
            for d in dias_cmd:
                if pendente.espera(estado.registro(slug, d.isoformat())):
                    try:
                        pendente.julgar(slug, d)
                    except ErroFabrica as e:
                        log(f"[juiz] {e}")
    for i, slug in enumerate(canais):
        if args.cmd in ("ciclo", "conferir") and not args.rascunho:
            # 29/12: fatia de tempo por canal, guardando para os canais seguintes que ainda não têm o vídeo
            if not _pendente(slug):
                prazo.fechar_canal()
            else:
                depois = [carregar_canal(s).get("metodo") for s in canais[i + 1:] if _pendente(s)]
                fatia = prazo.abrir_canal(carregar_canal(slug).get("metodo"), depois)
                log(f"[tempo] {slug}: até {fatia:.0f} min nesta rodada ({len(depois)} canal(is) depois)")
        if args.cmd == "ciclo" and not args.rascunho:
            motivo = pular_ciclo(slug, dia) or ("" if dia_do_canal(carregar_canal(slug), dia) or pendente.espera(estado.registro(slug, dia.isoformat())) else "não é dia de vídeo deste canal")
            if motivo:
                log(f"[ciclo] {slug} {dia}: {motivo}")
                continue
        if args.cmd in ("ciclo", "conferir") and not args.rascunho and (falta := _sem_folga(slug, [d for d in dias_cmd if precisa_rodar(slug, d, args.cmd)])):
            log(f"[limite] {slug}: {falta}; fica para a próxima rodada, sem gastar tentativa")
            continue
        try:
            if args.cmd == "conferir":
                try:  # na véspera e no dia do vídeo longo, avisa se ele não está agendado (só avisa)
                    from . import longo

                    longo.avisar_falta(slug, dia)
                except Exception as e:
                    log(f"[aviso] conferência do longo de {slug} falhou: {e}")
                for d in (dia, dia + timedelta(days=1)):  # hoje e o agendamento de amanhã
                    log(f"[conferir] {slug} {d}: {conferir(slug, d, args.real)}")
                continue
            if args.cmd == "piloto":
                piloto(slug, dia)
                continue
            if args.cmd == "aprovar":
                estado.atualizar(slug, dia.isoformat(), status="aprovado")
                log(f"[aprovar] {slug} {dia}: aprovado")
                continue
            if args.cmd in ("produzir", "ciclo"):
                produzir_dia(slug, dia, rascunho=args.rascunho)
            if args.cmd == "publicar" or (args.cmd == "ciclo" and not args.rascunho):
                reg = estado.registro(slug, dia.isoformat())
                if args.cmd == "ciclo" and reg.get("status") == "aguardando_aprovacao":
                    log(f"[ciclo] {slug} {dia}: pronto, esperando sua aprovação antes de agendar")
                    continue
                if args.cmd == "ciclo" and reg.get("status") == "abaixo_da_nota":
                    # so_com_nota: o alerta já saiu na produção; dia sem post por escolha, não é falha da rodada
                    log(f"[ciclo] {slug} {dia}: abaixo da nota do juiz ({reg.get('nota_juiz')}), dia sem post")
                    continue
                publicar(slug, dia, args.plataforma, args.real)
        except SemEpisodio as e:
            log(f"[aviso] {e}")  # minissérie sem episódio na fila: dia sem post, não é falha
        except (limite.LimiteClaude, limite.EsperaNota) as e:
            log(f"[espera] {slug} {dia}: {e}; a próxima rodada continua, sem gastar tentativa")
            esperam.append(f"{slug}: {str(e)[:160]}")
        except ErroFabrica as e:
            if args.cmd == "publicar" and args.plataforma == "tiktok" and "não está pronto" in str(e):
                log(f"[tiktok] {slug} {dia}: sem vídeo pronto do dia")  # dia sem Short não é falha do TikTok
                continue
            if args.plataforma == "tiktok" and "scope_not_authorized" in str(e):
                # bloqueio conhecido: o app do TikTok ainda não tem a permissão de envio; registra e não marca falha
                log(f"[tiktok] {slug} {dia}: bloqueado, falta a permissão de envio de vídeos no app do TikTok")
                estado.atualizar(slug, dia.isoformat(), tiktok_bloqueado="scope_not_authorized")
                continue
            falhas += 1
            log(f"[ERRO] {slug} {dia}: {e}")
            _contar_tentativa(args, slug, dia)
        except Exception:  # erro inesperado: mostra o rastro, segue para o próximo canal
            falhas += 1
            log(f"[ERRO] {slug} {dia}: inesperado")
            traceback.print_exc()
            _contar_tentativa(args, slug, dia)
    if esperam:
        alertar("esperando o Claude, nada foi enviado sem nota: " + " | ".join(esperam))
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())

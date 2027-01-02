"""Método "serie" (Os Sem-Manual): minissérie com história em ordem, elenco fixo e prancheta já dirigida.

Cada episódio é um arquivo series/<slug>/epNN.json (falas, planos, título, descrição). Aqui a nuvem só narra, abre o
tempo das cenas sem narração, renderiza, checa, pede a nota do juiz e devolve para a agenda. O roteiro é ficção fechada.
01/01/2027: todo episódio tem nota, mas ela não barra nem troca a ordem; sem nota, o episódio espera. Fila vazia = dia sem
vídeo, nunca erro."""
from __future__ import annotations

import json
import re
from pathlib import Path
from types import SimpleNamespace as N

import numpy as np
import soundfile as sf

from . import estado, juiz, lenda, orbita, pendente
from .alerta import alertar
from .config import RAIZ, ErroFabrica, carregar_canal, hoje_sp, pasta_video
from .limite import EsperaNota
from .qualidade import checar_video, minimo_do_canal
from .render import capa, renderizar

PASTA = RAIZ / "series"
RESPIRO = 0.06  # a cena muda entra este tanto antes da palavra seguinte
# 24/12: a escrita só acontecia com a fila zerada; uma falha do escritor virava dia sem episódio. Agora escreve
# antes de secar. Duas por rodada no máximo: uma repõe o episódio do dia, a outra faz a reserva crescer.
FILA_MINIMA = 3
ESCRITAS_POR_RODADA = 2


class SemEpisodio(ErroFabrica):
    """Não há episódio para este dia: o dia é pulado sem marcar falha."""


def episodios(slug: str) -> dict[int, Path]:
    return {int(p.stem[2:]): p for p in sorted((PASTA / slug).glob("ep[0-9][0-9].json"))}


def pauta_de(slug: str, n: int) -> str:
    return f"{slug} episódio {n:02d}"


def _prontos_antes(slug: str, dia: str) -> set[str]:
    """Episódios prontos, ainda sem envio, guardados para hoje ou para um dia antes deste (02/01/2027: a produção adiantada de
    vários dias fazia o mesmo episódio em todos eles, porque só contava o que já estava no YouTube)."""
    return {r.get("pauta") for d, r in estado.ler().get(slug, {}).items()
            if hoje_sp().isoformat() <= d < dia and r.get("status") in ("pronto", "aprovado") and r.get("pauta")}


def _mostrar_juiz(slug: str, n: int, ver: dict) -> None:
    """A série não tem volta de correção: o motivo da nota fica no log, para quem for consertar o episódio."""
    for p in ver.get("problemas") or []:
        print(f"[serie] {slug} ep. {n}, juiz: {p[:400]}", flush=True)
    if ver.get("correcoes"):
        print(f"[serie] {slug} ep. {n}, correções: {ver['correcoes'][:1500]}", flush=True)


def escolher(slug: str, dia: str) -> int:
    """O menor episódio que ainda não foi enviado nem está pronto para um dia antes deste. Nunca passa na frente de um episódio
    já agendado para depois."""
    enviados = {r.get("pauta"): d for d, r in estado.ler().get(slug, {}).items()
                if (r.get("youtube") or {}).get("ok") and d != dia}
    if any(d > dia for d in enviados.values()):
        raise SemEpisodio(f"{slug} {dia}: já há episódio agendado para depois; pulo o dia para não trocar a ordem")
    antes = [d for d, r in estado.ler().get(slug, {}).items() if hoje_sp().isoformat() <= d < dia and r.get("status") == pendente.AGUARDA]
    if antes:  # o de hoje ainda espera a nota: adiantar o de amanhã mandaria o mesmo episódio nos dois dias
        raise EsperaNota(f"{slug} {dia}: o episódio de {antes[0]} ainda espera a nota do juiz; este vem depois dele")
    prontos = _prontos_antes(slug, dia)
    fila = [n for n in episodios(slug) if pauta_de(slug, n) not in enviados and pauta_de(slug, n) not in prontos]
    try:
        escreve = bool(carregar_canal(slug).get("escrever_episodios"))
    except ErroFabrica:
        escreve = False
    for _ in range(ESCRITAS_POR_RODADA if escreve else 0):
        if len(fila) >= FILA_MINIMA:
            break
        n = max(episodios(slug), default=0) + 1
        print(f"[serie] {slug}: {len(fila)} na fila (mínimo {FILA_MINIMA}); escrevo o episódio {n}", flush=True)
        try:
            escrever(slug, n)
        except Exception as e:  # qualquer falha do escritor: a rodada segue com o que já está na fila
            alertar(f"{slug} {dia}: a escrita automática do episódio {n} falhou ({e})")
            break
        fila.append(n)
    if not fila:
        alertar(f"{slug} {dia}: série sem episódio para o dia (fila vazia)")
        raise SemEpisodio(f"{slug} {dia}: fila vazia, nenhum episódio novo em series/{slug}/")
    print(f"[serie] {slug}: episódio {fila[0]}; depois dele restam {len(fila) - 1} na fila", flush=True)
    return fila[0]


def montar(ep: dict, elenco: list, canal: dict, wav: Path) -> dict:
    """Narra e devolve as propriedades da composição Orbita. Plano com `b` acompanha a fala; com `seg` é cena muda."""
    planos = [dict(p) for p in ep["planos"]]
    falados = [p for p in planos if p.get("b")]
    bat, pal, tot, motor = lenda.narrar(ep["falas"], canal, wav)
    rot = N(batidas=[N(fala_pt=f) for f in ep["falas"]])
    pr = N(planos=[N(batida=p["b"], trecho_pt=p["tr"]) for p in falados])
    for p, (t, d) in zip(falados, orbita.tempos(pr, rot, "pt", pal, tot)):
        p |= {"t": float(t), "d": float(d)}
    blocos = []  # (índice do 1º plano mudo, planos mudos)
    for i, p in enumerate(planos):
        if not p.get("b"):
            if i and not planos[i - 1].get("b"):
                blocos[-1][1].append(p)
            else:
                blocos.append((i, [p]))
    voz, taxa = sf.read(wav)
    mudos = []
    for i, bloco in reversed(blocos):  # de trás para a frente: o que já está pronto só anda para a direita
        antes = planos[i - 1]
        corte = bat[antes["b"]]["t"] - RESPIRO if antes["b"] < len(bat) else tot
        for p in bloco:  # o congelamento do golpe soma tempo ao plano
            p["d"] = p["seg"] + sum(k["dur"] for k in (p.get("pos") or {}).get("para", []))
        abre = sum(p["d"] for p in bloco)
        voz = np.concatenate([voz[:int(corte * taxa)], np.zeros(int(abre * taxa)), voz[int(corte * taxa):]])
        for p in planos[i + len(bloco):]:
            p["t"] += abre
        pal = [(a + (abre if a >= corte else 0), b, w) for a, b, w in pal]
        bat = [b | {"t": b["t"] + (abre if b["t"] >= corte else 0)} for b in bat]
        mudos = [(corte, corte + abre)] + [(a + abre, z + abre) for a, z in mudos]
        antes["d"], t = corte - antes["t"], corte
        for p in bloco:
            p["t"] = t
            t += p["d"]
        if i + len(bloco) < len(planos):
            prox = planos[i + len(bloco)]
            prox["d"] += prox["t"] - t
            prox["t"] = t
        tot += abre
    sf.write(wav, voz, taxa)
    leg = lenda.legendas(pal, bat)
    for li in leg:
        for a, _ in mudos:
            if li[0] < a < li[1]:
                li[1] = round(a, 3)
    mus = canal.get("musica")
    return {"lang": "pt", "duracao": round(tot, 3), "audio": wav.name, "motor_voz": motor,
            "musica": {"arquivo": mus["arquivo"], "volume": mus.get("volume", 0.1)} if mus else None,
            "legendas": leg, "boca": lenda.boca(wav, tot), "ambiente": None,
            "direcao": ep.get("direcao") or {"paleta": "roxa", "transicao": "corte", "numero": "carimbo"},
            "elenco": elenco, "desenhos": ep.get("desenhos", []), "gancho": ep.get("gancho"),  # texto grande do quadro 0 (opcional)
            "planos": [{k: v for k, v in p.items() if k not in ("b", "tr", "seg")} for p in planos]}


def produzir(slug: str, dia, rascunho: bool = False) -> dict:
    canal, chave = carregar_canal(slug), dia.isoformat()
    pasta = pasta_video(slug, dia)
    video, reg = pasta / "video.mp4", estado.registro(slug, chave)
    if reg.get("status") in ("pronto", "aguardando_aprovacao", "aprovado") and video.exists() and not rascunho:
        if reg.get("pauta") not in _prontos_antes(slug, chave) or (reg.get("youtube") or {}).get("ok"):
            print(f"[produzir] {slug} {dia}: já pronto, pulando", flush=True)
            if (pasta / "meta.json").exists():
                _mostrar_juiz(slug, reg.get("episodio") or 0, json.loads((pasta / "meta.json").read_text(encoding="utf-8")).get("juiz") or {})
            return reg
        print(f"[produzir] {slug} {dia}: {reg.get('pauta')} já é o vídeo de um dia antes; faço o seguinte", flush=True)
    n = escolher(slug, chave)
    ep = json.loads(episodios(slug)[n].read_text(encoding="utf-8"))
    elenco = json.loads((PASTA / slug / "elenco.json").read_text(encoding="utf-8"))
    wav = pasta / "narracao.wav"
    props = montar(ep, elenco, canal, wav)
    motor, total = props.pop("motor_voz"), props["duracao"]
    print(f"[serie] {slug} ep. {n}: voz {motor}, {total:.1f} s, {orbita.ritmo(props['planos'])}", flush=True)
    renderizar(props, wav, video, rascunho=rascunho, composicao="Orbita")
    if rascunho:
        return {"status": "rascunho"}
    problemas = checar_video(video, total, canal["duracao_alvo"], minimo_do_canal(canal))
    if problemas:
        raise ErroFabrica(f"{slug} ep. {n} reprovado na checagem: " + "; ".join(problemas))
    capa(video, min(1.2, total / 2), pasta / "capa.jpg")
    pauta = pauta_de(slug, n)
    meta = {k: ep.get(k) for k in ("titulo", "descricao", "tags", "hashtags", "palavra_chave")}
    meta |= {"pauta": pauta, "episodio": n, "roteiro_por": "serie", "metodo": "serie", "duracao": total,
             "motor_voz": motor, "nota_juiz": None, "falas": ep["falas"]}
    cenas = [{"tipo": f"{p.get('fundo')}/{p.get('quadro')}", "inicio": round(q["t"], 2), "duracao": round(q["d"], 2),
              "texto": p.get("piada") or "", "fala": p.get("tr") or ""} for p, q in zip(ep["planos"], props["planos"])]
    try:
        ver, _ = juiz.julgar(canal, meta, cenas, video, total)
        meta |= {"nota_juiz": ver.nota, "juiz_versao": juiz.versao_ativa(), "juiz": ver.model_dump()}
        _mostrar_juiz(slug, n, meta["juiz"])
    except ErroFabrica as e:
        print(f"[serie] juiz indisponível ({e}); o episódio fica guardado até ele responder", flush=True)
    (pasta / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    sem_nota = meta["nota_juiz"] is None
    status = pendente.AGUARDA if sem_nota else "aguardando_aprovacao" if canal.get("aprovacao_humana") else "pronto"
    print(f"[produzir] {slug} {dia}: {status}, {total:.1f} s, juiz {meta['nota_juiz']}, \"{ep['titulo']}\"", flush=True)
    return estado.atualizar(slug, chave, pauta=pauta, episodio=n, status=status, titulo=ep["titulo"], nota_juiz=meta["nota_juiz"],
                            juiz_versao=meta.get("juiz_versao"), guardado=pendente.onde() if sem_nota else None,
                            duracao=total, roteiro_por="serie", metodo="serie", motor_voz=motor)


# ---------------------------------------------------------------- episódios novos escritos pela fábrica (23/12)
# Dono, 23/12/2026: "pode ligar o sim dos sem manual" — a partir do ep. 4 a fábrica escreve sozinha o próximo
# episódio quando a fila acaba (24/12: quando a fila tem menos de FILA_MINIMA, ver escolher). O vocabulário aceito
# sai do próprio código do render, para nada sair invisível.

def _chaves_ts(arq: Path, nome: str) -> set[str]:
    import re

    s = arq.read_text(encoding="utf-8")
    i = s.index(f"export const {nome}")
    return set(re.findall(r"^\s*([a-z_0-9]+):", s[i:s.index("};", i)], re.M))


def vocabulario(slug: str) -> dict[str, set[str]]:
    import re

    src = RAIZ / "render" / "src"
    casos = set()
    for arq in list((src / "orbita").glob("*.tsx")) + list((src / "kit").glob("*.tsx")):
        casos |= set(re.findall(r'case "([a-z_0-9]+)"', arq.read_text(encoding="utf-8")))
        casos |= set(re.findall(r'tipo === "([a-z_0-9]+)"', arq.read_text(encoding="utf-8")))
    objetos = set(re.findall(r"^  ([a-z_0-9]+):", (src / "orbita" / "objetos.tsx").read_text(encoding="utf-8"), re.M))
    vistos: dict[str, set[str]] = {}

    def anda(o, k=None):
        if isinstance(o, dict):
            for a, b in o.items():
                anda(b, a)
        elif isinstance(o, list):
            for x in o:
                anda(x, k)
        elif isinstance(o, str):
            vistos.setdefault(k, set()).add(o)

    for p in episodios(slug).values():
        anda(json.loads(p.read_text(encoding="utf-8"))["planos"])
    return {
        "corpo": _chaves_ts(src / "orbita" / "poses.ts", "CORPOS"),
        "rosto": _chaves_ts(src / "orbita" / "poses.ts", "ROSTOS"),
        "fundo": set(json.loads((src / "orbita" / "cenarios.json").read_text(encoding="utf-8"))),
        "som": {p.stem for p in (RAIZ / "render" / "public" / "sfx").glob("*")},
        "fx": set(re.findall(r'case "([a-z_0-9]+)"', (src / "orbita" / "poderes.tsx").read_text(encoding="utf-8"))), "efeito": casos, "objeto": objetos,  # fx: só o que poderes.tsx desenha (ep08 saiu com 'velocidade' em fx)
        "quadro": {"geral", "corpo", "medio", "close"},
        "camera": vistos.get("camera", set()) | {"parada", "aproxima"},
        "luz": vistos.get("luz", set()) | {"noite"},
        "mov": vistos.get("mov", set()) | {"fica"},
        "fig": {f["id"] for f in json.loads((PASTA / slug / "elenco.json").read_text(encoding="utf-8"))},
    }


# 01/01/2027: o melhor episódio (2.145 views) foi o único que abria com uma premissa que se entende sozinha. Em canal
# pequeno parecido, "você pode X, mas Y" chegou a 17 a 25 mil. Teste por faixa de episódios; regra em estado/experimento.json.
PREMISSA = """FORMATO DESTE EPISÓDIO (teste "premissa"), vale acima dos exemplos quando discordar:
- Quem nunca viu a série entende tudo: nada de "de novo", "a capa", "o dedo" ou outro fato de episódio passado sem explicar na hora.
- A 1ª fala é a premissa em 2ª pessoa, com poder e preço: "Você pode X, mas Y". Poder que qualquer um quer ter, preço
  concreto, estranho e que dá para desenhar. Ninguém usou essa premissa nos episódios até aqui.
- No plano 1 o poder E o preço já aparecem juntos na imagem, acontecendo com um herói do elenco.
- Depois, o herói usa o poder em 2 ou 3 situações do dia a dia (escola, casa, rua), cada uma pior que a anterior por causa
  do preço, e vence usando o preço a favor dele. A última fala é uma consequência que dá vontade de rever o começo.
- O título é a premissa, até 60 letras, e termina com "| Os Sem-Manual", sem número."""


def em_teste(slug: str, n: int) -> bool:
    try:
        t = carregar_canal(slug).get("formato_teste") or {}
    except ErroFabrica:
        return False
    ini, fim = t.get("episodios") or (0, -1)
    return t.get("nome") == "premissa" and ini <= n <= fim


def _erros_premissa(ep: dict) -> list[str]:
    erros, t = [], ep["titulo"]
    nome = t.split("|")[0].strip()
    if not re.match(r"(?i)você\b", nome) or not re.search(r"(?i)\bmas\b", nome) or len(nome) > 60:
        erros.append("o título é a premissa 'Você pode X, mas Y', até 60 letras")
    if not t.rstrip().endswith("| Os Sem-Manual"):
        erros.append("o título termina com '| Os Sem-Manual', sem número")
    if not re.match(r"(?i)você\b", ep["falas"][0].strip()) or not re.search(r"(?i)\bmas\b", ep["falas"][0]):
        erros.append("a 1ª fala é a premissa 'Você pode X, mas Y'")
    if not (ep["planos"][0].get("atores") if ep["planos"] else None):
        erros.append("o plano 1 precisa de um herói vivendo o poder e o preço")
    return erros


def validar_episodio(ep: dict, slug: str, numero: int = 0) -> list[str]:
    erros, voc = [], vocabulario(slug)
    for k in ("titulo", "descricao", "falas", "planos"):
        if not ep.get(k):
            erros.append(f"falta '{k}'")
    if erros:
        return erros
    falas, planos = ep["falas"], ep["planos"]
    if not 6 <= len(falas) <= 10:
        erros.append(f"{len(falas)} falas; use 6 a 10")
    n_pal = sum(len(f.split()) for f in falas)
    if not 45 <= n_pal <= 95:
        erros.append(f"{n_pal} palavras nas falas; o alvo é 45 a 95 (28 a 45 s)")
    if not 12 <= len(planos) <= 30:
        erros.append(f"{len(planos)} planos; use 12 a 30 (troca a cada ~2 s)")
    desenhos = {d.get("id") for d in ep.get("desenhos", [])}
    usados: dict[int, int] = {}
    for i, p in enumerate(planos, 1):
        if p.get("b"):
            b = int(p["b"])
            if not 1 <= b <= len(falas):
                erros.append(f"plano {i}: b={b} fora das falas")
                continue
            if b < max(usados, default=0):
                erros.append(f"plano {i}: b={b} volta para trás")
            usados[b] = usados.get(b, 0) + len(str(p.get("tr", "")).split())
        elif not isinstance(p.get("seg"), (int, float)) or not 0.4 <= p["seg"] <= 2.0:
            erros.append(f"plano {i}: sem 'b' precisa de 'seg' entre 0,4 e 2 s")
        for k, voc_k in (("fundo", "fundo"), ("quadro", "quadro"), ("camera", "camera"), ("luz", "luz")):
            if p.get(k) not in voc[voc_k]:
                erros.append(f"plano {i}: {k} '{p.get(k)}' não existe")
        for a in p.get("atores", []):
            if a.get("fig") not in voc["fig"]:
                erros.append(f"plano {i}: ator '{a.get('fig')}' não está no elenco")
            if a.get("mov") not in voc["mov"]:
                erros.append(f"plano {i}: mov '{a.get('mov')}' não existe")
            for c in a.get("chaves", []):
                if c.get("corpo") not in voc["corpo"]:
                    erros.append(f"plano {i}: corpo '{c.get('corpo')}' não existe")
                if c.get("rosto") not in voc["rosto"]:
                    erros.append(f"plano {i}: rosto '{c.get('rosto')}' não existe")
        for c in p.get("coisas", []):
            if c.get("obj") not in voc["objeto"] | desenhos:
                erros.append(f"plano {i}: objeto '{c.get('obj')}' não existe nem está em 'desenhos'")
        for s in p.get("sons", []):
            if s.get("nome") not in voc["som"]:
                erros.append(f"plano {i}: som '{s.get('nome')}' não existe")
        for f in p.get("fx", []):
            if f.get("tipo") not in voc["fx"]:
                erros.append(f"plano {i}: fx '{f.get('tipo')}' não existe")
        for f in p.get("efeitos", []):
            if f.get("tipo") not in voc["efeito"]:
                erros.append(f"plano {i}: efeito '{f.get('tipo')}' não existe")
    for b, n in usados.items():
        if n > len(falas[b - 1].split()):
            erros.append(f"fala {b}: os trechos somam {n} palavras, a fala tem {len(falas[b - 1].split())}")
    faltam = [b for b in range(1, len(falas) + 1) if b not in usados]
    if faltam:
        erros.append(f"falas {faltam} sem plano")
    if planos and planos[0].get("b") != 1:
        erros.append("o 1º plano tem que ser da fala 1")
    if em_teste(slug, numero):
        erros += _erros_premissa(ep)
    elif "Os Sem-Manual #" not in ep.get("titulo", ""):
        erros.append("o título termina com '| Os Sem-Manual #N'")
    return erros


def _pedido(slug: str, n: int, feedback: str) -> str:
    eps = episodios(slug)
    ultimos = [json.loads(eps[k].read_text(encoding="utf-8")) for k in sorted(eps)[-2:]]
    resumo = "\n".join(f"Ep. {k}: {json.loads(eps[k].read_text(encoding='utf-8'))['titulo']} — falas: "
                       + " / ".join(json.loads(eps[k].read_text(encoding="utf-8"))["falas"]) for k in sorted(eps))
    elenco = (PASTA / slug / "elenco.json").read_text(encoding="utf-8")
    voc = {k: sorted(v) for k, v in vocabulario(slug).items()}
    txt = (f"Escreva o episódio {n} da minissérie animada Os Sem-Manual (YouTube Shorts, PT-BR, 28 a 45 s).\n"
           f"Regras do dono: história original em ordem; ninguém morre nem sangra; vence quem usa o próprio defeito; "
           f"cada herói tem o poder de um botão do controle remoto do universo e um defeito junto; a última fala muda o "
           f"que se viu e puxa o próximo episódio; a 1ª fala já é o fato estranho (gancho de 1 frase inteira).\n"
           f"Episódios até aqui:\n{resumo}\n\nElenco fixo (use só estes ids em 'fig'): {elenco}\n\n"
           f"Vocabulário aceito (qualquer outro valor some na tela): {json.dumps(voc, ensure_ascii=False)}\n"
           "Formato: o mesmo JSON dos episódios abaixo (titulo terminando em '| Os Sem-Manual #" + str(n) + "', descricao, "
           "palavra_chave, tags, hashtags, falas, desenhos com objetos novos desenhados em paths SVG, planos). Plano com "
           "'b' (número da fala, a partir de 1) e 'tr' (o trecho exato da fala que ele cobre, em ordem) acompanha a voz; "
           "plano com 'seg' (0,4 a 2 s) é cena muda de luta. Troque de plano a cada ~2 s; 12 a 30 planos; 45 a 95 palavras.\n"
           "Dois episódios de exemplo:\n" + "\n".join(json.dumps(e, ensure_ascii=False) for e in ultimos))
    if em_teste(slug, n):
        txt += "\n" + PREMISSA
    if feedback:
        txt += f"\nA versão anterior foi reprovada no código. Corrija: {feedback}"
    return txt + "\nDevolva só o JSON do episódio."


def escrever(slug: str, n: int, tentativas: int = 3) -> Path:
    """Claude Code escreve o episódio n; o código confere o vocabulário e a estrutura antes de gravar na fila."""
    import os
    import subprocess

    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        raise SemEpisodio(f"{slug}: sem Claude Code para escrever o episódio {n}")
    feedback = ""
    for volta in range(1, tentativas + 1):
        cmd = ["claude", "-p", _pedido(slug, n, feedback), "--output-format", "json",
               "--model", os.environ.get("FABRICA_MODELO_CC", "opus"), "--max-turns", "6", "--tools", ""]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL, encoding="utf-8")
            saida = json.loads(r.stdout)
        except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            raise SemEpisodio(f"{slug}: Claude Code não escreveu o episódio {n} ({type(e).__name__})") from e
        if saida.get("is_error") or saida.get("subtype") not in (None, "success"):
            raise SemEpisodio(f"{slug}: Claude Code falhou no episódio {n}: {str(saida.get('result'))[:200]}")
        texto = str(saida.get("result", ""))
        try:
            ep = json.loads(texto[texto.find("{"): texto.rfind("}") + 1])
        except json.JSONDecodeError:
            feedback = "a resposta não era um JSON válido"
            continue
        erros = validar_episodio(ep, slug, n)
        print(f"[serie] {slug} ep. {n} volta {volta}: " + ("ok" if not erros else "; ".join(erros[:8])), flush=True)
        if not erros:
            arq = PASTA / slug / f"ep{n:02d}.json"
            arq.write_text(json.dumps(ep, ensure_ascii=False, indent=1), encoding="utf-8")
            return arq
        feedback = "; ".join(erros[:15])
    raise SemEpisodio(f"{slug}: episódio {n} reprovado no código em {tentativas} voltas: {feedback[:300]}")

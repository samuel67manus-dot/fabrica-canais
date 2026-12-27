"""Motor 2.5D dos canais de fatos (22/12/2026, pedido dele: "crie os motores de animacao sobre os novos canais criados
baseado no novo metodo de animacao 2.5d"). É a receita Órbita das lendas (fabrica/orbita.py, aprovada no Saci v6) levada
para os explainers: cada pedaço da fala vira um plano com o apresentador do canal numa pose forte, objetos que agem e um
cenário pintado com perto, meio e longe. O roteiro continua o mesmo (fabrica/roteiro.py); muda só o visual.

Cada canal tem o seu motor no yaml (bloco `motor_25d`): apresentador fixo, 5 cenários pintados em código
(render/src/canais25d, sigla do canal no nome), cor da legenda e do número, e a direção própria do canal. O Claude Code
dirige (prancheta), o código valida tudo o que tem regra e calcula o segundo de cada plano pela palavra falada.
Se a prancheta não passar, a fábrica usa o visual antigo (Short) com o mesmo roteiro: o dia não fica sem vídeo."""
from __future__ import annotations

import collections
import json
import os
import re
import statistics
import subprocess
import wave
from pathlib import Path
from typing import Literal

import numpy as np
from pydantic import BaseModel, Field, ValidationError

from . import orbita, roteiro, skills
from .config import ErroFabrica
from .orbita import Ator, Camera, Coisa, Desenho, Efeito, Figura, Som

PLANOS = (14, 30)
PALAVRAS_PLANO = 6
FPS = 30
# objetos prontos: os da lenda + os do dia a dia (render/src/orbita/objetos25d.tsx)
OBJETOS_25D = ("relogio", "ampulheta", "porta", "bandeira", "carrinho", "celular", "camisa", "dinheiro", "moedas", "ouro",
               "predio", "planeta", "regua", "lupa", "globo", "mapa", "pino", "cerebro", "bolo", "mamute", "sofa", "grafico",
               "holofote", "cartao", "trofeu", "lampada_ideia",
               "carro", "caneta", "tampa_caneta", "garrafa", "lata", "copo", "panela_pressao", "fosforo", "isqueiro", "ziper",
               "fita_adesiva", "microondas", "geladeira", "vaso_sanitario", "torneira", "gota", "gelo", "lampada_led", "pao_forma",
               "codigo_barras", "pote_mel", "banana", "coracao", "lua", "multidao")
OBJETOS = orbita.OBJETOS + OBJETOS_25D
NO_AR = orbita.NO_AR | {"planeta", "lampada_ideia", "bandeira", "pino", "relogio", "dinheiro", "cartao", "celular", "mapa", "grafico",
                          "gota", "lua", "coracao", "codigo_barras"}
CATALOGO = json.loads((Path(__file__).parent / "cenarios_25d.json").read_text(encoding="utf-8"))


class NumeroFato(BaseModel):
    texto: str = Field(max_length=12, pattern=r"\d", description="Como aparece na tela, curto: '31,700', '23%', '72'.")
    rotulo: str = Field(max_length=34, description="De onde vem o número, sem entregar a revelação antes da fala.")


class PlanoFato(BaseModel):
    cena: int = Field(ge=1, description="Número da cena do roteiro (começa em 1).")
    trecho: str = Field(description="Pedaço exato da fala desta cena que toca neste plano.")
    piada: str = Field(description="Em uma linha: o que se VÊ e por que combina com o trecho.")
    fundo: str = Field(description="Um dos cenários do canal (lista no pedido).")
    luz: Literal["noite", "lampiao", "por_do_sol", "dia", "agua"]
    quadro: Literal["geral", "corpo", "medio", "close"]
    camera: Camera = "aproxima"  # type: ignore[valid-type]
    ceu: list[Literal["estrelas", "raios", "brilho"]] = []
    moldura: bool = False
    atores: list[Ator] = Field(default=[], max_length=4)
    coisas: list[Coisa] = Field(default=[], max_length=7)
    efeitos: list[Efeito] = Field(default=[], max_length=4)
    numero: NumeroFato | None = None
    sons: list[Som] = Field(default=[], max_length=3)


class PranchetaFato(BaseModel):
    extras: list[Figura] = Field(default=[], max_length=3, description="Figuras além do apresentador (gente do fato), se precisar.")
    desenhos: list[Desenho] = Field(default=[], max_length=8)
    planos: list[PlanoFato] = Field(min_length=12, max_length=34)


# ---------- perfil do canal ----------
def perfil(canal: dict) -> dict:
    m = canal.get("motor_25d") or {}
    if not m:
        raise ErroFabrica(f"{canal.get('slug')}: sem bloco motor_25d no yaml")
    return m


def apresentador(canal: dict) -> Figura:
    return Figura.model_validate({**perfil(canal)["apresentador"], "id": "host"})


def cenarios(canal: dict) -> dict[str, str]:
    return {n: CATALOGO[n] for n in perfil(canal)["cenarios"] if n in CATALOGO}


def direcao(dia) -> dict:
    """Variedade do dia (câmeras, poses, passagem, estilo do número) com a roda das lendas; cor e cenário são do canal."""
    d = orbita.direcao(dia)
    return {k: d[k] for k in ("transicao", "numero", "cameras", "poses")}


def _texto_direcao(dr: dict) -> str:
    return (f"DIREÇÃO DE HOJE (obrigatória; é ela que faz este short não parecer com o de ontem):\n"
            f"- Câmeras do dia, use cada uma 2 a 4 vezes: {', '.join(dr['cameras'])}.\n"
            f"- Poses do dia, use pelo menos 3 no apresentador: {', '.join(dr['poses'])}.\n")


# ---------- validação ----------
_nucleo = orbita._nucleo


def _profundidade(P: list[PlanoFato]) -> list[str]:
    erros = []
    abertos = [p for p in P if p.quadro != "close" and not p.numero]
    fundos = sum(1 for p in abertos if any(a.prof >= 0.2 or a.mov in ("vem", "vai") for a in p.atores) or any((c.prof or 0) >= 0.2 for c in p.coisas))
    if abertos and fundos < 0.35 * len(abertos):
        erros.append(f"só {fundos} de {len(abertos)} planos abertos usam a profundidade do cenário; o alvo é 35%: alguém ou algo com prof de 0.3 a 0.7, 'vem' ou 'vai'")
    if not any(a.mov in ("vem", "vai") for p in P for a in p.atores):
        erros.append("falta alguém andando pelo cenário em direção à câmera ou para longe ('vem' ou 'vai') em pelo menos 1 plano")
    for n, p in enumerate(P, 1):
        chao = 1400 if p.quadro in ("geral", "corpo") else 1500
        for c in p.coisas:
            if (c.prof is None and not c.atras and c.mov in ("fica", "cai", "surge") and c.obj not in NO_AR and not c.obj.startswith("pais:") and c.y + 190 * c.tam < chao
                    and not p.numero and c.tam < 2.2):
                erros.append(f"plano {n}: '{c.obj}' fica parado no ar; ponha na mão (mao_dir), no chão (prof), grande no centro (tam 2.2+) ou em movimento")
    return erros


def validar(pr: PranchetaFato, canal: dict, cenas: list[dict], dr: dict | None = None) -> list[str]:
    erros: list[str] = []
    P = pr.planos
    figs = {"host"} | {f.id for f in pr.extras}
    des = {d.id for d in pr.desenhos}
    fundos_ok = cenarios(canal)
    if [p.cena for p in P] != sorted(p.cena for p in P):
        erros.append("os planos têm que seguir a ordem das cenas")
    for i, c in enumerate(cenas, 1):
        junto = " ".join(p.trecho for p in P if p.cena == i)
        if _nucleo(junto) != _nucleo(c["fala"]):
            erros.append(f"cena {i}: os trechos juntos dão \"{junto}\", mas a fala é \"{c['fala']}\"")
    if any(p.cena > len(cenas) for p in P):
        erros.append(f"o roteiro tem {len(cenas)} cenas; há plano com cena maior")
    lo, hi = PLANOS
    if not lo <= len(P) <= hi:
        erros.append(f"{len(P)} planos; o alvo é {lo} a {hi}")
    for n, p in enumerate(P, 1):
        if not _nucleo(p.trecho):
            erros.append(f"plano {n}: trecho vazio")
        if len(_nucleo(p.trecho)) > PALAVRAS_PLANO + 1:
            erros.append(f"plano {n}: mais de {PALAVRAS_PLANO} palavras; divida em dois planos")
        if p.fundo not in fundos_ok:
            erros.append(f"plano {n}: cenário '{p.fundo}' não é do canal; use {', '.join(fundos_ok)}")
        elif p.luz == "dia" and "noite" in fundos_ok[p.fundo]:
            erros.append(f"plano {n}: luz 'dia' num cenário de noite ('{p.fundo}')")
        for a in p.atores:
            if a.fig not in figs:
                erros.append(f"plano {n}: figura '{a.fig}' não existe; o apresentador é 'host' e os outros vêm em 'extras'")
            if a.chaves[0].q != 0 or [k.q for k in a.chaves] != sorted({k.q for k in a.chaves}):
                erros.append(f"plano {n}: as chaves de '{a.fig}' começam em q=0 e crescem")
            if a.dy < -40 and a.mov != "flutua" and not orbita._apoiado(a, p):  # type: ignore[arg-type]
                erros.append(f"plano {n}: '{a.fig}' está no ar (dy {a.dy}) sem apoio; use dy 0, 'salto', 'flutua' ou algo embaixo")
        for o in [c.obj for c in p.coisas] + [m for a in p.atores for m in (a.mao_esq, a.mao_dir) if m]:
            if o.startswith("pais:"):
                if roteiro._norm_pais(o[5:]) not in roteiro.PAISES_NE:
                    erros.append(f"plano {n}: país '{o[5:]}' não está no mapa; use o nome em inglês do Natural Earth (ex.: 'pais:Chile', 'pais:Belgium')")
            elif o not in des and o not in OBJETOS:
                erros.append(f"plano {n}: objeto '{o}' não existe; use a lista ou desenhe em 'desenhos'")
        if not p.atores and not p.coisas and not p.numero:
            erros.append(f"plano {n}: vazio, sem ator nem objeto")
        if p.numero and any(a.dy <= 0 and p.quadro != "geral" for a in p.atores):
            erros.append(f"plano {n}: número e rosto no mesmo lugar; tire o ator ou use quadro 'geral'")
        if n > 1 and (p.fundo, p.quadro) == (P[n - 2].fundo, P[n - 2].quadro):
            erros.append(f"planos {n - 1} e {n}: mesmo fundo e mesmo quadro; troque um dos dois")
    for d in pr.desenhos:
        for k, pc in enumerate(d.pecas, 1):
            if ruim := orbita._caminho_ruim(pc.d):
                erros.append(f"desenho '{d.id}', peça {k}: {ruim}")
    if P[0].fundo != P[-1].fundo or not all(any(a.fig == "host" for a in p.atores) for p in (P[0], P[-1])):
        erros.append("o 1º e o último plano têm que ter o apresentador e o mesmo fundo (o fim emenda no começo)")
    for n, p in enumerate(P, 1):
        host = next((a for a in p.atores if a.fig == "host" and not a.caido), None)
        if not host or p.quadro == "close":
            continue
        for c in p.coisas:
            if c.atras or c.mov in ("cruza_dir", "cruza_esq", "voa_camera", "chove") or c.obj in ("fumaca", "cheiro") or (c.prof or 0) > host.prof + 0.05:
                continue
            if abs(c.x - host.x) < 90 + 110 * c.tam and c.tam >= 1.1 and c.y + 150 * c.tam > 700:
                erros.append(f"plano {n}: '{c.obj}' fica na frente do apresentador e cobre o rosto ou o corpo; afaste em x (dupla em 320 e 770), ponha mais longe (prof) ou 'atras'")
        for c in p.coisas:  # o contrário também: o apresentador na frente do objeto do assunto (o juiz: "a Pina cobre a bandeira")
            if c.atras and 1.4 <= c.tam < 4 and c.mov not in ("cruza_dir", "cruza_esq", "chove") and abs(c.x - host.x) < 60 + 100 * c.tam:
                erros.append(f"plano {n}: o apresentador tapa '{c.obj}' (atrás dele em x {c.x}); ponha os dois lado a lado (dupla em 320 e 770)")
        for a in p.atores:
            if a is not host and not a.caido and a.prof <= host.prof and abs(a.x - host.x) < 220 * a.tam:
                erros.append(f"plano {n}: '{a.fig}' fica na frente do apresentador; afaste em x (dupla em 320 e 770) ou ponha um deles mais longe (prof)")
    # o objeto do gancho não troca de cor no meio do vídeo (o juiz: "a porta muda de verde para vermelha, quem vê mudo perde a ligação")
    for c0 in P[0].coisas:
        if not c0.cor:
            continue
        outras = {c.cor.lower() for p in P[1:] for c in p.coisas if c.obj == c0.obj and c.cor and sum(x.obj == c0.obj for x in p.coisas) == 1}
        if outras - {c0.cor.lower()}:
            erros.append(f"'{c0.obj}' do gancho muda de cor depois ({c0.cor} no plano 1, {', '.join(sorted(outras))} depois); "
                         "use a mesma 'cor' para quem vê mudo saber que é o mesmo objeto")
    # objeto grande colado na borda sai cortado (o juiz cobrou mamute e cronômetro pela metade)
    for n, p in enumerate(P, 1):
        for c in p.coisas:
            if c.prof is None and 1.2 <= c.tam < 4 and c.mov not in ("cruza_dir", "cruza_esq", "voa_camera", "chove") \
                    and (c.x - 140 * c.tam < -40 or c.x + 140 * c.tam > 1120):
                erros.append(f"plano {n}: '{c.obj}' (tam {c.tam}) em x {c.x} sai cortado na borda; traga para perto do centro "
                             f"(entre {int(100 + 140 * c.tam)} e {int(980 - 140 * c.tam)}) ou diminua")
    if len(_nucleo(P[0].trecho)) > 4:
        erros.append("plano 1: no máximo 4 palavras; o quadro 0 troca rápido para o 2º plano (o juiz cobra plano 1 longo)")
    if P[0].camera in ("chicote", "afasta"):
        erros.append("plano 1: câmera 'chicote' ou 'afasta' borra ou esconde o quadro 0; use outra")
    if not P[0].coisas:
        erros.append("plano 1: o quadro 0 mostra O OBJETO do assunto, grande (coisas com tam 1.6 ou mais), ao lado do apresentador")
    # 25/12: quadro 0 foi a queixa de 7 em 7 vídeos julgados (objeto tapado, cortado, pequeno ou entrando depois)
    if P[0].coisas:
        maior = max(P[0].coisas, key=lambda c: c.tam)
        h0 = next((a for a in P[0].atores if a.fig == 'host'), None)
        if maior.tam < 1.6 or maior.atras or maior.q > 0 or maior.mov in ('surge', 'cai', 'cruza_dir', 'cruza_esq', 'voa_camera', 'chove'):
            erros.append(f"plano 1: '{maior.obj}' tem que estar inteiro na tela desde o quadro 0: tam 1.6 ou mais, q 0, sem 'atras' e sem entrar depois (surge, cai, cruza)")
        if h0 and abs(maior.x - h0.x) < 90 + 110 * maior.tam:
            erros.append(f"plano 1: o apresentador e '{maior.obj}' se tapam no quadro 0; ponha um em cada lado (dupla em 320 e 770)")
        for c in P[0].coisas:
            if c is not maior and (c.tam < 1.0 or abs(c.x - maior.x) < 110 * (c.tam + maior.tam)):
                erros.append(f"plano 1: '{c.obj}' fica pequeno ou escondido atrás de '{maior.obj}' no quadro 0; aumente e afaste, ponha na mão do apresentador (mao_dir) ou tire")
        if len(P[0].coisas) > 3:
            erros.append('plano 1: no máximo 3 objetos no quadro 0; quem vê mudo tem 1 segundo para entender')
    if len({p.fundo for p in P}) < 4:
        erros.append("menos de 4 cenários diferentes")
    if len({p.quadro for p in P}) < 3:
        erros.append("use pelo menos 3 quadros diferentes (geral, corpo, medio, close)")
    numeros = [n for n, p in enumerate(P, 1) if p.numero]
    if not numeros and any(c.get("numero") for c in cenas):
        erros.append("o roteiro tem número: ponha o número dito na tela, num plano só dele ('numero')")
    com_troca = sum(1 for p in P if any(len(a.chaves) > 1 for a in p.atores) or any(c.mov not in ("fica", "flutua") for c in p.coisas))
    if com_troca < 0.6 * len(P):
        erros.append(f"só {com_troca} de {len(P)} planos têm troca de pose ou objeto agindo; o alvo é 60%")
    sem_host = [n for n, p in enumerate(P, 1) if not any(a.fig == "host" for a in p.atores)]
    if len(sem_host) > 0.45 * len(P):
        erros.append(f"o apresentador some em {len(sem_host)} de {len(P)} planos; ele é a cara do canal: no máximo 45% sem ele")
    if dr:
        poses = collections.Counter(k.corpo for p in P for a in p.atores if a.fig == "host" for k in {k.corpo: k for k in a.chaves}.values())
        erros += [f"o apresentador usa a pose '{n}' em {q} planos; o máximo é {orbita.MAX_POSE}" for n, q in poses.items() if q > orbita.MAX_POSE]
        if len(set(poses) & set(dr["poses"])) < 3:
            erros.append(f"use pelo menos 3 das poses do dia no apresentador ({', '.join(dr['poses'])})")
        cams = collections.Counter(p.camera for p in P)
        if cams.get("aproxima", 0) > 0.4 * len(P):
            erros.append(f"câmera 'aproxima' em {cams['aproxima']} de {len(P)} planos; o máximo é 40%")
        if faltam := [c for c in dr["cameras"] if not cams.get(c)]:
            erros.append(f"faltou usar a câmera do dia: {', '.join(faltam)}")
        erros += _profundidade(P)
    return erros


# ---------- roteiro -> prancheta ----------
def _pedido(canal: dict, rot: dict, cenas: list[dict], dr: dict | None) -> str:
    m = perfil(canal)
    linhas = []
    for i, c in enumerate(cenas, 1):
        extra = [f"tela: {c.get('texto')}"] if c.get("texto") else []
        if c.get("numero"):
            extra.append(f"NÚMERO: {json.dumps(c['numero'], ensure_ascii=False)}")
        if c.get("icone"):
            extra.append(f"objeto: {c['icone']}")
        linhas.append(f"{i}. ({c.get('tipo', '')}) {c['fala']}" + (f"   [{'; '.join(extra)}]" if extra else ""))
    cat = "\n".join(f"- {n}: {t}" for n, t in cenarios(canal).items())
    ap = apresentador(canal)
    return (f"Canal: {canal['nome']} ({canal['idioma']}). Estilo: {canal['estilo'].strip()}\n"
            f"Título do vídeo: {rot.get('titulo', '')}\nPalavra-chave (o OBJETO do quadro 0): {rot.get('palavra_chave', '')}\n"
            "Quadro 0 (plano 1): esse objeto inteiro e grande (tam 1.6+, q 0, sem 'atras', sem surgir depois), o apresentador ao lado sem tapar "
            "(um em 320, outro em 770), no máximo 3 objetos, e a cena já mostra o que o texto do gancho diz (texto 'escuro' pede luz 'noite').\n\n"
            f"Apresentador fixo do canal (id 'host'; não muda de roupa): {m.get('quem', '')} "
            f"Figura: {ap.model_dump_json(exclude={'id'})}\n\n"
            f"Direção do canal: {m.get('direcao', '').strip()}\n\n"
            f"Fala, uma cena por linha (corte cada uma em trechos de 1 a 6 palavras):\n" + "\n".join(linhas) + "\n\n"
            f"Cenários do canal (use só estes nomes):\n{cat}\n\nObjetos prontos: {', '.join(OBJETOS)}. ('carrinho' é carrinho de supermercado e 'carro' é automóvel; moto ou outro veículo se desenha em 'desenhos'. 'garrafa' e 'lata' são de refrigerante, 'copo' é de vidro com água, 'lampada_led' é lâmpada de casa apagada, 'lampada' é a de gênio. País de verdade: 'pais:<nome em inglês>' (ex.: 'pais:Chile'), silhueta real do mapa, pintada com 'cor'; nunca desenhe país à mão. 'multidao' é gente de verdade em fileiras.)\n"
            + ("\n" + _texto_direcao(dr) if dr else ""))


def dirigir(canal: dict, rot: dict, cenas: list[dict], feedback: str = "", anterior: PranchetaFato | None = None,
            dr: dict | None = None) -> PranchetaFato:
    pac = skills.carregar({"skills": {"roteiro": ["fatos-25d"]}}, "roteiro")
    if pac.faltando:
        raise ErroFabrica("falta skills/fatos-25d/SKILL.md")
    pedido = _pedido(canal, rot, cenas, dr)
    if anterior:
        pedido += "\nPrancheta anterior (edite esta, mantenha o que está certo):\n" + anterior.model_dump_json(exclude_defaults=True) + "\n"
    if feedback:
        pedido += f"\nEla foi reprovada. Corrija tudo isto: {feedback}\n"
    pedido += "\nMonte a prancheta completa no esquema pedido."
    cmd = ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(PranchetaFato.model_json_schema(), ensure_ascii=False),
           "--append-system-prompt", pac.texto, "--model", os.environ.get("FABRICA_MODELO_CC", "opus"), "--max-turns", "6", "--tools", ""]
    try:
        r = subprocess.run(cmd, input=pedido, capture_output=True, text=True, timeout=1200, encoding="utf-8")
    except FileNotFoundError as e:
        raise ErroFabrica("Claude Code não instalado") from e
    except subprocess.TimeoutExpired as e:
        raise ErroFabrica("Claude Code passou de 20 min (prancheta 2.5D)") from e
    try:
        saida = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise ErroFabrica(f"Claude Code sem JSON (código {r.returncode}): {(r.stderr or r.stdout)[-300:]}")
    if saida.get("is_error") or saida.get("subtype") not in (None, "success"):
        raise ErroFabrica(f"Claude Code falhou: {str(saida.get('result') or saida.get('subtype'))[:300]}")
    try:
        return PranchetaFato.model_validate(saida.get("structured_output"))
    except ValidationError as e:
        raise ErroFabrica(f"prancheta 2.5D fora do esquema: {e.errors()[0]['loc']} {e.errors()[0]['msg']}") from e


def montar(canal: dict, rot: dict, cenas: list[dict], feedback: str = "", anterior: PranchetaFato | None = None,
           dr: dict | None = None, tentativas: int = 4) -> PranchetaFato:
    """Pede a prancheta e devolve só a que passa na validação; cada erro volta como correção."""
    for n in range(1, tentativas + 1):
        try:
            pr = dirigir(canal, rot, cenas, feedback, anterior, dr)
        except ErroFabrica as e:
            print(f"[prancheta 2.5D {n}] {e}", flush=True)
            continue
        erros = validar(pr, canal, cenas, dr)
        if not erros:
            return pr
        feedback, anterior = "; ".join(erros[:14]), pr
        print(f"[prancheta 2.5D {n}] reprovada: {feedback}", flush=True)
    raise ErroFabrica("a prancheta 2.5D não passou na validação")


# ---------- tempos, legenda, boca e props ----------
def palavras_por_cena(cenas: list[dict], palavras: list[dict]) -> list[list[tuple[float, float, str]]]:
    """Uma entrada por palavra do roteiro (com a pontuação dele), com o tempo que a voz deu. Se a contagem não bater,
    reparte o tempo da fala da cena pelo tamanho das palavras."""
    saida = []
    for c in cenas:
        ini, fim = c["inicio"], c["inicio"] + c["duracao"]
        toks = [p for p in palavras if ini - 0.01 <= p["t"] < fim - 0.005]
        ws = c["fala"].split()
        reais = [w for w in ws if _nucleo(w)]
        if toks and len(toks) == len(reais):
            it = iter(toks)
            tempos = [(p["t"], p["d"]) for p in it]
            k, lista = 0, []
            for w in ws:
                if _nucleo(w):
                    lista.append((tempos[k][0], tempos[k][1], w)); k += 1
                elif lista:  # travessão solto: cola na palavra anterior
                    t, d, x = lista[-1]; lista[-1] = (t, d, f"{x} {w}")
            saida.append(lista)
            continue
        a = toks[0]["t"] if toks else ini
        z = (toks[-1]["t"] + toks[-1]["d"]) if toks else max(ini + 0.3, fim - 0.18)
        pesos = [len(w) + 1 for w in ws]
        passo, lista, feito = (z - a) / max(1, sum(pesos)), [], 0
        for w, p in zip(ws, pesos):
            lista.append((round(a + feito * passo, 3), round(p * passo * 0.92, 3), w))
            feito += p
        saida.append(lista)
    return saida


def tempos(pr: PranchetaFato, cenas: list[dict], por_cena: list[list[tuple]], total: float) -> list[tuple[float, float]]:
    ini = []
    for i, c in enumerate(cenas, 1):
        ws = [w for w in por_cena[i - 1] if _nucleo(w[2])]
        feito = 0
        for p in (p for p in pr.planos if p.cena == i):
            ini.append(ws[min(feito, len(ws) - 1)][0] if ws else c["inicio"])
            feito += len(_nucleo(p.trecho))
    ini[0] = 0.0
    fim = ini[1:] + [total]
    return [(round(a, 3), round(max(0.2, z - a), 3)) for a, z in zip(ini, fim)]


def legendas(por_cena: list[list[tuple]]) -> list:
    """Linhas no formato da LegendaV6: [início, fim, texto, [tempo de cada palavra]]."""
    linhas = []
    for lista in por_cena:
        atual: list = []
        for t, d, w in lista:
            atual.append((t, d, w))
            if len(atual) >= 4 or len(" ".join(x[2] for x in atual)) >= 18 or re.search(r"[.,!?…;:]$", w):
                linhas.append(atual); atual = []
        if atual:
            linhas.append(atual)
    saida = []
    for j, ln in enumerate(linhas):
        a = ln[0][0]
        z = linhas[j + 1][0][0] if j + 1 < len(linhas) else ln[-1][0] + ln[-1][1] + 0.4
        z = min(z, ln[-1][0] + ln[-1][1] + 0.6)
        saida.append([round(a, 3), round(z, 3), " ".join(w for *_, w in ln), [round(w[0], 3) for w in ln]])
    return saida


def boca(wav: Path, total: float) -> list[float]:
    """Abertura da boca por quadro (30 fps) pelo volume da voz."""
    with wave.open(str(wav)) as w:
        taxa, n = w.getframerate(), w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    jan, quadros = taxa // FPS, int(total * FPS) + 2
    rms = np.array([np.sqrt(np.mean(a[i * jan:(i + 1) * jan] ** 2)) if i * jan < len(a) else 0.0 for i in range(quadros)])
    ref = np.percentile(rms[rms > 0], 95) if (rms > 0).any() else 1.0
    v = np.clip(rms / max(ref, 1e-6), 0, 1) ** 0.8
    v[v < 0.12] = 0
    return [round(float(x), 3) for x in v]


def props(pr: PranchetaFato, canal: dict, rot: dict, cenas: list[dict], palavras: list[dict], total: float, wav: Path,
          dr: dict | None = None) -> dict:
    m = perfil(canal)
    pc = palavras_por_cena(cenas, palavras)
    planos = []
    for p, (t, d) in zip(pr.planos, tempos(pr, cenas, pc, total)):
        x = p.model_dump(exclude={"cena", "trecho", "piada", "numero"})
        x |= {"t": t, "d": d, "numero": p.numero.model_dump() if p.numero else None}
        planos.append(x)
    mus = canal.get("musica")
    gancho = (cenas[0].get("texto") or "").strip() if m.get("texto_gancho", True) else ""
    return {"duracao": round(total, 3), "audio": wav.name, "musica": {"arquivo": mus["arquivo"], "volume": mus.get("volume", 0.1)} if mus else None,
            "legendas": legendas(pc), "boca": boca(wav, total),
            "elenco": [apresentador(canal).model_dump()] + [f.model_dump() for f in pr.extras], "desenhos": [d.model_dump() for d in pr.desenhos],
            "direcao": {"paleta": m["paleta"], "transicao": (dr or {}).get("transicao", "corte"), "numero": m.get("numero", "carimbo")},
            "ambiente": None, "gancho": gancho or None, "planos": planos}


def ritmo(planos: list[dict]) -> str:
    ds = [p["d"] for p in planos]
    return f"{len(ds)} planos, mediana {statistics.median(ds):.2f} s, maior {max(ds):.2f} s"


def cenas_juiz(pr: PranchetaFato, planos: list[dict]) -> list[dict]:
    return [{"tipo": f"{p.fundo}/{p.quadro}", "inicio": x["t"], "duracao": x["d"], "texto": p.piada, "fala": p.trecho}
            for p, x in zip(pr.planos, planos)]


CONTEXTO_JUIZ = (
    "Visual deste canal (motor 2.5D, estilo aprovado pelo dono): um apresentador desenhado em código atua cada pedaço da fala "
    "dentro de cenários pintados com profundidade; um plano por pedaço de fala (1 a 2 s), pose que troca rápido e assenta, "
    "legenda de 1 ou 2 palavras no centro, o título do gancho no topo só no 1º plano e o número dito em tela cheia. "
    "Isso é o estilo, não defeito: cobre se cada plano MOSTRA o que a fala diz, se o objeto do assunto está no quadro 0 e "
    "se o fim emenda no começo. Não peça emoji, cartela fixa nem tipo de cena do visual antigo: em 'correcoes', fale de "
    "falas, ordem, objetos e do que cada plano deve mostrar.")

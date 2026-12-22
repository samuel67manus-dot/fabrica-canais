"""Prancheta da lenda: transforma o roteiro aprovado em ~20 planos no estilo do Saci v6 (receita Órbita).

O roteiro (fala, fatos, PT e EN) continua em fabrica/lenda.py. Aqui o Claude Code só dirige: para cada pedaço da fala,
diz o cenário, quem está em cena, a pose e o objeto, sempre dentro de um vocabulário fechado. O código valida, calcula
o segundo de cada plano pela palavra falada e entrega para render/src/orbita/Orbita.tsx. Se a prancheta não passar,
fabrica/lenda.py usa o visual antigo com o mesmo roteiro (o dia não fica sem vídeo)."""
from __future__ import annotations

import json
import os
import re
import statistics
import subprocess
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

from . import skills
from .config import RAIZ, ErroFabrica

FUNDOS = json.loads((Path(__file__).parent / "orbita_fundos.json").read_text(encoding="utf-8"))
PASTA_FUNDOS = RAIZ / "render" / "public" / "fundos" / "orbita"
PLANOS = (18, 30)
PALAVRAS_PLANO = 6  # a 2,3 palavras por segundo dá até 2,6 s; a mediana da referência é 1,3 a 1,5 s

Corpo = Literal["parado", "cintura", "vitoria", "aponta_dir", "aponta_esq", "aponta_cima", "mao_peito", "bracos_cruzados",
                "cochicha", "coca_cabeca", "mao_testa", "agacha", "salto", "segura_alto", "segura_frente", "segura_dir",
                "oferece", "encolhe", "assusta", "empurra", "puxa", "prepara", "golpeia", "voa", "forca", "da_ombros",
                "curva", "sentado", "dorme_em_pe", "carrega"]
Rosto = Literal["fala", "fala_malandro", "fala_bravo", "riso", "gargalha", "maroto", "piscada", "serio", "bravo", "grito",
                "susto", "medo", "triste", "dorme", "desconfia", "admirado", "esforco"]
OBJETOS = ("redemoinho", "peneira", "carta", "galinha", "gorro", "chapeu", "estrela", "tonto", "fogueira", "chama", "tocha",
           "espada", "lanca", "escudo", "martelo", "machado", "bastao", "arco", "flecha", "coroa", "bau", "pote_ouro",
           "moeda", "lampada", "barco", "pergaminho", "livro", "pedra", "arvore", "casa", "peixe", "cobra", "passaro",
           "sol", "nuvem", "fruta", "planta", "corda", "gema", "osso", "cajado", "tridente", "fumaca", "mao_gigante")
COR = r"^#[0-9A-Fa-f]{6}$"
Fundo = Literal[tuple(sorted(FUNDOS))]  # type: ignore[valid-type]


class Figura(BaseModel):
    id: str = Field(pattern=r"^[a-z0-9_]{2,20}$", description="'heroi' é quem narra; os outros têm nome próprio curto.")
    porte: Literal["crianca", "adulto", "gigante"]
    pele: str = Field(pattern=COR)
    cabelo: Literal["curto", "longo", "coque", "careca", "fogo", "coroa", "capacete", "chifres", "gorro", "chapeu",
                    "turbante", "palha", "lenco", "cartola", "prato"]
    cor_cabelo: str = Field(pattern=COR)
    cor_cabeca: str = Field(pattern=COR, description="Cor do que vai na cabeça (coroa, capacete, chapéu, chifres...).")
    barba: Literal["nenhuma", "bigode", "cheia", "longa"] = "nenhuma"
    roupa: Literal["colete", "tunica", "quimono", "manto", "vestido", "armadura", "folhas", "cauda", "pelo"]
    cor_roupa: str = Field(pattern=COR)
    cor_detalhe: str = Field(pattern=COR, description="Cinto, gola, calça ou nadadeira.")
    capa: str | None = Field(None, pattern=COR)
    ciclope: bool = False
    orelhas_pontudas: bool = False
    uma_perna: bool = False
    garras: bool = False
    boca_na_barriga: bool = False


class Peca(BaseModel):
    d: str = Field(max_length=700, description="Caminho SVG fechado, só M L C Q Z absolutos, dentro de -200 a 200.")
    cor: str = Field(pattern=COR)


class Desenho(BaseModel):
    id: str = Field(pattern=r"^[a-z0-9_]{2,24}$")
    pecas: list[Peca] = Field(min_length=1, max_length=14, description="De trás para a frente. A 1ª é a silhueta grande.")


class Chave(BaseModel):
    q: float = Field(ge=0, le=0.9, description="Momento da pose no plano: 0 = começo, 0.5 = meio.")
    corpo: Corpo
    rosto: Rosto
    vira: float = Field(0.35, ge=-1, le=1, description="Giro do rosto: -1 esquerda da tela, 1 direita.")
    olha_x: float = Field(0.3, ge=-1, le=1)
    olha_y: float = Field(0, ge=-1, le=1, description="-1 para cima, 1 para baixo.")


class Ator(BaseModel):
    fig: str
    x: int = Field(540, ge=0, le=1080)
    dy: int = Field(0, ge=-900, le=500, description="Sobe (negativo) ou desce o ator em px.")
    tam: float = Field(1.0, ge=0.3, le=1.8)
    mov: Literal["fica", "anda_dir", "anda_esq", "corre_dir", "corre_esq", "entra_dir", "entra_esq", "sobe", "cai",
                 "sai_dir", "sai_esq", "sai_cima", "flutua"] = "fica"
    caido: bool = False
    costas: bool = False
    mao_esq: str | None = None
    mao_dir: str | None = None
    sem_cabeca: bool = Field(False, description="Tira o chapéu, a coroa ou o capacete da figura neste plano.")
    chaves: list[Chave] = Field(min_length=1, max_length=4)


class Coisa(BaseModel):
    obj: str
    x: int = Field(ge=-200, le=1280)
    y: int = Field(ge=-200, le=2000)
    tam: float = Field(1.0, ge=0.15, le=7)
    gira: float = Field(0, ge=-360, le=360)
    q: float = Field(0, ge=0, le=0.9)
    ate: float = Field(1, ge=0.05, le=1)
    mov: Literal["fica", "surge", "cai", "voa_camera", "gira", "flutua", "cruza_dir", "cruza_esq", "sobe", "cresce",
                 "treme", "balanca", "chove"] = "fica"
    atras: bool = Field(False, description="true = atrás dos atores.")
    cor: str | None = Field(None, pattern=COR)


class Efeito(BaseModel):
    tipo: Literal["poeira", "impacto", "velocidade", "tonto", "estrelas", "exclama", "interroga", "zzz", "respingo", "treme"]
    q: float = Field(0, ge=0, le=0.9)
    x: int = Field(540, ge=0, le=1080)
    y: int = Field(1650, ge=0, le=1920)


class NumeroTela(BaseModel):
    texto: str = Field(max_length=7, pattern=r"\d", description="Como aparece na tela: '1560', '300', '9'.")
    rotulo_pt: str = Field(max_length=34)
    rotulo_en: str = Field(max_length=34)


class Som(BaseModel):
    nome: Literal["pop", "passo", "brilho", "numero", "corte", "assobio", "susto", "fogo"]
    q: float = Field(0, ge=0, le=0.95)


class Plano(BaseModel):
    batida: int = Field(ge=1, description="Número da frase do roteiro (começa em 1).")
    trecho_pt: str = Field(description="Pedaço exato da fala PT desta batida que toca neste plano.")
    trecho_en: str = Field(description="Pedaço exato da fala EN desta batida que toca neste plano.")
    piada: str = Field(description="Em uma linha: o que se VÊ e por que combina com o trecho.")
    fundo: Fundo  # type: ignore[valid-type]
    luz: Literal["noite", "lampiao", "por_do_sol", "dia", "agua"]
    quadro: Literal["geral", "corpo", "medio", "close"]
    camera: Literal["aproxima", "afasta", "parada", "segue_dir", "segue_esq"] = "aproxima"
    ceu: list[Literal["lua", "lua_canto", "estrelas", "raios", "brilho"]] = []
    moldura: bool = Field(False, description="Capim escuro desfocado na frente, nos dois cantos de baixo.")
    atores: list[Ator] = Field(default=[], max_length=4)
    coisas: list[Coisa] = Field(default=[], max_length=7)
    efeitos: list[Efeito] = Field(default=[], max_length=4)
    numero: NumeroTela | None = None
    sons: list[Som] = Field(default=[], max_length=3)


class Prancheta(BaseModel):
    elenco: list[Figura] = Field(min_length=1, max_length=5)
    desenhos: list[Desenho] = Field(default=[], max_length=8)
    ambiente: Literal["grilo", "amb_mata", "nenhum"] = "grilo"
    planos: list[Plano] = Field(min_length=12, max_length=34)


# ---------- validação ----------
def _nucleo(t: str) -> list[str]:
    return [p for p in (re.sub(r"[^\w%º°]", "", w.lower()) for w in t.split()) if p]


def _caminho_ruim(d: str) -> str | None:
    if not re.fullmatch(r"[MLCQZ0-9eE.,\s-]+", d) or not d.strip().startswith("M"):
        return "só pode usar M L C Q Z maiúsculos e números"
    nums = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", d)]
    if len(nums) < 6 or max(abs(n) for n in nums) > 260:
        return "precisa de 3 pontos ou mais, todos entre -200 e 200"
    return None


def validar(pr: Prancheta, rot) -> list[str]:
    erros: list[str] = []
    P, figs, des = pr.planos, {f.id for f in pr.elenco}, {d.id for d in pr.desenhos}
    if "heroi" not in figs:
        erros.append("falta a figura 'heroi' no elenco")
    if [p.batida for p in P] != sorted(p.batida for p in P):
        erros.append("os planos têm que seguir a ordem das batidas")
    for i, b in enumerate(rot.batidas, 1):
        for lang in ("pt", "en"):
            fala = getattr(b, f"fala_{lang}")
            junto = " ".join(getattr(p, f"trecho_{lang}") for p in P if p.batida == i)
            if _nucleo(junto) != _nucleo(fala):
                erros.append(f"batida {i}: os trechos {lang.upper()} juntos dão \"{junto}\", mas a fala é \"{fala}\"")
        nums = [p for p in P if p.batida == i and p.numero]
        if b.numero and len(nums) != 1:
            erros.append(f"batida {i}: a fala tem número; um plano dela (só um) precisa de 'numero'")
    lo, hi = PLANOS
    if not lo <= len(P) <= hi:
        erros.append(f"{len(P)} planos; o alvo é {lo} a {hi}")
    for n, p in enumerate(P, 1):
        vazios = [x for x in ("pt", "en") if not _nucleo(getattr(p, f"trecho_{x}"))]
        if vazios:
            erros.append(f"plano {n}: trecho vazio em {vazios}")
        if max(len(_nucleo(p.trecho_pt)), len(_nucleo(p.trecho_en))) > PALAVRAS_PLANO + 1:
            erros.append(f"plano {n}: mais de {PALAVRAS_PLANO} palavras; divida em dois planos")
        for a in p.atores:
            if a.fig not in figs:
                erros.append(f"plano {n}: figura '{a.fig}' não está no elenco")
            if a.chaves[0].q != 0 or [c.q for c in a.chaves] != sorted({c.q for c in a.chaves}):
                erros.append(f"plano {n}: as chaves de '{a.fig}' começam em q=0 e crescem")
        for o in [c.obj for c in p.coisas] + [m for a in p.atores for m in (a.mao_esq, a.mao_dir) if m]:
            if o not in des and o not in OBJETOS:
                erros.append(f"plano {n}: objeto '{o}' não existe; use a lista ou desenhe em 'desenhos'")
        if not p.atores and not p.coisas and not p.numero:
            erros.append(f"plano {n}: vazio, sem ator nem objeto")
        if p.numero and any(a.dy <= 0 and p.quadro != "geral" for a in p.atores):
            erros.append(f"plano {n}: número e rosto no mesmo lugar; tire o ator ou use quadro 'geral'")
        if n > 1 and (p.fundo, p.quadro) == (P[n - 2].fundo, P[n - 2].quadro):
            erros.append(f"planos {n - 1} e {n}: mesmo fundo e mesmo quadro; troque um dos dois")
    for d in pr.desenhos:
        for k, pc in enumerate(d.pecas, 1):
            if ruim := _caminho_ruim(pc.d):
                erros.append(f"desenho '{d.id}', peça {k}: {ruim}")
    if P[0].fundo != P[-1].fundo or not all(any(a.fig == "heroi" for a in p.atores) for p in (P[0], P[-1])):
        erros.append("o 1º e o último plano têm que ter o herói e o mesmo fundo (o fim emenda no começo)")
    if len({p.fundo for p in P}) < 5:
        erros.append("menos de 5 cenários diferentes")
    if len({p.quadro for p in P}) < 3:
        erros.append("use pelo menos 3 quadros diferentes (geral, corpo, medio, close)")
    com_troca = sum(1 for p in P if any(len(a.chaves) > 1 for a in p.atores) or any(c.mov not in ("fica", "flutua") for c in p.coisas))
    if com_troca < 0.6 * len(P):
        erros.append(f"só {com_troca} de {len(P)} planos têm troca de pose ou objeto agindo; o alvo é 60%")
    return erros


# ---------- roteiro -> prancheta ----------
def _catalogo() -> str:
    return "\n".join(f"- {n}: {t}" for n, t in FUNDOS.items() if (PASTA_FUNDOS / f"{n}.jpg").exists())


def dirigir(rot, feedback: str = "", anterior: Prancheta | None = None) -> Prancheta:
    pac = skills.carregar({"skills": {"roteiro": ["lenda-orbita"]}}, "roteiro")
    if pac.faltando:
        raise ErroFabrica("falta skills/lenda-orbita/SKILL.md")
    falas = "\n".join(f"{i}. PT: {b.fala_pt}\n   EN: {b.fala_en}" + (f"\n   NÚMERO: {b.numero.valor:g} ({b.numero.rotulo_pt} / {b.numero.rotulo_en})" if b.numero else "")
                      for i, b in enumerate(rot.batidas, 1))
    pedido = (f"Lenda: {rot.lenda}. Origem: {rot.origem_pt}.\nPersonagem no roteiro: {rot.personagem.model_dump_json()}\n"
              f"Segunda figura no roteiro: {rot.outro}\n\nFala, uma frase por batida:\n{falas}\n\n"
              f"Cenários que existem (use só estes nomes):\n{_catalogo()}\n\nObjetos prontos: {', '.join(OBJETOS)}.\n")
    if anterior:
        pedido += "\nPrancheta anterior (edite esta, mantenha o que está certo):\n" + anterior.model_dump_json(exclude_defaults=True) + "\n"
    if feedback:
        pedido += f"\nEla foi reprovada. Corrija tudo isto: {feedback}\n"
    pedido += "\nMonte a prancheta completa no esquema pedido."
    cmd = ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(Prancheta.model_json_schema(), ensure_ascii=False),
           "--append-system-prompt", pac.texto, "--model", os.environ.get("FABRICA_MODELO_CC", "opus"), "--max-turns", "6", "--tools", ""]
    try:  # o pedido vai pela entrada padrão: com a prancheta anterior ele passa do limite de argumento do Windows
        r = subprocess.run(cmd, input=pedido, capture_output=True, text=True, timeout=1200, encoding="utf-8")
    except FileNotFoundError as e:
        raise ErroFabrica("Claude Code não instalado") from e
    except subprocess.TimeoutExpired as e:
        raise ErroFabrica("Claude Code passou de 20 min (prancheta)") from e
    try:
        saida = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise ErroFabrica(f"Claude Code sem JSON (código {r.returncode}): {(r.stderr or r.stdout)[-300:]}")
    if saida.get("is_error") or saida.get("subtype") not in (None, "success"):
        raise ErroFabrica(f"Claude Code falhou: {str(saida.get('result') or saida.get('subtype'))[:300]}")
    try:
        return Prancheta.model_validate(saida.get("structured_output"))
    except ValidationError as e:
        raise ErroFabrica(f"prancheta fora do esquema: {e.errors()[0]['loc']} {e.errors()[0]['msg']}") from e


def montar(rot, feedback: str = "", anterior: Prancheta | None = None, tentativas: int = 3) -> Prancheta:
    """Pede a prancheta e devolve só a que passa na validação; cada erro volta como correção."""
    for n in range(1, tentativas + 1):
        try:
            pr = dirigir(rot, feedback, anterior)
        except ErroFabrica as e:
            print(f"[prancheta {n}] {e}", flush=True)
            continue
        erros = validar(pr, rot)
        if not erros:
            return pr
        feedback, anterior = "; ".join(erros[:14]), pr
        print(f"[prancheta {n}] reprovada: {feedback}", flush=True)
    raise ErroFabrica("a prancheta não passou na validação")


# ---------- tempos e props ----------
def tempos(pr: Prancheta, rot, lang: str, palavras: list, total: float) -> list[tuple[float, float]]:
    """Início e duração de cada plano: o plano começa na 1ª palavra do trecho dele. `palavras` tem uma entrada por palavra."""
    ini, base = [], 0
    for i, b in enumerate(rot.batidas, 1):
        fala = getattr(b, f"fala_{lang}").split()
        reais = [k for k, w in enumerate(fala) if _nucleo(w)]  # travessão solto não é palavra
        feito = 0
        for p in (p for p in pr.planos if p.batida == i):
            ini.append(palavras[base + reais[feito]][0])
            feito += len(_nucleo(getattr(p, f"trecho_{lang}")))
        base += len(fala)
    ini[0] = 0.0
    fim = ini[1:] + [total]
    return [(round(a, 3), round(z - a, 3)) for a, z in zip(ini, fim)]


def props(pr: Prancheta, rot, lang: str, palavras: list, total: float) -> dict:
    planos = []
    for p, (t, d) in zip(pr.planos, tempos(pr, rot, lang, palavras, total)):
        x = p.model_dump(exclude={"batida", "trecho_pt", "trecho_en", "piada", "numero"})
        x |= {"t": t, "d": d, "numero": {"texto": p.numero.texto, "rotulo": getattr(p.numero, f"rotulo_{lang}")} if p.numero else None}
        planos.append(x)
    return {"elenco": [f.model_dump() for f in pr.elenco], "desenhos": [d.model_dump() for d in pr.desenhos],
            "ambiente": None if pr.ambiente == "nenhum" else pr.ambiente, "planos": planos}


def ritmo(planos: list[dict]) -> str:
    ds = [p["d"] for p in planos]
    return f"{len(ds)} planos, mediana {statistics.median(ds):.2f} s, maior {max(ds):.2f} s"

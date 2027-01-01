"""Prancheta da lenda: transforma o roteiro aprovado em ~20 planos no estilo do Saci v6 (receita Órbita).

O roteiro (fala, fatos, PT e EN) continua em fabrica/lenda.py. Aqui o Claude Code só dirige: para cada pedaço da fala,
diz o cenário, quem está em cena, a pose e o objeto, sempre dentro de um vocabulário fechado. O código valida, calcula
o segundo de cada plano pela palavra falada e entrega para render/src/orbita/Orbita.tsx. Se a prancheta não passar,
fabrica/lenda.py usa o visual antigo com o mesmo roteiro (o dia não fica sem vídeo)."""
from __future__ import annotations

import collections
import json
import os
import re
import statistics
import subprocess
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

from . import limite, skills
from .config import RAIZ, ErroFabrica

FUNDOS = json.loads((Path(__file__).parent / "orbita_fundos.json").read_text(encoding="utf-8"))
# objeto pintado que passa na frente de quem está atrás dele (recortes em fundos/orbita/frente)
FRENTE = {"biblioteca": " [mesa na frente à direita: o ator sai atrás dela, da cintura para cima; objeto só em cima dela: x 520 a 950, y 1330]",
          "redacao": " [mesa à esquerda: quem tem prof 0.2 ou mais fica atrás dela]", "mata": " [tronco grande à direita: prof 0.6 em x 950 fica atrás dele]",
          "floresta_russa": " [troncos em x 150 e x 920: prof 0.6 ali fica meio escondido atrás deles]"}
PASTA_FUNDOS = RAIZ / "render" / "public" / "fundos" / "orbita"
PLANOS = (18, 30)
PLANOS_NASCEU = (36, 54)  # formato "Você nasceu como X", 60 a 75 s: o mesmo ritmo de 1,3 a 1,7 s por plano
PALAVRAS_PLANO = 6  # a 2,3 palavras por segundo dá até 2,6 s; a mediana da referência é 1,3 a 1,5 s

Corpo = Literal["parado", "cintura", "vitoria", "aponta_dir", "aponta_esq", "aponta_cima", "mao_peito", "bracos_cruzados",
                "cochicha", "coca_cabeca", "mao_testa", "agacha", "salto", "segura_alto", "segura_frente", "segura_dir",
                "oferece", "encolhe", "assusta", "empurra", "puxa", "prepara", "golpeia", "voa", "forca", "da_ombros",
                "curva", "sentado", "dorme_em_pe", "carrega", "mao_orelha", "aponta_voce", "chama", "pensa", "espreita",
                "bate_palma", "danca", "chuta", "equilibra", "esconde_rosto", "reverencia", "espreguica", "rema", "conta_segredo"]
Jeito = Literal["malandro", "pesado", "nervoso", "sereno", "fantasma", "bicho"]
Rosto = Literal["fala", "fala_malandro", "fala_bravo", "fala_serio", "fala_medo", "firme", "riso", "gargalha", "maroto", "piscada", "serio", "bravo", "grito",
                "susto", "medo", "triste", "dorme", "desconfia", "admirado", "esforco"]
OBJETOS = ("redemoinho", "peneira", "carta", "galinha", "gorro", "chapeu", "estrela", "tonto", "fogueira", "chama", "tocha",
           "espada", "lanca", "escudo", "martelo", "machado", "bastao", "arco", "flecha", "coroa", "bau", "pote_ouro",
           "moeda", "lampada", "barco", "pergaminho", "livro", "pedra", "arvore", "casa", "peixe", "cobra", "passaro",
           "sol", "nuvem", "fruta", "planta", "corda", "gema", "osso", "cajado", "tridente", "fumaca", "cheiro", "mao_gigante")
COR = r"^#[0-9A-Fa-f]{6}$"
Fundo = Literal[tuple(sorted(FUNDOS))]  # type: ignore[valid-type]


class Figura(BaseModel):
    id: str = Field(pattern=r"^[a-z0-9_]{2,20}$", description="'heroi' é quem narra; os outros têm nome próprio curto.")
    porte: Literal["crianca", "adulto", "gigante"]
    jeito: Jeito = Field("malandro", description="Como o corpo se mexe: malandro (solto, ginga), pesado (lento, o chão sente), "
                         "nervoso (rápido, treme), sereno (calmo, solene), fantasma (paira), bicho (curvado, anda aos pulos).")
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
    pes_virados: bool = Field(False, description="Pés virados para trás, descalços (Curupira).")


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
                 "sai_dir", "sai_esq", "sai_cima", "vem", "vai", "flutua"] = "fica"
    prof: float = Field(0, ge=0, le=0.9, description="Distância no cenário: 0 = junto da câmera, 0.9 = quase no horizonte. O motor encolhe e sobe o pé.")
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
    prof: float | None = Field(None, ge=0, le=0.9, description="Preenchido = pousado no chão a essa distância (0 perto, 0.9 longe); o motor calcula y e escala. "
                               "null = solto na tela, em x e y.")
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


Camera = Literal["aproxima", "afasta", "parada", "segue_dir", "segue_esq", "orbita", "mergulho", "inclina", "sobe", "desce",
                 "chicote", "mao"]


class Plano(BaseModel):
    batida: int = Field(ge=1, description="Número da frase do roteiro (começa em 1).")
    trecho_pt: str = Field(description="Pedaço exato da fala PT desta batida que toca neste plano.")
    trecho_en: str = Field(description="Pedaço exato da fala EN desta batida que toca neste plano.")
    piada: str = Field(description="Em uma linha: o que se VÊ e por que combina com o trecho.")
    fundo: Fundo  # type: ignore[valid-type]
    luz: Literal["noite", "lampiao", "por_do_sol", "dia", "agua"]
    quadro: Literal["geral", "corpo", "medio", "close"]
    camera: Camera = "aproxima"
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
    planos: list[Plano] = Field(min_length=12, max_length=58)


# ---------- direção do dia ----------
# Cada eixo tem um tamanho diferente, então dois dias seguidos nunca repetem nenhum e a combinação inteira só volta depois de meses.
MAX_POSE = 3
ABERTURAS = {
    "lua": "o herói inteiro na frente da lua gigante, já fazendo a coisa estranha dele",
    "olho": "começa colado no rosto do herói (`close`, câmera `afasta`), encarando quem assiste; nada de lua",
    # 01/01: queda, objeto e invasao abriam com a tela vazia (herói fora do quadro 0); foi assim em 28, 29 e 30/12
    "queda": "o herói já no ar no quadro 0, inteiro e grande (pose `salto` com mov `flutua`, rosto de susto), acima de um lugar; ele só "
             "despenca no plano 2 (`mov: cai`) e o chão treme; nada de lua",
    "objeto": "a coisa mais estranha da lenda enorme na tela com o herói já agarrado nela no quadro 0, rosto inteiro à vista; nada de lua",
    "perseguicao": "já no meio de uma correria: a vítima foge para a câmera seguir e o herói vem atrás (`corre_dir`, `segue_dir`); nada de lua",
    "multidao": "`geral`: duas ou três pessoas pequenas olham para cima, de queixo caído, e o herói enorme ocupa a tela; nada de lua",
    "invasao": "alguém faz uma coisa comum do dia a dia (come, dorme, pesca) e o herói já está em cima da pessoa no quadro 0, no flagra; "
               "ele estraga tudo no meio do plano (2ª pose); nada de lua",
}
PALETAS = {"roxa": "noite roxa", "azul": "noite azul fria", "brasa": "noite vermelha, de brasa", "esmeralda": "noite verde, de mata",
           "dourada": "história de dia e de fim de tarde: metade dos planos com `por_do_sol` ou `dia`"}
TRANSICOES = ("corte", "iris", "empurra", "cortina")
NUMEROS = ("carimbo", "blocos", "placa", "contador")
CAMERAS = (("orbita", "mergulho"), ("inclina", "chicote"), ("sobe", "mao"), ("orbita", "inclina"), ("mergulho", "desce"),
           ("chicote", "mao"), ("sobe", "inclina"), ("desce", "orbita"), ("mao", "mergulho"))
# quem começa o plano fora da tela (ou só com o pé nela): no plano 1 o feed mostraria um cenário vazio
CHEGA_DEPOIS = ("entra_dir", "entra_esq", "sobe", "cai")
RARAS = ("mao_orelha", "aponta_voce", "chama", "pensa", "espreita", "bate_palma", "danca", "chuta", "equilibra", "esconde_rosto",
         "reverencia", "espreguica", "rema", "conta_segredo", "forca", "da_ombros", "golpeia", "voa", "empurra", "puxa", "sentado",
         "carrega", "oferece")


def direcao(dia) -> dict:
    """Pacote de direção do dia, sempre igual para a mesma data (PT e EN saem com a mesma)."""
    n = dia.toordinal()
    roda = lambda t, passo=1: list(t)[n * passo % len(t)]
    return {"abertura": roda(ABERTURAS, 3), "paleta": roda(PALETAS, 2), "transicao": roda(TRANSICOES), "numero": roda(NUMEROS, 3),
            "cameras": roda(CAMERAS, 2), "poses": [RARAS[(n * 8 + k) % len(RARAS)] for k in range(8)]}


def _texto_direcao(dr: dict, formato: str = "") -> str:
    abertura = ("- Abertura: a do formato 'casa' (a cena com o detalhe impossível), sem lua gigante. O último plano volta a ela.\n" if formato == "casa" else
                f"- Abertura '{dr['abertura']}': {ABERTURAS[dr['abertura']]}. O último plano volta a esta mesma situação.\n")
    return (f"DIREÇÃO DE HOJE (obrigatória; é ela que faz este short não parecer com o de ontem):\n"
            f"{abertura}"
            f"- Cor: {PALETAS[dr['paleta']]}.\n- Câmeras do dia, use cada uma 2 a 4 vezes: {', '.join(dr['cameras'])}.\n"
            f"- Poses do dia, use pelo menos 4 no herói: {', '.join(dr['poses'])}.\n")


# ---------- validação ----------
# o que pode ficar parado no ar sem parecer erro
NO_AR = {"sol", "nuvem", "estrela", "tonto", "fumaca", "cheiro", "chama", "passaro", "mao_gigante", "redemoinho"}


def profundidade(P: list[Plano]) -> list[str]:
    """Cenário usado como lugar, não como papel de parede."""
    erros = []
    for n, p in enumerate(P, 1):
        for c in p.coisas:
            if c.obj == "cheiro" and c.tam > 1:
                erros.append(f"plano {n}: cheiro com tam {c.tam} vira macarrão; use até 1, ou 'fumaca' para nuvem e sumiço")
            chao = 1400 if p.quadro in ("geral", "corpo") else 1500
            if (c.prof is None and not c.atras and c.mov in ("fica", "cai", "surge") and c.obj not in NO_AR and c.y + 190 * c.tam < chao
                    and p.fundo not in ("biblioteca", "redacao", "ceu", "nuvens", "fundo_mar")):
                erros.append(f"plano {n}: '{c.obj}' fica parado no ar; ponha na mão (mao_dir), no chão (prof) ou em movimento")
    abertos = [p for p in P if p.quadro != "close"]
    fundos = sum(1 for p in abertos if any(a.prof >= 0.2 or a.mov in ("vem", "vai") for a in p.atores) or any((c.prof or 0) >= 0.2 for c in p.coisas))
    if fundos < 0.4 * len(abertos):
        erros.append(f"só {fundos} de {len(abertos)} planos abertos usam a profundidade do cenário; o alvo é 40%: alguém ou algo com prof de 0.3 a 0.7, 'vem' ou 'vai'")
    if not any(a.mov in ("vem", "vai") for p in P for a in p.atores):
        erros.append("falta alguém andando pelo cenário em direção à câmera ou para longe ('vem' ou 'vai') em pelo menos 1 plano")
    return erros


LEGENDA_TOPO = 1480  # a legenda fica em y 1540 (render/src/LendaV6.tsx)


def _detalhe_grande(c: Coisa, p: Plano, desenhos: list[Desenho]) -> bool:
    """A coisa se lê no celular: 340 px de largura, inteira na tela e com 200 px ou mais acima da legenda. Mesma conta do motor (Orbita.tsx)."""
    pts = [float(n) for d in desenhos if d.id == c.obj for pc in d.pecas for n in re.findall(r"-?\d+(?:\.\d+)?", pc.d)] or [-170, -170, 170, 170]
    xs, ys = pts[::2], pts[1::2]
    tam, x, y = c.tam, c.x, c.y
    if c.prof is not None:
        perto, chao = 1 - 0.86 * c.prof, 1820 if p.quadro == "geral" else 1670
        tam, x = tam * perto, 540 + (x - 540) * (1 - 0.35 * c.prof)
        y = 900 + (chao - 900) * perto - 185 * tam
    esq, dir_, topo, base = x + min(xs) * tam, x + max(xs) * tam, y + min(ys) * tam, y + max(ys) * tam
    return dir_ - esq >= 340 and esq >= 0 and dir_ <= 1080 and min(base, LEGENDA_TOPO) - max(topo, 0) >= 200


SEM_RISO = {"fala": "fala_serio", "fala_malandro": "fala_serio", "serio": "firme", "maroto": "firme", "piscada": "firme", "riso": "firme",
            "gargalha": "susto", "admirado": "susto"}


def _rostos_casa(planos: list[dict]) -> None:
    """01/01/2027: no 1º vídeo 'casa' a criança e a avó sorriam até na hora do susto, porque o rosto `fala` fechado é um sorriso.
    Gente da casa não sorri; no 1º e no último plano a criança está assustada e olha para o detalhe. A criatura fica como veio."""
    for n, p in enumerate(planos):
        ponta = n in (0, len(planos) - 1)
        for a in p["atores"]:
            if a["fig"] == "criatura":
                continue
            for k in a["chaves"]:
                r = k["rosto"]
                if ponta and a["fig"] == "heroi":
                    k["rosto"] = "fala_medo" if r.startswith("fala") else r if r in ("medo", "susto", "grito") else "susto"
                else:
                    k["rosto"] = SEM_RISO.get(r, r)
            if n == 0 and a["fig"] == "heroi" and p["coisas"]:
                lado = 1 if p["coisas"][0]["x"] >= a["x"] else -1
                for k in a["chaves"]:
                    k |= {"vira": 0.55 * lado, "olha_x": 0.85 * lado, "olha_y": 0.6}


def _apoiado(a: Ator, p: Plano) -> bool:
    if a.dy >= -(1 - a.tam) * 900:  # menor e mais alto na tela = mais longe, com o pé no chão
        return True
    return any(abs(c.x - a.x) < 260 and not c.atras for c in p.coisas) or any(o.caido and abs(o.x - a.x) < 420 for o in p.atores)


def _nucleo(t: str) -> list[str]:
    return [p for p in (re.sub(r"[^\w%º°]", "", w.lower()) for w in t.split()) if p]


def _caminho_ruim(d: str) -> str | None:
    if not re.fullmatch(r"[MLCQZ0-9eE.,\s-]+", d) or not d.strip().startswith("M"):
        return "só pode usar M L C Q Z maiúsculos e números"
    nums = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", d)]
    if len(nums) < 6 or max(abs(n) for n in nums) > 260:
        return "precisa de 3 pontos ou mais, todos entre -200 e 200"
    return None


def _conta(valores) -> list[tuple[str, int]]:
    return collections.Counter(valores).most_common()


def variedade(pr: Prancheta, dr: dict) -> list[str]:
    """O que impede um short de sair com a cara do anterior: teto de repetição dentro do vídeo e a direção do dia."""
    erros, P = [], pr.planos
    poses = _conta(c for p in P for c in {c.corpo for a in p.atores if a.fig == "heroi" for c in a.chaves})
    teto = max(MAX_POSE, len(P) // 9)  # vídeo de 60 a 75 s tem o dobro de planos: o teto sobe junto
    erros += [f"o herói usa a pose '{n}' em {q} planos; o máximo é {teto}, troque por outra da lista" for n, q in poses if q > teto]
    usadas = {n for n, _ in poses} & set(dr["poses"])
    if len(usadas) < 4:
        erros.append(f"use pelo menos 4 das poses do dia no herói ({', '.join(dr['poses'])}); usou {sorted(usadas)}")
    cams = dict(_conta(p.camera for p in P))
    if cams.get("aproxima", 0) > 0.4 * len(P):
        erros.append(f"câmera 'aproxima' em {cams['aproxima']} de {len(P)} planos; o máximo é 40%. Use também {', '.join(dr['cameras'])}")
    if faltam := [c for c in dr["cameras"] if not cams.get(c)]:
        erros.append(f"faltou usar a câmera do dia: {', '.join(faltam)}")
    luas = [n for n, p in enumerate(P, 1) if "lua" in p.ceu]
    if dr["abertura"] != "lua" and (1 in luas or len(P) in luas):
        erros.append(f"a abertura de hoje é '{dr['abertura']}': o 1º e o último plano não levam a lua gigante")
    if len(luas) > 3:
        erros.append(f"lua gigante em {len(luas)} planos; o máximo é 3")
    if dr["paleta"] == "dourada" and sum(p.luz in ("por_do_sol", "dia") for p in P) < 0.45 * len(P):
        erros.append("a cor de hoje é dourada: pelo menos 45% dos planos com luz 'por_do_sol' ou 'dia'")
    return erros


def validar(pr: Prancheta, rot, dr: dict | None = None, planos: tuple[int, int] = PLANOS, palavras: int = PALAVRAS_PLANO) -> list[str]:
    """`planos` e `palavras` mudam só no vídeo longo (fabrica/longo.py): capítulo maior, plano um pouco mais longo."""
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
    lo, hi = PLANOS_NASCEU if getattr(rot, "formato", "") == "nasceu" else planos
    if not lo <= len(P) <= hi:
        erros.append(f"{len(P)} planos; o alvo é {lo} a {hi}")
    if getattr(rot, "formato", "") == "nasceu" and not any(a.fig == "heroi" and 380 <= a.x <= 700 for a in P[0].atores):
        erros.append("plano 1: o herói fica inteiro e no centro (x 380 a 700); é o quadro que o feed mostra")
    if getattr(rot, "formato", "") == "casa":
        a = P[0]
        if len(a.atores) + len(a.coisas) < 2 or a.quadro == "close":
            erros.append("plano 1: a criança e o detalhe impossível aparecem juntos no quadro 0, grandes, em quadro 'medio', 'corpo' ou 'geral'")
        if next((f.porte for f in pr.elenco if f.id == "heroi"), "") != "crianca":
            erros.append("no formato 'casa' o 'heroi' é a criança que pergunta (porte 'crianca')")
        if any(c.q > 0 for c in a.coisas):
            erros.append("plano 1: o detalhe impossível já está na tela em q=0")
        if a.coisas and not any(_detalhe_grande(c, a, pr.desenhos) for c in a.coisas):
            erros.append("plano 1: o detalhe impossível está pequeno, cortado ou embaixo da legenda. Ele ocupa pelo menos 340 px de largura, inteiro na "
                         "tela e acima de y 1480: aumente `tam`, afaste da borda e use prof de 0.2 a 0.4 se ele fica no chão. Se são várias peças "
                         "(pegadas, por exemplo), junte todas num desenho só")
    if palavras == PALAVRAS_PLANO and (fora := [a.mov for a in P[0].atores if a.fig == "heroi" and a.mov in CHEGA_DEPOIS]):  # capítulo do longo não passa no feed
        erros.append(f"plano 1: com mov '{fora[0]}' o herói ainda está fora da tela no quadro 0, e o feed mostra um cenário vazio; "
                     "comece com ele inteiro na tela (mov 'fica' ou 'flutua') e deixe a chegada para o plano 2")
    for n, p in enumerate(P, 1):
        vazios = [x for x in ("pt", "en") if not _nucleo(getattr(p, f"trecho_{x}"))]
        if vazios:
            erros.append(f"plano {n}: trecho vazio em {vazios}")
        if max(len(_nucleo(p.trecho_pt)), len(_nucleo(p.trecho_en))) > palavras + 1:
            erros.append(f"plano {n}: mais de {palavras} palavras; divida em dois planos")
        for a in p.atores:
            if a.fig not in figs:
                erros.append(f"plano {n}: figura '{a.fig}' não está no elenco")
            if a.chaves[0].q != 0 or [c.q for c in a.chaves] != sorted({c.q for c in a.chaves}):
                erros.append(f"plano {n}: as chaves de '{a.fig}' começam em q=0 e crescem")
        for o in [c.obj for c in p.coisas] + [m for a in p.atores for m in (a.mao_esq, a.mao_dir) if m]:
            if o not in des and o not in OBJETOS:
                erros.append(f"plano {n}: objeto '{o}' não existe; use a lista ou desenhe em 'desenhos'")
        for a in p.atores:
            if a.dy < -40 and a.mov != "flutua" and not _apoiado(a, p):
                erros.append(f"plano {n}: '{a.fig}' está no ar (dy {a.dy}) sem apoio; ponha um objeto ou alguém caído embaixo dele, "
                             "use dy 0, mov 'flutua', a pose 'salto', ou tam menor se ele está mais longe")
        if p.luz == "dia" and "noite" in FUNDOS[p.fundo]:
            erros.append(f"plano {n}: luz 'dia' num cenário pintado de noite ('{p.fundo}'); troque o cenário por um de dia")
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
    return erros + (variedade(pr, dr) + profundidade(P) if dr else [])


# ---------- roteiro -> prancheta ----------
def _catalogo() -> str:
    return "\n".join(f"- {n}: {t}{FRENTE.get(n, '')}" for n, t in FUNDOS.items() if (PASTA_FUNDOS / f"{n}.jpg").exists())


def dirigir(rot, feedback: str = "", anterior: Prancheta | None = None, dr: dict | None = None, extra: str = "",
            esquema: type[Prancheta] = Prancheta) -> Prancheta:
    """`extra` (regras a mais no pedido) e `esquema` (prancheta com mais planos) são do vídeo longo."""
    pac = skills.carregar({"skills": {"roteiro": ["lenda-orbita"]}}, "roteiro")
    if pac.faltando:
        raise ErroFabrica("falta skills/lenda-orbita/SKILL.md")
    falas = "\n".join(f"{i}. PT: {b.fala_pt}\n   EN: {b.fala_en}" + (f"\n   NÚMERO: {b.numero.valor:g} ({b.numero.rotulo_pt} / {b.numero.rotulo_en})" if b.numero else "")
                      for i, b in enumerate(rot.batidas, 1))
    pedido = (f"Lenda: {rot.lenda}. Origem: {rot.origem_pt}.\nPersonagem no roteiro: {rot.personagem.model_dump_json()}\n"
              f"Segunda figura no roteiro: {rot.outro}\n\nFala, uma frase por batida:\n{falas}\n\n"
              f"Cenários que existem (use só estes nomes):\n{_catalogo()}\n\nObjetos prontos: {', '.join(OBJETOS)}.\n")
    if getattr(rot, "formato", "") == "nasceu":
        lo, hi = PLANOS_NASCEU
        pedido += (f"\nFORMATO 'VOCÊ NASCEU COMO X' (leia a seção com este nome no guia): narrador em 2ª pessoa, vídeo de 60 a 75 s, "
                   f"{lo} a {hi} planos. O herói é o espectador: ele age e reage, não usa rosto `fala*`. "
                   "PLANO 1: só o herói, inteiro e no centro (x 380 a 700), já mostrando o fato estranho da batida 1 "
                   "(o objeto dele grande, na mão). Sem perseguição e sem segunda figura no plano 1. "
                   "Nunca 3 planos seguidos no mesmo fundo com o mesmo enquadramento; 5 cenários ou mais nos 12 primeiros planos.\n")
    if getattr(rot, "formato", "") == "casa":
        quem = ", ".join(f"{i}={b.quem}" for i, b in enumerate(rot.batidas, 1))
        pedido += (f"\nFORMATO 'CASA' (leia a seção com este nome no guia). Quem fala em cada batida: {quem}. No elenco, 'heroi' é a CRIANÇA "
                   "(porte crianca, pijama ou roupa de casa), 'adulto' é quem responde e 'criatura' é o personagem do roteiro (as cores dele são "
                   f"as dela). Texto fixo do topo no plano 1, já escrito pelo código: \"{rot.gancho_pt}\" / \"{rot.gancho_en}\"; deixe o terço de "
                   "cima do plano 1 livre de rosto. PLANO 1: a criança de um lado e o detalhe impossível do outro, grande (um terço da largura ou "
                   "mais), os dois inteiros na tela desde o quadro 0; quem vê sem som entende o que está errado. Se o detalhe não existe na "
                   "lista de objetos, desenhe em 'desenhos' com contorno forte e cor que se destaca do fundo. A criança aponta e olha para o detalhe, com "
                   "medo ou susto, nunca para outro lado.\nEM TODO PLANO: a coisa que a fala cita aparece inteira e maior que o resto, na frente de quem "
                   "fala e fora da legenda (y 1480 para baixo). Gente da casa não sorri; use `fala_serio`, `fala_medo`, `medo`, `susto`, `desconfia`, `firme`. "
                   "Quem foge, persegue ou vai embora está em movimento (`corre_*`, `vai`), não parado de frente. Nos 6 primeiros segundos o detalhe do "
                   "quadro 0 continua à vista. Se alguém sai ou entra com a porta trancada, um plano mostra por onde.\n")
    if dr:
        pedido += "\n" + _texto_direcao(dr, getattr(rot, "formato", ""))
    if anterior:
        pedido += "\nPrancheta anterior (edite esta, mantenha o que está certo):\n" + anterior.model_dump_json(exclude_defaults=True) + "\n"
    if feedback:
        pedido += f"\nEla foi reprovada. Corrija tudo isto: {feedback}\n"
    pedido += extra + "\nMonte a prancheta completa no esquema pedido."
    cmd = ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(esquema.model_json_schema(), ensure_ascii=False),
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
        raise limite.erro(f"Claude Code sem JSON (código {r.returncode}): {(r.stderr or r.stdout)[-300:]}")
    if saida.get("is_error") or saida.get("subtype") not in (None, "success"):
        raise limite.erro(f"Claude Code falhou: {str(saida.get('result') or saida.get('subtype'))[:300]}")
    try:
        return esquema.model_validate(saida.get("structured_output"))
    except ValidationError as e:
        raise ErroFabrica(f"prancheta fora do esquema: {e.errors()[0]['loc']} {e.errors()[0]['msg']}") from e


def montar(rot, feedback: str = "", anterior: Prancheta | None = None, tentativas: int = 4, dr: dict | None = None) -> Prancheta:
    """Pede a prancheta e devolve só a que passa na validação; cada erro volta como correção."""
    for n in range(1, tentativas + 1):
        try:
            pr = dirigir(rot, feedback, anterior, dr)
        except limite.LimiteClaude:
            raise
        except ErroFabrica as e:
            print(f"[prancheta {n}] {e}", flush=True)
            continue
        erros = validar(pr, rot, dr)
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


def props(pr: Prancheta, rot, lang: str, palavras: list, total: float, dr: dict | None = None) -> dict:
    planos = []
    for p, (t, d) in zip(pr.planos, tempos(pr, rot, lang, palavras, total)):
        x = p.model_dump(exclude={"batida", "trecho_pt", "trecho_en", "piada", "numero"})
        x |= {"t": t, "d": d, "numero": {"texto": p.numero.texto, "rotulo": getattr(p.numero, f"rotulo_{lang}")} if p.numero else None}
        planos.append(x)
    if getattr(rot, "formato", "") == "casa":
        _rostos_casa(planos)
    elenco = [f.model_dump() for f in pr.elenco]
    if "curupira" in rot.lenda.lower():  # a regra da lenda não depende de a prancheta lembrar
        dono = "criatura" if any(f["id"] == "criatura" for f in elenco) else "heroi"
        for f in elenco:
            f["pes_virados"] = f["pes_virados"] or f["id"] == dono
    return {"elenco": elenco, "desenhos": [d.model_dump() for d in pr.desenhos],
            "direcao": {k: dr[k] for k in ("paleta", "transicao", "numero")} if dr else None,
            "ambiente": None if pr.ambiente == "nenhum" else pr.ambiente, "planos": planos}


def ritmo(planos: list[dict]) -> str:
    ds = [p["d"] for p in planos]
    return f"{len(ds)} planos, mediana {statistics.median(ds):.2f} s, maior {max(ds):.2f} s"

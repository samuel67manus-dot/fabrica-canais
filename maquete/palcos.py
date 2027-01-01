"""palcos.py: palco sob medida. O nome diz como ele é: palco_<chão esquerdo>_<chão direito>_<linha>_<fundo>, por exemplo
palco_neve_gelo_vermelha_ilhas. Um lugar só, claro e limpo, que a história inteira usa; os objetos entram por cima."""
import math, random
from kit import mat, caixa, esfera, cil, tubo, vazio, plano
import estreito as ES

CHAO = {"neve": ("#eaf2ff", .7, "neve"), "gelo": ("#6fbcf2", .35, "neve"), "grama": ("#8fd14f", .9, "grama"), "areia": ("#f4d08a", .9, "neve"), "asfalto": ("#6a7486", .9, "asfalto"), "terra": ("#c48a58", .9, "neve"),
        "madeira": ("#d39a5e", .7, "tabuas"), "azul": ("#4f9fe8", .6, "vinil"), "amarelo": ("#ffc94f", .6, "vinil"), "laranja": ("#ff8a4a", .6, "vinil"), "verde": ("#4fc48a", .6, "vinil"), "roxo": ("#8a6ae0", .6, "vinil"), "rosa": ("#ff8fb4", .6, "vinil"), "branco": ("#f4f6fb", .6, "vinil")}
LINHA = {"sem": None, "vermelha": "#ff2740", "branca": "#ffffff", "amarela": "#ffd21f", "preta": "#1c2230"}
FUNDO = ("montanhas", "ilhas", "cidade", "campo", "dunas", "mar", "floresta", "parede", "liso")
CEU = {"dunas": "#ffd9a0", "liso": "#7fb6ea"}


def partes(nome):
    """(chão esquerdo, chão direito, linha, fundo) ou None se o nome não é de um palco que existe"""
    p = nome.split("_")
    return tuple(p[1:]) if len(p) == 5 and p[0] == "palco" and p[1] in CHAO and p[2] in CHAO and p[3] in LINHA and p[4] in FUNDO else None


def _montanhas(r, rd):
    for x, y, ra, h, c in ((-7, 20, 5, 7.5, "#7f9ade"), (1.5, 26, 7, 11, "#6a88cc"), (8.5, 21, 5.4, 8.4, "#8fa8e4"), (-15, 29, 7, 10, "#6a88cc"), (17, 30, 7, 11, "#7a96d6")): cil("pico", ra, h, (x, y, h / 2), mat(c, .95), pai=r, seg=9, r2=0); cil("neve", ra * .42, h * .42, (x, y, h * .792), mat("#ffffff", .8), pai=r, seg=9, r2=0)


def _ilhas(r, rd):
    ES._mesa(r, -3.2, 15, 2.2, 2.0, 2.2, 3); ES._mesa(r, 4.3, 15.6, 3.0, 2.3, 3.2, 8)


def _cidade(r, rd):
    for k in range(11):
        x, l, h = -11 + k * 2.2 + rd.uniform(-.3, .3), rd.uniform(1.5, 2.1), rd.uniform(3, 8.5); y = 15 + (k % 3) * 2.2; caixa("predio", (l, 1.6, h), (x, y, h / 2), mat(rd.choice(("#ff9f6b", "#6fb7e8", "#f4c95a", "#8f86e0", "#5fc4ac", "#f2857f")), .8), .05, r)
        for j in range(int(h / .9)):
            for i in (-1, 0, 1): caixa("janela", (l * .18, .05, .42), (x + i * l * .29, y - .82, .7 + j * .9), mat("#fff3c4" if rd.random() < .7 else "#dff0ff", .4, emite=.3), .01, r)


def _campo(r, rd):
    for x, h, cor in ((-16, 2.4, "#6fbf62"), (-4, 1.7, "#86cc70"), (8, 2.1, "#7cc46a"), (20, 2.7, "#6ab860")): esfera("morro", 9, (x, 40, -1.5), mat(cor, .9), (1.6, 1, h * .3), r, 36)
    for x, y, s in ((-4.6, 10, 1.2), (-2.9, 15, 1.5), (4.4, 11, 1.3), (6.2, 15, 1.6)):
        cil("tronco", .11 * s, 1.0 * s, (x, y, .5 * s), mat("#8a5a34", .8, tex="madeira"), pai=r, seg=14)
        for dx, dz, q_ in ((0, 1.65, .72), (-.42, 1.35, .5), (.45, 1.4, .52)): esfera("copa", q_ * s, (x + dx * s, y, dz * s), mat("#3fa84f", .9, tex="grama"), pai=r, seg=24)


def _dunas(r, rd):
    for x, y, l, h, c in ((-16, 40, 12, 3.4, "#e8b468"), (-3, 46, 14, 2.6, "#efc078"), (11, 40, 12, 3.2, "#e3ab5e"), (-8, 24, 8, 1.1, "#f0c47c"), (8, 22, 8, 1.0, "#ecbd72")): esfera("duna", l, (x, y, -l + h), mat(c, .9, tex="neve"), (1.5, .8, 1), r, 40)


def _mar(r, rd):
    plano("mar", 90, 60, (0, 41, .02), mat("#2f9fd8", .15, .2, verniz=1), r)
    for k in range(14): caixa("onda", (rd.uniform(1, 2.6), .1, .02), (rd.uniform(-8, 8), 12 + k * 1.2, .04), mat("#d8f4ff", .5), 0, r)
    for x in range(-9, 10): esfera("espuma", .5, (x * 1.0, 11.1, -.12), mat("#ffffff", .7, tex="neve"), (1.3, .6, .5), r, 16)


def _floresta(r, rd):
    for k in range(16):
        sx = -1 if k % 2 else 1; x, y, s = sx * rd.uniform(2.6, 8), rd.uniform(7.5, 18), rd.uniform(1.0, 1.7); cil("tronco", .09 * s, .5 * s, (x, y, .25 * s), mat("#7a4a2a", .8, tex="madeira"), pai=r, seg=12)
        for j in range(3): cil("pinheiro", (.68 - j * .17) * s, .8 * s, (x, y, (.75 + j * .48) * s), mat("#2a9a62" if k % 3 else "#3fb070", .9), pai=r, seg=20, r2=0)
    _montanhas(r, rd)


def _parede(r, rd):
    caixa("parede", (22, .2, 9), (0, 5.4, 4.5), mat("#fff0d8", .8, tex="vinil", verniz=0), 0, r); caixa("faixa", (22, .24, 1.3), (0, 5.38, .65), mat("#ff9d6b", .7, tex="vinil", verniz=0), 0, r); caixa("friso", (22, .3, .09), (0, 5.36, 1.34), mat("#ffffff", .6), .02, r)
    for x, l, a in ((-1.75, 1.5, 1.5), (3.6, 1.5, 1.5)):  # janelas com céu: a parede lisa deixava metade do quadro vazia
        caixa("jan_m", (l + .22, .12, a + .22), (x, 5.28, 2.75), mat("#ffffff", .5, verniz=.4), .03, r); caixa("jan_v", (l, .14, a), (x, 5.27, 2.75), mat("#9fdcff", .3, emite=.55), .01, r)
        for dx, dz, q in ((-.3, -.35, .26), (.05, -.28, .34), (.38, -.36, .24)): esfera("jan_n", q, (x + dx, 5.19, 2.75 + dz), mat("#ffffff", .8, emite=.35), (1.2, .1, .8), r, 20)
        caixa("jan_c", (.07, .16, a), (x, 5.26, 2.75), mat("#ffffff", .5), .01, r); caixa("jan_h", (l, .16, .07), (x, 5.26, 2.75), mat("#ffffff", .5), .01, r); caixa("jan_p", (l + .5, .3, .09), (x, 5.2, 1.86), mat("#ffffff", .5), .02, r)
    caixa("quadro_m", (1.0, .1, 1.25), (.85, 5.28, 2.8), mat("#c98d3a", .4, .5), .03, r); caixa("quadro_f", (.82, .12, 1.07), (.85, 5.27, 2.8), mat("#ff7f6b", .7), .01, r); esfera("quadro_s", .22, (.85, 5.2, 2.9), mat("#ffe08a", .5), (1, .1, 1), r, 24); esfera("quadro_t", .5, (.85, 5.21, 2.38), mat("#3f9a8c", .7), (.8, .08, .35), r, 24)


def palco(nome):
    p = partes(nome)
    if not p: return None
    a, b, linha, fundo = p

    def monta(r):
        rd = random.Random(7)
        for lado, n in ((-1, a), (1, b)): c, rug, tex = CHAO[n]; plano("chao_" + n, 120, 400, (lado * 60, 190, 0), mat(c, rug, tex=tex, verniz=.3 if n == "gelo" else 0), r)
        if LINHA[linha]:
            for k in range(-3, 44): caixa("linha", (.13, .50, .014), (0, -1.2 + k * .5, .010), mat(LINHA[linha], .45, emite=.3) if k % 2 else mat("#ffffff" if linha != "branca" else CHAO[a][0], .5), .004, r)
        {"montanhas": _montanhas, "ilhas": _ilhas, "cidade": _cidade, "campo": _campo, "dunas": _dunas, "mar": _mar, "floresta": _floresta, "parede": _parede, "liso": lambda r, rd: None}[fundo](r, rd)
        return dict(ceu=CEU.get(fundo, "#8fd0f5"), fora=fundo != "parede", luzes=[])
    return monta

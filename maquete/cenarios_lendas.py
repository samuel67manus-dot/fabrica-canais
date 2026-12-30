"""Cenários 3D das lendas e dos vídeos longos: os 57 nomes de fabrica/orbita_fundos.json saem de 5 moldes com tintas e peças próprias.
Palco igual ao dos canais: chão em z=0, atores perto de y=0, câmera em -Y. Ao ar livre (`fora`) o céu vem da luz do plano."""
import random
from kit import *
from cenarios import piso, parede, estante, pico, estrelas, casa_degraus

W2 = math.pi * 2


def _arvore(r, x, y, s, tronco, copa, tipo="copa"):
    cil("tronco", .12 * s, 1.6 * s, (x, y, .8 * s), mat(tronco, .9), pai=r, seg=8)
    if tipo == "pinheiro":
        for k in range(3): cil("pinheiro", (.95 - k * .24) * s, 1.1 * s, (x, y, (1.5 + k * .75) * s), mat(copa, .9), pai=r, seg=8, r2=0)
    elif tipo == "palmeira":
        for k in range(6): a = W2 * k / 6; tubo("folha", [(x, y, 1.6 * s), (x + .6 * s * math.cos(a), y + .4 * s * math.sin(a), 1.8 * s), (x + 1.1 * s * math.cos(a), y + .7 * s * math.sin(a), 1.3 * s)], .07 * s, mat(copa, .8), r)
    elif tipo == "betula":
        cil("tronco2", .1 * s, 3.4 * s, (x, y, 1.7 * s), mat("#e8e8e0", .8), pai=r, seg=8)
    else:
        for dx, dz, q in ((0, 2.1, 1.0), (-.55, 1.8, .7), (.5, 1.75, .75)): esfera("copa", q * s, (x + dx * s, y, dz * s), mat(copa, .9), pai=r, seg=10)


def _morros(r, cor, y=40, alt=1.0):
    for x, h in ((-13, 2.0), (-4, 1.3), (6, 1.8), (15, 2.4)): esfera("morro", 7, (x, y, -1.4), mat(cor, .95), (1.6, 1, h * .34 * alt), r, 12)


def mata(r, chao="#27402c", tronco="#3a2a1c", copa="#1f5a34", tipo="copa", n=9, neve=False, clareira=True, semente=3):
    rd = random.Random(semente); plano("chao", 40, 40, (0, 12, 0), mat("#eef3f7" if neve else chao, .95), r)
    for k in range(n):
        lado = -1 if k % 2 else 1; x = lado * rd.uniform(1.9 if clareira else 1.3, 6.5); y = rd.uniform(2.2, 13)
        _arvore(r, x, y, rd.uniform(.9, 1.6), tronco, copa, tipo)
    for k in range(7): esfera("moita", rd.uniform(.25, .5), (rd.choice((-1, 1)) * rd.uniform(1.6, 5), rd.uniform(.5, 6), .1), mat(copa, .95), (1.3, 1, .6), r, 8)
    return dict(ceu="#0b1430", fora=True, luzes=[("ponto", (0, -1.4, 2.6), "#cfe0ff", 12)])


def vila(r, chao="#6a5a48", casas=("#c9a074", "#b88a5c", "#d4b088"), telhado="#8a3a26", janela="#ffd27a", estilo="casa", n=5, semente=5):
    rd = random.Random(semente); plano("chao", 40, 40, (0, 12, 0), mat(chao, .95), r)
    for k in range(n):
        x = -5.2 + k * 10.4 / max(1, n - 1); l, a, c = rd.uniform(1.9, 2.5), rd.uniform(2.2, 3.4), casas[k % len(casas)]
        if abs(x) < .6: x += 1.4
        if estilo == "degraus": casa_degraus(r, x, 6.0, l, a + .8, c, semente + k); continue
        caixa("casa", (l, 1.8, a), (x, 6.0, a / 2), mat(c, .9), .02, r)
        if estilo == "plana": caixa("beiral", (l + .2, 2.0, .16), (x, 6.0, a + .08), mat(telhado, .9), .02, r)
        elif estilo == "curvo":
            for j, q in enumerate((1.25, .8)): cil("telhado", l * .62 * q, .5, (x, 6.0, a + .25 + j * .55), mat(telhado, .8), (0, 0, math.pi / 4), r, 4, l * .2 * q)
        elif estilo == "palha": cil("telhado", l * .72, 1.3, (x, 6.0, a + .65), mat(telhado, .95), pai=r, seg=10, r2=0)
        else: cil("telhado", l * .74, 1.0, (x, 6.0, a + .5), mat(telhado, .9), (0, 0, math.pi / 4), r, 4, 0)
        caixa("porta", (.5, .05, 1.0), (x - l * .2, 5.09, .5), mat("#3f2a18", .8), .02, r)
        caixa("janela", (.42, .05, .5), (x + l * .22, 5.09, a * .6), mat(janela, .4, emite=1.2), .01, r)
    return dict(ceu="#0b1430", fora=True, luzes=[("ponto", (0, 3.6, 2.4), "#ffc878", 12), ("ponto", (0, -1.4, 2.6), "#dfe8ff", 10)])


def agua(r, cor="#1a4a6a", margem="#6a5a48", longe="#27402c", peca=None):
    plano("agua", 80, 60, (0, 34, -.02), mat(cor, .1, .35), r); plano("margem", 40, 9, (0, .5, 0), mat(margem, .95), r)
    for k in range(8): caixa("onda", (1.3 + (k % 3) * .7, .08, .01), (-4 + (k * 2.3) % 8, 5.6 + k * 1.6, .0), mat("#bfe8f4", .4), 0, r)
    if longe: _morros(r, longe, 46)
    if peca == "piramides":
        for x, s in ((-5, 3.2), (-.5, 4.4), (4.5, 2.8)): cil("piramide", s, s * 1.3, (x, 40, s * .65), mat("#c9a870", .95), (0, 0, math.pi / 4), r, 4, 0)
    elif peca == "navio":
        plano("conves", 9, 9, (0, 1.5, .02), mat("#7a5030", .9), r); cil("mastro", .14, 7, (0, 4.2, 3.5), mat("#5a3a22", .8), pai=r, seg=10); caixa("vela", (3.6, .05, 3.2), (0, 4.3, 4.4), mat("#e8dcc0", .9), .02, r)
        for x in (-4.3, 4.3): caixa("amurada", (.15, 9, .8), (x, 1.5, .4), mat("#5a3a22", .9), .02, r)
    elif peca == "ponte":
        for k in range(3): tubo("arco", [(-4 + k * 4 - 1.8, 7, 0), (-4 + k * 4, 7, 1.9), (-4 + k * 4 + 1.8, 7, 0)], .34, mat("#8a8f98", .95), r)
        caixa("tabuleiro", (13, 1.2, .4), (0, 7, 2.1), mat("#9a9da4", .95), .03, r)
    elif peca == "bambu":
        for k in range(9): x = (-1 if k % 2 else 1) * (2.2 + (k * .53) % 3); cil("bambu", .07, 5.5, (x, 3 + (k * 1.1) % 4, 2.75), mat("#5fa04a", .7), pai=r, seg=8)
    elif peca == "palmeira":
        for x, y in ((-3.2, 2.5), (3.4, 3.4)): _arvore(r, x, y, 1.5, "#8a5a2e", "#2f8a45", "palmeira")
    elif peca == "falesia":
        caixa("falesia", (20, 6, 3), (0, 1.5, -1.5), mat("#4a6a4a", .95), .1, r)
    return dict(ceu="#0b1430", fora=True, luzes=[("ponto", (0, -1.4, 2.6), "#cfe8ff", 12)])


def aberto(r, chao="#8a6a48", longe="#6a4a3a", peca=None, alt=1.0):
    plano("chao", 80, 80, (0, 30, 0), mat(chao, .95), r); _morros(r, longe, 44, alt)
    if peca == "dunas":
        for x, y, s in ((-5, 9, 3.2), (4, 13, 4.2), (-1, 20, 5.5), (8, 24, 5)): esfera("duna", s, (x, y, -s * .55), mat(chao, .95), (1.8, 1, .55), r, 12)
    elif peca == "picos":
        for x, y, ra, h in ((-5, 14, 3.4, 7), (1, 18, 4.6, 9.5), (6, 15, 3.4, 7.5)): pico(r, x, y, ra, h, longe)
    elif peca == "nuvens":
        for k in range(14): esfera("nuvem", 1.6 + (k % 3) * .5, (-9 + k * 1.4, 3 + (k * 2.7) % 12, -.6), mat("#f4f0f8", .95), (1.8, 1, .5), r, 10)
    elif peca == "acacia":
        for x, y in ((-3.4, 6), (3.8, 9), (-1.5, 14)):
            cil("tronco", .13, 2.4, (x, y, 1.2), mat("#4a3524", .9), pai=r, seg=8); esfera("copa", 1.7, (x, y, 2.7), mat("#5a6a2a", .95), (1, 1, .22), r, 12)
    elif peca == "estrada":
        plano("estrada", 3.4, 60, (0, 22, .01), mat("#a8845a", .95), r)
        for x, y in ((-3.0, 4), (3.2, 7), (-3.6, 11)): _arvore(r, x, y, 1.1, "#4a3524", "#4a6a2a")
    elif peca == "cerca":
        for k in range(12): caixa("mourao", (.12, .12, 1.1), (-6 + k * 1.1, 4.6, .55), mat("#6b4526", .9), .01, r)
        for z in (.4, .85): caixa("tabua", (13, .06, .12), (0, 4.6, z), mat("#7a5030", .9), .01, r)
        caixa("casa", (3.4, 2.4, 2.6), (2.6, 8.5, 1.3), mat("#d8c8a8", .9), .02, r); cil("telhado", 2.6, 1.3, (2.6, 8.5, 3.25), mat("#8a3a26", .9), (0, 0, math.pi / 4), r, 4, 0)
    elif peca == "terracos":
        for k in range(5): caixa("terraco", (30, 3, .7), (0, 9 + k * 2.6, .35 + k * .7), mat("#6a8a4a" if k % 2 else "#7a9a52", .95), .04, r)
    elif peca == "paredao":
        for x in (-6.5, 6.5): caixa("paredao", (5, 30, 11), (x, 14, 5.5), mat(longe, .95), .3, r)
    return dict(ceu="#0b1430", fora=True, luzes=[("ponto", (0, -1.4, 2.6), "#e8ecff", 10)])


def interior(r, chao="#6b4526", cor="#4a3524", rodape="#2a1c12", peca=None, luz="#ffc878"):
    piso(r, chao); parede(r, cor, rodape=rodape); F = mat("#ff9a3a", .4, emite=2.4)
    if peca in ("mesa", "livros"):
        for sx in (-1, 1): estante(r, sx * 2.6, 5.15, 1.9, 3.3, 5, "#3f2a18", ("#8a2a2a", "#2e5a4a", "#c9a24a", "#e8dcc0"), 40 + sx)
        caixa("mesa", (2.2, .9, .08), (1.9, 2.2, .86), mat("#3f2a18", .6), .02, r)
        for sx in (-1, 1): caixa("pe", (.1, .8, .86), (1.9 + sx * .95, 2.2, .43), mat("#3f2a18", .7), .01, r)
        esfera("lampiao", .13, (2.5, 2.2, 1.1), F, pai=r, seg=10)
    elif peca == "cama":
        caixa("cama", (1.7, 2.3, .45), (-2.0, 3.9, .32), mat("#e8e0f0", .8), .08, r); caixa("coberta", (1.74, 1.5, .5), (-2.0, 3.5, .34), mat("#3a6ad0", .8), .08, r)
        caixa("janela", (1.8, .06, 1.6), (1.2, 5.38, 2.5), mat("#16224a", .3, emite=.3), .02, r); esfera("lua", .25, (1.6, 5.3, 2.9), mat("#fff6d0", .4, emite=2), (1, .2, 1), r, 14)
    elif peca == "tatame":
        for k in range(-3, 4): caixa("friso", (.04, 9, .01), (k * 1.5, 1.5, .005), mat("#5a4a2a", .9), 0, r)
        for k in range(5): caixa("painel", (2.3, .05, 3.6), (-5.2 + k * 2.6, 5.36, 1.9), mat("#f1e8d0", .8), .01, r); caixa("ripa", (.06, .06, 3.6), (-5.2 + k * 2.6 + 1.2, 5.33, 1.9), mat("#3a2a1c", .8), 0, r)
        caixa("lanterna", (.4, .4, .6), (2.4, 3.6, .3), mat("#ffe2a8", .5, emite=1.6), .03, r)
    elif peca == "fogo":
        for sx in (-1, 1):
            for k in range(3): cil("pilar", .22, 6, (sx * (2.2 + k * 1.5), 2 + k * 1.3, 3), mat("#5a3a22", .9), pai=r, seg=10)
        cil("fogueira", .6, .12, (0, 3.2, .06), mat("#2a1c12", .9), pai=r, seg=12); cil("chama", .34, .9, (0, 3.2, .55), F, pai=r, seg=8, r2=0)
    elif peca == "fornalha":
        caixa("fornalha", (2.2, 1.4, 2.6), (-2.2, 4.6, 1.3), mat("#4a4038", .95), .05, r); caixa("boca", (1.0, .1, .8), (-2.2, 3.86, .9), F, .04, r)
        caixa("bigorna", (.9, .4, .3), (1.6, 2.6, .85), mat("#3a3f44", .4, 1), .04, r); cil("toco", .3, .7, (1.6, 2.6, .35), mat("#5a3a22", .9), pai=r, seg=10)
    elif peca == "colunas":
        for sx in (-1, 1):
            for k in range(3):
                x, y = sx * (2.0 + k * 1.5), 1.6 + k * 1.4; cil("coluna", .28, 5.6, (x, y, 2.8), mat("#e8e4d8", .7), pai=r, seg=14); caixa("capitel", (.8, .8, .2), (x, y, 5.7), mat("#e8e4d8", .7), .02, r)
    elif peca == "tochas":
        for sx in (-1, 1):
            for k in range(2):
                x, y = sx * (2.3 + k * 1.6), 2 + k * 1.8; caixa("coluna", (.7, .7, 6), (x, y, 3), mat("#b89a60", .9), .03, r); cil("tocha", .08, .5, (x - sx * .45, y - .3, 2.2), mat("#3a2a1c", .8), pai=r, seg=6); cil("chama", .12, .34, (x - sx * .45, y - .3, 2.6), F, pai=r, seg=6, r2=0)
    elif peca == "pedra":
        rd = random.Random(8)
        for k in range(9): esfera("rocha", rd.uniform(.5, 1.3), (rd.choice((-1, 1)) * rd.uniform(2.2, 5.5), rd.uniform(1, 5), rd.uniform(0, .3)), mat("#5a4a40", .95), (1, 1, rd.uniform(.6, 1.6)), r, 8)
        for k in range(7): cil("estalactite", .22, 1.4, (-4.5 + k * 1.5, 2 + (k * 1.3) % 3, 6.2), mat("#4a3c34", .95), (math.pi, 0, 0), r, 7, 0)
        esfera("brasa", .5, (0, 4.8, .1), F, (1.6, 1, .3), r, 10)
    elif peca == "corredor":
        for sx in (-1, 1): caixa("muro", (.8, 12, 5.5), (sx * 2.6, 3, 2.75), mat("#6a6058", .95), .03, r)
        esfera("lua", .3, (1.2, 5.3, 4.6), mat("#fff6d0", .4, emite=2), (1, .2, 1), r, 14)
    elif peca == "poleiro":
        for z in (.9, 1.5): caixa("poleiro", (5, .08, .08), (0, 4.4, z), mat("#7a5030", .9), .01, r)
        for k in range(5): esfera("ninho", .28, (-2.4 + k * 1.2, 5.0, .2), mat("#c9a24a", .95), (1, 1, .5), r, 8)
    elif peca == "corais":
        rd = random.Random(9)
        for k in range(8):
            x, y = rd.choice((-1, 1)) * rd.uniform(1.8, 5), rd.uniform(1.5, 5); c = rd.choice(("#ff6a7a", "#ffb04a", "#b06ad0"))
            for j in range(3): cil("coral", .09, rd.uniform(.6, 1.3), (x + j * .22 - .22, y, .5), mat(c, .8), (0, (j - 1) * .3, 0), r, 6)
    return dict(ceu="#1a120c", luzes=[("ponto", (-1.6, 2.6, 2.6), luz, 22), ("ponto", (1.2, -1.4, 2.8), "#ffe2c0", 14)])


NOITE, NEVE, AREIA, TERRA = "#27402c", "#eef3f7", "#d8b878", "#7a5a3c"
TABELA = {
    "clareira": (mata, dict(tipo="pinheiro")), "mata": (mata, dict(n=13, clareira=False)), "arena": (mata, dict(chao="#5a4530", n=11)), "capim": (mata, dict(chao="#3f5a2a", copa="#5a7a2a", n=4)),
    "pinheiros": (mata, dict(tipo="pinheiro", copa="#1f4a3a")), "bosque": (mata, dict(chao="#5a8a3a", copa="#4a9a3a", tronco="#5a3a22")), "floresta_russa": (mata, dict(tipo="betula", neve=True, copa="#dfe8ee")),
    "amazonia": (mata, dict(chao="#3a5a2a", copa="#2a7a3a", n=13)),
    "vila": (vila, {}), "rua": (vila, dict(chao="#55585e", casas=("#e8c8a0", "#a8c8d8", "#e0a8a0"), estilo="plana")), "varanda": (vila, dict(n=3, chao="#7a5a3c")),
    "vila_grega": (vila, dict(chao="#d8cdb8", casas=("#f4f1ea", "#ece6da"), telhado="#3a6ad0", estilo="plana")), "japao_vila": (vila, dict(casas=("#e8dcc0", "#d8c8a8"), telhado="#3a3f48", estilo="curvo")),
    "aldeia_medieval": (vila, dict(chao="#6a7a4a", casas=("#e8dcc0", "#d8c8a8"), telhado="#6b4526")), "aldeia_mali": (vila, dict(chao="#c08a50", casas=("#b8804a", "#a8703c"), telhado="#c9a24a", estilo="palha")),
    "bazar": (vila, dict(chao="#8a6a48", casas=("#c9a074", "#d8b088"), telhado="#8a2a2a", janela="#ffb04a", estilo="plana")), "castelo": (vila, dict(chao="#5a5f68", casas=("#7a8088", "#6a7078"), telhado="#3a3f48", estilo="degraus")),
    "babilonia": (vila, dict(chao="#a8845a", casas=("#3a6ab0", "#c9a24a"), telhado="#c9a24a", estilo="degraus", n=4)), "china_palacio": (vila, dict(chao="#8a8078", casas=("#b8202a", "#a01a24"), telhado="#c9a24a", estilo="curvo", n=3)),
    "rio": (agua, {}), "mar": (agua, dict(cor="#12365a", margem=AREIA, longe=None)), "praia": (agua, dict(cor="#12365a", margem=AREIA, longe=None, peca="palmeira")), "japao_rio": (agua, dict(peca="bambu")),
    "nilo": (agua, dict(margem=AREIA, longe=None, peca="piramides")), "lago_andes": (agua, dict(cor="#3a8ab0", margem="#7a8a5a", longe="#5a6880")), "penhasco": (agua, dict(margem="#4a6a4a", longe=None, peca="falesia")),
    "navio": (agua, dict(longe=None, peca="navio")), "ponte": (agua, dict(peca="ponte")),
    "chao": (aberto, dict(chao="#6a5038", longe="#27402c")), "estrada": (aberto, dict(chao="#8a9a4a", longe="#6a7a3a", peca="estrada")), "morro": (aberto, dict(chao="#3a5a34", longe="#1f3a2a", alt=.5)),
    "cerca": (aberto, dict(chao="#3f5a2a", longe="#27402c", peca="cerca")), "terreiro": (aberto, dict(chao="#b08a5a", longe="#5a8a3a", peca="cerca")), "colina_verde": (aberto, dict(chao="#4a9a3a", longe="#3a7a34", alt=1.4)),
    "deserto": (aberto, dict(chao=AREIA, longe="#b8985a", peca="dunas")), "deserto_sol": (aberto, dict(chao="#e8c888", longe="#c8a868", peca="dunas")), "savana": (aberto, dict(chao="#c8a050", longe="#8a6a3a", peca="acacia")),
    "pampa": (aberto, dict(chao="#4a6a34", longe="#3a5a2a", alt=.3)), "canion": (aberto, dict(chao="#c06a3a", longe="#a8522a", peca="paredao")), "vale_andes": (aberto, dict(chao="#7a9a52", longe="#5a6880", peca="terracos")),
    "nevada": (aberto, dict(chao=NEVE, longe="#6a7890", peca="picos")), "china_montanha": (aberto, dict(chao="#8a8f98", longe="#5a7a6a", peca="picos")), "nuvens": (aberto, dict(chao="#e8e4f0", longe="#f4f0f8", peca="nuvens")),
    "ceu": (aberto, dict(chao="#3a3f60", longe="#4a4f78", peca="nuvens")),
    "redacao": (interior, dict(peca="mesa")), "biblioteca": (interior, dict(peca="livros", cor="#5a3a2a")), "quarto": (interior, dict(peca="cama", chao="#4a5a7a", cor="#2a3a5e", luz="#c0d0ff")),
    "japao_sala": (interior, dict(peca="tatame", chao="#b8a878", cor="#e8dcc0", rodape="#3a2a1c")), "salao_nordico": (interior, dict(peca="fogo", chao="#4a3524", cor="#3a2a1c")),
    "forja": (interior, dict(peca="fornalha", chao="#3a3430", cor="#2a2420", luz="#ff9a4a")), "palacio_grego": (interior, dict(peca="colunas", chao="#d8cdb8", cor="#c8b898", rodape="#8a7a5a")),
    "templo_grego": (interior, dict(peca="colunas", chao="#8a8f98", cor="#1a2440", luz="#cfe0ff")), "templo_egito": (interior, dict(peca="tochas", chao="#a8845a", cor="#8a6a40")),
    "caverna": (interior, dict(peca="pedra", chao="#4a3c34", cor="#2a201c", luz="#ff8a3a")), "labirinto": (interior, dict(peca="corredor", chao="#5a544c", cor="#3a3f55", luz="#cfe0ff")),
    "galinheiro": (interior, dict(peca="poleiro", chao="#8a6a3c", cor="#6b4526")), "fundo_mar": (interior, dict(peca="corais", chao="#c8b888", cor="#1a6a8a", rodape=None, luz="#bff4ff")),
}


def cenario(nome):
    """construtor do cenário da lenda; nome desconhecido cai na clareira"""
    f, kw = TABELA.get(nome, TABELA["clareira"]); return lambda r: f(r, **kw)

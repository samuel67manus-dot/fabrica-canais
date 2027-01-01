"""Cenários da maquete, um por nome do catálogo do canal (fabrica/cenarios_25d.json). Palco: chão em z=0, atores perto de y=0,
câmera em -Y olhando +Y, parede do fundo em y=5.5. Cada função monta sob `r` e devolve luzes próprias e as cores do ar."""
import random
import mapas
from kit import *


def piso(r, cor, cor2=None, n=14, lado=14.0):
    """chão; com cor2 vira xadrez (uma malha só, duas tintas)"""
    if not cor2: return plano("piso", lado, lado, (0, 1.5, 0), mat(cor, .8), r)
    q = lado / n; vs, fs = [], []
    for j in range(n + 1): vs += [(-lado / 2 + i * q, -lado / 2 + 1.5 + j * q, 0) for i in range(n + 1)]
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; fs.append((a, a + 1, a + n + 2, a + n + 1))
    return malha("piso", vs, fs, [mat(cor, .5), mat(cor2, .5)], r, qual=[(k // n + k % n) % 2 for k in range(n * n)])


def parede(r, cor, y=5.5, larg=13, alt=7, rodape=None):
    caixa("parede", (larg, .2, alt), (0, y, alt / 2), mat(cor, .9), 0, r)
    for x in (-1, 1): caixa("lateral", (.2, 9, alt), (x * larg / 2, y - 4.5, alt / 2), mat(cor, .9), 0, r)
    if rodape: caixa("rodape", (larg, .06, .22), (0, y - .12, .11), mat(rodape, .7), 0, r)


def estante(r, x, y, larg=2.2, alt=2.6, niveis=4, madeira="#6b4526", cores=("#c8321f", "#e0b040", "#2e6a5a", "#d8d2c0"), semente=1, rot=0, fundo=.42):
    e = vazio("estante", (x, y, 0), r); e.rotation_euler = (0, 0, rot)
    rd = random.Random(semente); M = mat(madeira, .7, tex=None if madeira.lower() not in ("#b9773a",) else "madeira"); caixa("fundo", (larg, .04, alt), (0, fundo / 2, alt / 2), M, .005, e)
    for sx in (-1, 1): caixa("lado", (.07, fundo, alt), (sx * larg / 2, 0, alt / 2), M, .012, e)
    for k in range(niveis + 1): caixa("prateleira", (larg, fundo, .05), (0, 0, k * (alt - .05) / niveis + .025), M, .01, e)
    for k in range(niveis):
        z = k * (alt - .05) / niveis + .05; px = -larg / 2 + .16
        while px < larg / 2 - .16:
            cor = rd.choice(cores); h = rd.uniform(.22, min(.46, (alt - .2) / niveis - .1)); w = rd.uniform(.14, .24); tipo = rd.random()
            if tipo < .34:
                cil("lata", w / 2, h, (px, -.04, z + h / 2), mat(cor, .4), pai=e, seg=24); cil("tampa", w / 2 + .006, .03, (px, -.04, z + h), mat("#dfe6f2", .25, 1), pai=e, seg=24); cil("rotulo", w / 2 + .003, h * .4, (px, -.04, z + h * .45), mat("#fff6e4", .8, tex="papel"), pai=e, seg=24)
            elif tipo < .62:  # livros em pé
                n = rd.randint(2, 4); w = .06 * n + .02
                for q in range(n): caixa("livro", (.052, .24, h * rd.uniform(.86, 1)), (px - w / 2 + .04 + q * .06, -.03, z + h * .46), mat(rd.choice(cores), .7, tex="papel"), .006, e)
            elif tipo < .82: caixa("pacote", (w, .2, h), (px, -.04, z + h / 2), mat(cor, .7, tex="papel"), .012, e); caixa("etiqueta", (w * .7, .204, h * .3), (px, -.041, z + h * .5), mat("#fff6e4", .8, tex="papel"), .004, e)
            else: esfera("esfera", w * .55, (px, -.04, z + w * .55), mat(cor, .4), pai=e, seg=20)
            px += w + rd.uniform(.05, .1)
    return e


def letreiro(r, s, pos, tam=.6, cor="#f2c14e", emite=0, placa=None, rot=(math.pi / 2, 0, 0)):
    t = texto("letreiro", s, tam, pos, mat(cor, .4, emite=emite), rot, .03, r)
    if placa: caixa("placa", (len(s) * tam * .72 + .4, .06, tam * 1.5), (pos[0], pos[1] + .06, pos[2]), mat(placa, .8), .02, r)
    return t


def engrenagem(r, pos, raio, cor="#d9a441", dentes=10, rot=(math.pi / 2, 0, 0)):
    e = vazio("engr", pos, r); e.rotation_euler = rot; M = mat(cor, .35, 1)
    cil("disco", raio, .08, (0, 0, 0), M, pai=e, seg=24); cil("miolo", raio * .3, .12, (0, 0, 0), mat("#5a3a22", .5, 1), pai=e, seg=12)
    for k in range(dentes):
        a = W2 * k / dentes; caixa("dente", (raio * .3, raio * .22, .08), ((raio * 1.05) * math.cos(a), (raio * 1.05) * math.sin(a), 0), M, .005, e, (0, 0, a))
    return e


W2 = math.pi * 2


def aro(r, pos, raio, esp, cor, emite=0, metal=1):
    return tubo("aro", [(pos[0] + raio * math.cos(a), pos[1], pos[2] + raio * math.sin(a)) for a in [k * W2 / 12 for k in range(12)]], esp, mat(cor, .3, metal, emite), r, True)


# ------------------------------------------------------------ Price Time Machine
def ptm_maquina(r):
    piso(r, "#20352e", "#182a25"); parede(r, "#1c3a33", rodape="#d9a441")
    for k, (ra, e) in enumerate(((1.75, .11), (1.45, .06), (1.2, .04))): aro(r, (0, 4.6 - k * .25, 2.1), ra, e, "#e2b04a")
    cil("brilho", 1.2, .05, (0, 4.75, 2.1), mat("#5fe0a8", .5, emite=1.1), (math.pi / 2, 0, 0), r, 28)
    cil("relogio", .42, .12, (0, 4.3, 4.15), mat("#f4ead2", .5), (math.pi / 2, 0, 0), r); aro(r, (0, 4.3, 4.15), .44, .05, "#d9a441")
    caixa("pont1", (.04, .04, .3), (0, 4.22, 4.28), mat("#1d1512"), 0, r); caixa("pont2", (.22, .04, .04), (.1, 4.22, 4.15), mat("#1d1512"), 0, r)
    caixa("degrau", (3.2, 1.2, .16), (0, 4.5, .08), mat("#3b2a1e", .7), .03, r)
    for x, z, ra in ((-2.9, 1.0, .75), (-3.3, 2.3, .5), (2.9, .8, .65), (3.25, 2.0, .85), (-2.5, 3.4, .4), (2.6, 3.5, .5)): engrenagem(r, (x, 5.3, z), ra)
    for x in (-2.2, 2.2): cil("coluna", .14, 4.2, (x, 4.8, 2.1), mat("#b88a3a", .35, 1), pai=r, seg=14)
    return dict(ceu="#0e1f1b", luzes=[("ponto", (0, 3.6, 2.2), "#7dffc0", 26), ("ponto", (0, -1.5, 3.2), "#ffe2b0", 18)])


def ptm_armazem(r):
    piso(r, "#7a5633"); parede(r, "#b08a5a", rodape="#5a3a22")
    for k in range(-6, 7): caixa("tabua", (.02, 14, .012), (k * 1.0, 1.5, .004), mat("#5d3f24", .9), 0, r)
    estante(r, -2.2, 5.15, 2.6, 3.4, 5, semente=3); estante(r, 2.2, 5.15, 2.6, 3.4, 5, semente=8)
    letreiro(r, "GENERAL STORE", (0, 5.3, 4.35), .5, "#f4e3b0", placa="#6b2d1c")
    b = vazio("barril", (2.3, 2.6, 0), r); torno("corpo", [(0, 0), (.3, 0), (.38, .25), (.4, .5), (.38, .75), (.3, 1.0), (0, 1.0)], mat("#8a5a2e", .8), pai=b, seg=18)
    for z in (.2, .8): cil("cinta", .385, .05, (0, 0, z), mat("#3a3a3a", .4, 1), pai=b, seg=18)
    caixa("balcao", (2.6, .7, .95), (-2.3, 3.0, .475), mat("#6b4526", .7), .03, r); caixa("tampo", (2.8, .85, .07), (-2.3, 3.0, .98), mat("#3f2a18", .5), .02, r)
    cil("lampiao", .12, .3, (-1.6, 3.0, 1.2), mat("#ffd27a", .4, emite=1.8), pai=r, seg=10)
    for i in range(3): esfera("saco", .32, (-3.3 + i * .15, 1.2 + i * .5, .26), mat("#cdb892", .95), (1, 1, .85), r, 12)
    return dict(ceu="#3a2414", luzes=[("ponto", (-1.6, 2.7, 1.5), "#ffbf66", 22), ("ponto", (1.5, -1.0, 2.8), "#ffd9a0", 20)])


def ptm_lanchonete(r):
    piso(r, "#e9e2d0", "#22262b", 18, 13.5); parede(r, "#2f7f86", rodape="#c8d0d4")
    caixa("faixa", (13, .05, .5), (0, 5.38, 1.3), mat("#e8413c", .5), 0, r)
    caixa("janela", (4.4, .06, 1.5), (0, 5.38, 2.35), mat("#7fc4dc", .2, emite=.35), .03, r)
    for x in (-2.2, -.73, .73, 2.2): caixa("caixilho", (.09, .1, 1.6), (x, 5.34, 2.35), mat("#dfe5e8", .3, .8), 0, r)
    letreiro(r, "DINER", (0, 5.3, 3.55), .62, "#ff4f6b", 1.6)
    tubo("neon", [(x, 5.33, z) for x, z in ((-1.45, 3.15), (1.45, 3.15), (1.45, 3.95), (-1.45, 3.95))], .03, mat("#5ff0ff", .3, emite=1.6), r, True)
    caixa("balcao", (5.6, .8, 1.0), (.6, 3.6, .5), mat("#d7dde0", .25, .9), .04, r); caixa("frente", (5.6, .04, .55), (.6, 3.18, .5), mat("#e8413c", .4), 0, r); caixa("tampo", (5.9, 1.0, .07), (.6, 3.6, 1.03), mat("#f4f6f7", .2, .6), .02, r)
    for x in (-1.6, -.4, .8, 2.0, 3.2):
        cil("haste", .045, .62, (x, 2.75, .31), mat("#cfd5d8", .2, 1), pai=r, seg=10); cil("assento", .24, .12, (x, 2.75, .68), mat("#e8413c", .45), pai=r, seg=16); cil("base", .2, .04, (x, 2.75, .02), mat("#cfd5d8", .2, 1), pai=r, seg=14)
    for x, c in ((-1.0, "#e8413c"), (-.7, "#f2c14e")): cil("frasco", .06, .26, (x, 3.5, 1.2), mat(c, .3), pai=r, seg=10)
    return dict(ceu="#1c4a50", luzes=[("ponto", (0, 4.4, 3.6), "#ff6a86", 22), ("ponto", (-.5, -1.2, 3.0), "#fff1d8", 24)])


def ptm_mercado(r):
    """corredor de mercado: piso xadrez, gôndolas de madeira clara e verde com compras, geladeira ao fundo, luminárias e bandeirolas"""
    Cr, Ve, Am, Vm = mat("#fff0d2", .8, tex="reboco", verniz=0), mat("#1f8a5a", .5, tex="lambri", verniz=.3), mat("#ffc23d", .4, .2, verniz=.6), mat("#e8413c", .5, verniz=.5)
    piso(r, "#fff3dc", "#4fb890", 20)
    caixa("parede", (13, .2, 8), (0, 6.6, 4), Cr, 0, r); caixa("faixa", (13, .08, .5), (0, 6.46, 3.75), Ve, .02, r); caixa("friso", (13, .12, .08), (0, 6.42, 3.46), Am, .02, r)
    for x in (-1, 1): caixa("lateral", (.2, 11, 8), (x * 4.6, 1.6, 4), Cr, 0, r)
    cs = ("#e8413c", "#ffc23d", "#3aa0e0", "#49b56a", "#ff8a3c", "#8a5ad0", "#fff6e4")
    for k in range(3):
        for sx in (-1, 1): estante(r, sx * 2.55, 1.9 + k * 1.75, 1.7, 2.7, 5, "#b9773a", cs, 60 + k * 2 + sx, sx * -math.pi / 2, .55); caixa("testeira", (.62, 1.72, .22), (sx * 2.55, 1.9 + k * 1.75, 2.80), (Ve, Vm, Am)[k], .03, r)
    # geladeira de bebidas no fundo
    g = vazio("geladeira", (0, 6.1, 0), r); caixa("corpo", (3.0, .6, 2.9), (0, 0, 1.45), mat("#1f8a5a", .45, verniz=.6), .05, g); caixa("dentro", (2.7, .04, 2.2), (0, -.31, 1.5), mat("#dff6ff", .5, emite=.35), .01, g)
    rd = random.Random(5)
    for j in range(3):
        caixa("prat", (2.7, .16, .04), (0, -.36, .55 + j * .72), mat("#ffffff", .4), .008, g)
        for i in range(11): h = rd.uniform(.34, .5); cil("gf", .075, h, (-1.2 + i * .24, -.38, .57 + j * .72 + h / 2), mat(cs[(i // 2 + j) % 6], .35, verniz=.6), pai=g, seg=18); cil("tg", .045, .08, (-1.2 + i * .24, -.38, .6 + j * .72 + h), mat("#ffffff", .4), pai=g, seg=14)
    for x in (-.45, .45): caixa("divisa", (.05, .08, 2.25), (x, -.42, 1.5), mat("#d4dbe8", .25, 1), .01, g)
    texto("leite_t", "FRESH", .34, (0, -.34, 2.74), mat("#ffd668", .4, emite=.5), prof=.02, pai=g)
    for k in range(3): cil("fio", .012, 1.4, (0, 1.2 + k * 1.9, 5.0), mat("#231a3a", .5), pai=r, seg=8); torno("cupula", [(.06, .22), (.1, .2), (.40, 0), (.39, -.01), (.08, .17)], Vm if k % 2 == 0 else Ve, (0, 1.2 + k * 1.9, 4.15), pai=r, seg=32); esfera("lampada", .13, (0, 1.2 + k * 1.9, 4.17), mat("#fff6dc", .3, emite=2.4), pai=r, seg=16)
    for x, y, s, c in ((-1.55, 4.9, .34, "#ff4a4a"), (1.55, 4.9, .34, "#ff9a2e")):  # caixotes de fruta
        caixa("caixote", (.95, .7, .42), (x, y, .32), mat("#b9773a", .6, tex="madeira", verniz=.2), .02, r)
        for i in range(12): esfera("fruta", .125, (x - .33 + (i % 4) * .22, y - .2 + (i // 4) * .2, .56 + .03 * (i % 2)), mat(c, .4, verniz=.7), pai=r, seg=16)
    return dict(ceu="#ffe2ad", luzes=[("ponto", (0, 1.0, 3.8), "#fff0d0", 6), ("ponto", (0, 4.6, 3.6), "#fff0d0", 8)])


def ptm_cofre(r):
    """sala de casa onde mora o cofre: papel de parede pêssego, lambri creme, quadros, abajur, tapete e uma janela aberta de verdade (vão na parede), por onde o ladrão pesca as compras"""
    Pa, Cr, Ou, Ma, Br = mat("#e8bfa0", .85, tex="papel", verniz=0), mat("#f6e2c0", .6, tex="lambri", verniz=.2), mat("#ffc23d", .35, .3, verniz=.6), mat("#8a4f2a", .55, tex="madeira", verniz=.3), mat("#fff3df", .5)
    Y, X0, X1, Z0, Z1 = 2.9, .05, 1.85, 1.30, 3.45; W_ = 6.5
    plano("piso", 14, 9, (0, -1.5, 0), mat("#c98a4e", .45, tex="tabuas", verniz=.35), r)
    def peca(nome, x0, x1, z0, z1, y, e, m, b=0): caixa(nome, (x1 - x0, e, z1 - z0), ((x0 + x1) / 2, y, (z0 + z1) / 2), m, b, r)
    for q in ((-W_, X0, 0, 8), (X1, W_, 0, 8), (X0, X1, 0, Z0), (X0, X1, Z1, 8)): peca("parede", *q, Y + .1, .2, Pa)
    peca("lambri", -W_, W_, 0, 1.12, Y - .02, .06, Cr); peca("friso", -W_, W_, 1.12, 1.21, Y - .05, .14, Ou, .02); peca("rodape", -W_, W_, 0, .16, Y - .07, .1, Ma, .02)
    for k in range(17):
        x = -4.4 + k * .55
        if x + .08 < X0 - .1 or x - .08 > X1 + .1: caixa("listra", (.16, .02, 6.6), (x, Y - .008, 4.5), mat("#f4d6ba", .85, tex="papel"), 0, r)
        else: caixa("listra", (.16, .02, 4.4), (x, Y - .008, Z1 + 2.3), mat("#f4d6ba", .85, tex="papel"), 0, r)
    for x in (-1, 1): caixa("lateral", (.2, 7, 8), (x * 4.4, -.4, 4), Pa, 0, r); caixa("lambri", (.06, 7, 1.12), (x * 4.27, -.4, .56), Cr, 0, r)
    # a noite lá fora
    plano("noite", 9, 7, (.9, 7.2, 3.6), mat("#ffffff", 1, emite=.9, ceu=dict(cores=("#6a8aff", "#3a49b0", "#1f2270"), estrelas=90, nuvem=.4, semente=9, cor_nuvem="#8aa0ff")), r, (math.pi / 2, 0, 0)); esfera("lua_j", .42, (2.05, 7.0, 4.6), mat("#fff2c0", .4, emite=1.3), (1, .1, 1), r, 32)
    for x, l, h in ((-1.6, 1.3, 2.0), (-.3, 1.0, 1.55), (.9, 1.2, 1.9), (2.4, 1.4, 1.6)):
        caixa("casa_f", (l, .5, h), (x, 6.6, h / 2), mat("#2a2f78", .9), .02, r)
        for k in range(4): caixa("luz_f", (.16, .02, .2), (x - l * .22 + (k % 2) * l * .44, 6.34, h - .3 - (k // 2) * .42), mat("#ffd668", .5, emite=1.2 if (k + int(l * 10)) % 3 else .1), 0, r)
    # batente, peitoril e as duas folhas abertas para dentro
    for x in (X0, X1): caixa("batente", (.11, .30, Z1 - Z0 + .1), (x, Y + .02, (Z0 + Z1) / 2), Br, .02, r)
    caixa("verga", (X1 - X0 + .22, .30, .12), ((X0 + X1) / 2, Y + .02, Z1), Br, .02, r); caixa("peitoril", (X1 - X0 + .40, .48, .10), ((X0 + X1) / 2, Y - .08, Z0), Br, .025, r)
    for sx, x in ((-1, X0), (1, X1)):
        f = vazio("folha_j", (x, Y - .12, (Z0 + Z1) / 2 + .02), r); f.rotation_euler = (0, 0, sx * -.62 if sx < 0 else -.62); L_ = .62
        for a, b, w, h in ((0, 0, .07, 2.02), (L_, 0, .07, 2.02), (L_ / 2, 1.0, L_, .07), (L_ / 2, -1.0, L_, .07), (L_ / 2, 0, L_, .045)): caixa("caixilho", (w, .06, h), (a if sx > 0 else -a, 0, b), Br, .012, f)
        f.rotation_euler = (0, 0, sx * -.35)
    for x, z, l, a, c in ((-1.05, 2.75, .8, 1.0, "#2f7fd0"), (-2.2, 2.4, .75, .8, "#ffb02e"), (3.3, 2.7, .95, 1.1, "#5a45c8")):
        q = vazio("quadro", (x, Y - .04, z), r); caixa("moldura", (l, .08, a), (0, 0, 0), Ou, .04, q); caixa("tela", (l - .18, .03, a - .18), (0, -.04, 0), mat("#fff3df", .8, tex="papel"), .01, q); cil("moeda_q", min(l, a) * .27, .02, (0, -.065, 0), mat(c, .5), (math.pi / 2, 0, 0), q, 36); texto("cif", "$", min(l, a) * .36, (0, -.08, 0), mat("#ffffff", .5), prof=.006, pai=q)
    a = vazio("abajur", (-1.95, 2.45, 0), r); cil("base", .22, .05, (0, 0, .025), Ou, pai=a, seg=32); cil("haste", .028, 1.5, (0, 0, .75), Ou, pai=a, seg=16); torno("cup", [(.2, .36), (.38, 0), (.37, -.01), (.19, .35)], mat("#ffe2a8", .7, tex="pano", emite=.55), (0, 0, 1.45), pai=a, seg=36)
    cil("tapete", 1.65, .03, (0, .55, .015), mat("#2f4fa8", .95, tex="pano"), pai=r, seg=64)
    for ra, ri, cor in ((1.56, .07, "#ffc23d"), (1.28, .03, "#fff0d2"), (.8, .05, "#ffc23d")): aro_chao(r, (0, .55, .032), ra, ri, mat(cor, .95, tex="pano"), True)
    return dict(ceu="#e08a8a", luzes=[("ponto", (.9, 2.2, 2.9), "#fff0d8", 7), ("ponto", (-1.9, 1.9, 2.2), "#ffd08a", 4)])


def ptm_biblioteca(r):
    """biblioteca antiga: estantes até o teto, arcos de madeira, velas e vitral; onde mora o livro de 1494"""
    Pa, Ma, Ou = mat("#2f3f9a", .85, tex="reboco", verniz=0), mat("#7a3f22", .55, tex="madeira", verniz=.35), mat("#ffc23d", .35, .3, verniz=.6)
    plano("piso", 14, 14, (0, 1.5, 0), mat("#8a4f3a", .45, tex="hexagono", cor2="#d9a05a", verniz=.4), r)
    caixa("parede", (13, .2, 8), (0, 5.6, 4), Pa, 0, r)
    for x in (-1, 1): caixa("lateral", (.2, 9, 8), (x * 4.5, 1.2, 4), Pa, 0, r)
    cs = ("#c8402f", "#ffb02e", "#1f8a7a", "#f6e2bb", "#8a5ad0", "#3f8cff"); rd = random.Random(14)
    for sx in (-1, 1):
        for cx in (1.72, 3.45):
            e = vazio("estante_b", (sx * cx, 5.1, 0), r); caixa("fundo", (1.62, .04, 7.0), (0, .24, 3.5), Ma, .005, e)
            for s in (-1, 1): caixa("lado", (.09, .52, 7.1), (s * .81, 0, 3.55), Ma, .02, e)
            for k in range(12):
                z = .08 + k * .60; caixa("prat", (1.62, .50, .06), (0, 0, z), Ma, .012, e); px = -.72
                while px < .70 and k < 11:
                    w = rd.uniform(.07, .13); h = rd.uniform(.36, .50); caixa("livro", (w, .30, h), (px + w / 2, -.06, z + .03 + h / 2), mat(rd.choice(cs), .65, tex="pano"), .012, e, (0, .12 if rd.random() < .08 else 0, 0)); caixa("fio_l", (w + .003, .302, .02), (px + w / 2, -.061, z + .03 + h * .78), Ou, 0, e); px += w + .012
            caixa("cornija", (1.82, .62, .16), (0, -.02, 7.14), Ou, .03, e)
    v = vazio("vitral", (0, 5.46, 2.9), r); plano("luz_v", 1.35, 3.0, (0, -.01, 0), mat("#ffffff", 1, emite=1.1, ceu=dict(cores=("#ffe9a0", "#ffb35a", "#ff7a6a", "#a04ab0"), nuvem=.3, semente=5)), v, (math.pi / 2, 0, 0))
    for x in (-.7, -.23, .23, .7): caixa("chumbo", (.06, .1, 3.05), (x, -.05, 0), Ma, .01, v)
    for z in (-1.5, -.75, 0, .75, 1.5): caixa("chumbo", (1.46, .1, .06), (0, -.05, z), Ma, .01, v)
    m = vazio("mesa_b", (2.75, 3.6, 0), r); caixa("tampo", (1.4, .8, .1), (0, 0, .95), Ma, .03, m)
    for x in (-.58, .58): caixa("pe", (.1, .6, .9), (x, 0, .45), Ma, .03, m)
    for x, h in ((-.4, .30), (-.2, .44), (.0, .22)): cil("vela", .05, h, (x, 0, 1.0 + h / 2), mat("#fff0d2", .6), pai=m, seg=20); esfera("chama", .045, (x, 0, 1.06 + h), mat("#ffc24a", .3, emite=2.6), (1, 1, 1.7), m, 16)
    for k in range(3): caixa("pilha", (.44, .32, .09), (.42, 0, 1.05 + k * .095), mat(cs[k], .65, tex="pano"), .015, m, (0, 0, .2 * (k - 1)))
    cil("tapete", 1.6, .03, (0, .5, .015), mat("#a02f4a", .95, tex="pano"), pai=r, seg=64); aro_chao(r, (0, .5, .032), 1.5, .07, mat("#ffc23d", .95, tex="pano"), True); aro_chao(r, (0, .5, .032), 1.05, .03, mat("#fff0d2", .95, tex="pano"), True)
    return dict(ceu="#7a6ac0", luzes=[("ponto", (2.5, 3.0, 1.9), "#ffc87a", 7), ("ponto", (-2.4, 3.0, 4.0), "#ffd9a0", 6)])


def ptm_rua73(r):
    """rua de comércio de 1973: fachadas laranja, mostarda e marrom com toldo listrado, bomba de gasolina e carro da época"""
    plano("rua", 60, 6.0, (0, -.2, 0), mat("#5a4f78", .85, tex="asfalto"), r); caixa("calcada", (60, 3.0, .12), (0, 4.2, .0), mat("#f0c9a0", .75, tex="azulejo", cor2="#c98a6a"), .02, r); plano("longe", 60, 40, (0, 25, -.01), mat("#d98a5a", .9), r)
    for k in range(9): caixa("faixa", (1.1, .16, .012), (-8 + k * 2.1, -.9, .006), mat("#ffe9b0", .7), 0, r)
    for k, (x, l, a, c, t, s) in enumerate(((-4.75, 2.7, 4.6, "#b8542f", "#ffc23d", "DISCO"), (-1.75, 3.0, 4.0, "#e8a02e", "#c8402f", "GROCERY"), (1.5, 3.1, 4.9, "#1f8a7a", "#ff8a3c", "MEAT"), (4.7, 2.9, 4.2, "#8a3f5e", "#ffc23d", "GAS"))):
        f = vazio("loja", (x, 6.3, 0), r); caixa("corpo", (l, 1.2, a), (0, 0, a / 2), mat(c, .85, tex="tijolo", cor2="#f0d0a0"), 0, f); caixa("cornija", (l + .1, 1.36, .2), (0, 0, a), mat("#fff0d2", .7), .03, f); caixa("vitrine", (l - .7, .06, 1.35), (0, -.61, 1.05), mat("#ffe6a0", .3, emite=.75), .02, f); caixa("base", (l - .5, .1, .3), (0, -.62, .22), mat("#6a3a22", .6, tex="madeira"), .02, f)
        n = 8
        for q in range(n): caixa("toldo", ((l - .3) / n, .9, .05), (-(l - .3) / 2 + (q + .5) * (l - .3) / n, -.95, 2.02), mat(t if q % 2 else "#fff6e4", .85, tex="pano"), .01, f, (.42, 0, 0))
        caixa("letreiro_c", (l - .5, .12, .56), (0, -.66, 2.75), mat("#3a1f2a", .5), .05, f); texto("letreiro_t", s, min(.42, (l - .8) / (.72 * len(s))), (0, -.74, 2.75), mat("#ffd668", .4, emite=.9), prof=.02, pai=f)
        for q in (-1, 1): caixa("jan", (.55, .06, .7), (q * l * .24, -.61, 3.55), mat("#ffdf9a", .3, emite=.5), .02, f)
    b = vazio("bomba", (2.7, 3.3, .06), r); caixa("corpo_b", (.55, .4, 1.25), (0, 0, .63), mat("#e8413c", .4, verniz=.8), .08, b); caixa("visor", (.42, .03, .36), (0, -.2, .92), mat("#fff6e4", .4, emite=.3), .02, b); esfera("globo_b", .23, (0, 0, 1.45), mat("#fff6e4", .3, emite=.7), pai=b, seg=26); tubo("mang", [(.28, 0, .9), (.46, -.05, .6), (.40, -.08, .25), (.31, -.05, .5)], .03, mat("#231a3a", .5), b)
    q = vazio("carro73", (-2.75, 2.6, 0), r); Ca = mat("#ff8a3c", .35, verniz=1); caixa("lata_c", (2.1, .85, .42), (0, 0, .46), Ca, .12, q); caixa("cabine", (1.05, .78, .40), (.12, 0, .82), mat("#fff0d2", .4, verniz=.8), .12, q); caixa("vidro", (.92, .80, .25), (.12, 0, .84), mat("#5fb8d8", .15, verniz=1), .05, q); caixa("friso_c", (2.12, .87, .05), (0, 0, .44), mat("#d4dbe8", .2, 1), .01, q)
    for x in (-.66, .66): cil("roda", .25, .9, (x, 0, .25), mat("#231a2a", .6), (math.pi / 2, 0, 0), q, 28); cil("cal", .14, .92, (x, 0, .25), mat("#d4dbe8", .2, 1), (math.pi / 2, 0, 0), q, 24)
    return dict(ceu="#ffb070", fora=True, luzes=[("ponto", (0, 4.0, 2.4), "#ffcf7a", 4)])


# ------------------------------------------------------------ peças comuns dos outros canais
def predio(r, x, y, larg, alt, cor, luz="#ffe08a", semente=1, fundo=1.2):
    rd = random.Random(semente); caixa("predio", (larg, fundo, alt), (x, y, alt / 2), mat(cor, .85), .04, r); caixa("coroa", (larg + .16, fundo + .16, .16), (x, y, alt), mat(cor, .6), .03, r); J, J2, A = mat(luz, .4, emite=.95), mat("#ffb060", .4, emite=.8), mat("#1c1646", .2, verniz=.8)
    n = max(2, int(larg / .55)); w = larg / n * .56
    for j in range(int((alt - .5) / .72)):
        for i in range(n): u = rd.random(); caixa("janela", (w, .05, .44), (x - larg / 2 + (i + .5) * larg / n, y - fundo / 2 - .01, .7 + j * .72), J if u < .34 else J2 if u < .46 else A, .015, r)


def estrelas(r, n=46, semente=4, y=9.0):
    rd = random.Random(semente); M = mat("#ffffff", .3, emite=2.5)
    for _ in range(n): esfera("estrela", rd.uniform(.02, .05), (rd.uniform(-6, 6), y, rd.uniform(.8, 8.5)), M, pai=r, seg=6)


def pico(r, x, y, raio, alt, cor, neve="#f4f8fb"):
    cil("pico", raio, alt, (x, y, alt / 2), mat(cor, .95), pai=r, seg=9, r2=0); cil("neve", raio * .42, alt * .4, (x, y, alt * .803), mat(neve, .7), pai=r, seg=9, r2=0)


def aro_chao(r, pos, raio, esp, m, chato=False):
    if chato:
        n = 72; a = [k * W2 / n for k in range(n)]; vs = [(q * math.cos(t) + pos[0], q * math.sin(t) + pos[1], pos[2]) for q in (raio - esp, raio + esp) for t in a]
        return malha("aro", vs, [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)], [m], r)
    return tubo("aro", [(pos[0] + raio * math.cos(a), pos[1] + raio * math.sin(a), pos[2]) for a in [k * W2 / 16 for k in range(16)]], esp, m, r, True)


def folha(r, pos, giro, comp, larg, cor, queda=1.0):
    """folha arqueada: malha de 5 seções com vinco no meio"""
    vs, fs = [], []
    for k in range(6):
        u = k / 5; w = larg * .32 * comp * math.sin(math.pi * (.06 + .94 * u)) ** .8; x, z = comp * u * (.55 + .25 * u) * queda, comp * (1.15 * u - .75 * u * u * queda)
        for q, dz in ((-1, .03), (0, 0), (1, .03)): vs.append((x, q * w, z + dz * comp))
    for k in range(5):
        for q in (0, 1): a = k * 3 + q; fs.append((a, a + 3, a + 4, a + 1))
    o = malha("folha", vs, fs, [mat(cor, .5)], r, liso=True); o.location = pos; o.rotation_euler = (0, 0, giro); return o


def placa(r, s, pos, cor, tam=.26, poste=1.5):
    cil("poste", .035, poste, (pos[0], pos[1], poste / 2), mat("#c8d0d4", .3, 1), pai=r, seg=8)
    caixa("placa", (len(s) * tam * .7 + .3, .05, tam * 1.9), (pos[0], pos[1], poste + tam * .7), mat(cor, .5), .03, r); texto("t", s, tam, (pos[0], pos[1] - .04, poste + tam * .7), mat("#ffffff", .5), pai=r)


# ------------------------------------------------------------ Scale Shock Facts
def ss_laboratorio(r):
    """laboratório de medidas: parede violeta e azulejo claro para o amarelo e o verde do apresentador saltarem"""
    V, Az, Am, Mad, Br = mat("#6b3fc4", .9), mat("#e9defc", .4, tex="azulejo", cor2="#7a58c9", verniz=.5), mat("#ffb400", .45), mat("#b9773a", .55, tex="madeira", verniz=.25), mat("#f6f2ff", .5)
    plano("piso", 14, 14, (0, 1.5, 0), mat("#c9823f", .42, tex="tabuas", verniz=.35), r)
    caixa("parede", (13, .2, 7), (0, 5.5, 3.5), V, 0, r); caixa("azulejos", (13, .06, 1.6), (0, 5.38, .8), Az, 0, r); caixa("friso", (13, .12, .1), (0, 5.36, 1.64), Am, .02, r); caixa("rodape", (13, .1, .16), (0, 5.33, .08), mat("#2a1760", .5), .02, r)
    for x in (-1, 1): caixa("lateral", (.2, 9, 7), (x * 5.2, 1.2, 3.5), V, 0, r); caixa("azulejos", (.06, 9, 1.6), (x * 5.07, 1.2, .8), Az, 0, r)
    cil("tapete", 1.75, .03, (0, .5, .015), mat("#f6e7cc", .95, tex="trico"), pai=r, seg=48); aro_chao(r, (0, .5, .03), 1.72, .05, mat("#ff5a4a", .9, tex="trico")); aro_chao(r, (0, .5, .02), 1.3, .03, mat("#ff5a4a", .9, tex="trico"))
    # régua gigante da parede
    caixa("regua", (.62, .1, 5.2), (.15, 5.3, 2.75), Am, .04, r)
    for k in range(26): caixa("marca", (.36 if k % 5 == 0 else .18, .02, .035), (-.02 if k % 5 == 0 else -.07, 5.24, .35 + k * .19), mat("#2a1760", .5), .005, r)
    for k, t in enumerate(("1", "10", "100", "1K", "10K", "100K")): caixa("ficha", (.62, .05, .34), (.92, 5.3, .52 + k * .86), mat("#2a1760", .4), .05, r); texto("n", t, .34, (.92, 5.26, .52 + k * .86), mat("#ffd668", .4), pai=r)
    for sx in (-1, 1): estante(r, sx * 2.55, 5.05, 1.7, 3.5, 5, "#b9773a", ("#12c4b4", "#ffb400", "#ff5a4a", "#f6f2ff", "#3f8cff"), 20 + sx)
    # bancada com vidraria
    b = vazio("bancada", (-2.35, 3.1, 0), r); caixa("corpo", (2.3, .7, .86), (0, 0, .43), mat("#2f6fe0", .5), .03, b); caixa("tampo", (2.5, .84, .08), (0, 0, .92), Br, .03, b)
    for x in (-.56, .56): caixa("porta", (1.0, .03, .66), (x, -.355, .42), mat("#4a86f0", .5), .03, b); cil("puxador", .025, .2, (x * .35, -.4, .55), mat("#dfe6f2", .25, 1), pai=b, seg=12)
    for k, (h, c) in enumerate(((.5, "#12e0c8"), (.34, "#ffb400"), (.26, "#ff4a5a"))):
        x = -.8 + k * .5; torno("frasco", [(0, 0), (.12 * (1 + h), 0), (.135 * (1 + h), .03), (.13 * (1 + h), h * .5), (.05, h), (.05, h + .12), (.062, h + .13)], mat("#dff6ff", .05, alfa=.35, verniz=1), (x, -.05, .96), pai=b, seg=28)
        torno("liquido", [(0, .01), (.11 * (1 + h), .012), (.12 * (1 + h), .03), (.115 * (1 + h), h * .42), (0, h * .42)], mat(c, .25, verniz=.6), (x, -.05, .965), pai=b, seg=24)
    g = vazio("globo", (.85, 0, .96), b); esfera("bola", .2, (0, 0, .3), mat("#2f8fe0", .3), pai=g, seg=28); tubo("arco", [(.23 * math.sin(a), 0, .3 - .23 * math.cos(a)) for a in (.1, .8, 1.6, 2.4, 3.0)], .014, mat("#ffb400", .3, 1), g); cil("pe", .12, .03, (0, 0, .015), mat("#ffb400", .3, 1), pai=g, seg=24); cil("haste", .02, .09, (0, 0, .06), mat("#ffb400", .3, 1), pai=g, seg=10)
    for a, e, q in ((.5, .3, .1), (-.6, -.1, .09), (.1, -.5, .07)): esfera("terra", q, (.17 * math.sin(a), -.15, .3 + .16 * math.sin(e)), mat("#46b85a", .6), (1, .45, 1), g, 12)
    # planta e luminárias
    v = vazio("planta", (2.5, 3.4, 0), r); torno("vaso", [(0, 0), (.24, 0), (.32, .42), (.35, .44), (.35, .5), (.3, .5)], mat("#ff5a4a", .55), pai=v, seg=28); cil("terra", .3, .02, (0, 0, .47), mat("#3a2416", .95), pai=v, seg=20)
    for k in range(9): a = k * 2.4; q = .5 + .06 * k; folha(v, (0, 0, .48), a, q, .55 + .05 * (k % 3), "#23a55a" if k % 2 else "#33c06a")
    for x in (-1.7, 1.7): cil("fio", .012, 1.6, (x, 2.8, 4.9), mat("#2a1760", .5), pai=r, seg=8); torno("cupula", [(.06, .22), (.1, .2), (.34, 0), (.33, -.01), (.08, .17)], mat("#ffb400", .35), (x, 2.8, 3.95), pai=r, seg=32); esfera("lampada", .11, (x, 2.8, 3.97), mat("#fff0c0", .3, emite=2.6), pai=r, seg=16)
    q = vazio("quadro", (-1.15, 5.33, 2.75), r); caixa("moldura", (1.25, .08, 1.6), (0, 0, 0), Mad, .03, q); caixa("tela", (1.08, .02, 1.43), (0, -.045, 0), mat("#123a3a", .9, tex="papel"), .01, q)
    for k, (h, c) in enumerate(((.18, "#ffb400"), (.42, "#ff5a4a"), (.95, "#12e0c8"))): caixa("barra", (.22, .02, h), (-.32 + k * .32, -.065, -.55 + h / 2), mat(c, .6), .02, q)
    return dict(ceu="#6a4fb8", luzes=[("ponto", (-1.7, 2.6, 3.7), "#ffdf9a", 5), ("ponto", (1.7, 2.6, 3.7), "#ffdf9a", 5)])


def ss_sala(r):
    """sala trancada: azulejo antigo, parede de tábuas coral, piso sextavado, riscos de quem contou os dias; a porta de cofre entra como objeto"""
    Co, Az, Am, Rx = mat("#f27a5e", .75, tex="lambri", verniz=0), mat("#ffe9d0", .4, tex="azulejo_gasto", cor2="#ff9a6a", verniz=.5), mat("#ffb400", .45), mat("#3a1f6a", .5)
    plano("piso", 14, 14, (0, 1.5, 0), mat("#5a45c8", .45, tex="hexagono", cor2="#3a2a96", verniz=.35), r)
    caixa("parede", (13, .2, 8), (0, 5.4, 4), Co, 0, r); caixa("azulejos", (13, .06, 1.5), (0, 5.28, .75), Az, 0, r); caixa("friso", (13, .12, .1), (0, 5.26, 1.54), Am, .02, r); caixa("rodape", (13, .1, .16), (0, 5.23, .08), Rx, .02, r)
    for x in (-1, 1): caixa("lateral", (.2, 9, 8), (x * 4.4, 1.1, 4), Co, 0, r); caixa("azulejos", (.06, 9, 1.5), (x * 4.27, 1.1, .75), Az, 0, r); caixa("friso", (.12, 9, .1), (x * 4.25, 1.1, 1.54), Am, .02, r)
    rd = random.Random(8); G = mat("#fff0dc", .8, tex="papel")  # contagem de dias riscada na parede
    for k in range(44):  # a parede toda contada: ninguém sai daqui cedo
        x, z = -3.9 + (k % 11) * .74 + rd.uniform(-.05, .05), 1.95 + (k // 11) * .74 + rd.uniform(-.05, .05)
        for i in range(4): caixa("risco", (.035, .02, .36), (x + i * .1, 5.29, z + rd.uniform(-.02, .02)), G, .008, r, (0, rd.uniform(-.06, .06), 0))
        caixa("corte", (.035, .02, .52), (x + .15, 5.285, z), G, .008, r, (0, 1.05, 0))
    cil("tapete", 1.55, .03, (0, .4, .015), mat("#ffe08a", .95, tex="pano"), pai=r, seg=64)  # tapete em anéis: trama grossa e cores que separam o boneco do piso
    for ra, ri, z, cor in ((1.55, .07, .032, "#12a89a"), (1.2, .1, .031, "#ffb347"), (.72, .1, .031, "#ffb347")): aro_chao(r, (0, .4, z), ra - ri, ri, mat(cor, .95, tex="pano"), True)
    return dict(ceu="#7a4fb8", luzes=[("ponto", (-2.4, 3.0, 4.3), "#ffdf9a", 6), ("ponto", (2.4, 3.0, 4.3), "#ffdf9a", 6)])


def ss_espaco(r):
    plano("solo", 60, 60, (0, 20, 0), mat("#b9b4c9", .95, tex="regolito"), r); rd = random.Random(6)
    for x, y, ra in ((-1.6, 1.9, .7), (1.9, 3.2, 1.0), (-.6, 5.2, 1.3), (2.6, .6, .5), (-2.8, 4.0, .9), (1.2, 8, 1.6)):
        torno("cratera", [(0, .004), (ra * .7, .006), (ra * .86, .03), (ra, .11 * ra + .03), (ra * 1.12, .08 * ra), (ra * 1.4, .002)], mat("#aaa4bd", .95, tex="regolito"), (x, y, 0), pai=r, seg=40); cil("fundo", ra * .8, .006, (x, y, .008), mat("#6f6a86", .95, tex="regolito"), pai=r, seg=32)
    t = vazio("terra", (3.5, 26, 6.4), r); gira_sempre(t, 2, .05); esfera("mar", 3.1, (0, 0, 0), mat("#1f7be8", .35, emite=.35, verniz=.6), pai=t, seg=48)
    ponto = lambda a, b, q, h: tuple((3.1 - q + h) * v for v in (math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))  # calota: só a casca da bola aparece na superfície
    for a, b, q in ((-.55, .55, 2.2), (-.25, .3, 1.9), (-.75, .15, 1.7), (-.3, -.35, 2.0), (-.15, -.62, 1.6), (.55, .5, 2.2), (.85, .2, 2.0), (.6, -.05, 1.7), (.75, -.55, 1.8), (-1.3, 0, 2.0)): esfera("continente", q, ponto(a, b, q, .05), mat("#46c46a", .7, emite=.3), pai=t, seg=40)
    for a, b, q in ((-.1, .1, 1.5), (.2, .16, 1.3), (-.6, -.12, 1.4), (.4, -.4, 1.5), (0, .75, 1.6), (.9, .55, 1.4)): esfera("nuvem", q, ponto(a, b, q, .09), mat("#ffffff", .8, emite=.35), pai=t, seg=36)
    for _ in range(26): x, y = rd.uniform(-5, 5), rd.uniform(1.6, 14); q = rd.uniform(.05, .26); esfera("pedra", q, (x + (.9 if x > 0 else -.9), y, q * .3), mat(rd.choice(("#9a94ad", "#87819b")), .95, tex="regolito"), (1.2, 1, .75), r, 12)
    for x, y, h, l in ((-7, 17, 1.6, 5), (6, 19, 2.2, 6), (-1, 24, 1.4, 7)): esfera("morro", l, (x, y, -l + h), mat("#8f89a8", .95, tex="regolito"), pai=r, seg=32)
    return dict(ceu="#0b0a24", fora=True, espaco=True, luzes=[])


def ss_doca(r):
    """doca no espaço: convés de metal com mureta amarela, a Terra ao fundo. Para a cena em que a Lua é objeto: aqui não há chão lunar, só existe uma Lua"""
    plano("conves", 16, 13, (0, 0, 0), mat("#7d86a8", .6, tex="metal", cor2="#525a80"), r)
    for k in range(9): caixa("junta", (16, .022, .008), (0, -5 + 1.25 * k, .002), mat("#222a5c", .7), 0, r)
    for k in range(13): caixa("junta", (.022, 13, .008), (-7.5 + 1.25 * k, 0, .002), mat("#222a5c", .7), 0, r)
    caixa("mureta", (16, .22, .42), (0, 5.6, .21), mat("#5b6cc0", .5, tex="metal", cor2="#36428a"), .02, r); caixa("corrimao", (16, .30, .10), (0, 5.6, .47), mat("#ffb400", .4, verniz=.5), .03, r)
    for k in range(-7, 8): caixa("faixa", (.24, .012, .30), (k * 1.05, 5.48, .21), mat("#ffb400" if k % 2 else "#0a1f44", .5), .004, r)
    for x in (-3.1, 3.1):
        cil("poste", .05, 1.5, (x, 5.3, .75), mat("#c3cbe0", .3, 1), pai=r, seg=16); esfera("lampada", .13, (x, 5.3, 1.58), mat("#ffe9a0", .4, emite=2.2), pai=r, seg=20)
    t = vazio("terra", (3.9, 26, 7.4), r); gira_sempre(t, 2, .05); esfera("mar", 2.6, (0, 0, 0), mat("#1f7be8", .35, emite=.35, verniz=.6), pai=t, seg=48)
    ponto = lambda a, b, q, h: tuple((2.6 - q + h) * v for v in (math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b)))
    for a, b, q in ((-.55, .55, 1.85), (-.25, .3, 1.6), (-.75, .15, 1.4), (-.3, -.35, 1.7), (.55, .5, 1.85), (.85, .2, 1.7), (.6, -.05, 1.4), (-1.3, 0, 1.7)): esfera("continente", q, ponto(a, b, q, .05), mat("#46c46a", .7, emite=.3), pai=t, seg=40)
    return dict(ceu="#0b0a24", fora=True, espaco=True, luzes=[])


def ss_salar(r):
    """salar molhado: crosta em polígonos que espelha o céu"""
    plano("sal", 90, 90, (0, 30, 0), mat("#c9d4ff", .36, tex="sal", cor2="#ffffff", verniz=0, reflexo=.6), r); rd = random.Random(9)
    esfera("sol", 3.4, (-2.4, 56, 5.2), mat("#ffd98a", .4, emite=1.9), pai=r, seg=40)
    for x, y, l, h, c in ((-19, 50, 10, 4.6, "#8a4aa8"), (-7, 53, 9, 3.0, "#a050a0"), (6, 52, 10, 3.8, "#8a4aa8"), (20, 50, 11, 5.4, "#7a3f9a"), (-13, 44, 7, 1.9, "#5e2f86"), (14, 45, 8, 2.2, "#5e2f86")): esfera("serra", l, (x, y, -l + h), mat(c, .95), (1.25, .6, 1), r, 40)
    for x, y, q in ((-2.3, 5.4, .8), (2.5, 7, 1.0), (-3.6, 9.5, 1.2), (3.9, 12, 1.3), (-1.2, 14, .9), (1.3, 18, 1.2)): torno("monte", [(0, q * .62), (q * .1, q * .58), (q * .62, q * .1), (q * .8, 0)], mat("#ffffff", .7, tex="neve"), (x, y, 0), pai=r, seg=28)
    for _ in range(22): x, y = rd.uniform(-3.4, 3.4), rd.uniform(1.4, 9); q = rd.uniform(.03, .1); caixa("cristal", (q, q, q * 1.2), (x + (.5 if x > 0 else -.5), y, q * .4), mat("#eef2ff", .2, verniz=.8), q * .15, r, (rd.uniform(0, .6), rd.uniform(0, .6), rd.uniform(0, 3)))
    return dict(ceu="#ff9a5a", fora=True, luzes=[])


def ss_deserto(r):
    """deserto do Egito de dia: areia clara, dunas e palmeiras; as pirâmides entram como objeto"""
    plano("areia", 90, 90, (0, 30, 0), mat("#f4d08a", .9, tex="neve"), r); rd = random.Random(5)
    for x, y, l, h, c in ((-16, 40, 12, 3.4, "#e8b468"), (-3, 46, 14, 2.6, "#efc078"), (11, 40, 12, 3.2, "#e3ab5e"), (24, 48, 14, 4.2, "#d99c54"), (-8, 24, 8, 1.1, "#f0c47c"), (8, 22, 8, 1.0, "#ecbd72")): esfera("duna", l, (x, y, -l + h), mat(c, .9, tex="neve"), (1.5, .8, 1), r, 40)
    for x, y, h in ((-3.2, 7.5, 2.5), (-2.5, 9.5, 2.1), (3.9, 9, 2.7)):
        p = vazio("palmeira", (x, y, 0), r); tubo("tronco", [(0, 0, 0), (.08, 0, h * .4), (.05, 0, h * .75), (.16, 0, h)], .085, mat("#a8703a", .9, tex="madeira"), p, lados=12)
        for k in range(9): folha(p, (.16, 0, h), k * 2.4, 1.0 + .06 * k, .5, "#2fa84a" if k % 2 else "#49c25a", 1.3)
    for _ in range(16): x, y = rd.uniform(-4, 4), rd.uniform(1.6, 9); q = rd.uniform(.03, .11); esfera("pedra", q, (x + (.8 if x > 0 else -.8), y, q * .3), mat("#c98f4e", .9), (1.3, 1, .7), r, 12)
    return dict(ceu="#8fd0f5", fora=True, luzes=[])


def ss_gelo(r):
    plano("neve", 90, 90, (0, 30, 0), mat("#eaf4ff", .6, tex="neve", verniz=.15), r); rd = random.Random(11)
    for _ in range(16): x, y = rd.uniform(-5, 5), rd.uniform(3.2, 12); q = rd.uniform(.3, .95); caixa("bloco", (q, q, q * .8), (x if abs(x) > 1.2 else x + 2.4, y, q * .36), mat(rd.choice(("#7fd4f5", "#a8e4fa", "#5cc0ee")), .15, alfa=.88, verniz=1), .06 * q, r, (rd.uniform(-.1, .1), rd.uniform(-.1, .1), rd.uniform(0, 1.5)))
    for x, y, ra, al in ((-9, 32, 7, 10), (-1, 38, 8, 13), (8, 34, 7, 9.5), (17, 38, 8, 12), (-18, 38, 8, 12)): pico(r, x, y, ra, al, "#5f8fd0")
    for k in range(-6, 7): esfera("monte", 1.4, (k * 2.1 + .5, 15 + (k % 3) * 1.4, -.8), mat("#ffffff", .7, tex="neve"), (1.6, 1, .8), r, 24)
    return dict(ceu="#8fd0f5", fora=True, luzes=[])


def ss_estadio(r):
    """estádio à noite: gramado listrado, arquibancada cheia de gente de brinquedo, painéis acesos e refletores"""
    G = [mat("#2fa84a", .95, tex="grama"), mat("#1f8f3c", .95, tex="grama")]; Br = mat("#ffffff", .8, tex="papel")
    for k in range(9): plano("faixa", 16, 1.0, (0, -3.0 + k, 0), G[k % 2], r)
    for k in range(9): plano("faixa_perto", 16, 1.0, (0, -12.0 + k, 0), G[k % 2], r)
    for y in (0.9, 4.6): plano("linha", 14, .09, (0, y, .006), Br, r)
    aro_chao(r, (0, 1.9, .004), 1.6, .045, Br, chato=True)
    rd = random.Random(7); cs = [mat(c, .7) for c in ("#ff3d3d", "#ffc21f", "#2f8cff", "#ffffff", "#ff7a1f", "#19c4a8", "#d04aff")]; ps = [mat(c, .6, tex="pele") for c in ("#f0b98e", "#c98b5e", "#8a5636", "#e8a878")]
    caixa("mureta", (15, .18, .62), (0, 5.55, .31), mat("#152a7a", .5), .02, r)
    for k in range(6): caixa("painel", (2.3, .06, .42), (-6 + k * 2.4, 5.43, .34), mat(("#ffb400", "#12d8c4", "#ff3d6a")[k % 3], .4, emite=.75), .02, r); texto("anuncio", ("ZOOM", "SCALE", "WOW!")[k % 3], .5, (-6 + k * 2.4, 5.39, .34), mat("#1a0f4a", .5), pai=r)
    for j in range(8):
        caixa("degrau", (15, .9, .5), (0, 6.2 + j * .85, .45 + j * .55), mat("#2b3fa0" if j % 2 else "#24358c", .9), .02, r)
        for i in range(26):
            if rd.random() < .07: continue
            x, y, z = -6.6 + i * .53 + rd.uniform(-.08, .08), 5.95 + j * .85, .7 + j * .55 + rd.uniform(0, .1); m = rd.choice(cs)
            torno("corpo", [(0, .34), (.07, .33), (.125, .24), (.15, .06), (.14, 0)], m, (x, y, z), pai=r, seg=10); esfera("cabeca", .095, (x, y, z + .42), rd.choice(ps), pai=r, seg=12)
            if rd.random() < .4:
                for sx in (-1, 1): cil("braco", .032, .28, (x + sx * .15, y, z + .42), m, (0, sx * .4, 0), r, 8)
            if rd.random() < .3: torno("bone", [(0, .09), (.07, .07), (.1, 0)], rd.choice(cs), (x, y, z + .45), pai=r, seg=10)
    caixa("cobertura", (16, 3.4, .3), (0, 12.6, 7.6), mat("#f6f2ff", .5), .06, r, (-.12, 0, 0))
    for x in (-3.0, 3.0):
        cil("torre", .1, 6.4, (x, 5.75, 3.2), mat("#c3cbe0", .3, 1), pai=r, seg=14); caixa("quadro", (1.7, .16, 1.0), (x, 5.7, 6.6), mat("#1a2350", .5), .04, r)
        for a in range(4):
            for b in range(2): cil("refletor", .17, .1, (x - .6 + a * .4, 5.6, 6.38 + b * .44), mat("#fff8e0", .3, emite=3.2), (math.pi / 2, 0, 0), r, 18)
    T = mat("#ffffff", .3)
    for x in (-1.5, 1.5): cil("trave", .055, 1.55, (x, 4.7, .775), T, pai=r, seg=16)
    cil("travessao", .055, 3.1, (0, 4.7, 1.55), T, (0, math.pi / 2, 0), r, 16)
    R = mat("#dfe8ff", .7, alfa=.55)
    for k in range(13): caixa("rede", (.012, .012, 1.5), (-1.44 + k * .24, 5.2, .75), R, 0, r)
    for k in range(6): caixa("rede", (2.9, .012, .012), (0, 5.2, .2 + k * .25), R, 0, r)
    return dict(ceu="#141c58", fora=True, estadio=True, luzes=[])


def ss_cidade(r):
    """telhado ao pôr do sol: tijolo, varal de lâmpadas e prédios coloridos"""
    plano("piso", 14, 12, (0, 0, 0), mat("#7a5fc9", .7, tex="azulejo", cor2="#3a2a78", verniz=0), r)
    caixa("mureta", (11, .3, .72), (0, 5.2, .36), mat("#b8402f", .9, tex="tijolo", cor2="#f0c9a0"), 0, r); caixa("tampo", (11.2, .42, .1), (0, 5.2, .77), mat("#f3dcc0", .8), .03, r)
    for k, (x, y, l, a, c) in enumerate(((-4.6, 11, 2.6, 7.2, "#b0357a"), (-1.7, 13, 2.8, 10.0, "#4a2f9e"), (1.5, 12, 2.5, 7.6, "#d4553f"), (4.6, 13, 2.9, 11, "#2f4fb0"), (0.2, 18, 3.4, 14.5, "#6a35a0"), (-7.5, 16, 3.2, 12, "#8a2f8a"), (7.8, 17, 3.2, 14, "#b03a6a"))): predio(r, x, y, l, a, c, semente=k + 2)
    # caixa d'água de madeira
    c = vazio("caixa", (2.75, 4.0, 0), r); cil("corpo", .58, .95, (0, 0, 1.75), mat("#a8662e", .7, tex="madeira"), pai=c, seg=32); torno("tampa", [(0, .42), (.1, .38), (.66, 0), (.64, -.03)], mat("#19a89a", .5), (0, 0, 2.23), pai=c, seg=32)
    for z in (1.42, 1.75, 2.08): cil("cinta", .592, .045, (0, 0, z), mat("#c3cbe0", .3, 1), pai=c, seg=32)
    for a in range(4): cil("pe", .045, 1.28, (.42 * math.cos(a * 1.57 + .8), .42 * math.sin(a * 1.57 + .8), .64), mat("#3a2f6a", .5), pai=c, seg=12)
    # ar condicionado, vasos e varal de lâmpadas
    q = vazio("ar", (-2.8, 4.35, 0), r); caixa("corpo", (1.0, .7, .7), (0, 0, .38), mat("#e8ecf4", .45), .05, q); cil("grade", .25, .03, (0, -.36, .4), mat("#4a5478", .5), (math.pi / 2, 0, 0), q, 32)
    h = gira_sempre(vazio("helice", (0, -.385, .4), q), 1, 5.0)
    for k in range(4): caixa("pa", (.42, .02, .07), (0, 0, 0), mat("#ffb400", .4), .01, h, (0, k * math.pi / 4, 0))
    for x, c1 in ((-1.55, "#19a89a"), (1.55, "#ffb400")):
        v = vazio("vaso", (x, 4.75, 0), r); torno("pote", [(0, 0), (.17, 0), (.22, .3), (.25, .31), (.25, .36), (.2, .36)], mat(c1, .5), pai=v, seg=24)
        for k in range(8): folha(v, (0, 0, .34), k * 2.4, .28 + .04 * k, .4, "#23a55a" if k % 2 else "#3fc46a", .8)
    for x in (-3.6, 3.6): cil("poste", .045, 3.1, (x, 4.6, 1.55), mat("#3a2f6a", .5), pai=r, seg=12)
    pts = [(-3.6 + k * .6, 4.6, 3.05 - .55 * (1 - ((k - 6) / 6) ** 2)) for k in range(13)]; tubo("fio", pts, .012, mat("#2a1f4a", .6), r, lados=6, passos=2)
    for k, (x, y, z) in enumerate(pts[1:-1]): cil("bocal", .03, .06, (x, y, z - .04), mat("#2a1f4a", .5), pai=r, seg=10); esfera("lampada", .062, (x, y, z - .115), mat("#ffdf8a", .3, emite=2.4), pai=r, seg=14)
    return dict(ceu="#ff8a5a", fora=True, luzes=[("ponto", (0, 4.0, 2.4), "#ffcf7a", 3.2)])


# ------------------------------------------------------------ Map Twist
def mt_sala_mapas(r):
    """sala da cartógrafa: parede verde-petróleo, lambri de madeira, mapa-múndi de verdade em relevo, globo, estante, rosa dos ventos no tapete"""
    Pe, Ma, Ou, Cr = mat("#17867f", .8, tex="reboco", verniz=0), mat("#a8683a", .6, tex="lambri", verniz=.2), mat("#ffc23d", .4, .3, verniz=.5), mat("#fff0d2", .8, tex="papel")
    plano("piso", 14, 14, (0, 1.5, 0), mat("#c98a4e", .5, tex="tabuas", verniz=.3), r)
    caixa("parede", (13, .2, 8), (0, 5.4, 4), Pe, 0, r); caixa("lambri", (13, .06, 1.3), (0, 5.28, .65), Ma, 0, r); caixa("friso", (13, .14, .1), (0, 5.25, 1.34), Ou, .02, r); caixa("rodape", (13, .1, .16), (0, 5.23, .08), mat("#5a3218", .6), .02, r)
    for x in (-1, 1): caixa("lateral", (.2, 9, 8), (x * 4.5, 1.1, 4), Pe, 0, r); caixa("lambri", (.06, 9, 1.3), (x * 4.37, 1.1, .65), Ma, 0, r); caixa("friso", (.14, 9, .1), (x * 4.35, 1.1, 1.34), Ou, .02, r)
    caixa("moldura", (5.2, .1, 2.6), (0, 5.24, 3.1), Ma, .04, r); caixa("mar", (4.95, .06, 2.35), (0, 5.19, 3.1), mat("#3fa9c9", .6, tex="papel"), .02, r); mapas.mundo(r, 4.7, (0, 5.13, 3.02))
    for x, z in ((-1.35, 3.35), (.05, 3.5), (1.2, 3.35), (1.75, 2.5), (-.75, 2.65)): esfera("pino", .055, (x, 4.98, z), mat("#ff4a4a", .3, verniz=.8), pai=r, seg=16); cil("haste", .01, .1, (x, 5.05, z), mat("#dfe6f2", .3, 1), (math.pi / 2, 0, 0), r, 8)
    for sx, sem in ((-1, 31), (1, 34)): estante(r, sx * 3.45, 5.0, 1.5, 3.3, 5, "#b9773a", ("#ff6b35", "#17867f", "#ffc23d", "#fff0d2", "#c8402f"), sem)
    m = vazio("mesa", (-2.75, 3.3, 0), r); caixa("tampo", (1.5, .85, .09), (0, 0, .92), Ma, .03, m)
    for sx in (-1, 1):
        for sy in (-1, 1): cil("perna", .05, .9, (sx * .62, sy * .32, .45), Ma, pai=m, seg=16)
    for k in range(3): cil("rolo", .055, .9, (-.25 + k * .13, .05, 1.02 + (.09 if k == 1 else 0)), Cr, (0, math.pi / 2, .2), m, 20)
    g = vazio("globo", (.42, 0, .97), m); esfera("bola", .27, (0, 0, .4), mat("#3fa9e0", .3, verniz=.8), pai=g, seg=36); tubo("arco", [(.31 * math.sin(a), 0, .4 - .31 * math.cos(a)) for a in (.1, .8, 1.6, 2.4, 3.0)], .017, Ou, g); cil("pe", .16, .035, (0, 0, .017), Ou, pai=g, seg=28); cil("haste", .025, .1, (0, 0, .07), Ou, pai=g, seg=12)
    for a, e, q in ((.5, .3, .13), (-.6, -.1, .12), (.1, -.6, .09), (-.2, .7, .08)): esfera("terra", q, (.235 * math.sin(a) * math.cos(e), -.21 * math.cos(a), .4 + .235 * math.sin(e)), mat("#7fcf5a", .6), (1, .4, 1), g, 16)
    cil("tapete", 1.6, .03, (0, .4, .015), mat("#f6e2bb", .95, tex="pano"), pai=r, seg=64); aro_chao(r, (0, .4, .032), 1.52, .07, mat("#ff6b35", .95, tex="pano"), True); aro_chao(r, (0, .4, .032), 1.24, .03, mat("#17867f", .95, tex="pano"), True)
    for k in range(8):
        a = W2 * k / 8; L = 1.12 if k % 2 == 0 else .72; w = .15; d, n = (math.sin(a), math.cos(a)), (math.cos(a), -math.sin(a)); P = lambda u, v: (d[0] * u + n[0] * v, .4 + d[1] * u + n[1] * v, .034 if k % 2 else .036)
        malha("ponta", [P(0, 0), P(w, w), P(L, 0)], [(0, 1, 2)], [mat("#17867f" if k % 2 == 0 else "#ff9a5a", .95, tex="pano")], r); malha("ponta2", [P(0, 0), P(L, 0), P(w, -w)], [(0, 1, 2)], [mat("#0f5f5a" if k % 2 == 0 else "#ffc78f", .95, tex="pano")], r)
        for nome, f in (("v1", (P(0, 0), P(L, 0), P(w, w))), ("v2", (P(0, 0), P(w, -w), P(L, 0)))): malha(nome, list(f), [(0, 1, 2)], [mat("#17867f" if k % 2 == 0 else "#ff9a5a", .95, tex="pano")], r)
    for x in (-1.9, 1.9): cil("fio", .012, 1.8, (x, 3.0, 5.2), mat("#5a3218", .5), pai=r, seg=8); torno("cupula", [(.06, .22), (.1, .2), (.34, 0), (.33, -.01), (.08, .17)], mat("#ff6b35", .4, verniz=.5), (x, 3.0, 4.15), pai=r, seg=32); esfera("lampada", .11, (x, 3.0, 4.17), mat("#fff0c0", .3, emite=2.4), pai=r, seg=16)
    return dict(ceu="#2a9a90", luzes=[("ponto", (-1.9, 2.8, 3.9), "#ffdf9a", 6), ("ponto", (1.9, 2.8, 3.9), "#ffdf9a", 6)])


def mt_fronteira(r):
    """estrada no campo com a linha de fronteira pintada: verde de um lado, amarelo do outro, cancela e placa"""
    plano("campo_a", 40, 80, (-20.0, 30, 0), mat("#8fd14f", .9, tex="grama"), r); plano("campo_b", 40, 80, (20.0, 30, 0), mat("#ffc94f", .9, tex="grama"), r)
    plano("estrada", 60, 3.4, (0, 1.2, .006), mat("#6a7486", .9, tex="asfalto"), r)
    for y in (-.42, 2.82): plano("beira", 60, .12, (0, y, .009), mat("#fff3df", .7), r)
    for k in range(-9, 10): caixa("faixa", (.75, .12, .004), (k * 1.5 + .7, 1.2, .012), mat("#fff3df", .6), 0, r)
    for k in range(-3, 40): caixa("linha", (.26, .5, .012), (0, -1.0 + k * .8, .014), mat("#ffffff" if k % 2 else "#ff4a4a", .5), .004, r)
    p = vazio("cancela", (-.9, 3.3, 0), r); caixa("base", (.34, .34, .95), (0, 0, .47), mat("#ff6b35", .45, verniz=.6), .04, p); b = vazio("barra", (0, -.02, .86), p); b.rotation_euler = (0, -.9, 0)
    for k in range(7): caixa("listra", (.36, .09, .13), (.28 + k * .36, 0, 0), mat("#ff4a4a" if k % 2 else "#fff3df", .45, verniz=.5), .02, b)
    q = vazio("placa", (2.3, 3.7, 0), r)
    for sx in (-1, 1): cil("poste", .05, 2.1, (sx * .75, 0, 1.05), mat("#dfe6f2", .3, 1), pai=q, seg=16)
    caixa("chapa", (2.0, .07, .8), (0, -.04, 1.95), mat("#17867f", .5, verniz=.4), .05, q); caixa("filete", (1.86, .072, .66), (0, -.046, 1.95), mat("#fff3df", .5), .04, q); caixa("miolo", (1.8, .074, .6), (0, -.052, 1.95), mat("#17867f", .5, verniz=.4), .04, q); texto("t", "BORDER", .36, (0, -.095, 1.95), mat("#ffffff", .5, emite=.2), pai=q)
    for x, y, s, cor in ((-4.2, 8, 1.1, "#3fa84f"), (-2.6, 12, 1.4, "#4fbf5a"), (-6.5, 14, 1.6, "#3fa84f"), (3.9, 9, 1.2, "#e08a2a"), (5.8, 13, 1.5, "#f0a03a"), (2.6, 16, 1.6, "#e08a2a")):
        cil("tronco", .11 * s, 1.0 * s, (x, y, .5 * s), mat("#8a5a34", .8, tex="madeira"), pai=r, seg=14)
        for dx, dz, q_ in ((0, 1.65, .72), (-.42, 1.35, .5), (.45, 1.4, .52)): esfera("copa", q_ * s, (x + dx * s, y, dz * s), mat(cor, .9, tex="grama"), pai=r, seg=24)
    for x, h, cor in ((-16, 2.4, "#5fae5a"), (-4, 1.7, "#79c066"), (8, 2.1, "#e8b04a"), (20, 2.7, "#d89a3a")): esfera("morro", 9, (x, 48, -1.5), mat(cor, .9), (1.6, 1, h * .3), r, 36)
    return dict(ceu="#bcd9f2", fora=True, luzes=[])


def casa_degraus(r, x, y, larg, alt, cor, semente=1):
    caixa("casa", (larg, 1.6, alt), (x, y, alt / 2), mat(cor, .9), 0, r)
    for k in range(4): caixa("degrau", (larg * (1 - k * .24), 1.6, .38), (x, y, alt + .19 + k * .38), mat(cor, .9), 0, r)
    caixa("porta", (.5, .05, 1.0), (x, y - .81, .5), mat("#3f2a18", .7), .02, r); rd = random.Random(semente)
    for j in range(max(1, int((alt - 1.3) / .9))):
        for i in (-1, 1): caixa("janela", (.34, .05, .5), (x + i * larg * .26, y - .81, 1.7 + j * .9), mat("#ffe9a0", .4, emite=1.2) if rd.random() < .6 else mat("#f4f6f7", .5), .01, r)


def mt_vila(r):
    piso(r, "#8a8078", "#7d736b", 18, 13.5)
    for k, (x, l, a, c) in enumerate(((-3.6, 2.0, 3.4, "#a8523a"), (-1.5, 2.1, 4.2, "#c47a4a"), (.7, 2.0, 3.6, "#8f4630"), (2.8, 2.1, 4.4, "#b8643c"), (4.9, 1.9, 3.3, "#a8523a"))): casa_degraus(r, x, 5.6, l, a, c, k + 3)
    for k in range(-2, 9):
        for a in (.785, -.785): caixa("cruz", (.5, .1, .006), (0, k * .9, .008), mat("#f4f6f7", .6), 0, r, (0, 0, a))
    cil("poste", .05, 2.6, (-1.9, 3.6, 1.3), mat("#22262b", .5), pai=r, seg=8); esfera("lampiao", .16, (-1.9, 3.6, 2.7), mat("#ffd27a", .4, emite=2), pai=r, seg=10)
    return dict(ceu="#e0a070", fora=True, luzes=[("ponto", (-1.9, 3.2, 2.5), "#ffc878", 16)])


def mt_ilha(r):
    plano("mar", 80, 80, (0, 30, 0), mat("#2a8fc0", .12, .3), r)
    for k in range(9): caixa("onda", (1.2 + (k % 3) * .6, .08, .01), (-3 + (k * 1.7) % 6, .5 + k * 1.3, .01), mat("#bfe8f4", .4), 0, r)
    esfera("ilhota", 1.5, (1.5, 6.5, -.25), mat("#e8d090", .9), (1.3, 1, .35), r, 14)
    tubo("palmeira", [(1.5, 6.5, .2), (1.6, 6.5, 1.2), (1.9, 6.5, 2.1)], .09, mat("#8a5a2e", .8), r)
    for k in range(6): a = W2 * k / 6; tubo("folha", [(1.9, 6.5, 2.1), (1.9 + .55 * math.cos(a), 6.5 + .4 * math.sin(a), 2.3), (1.9 + 1.0 * math.cos(a), 6.5 + .7 * math.sin(a), 1.85)], .06, mat("#3f9f4a", .8), r)
    for x, z, s in ((-2.2, 5.5, .7), (1.2, 6.4, .5), (3.2, 4.8, .6)): esfera("nuvem", s, (x, 30, z + 2), mat("#ffffff", .9, emite=.3), (2.2, 1, .7), r, 10)
    caixa("pier", (1.4, 3.6, .12), (0, .6, .12), mat("#8a5a2e", .8), .02, r)
    for sx in (-1, 1):
        for y in (-.9, .6, 2.1): cil("estaca", .07, .5, (sx * .6, y, .0), mat("#6b4526", .8), pai=r, seg=8)
    return dict(ceu="#8fd0f2", fora=True, luzes=[])


def mt_estreito(r):
    """gelo do mar entre as duas ilhas Diomedes, com a linha da data no meio"""
    import estreito
    return estreito.mt_estreito(r)


def mt_montanha(r):
    """neve e picos do Alasca: chão de neve, montanhas facetadas, pinheiros nevados"""
    plano("neve", 60, 60, (0, 20, 0), mat("#eef6ff", .6, tex="neve"), r)
    for x, y, ra, h, c in ((-6.5, 17, 4.2, 7.5, "#6f8fd0"), (1.5, 23, 6.0, 11.5, "#5a7ac4"), (8.0, 18, 4.6, 8.4, "#7f9ade"), (-14, 26, 6, 10, "#5a7ac4"), (16, 27, 6, 11, "#6a88cc")): pico(r, x, y, ra, h, c, "#ffffff")
    for x, y, s in ((-3.3, 5.2, .9), (3.4, 5.6, 1.0), (-4.9, 8.5, 1.3), (5.2, 9.0, 1.3), (-2.4, 10.5, 1.2), (2.7, 11.5, 1.3)):
        cil("tronco", .09 * s, .5 * s, (x, y, .25 * s), mat("#7a4a2a", .8, tex="madeira"), pai=r, seg=12)
        for k in range(3): cil("pinheiro", (.68 - k * .17) * s, .8 * s, (x, y, (.75 + k * .48) * s), mat("#1f8a6a", .9), pai=r, seg=20, r2=0); cil("neve_p", (.44 - k * .11) * s, .52 * s, (x, y - .01, (.905 + k * .48) * s), mat("#ffffff", .7), pai=r, seg=20, r2=0)
    for x, y, s in ((2.2, 3.6, .45), (-2.6, 4.0, .5), (4.2, 4.2, .4)): esfera("monte", s, (x, y, 0), mat("#ffffff", .6, tex="neve"), (1.5, 1, .55), r, 24)
    return dict(ceu="#cfe4f4", fora=True, luzes=[])


# ------------------------------------------------------------ Mind Bugs
def mb_quarto(r):
    piso(r, "#4a3a5e"); parede(r, "#3a2a55", rodape="#21142e")
    caixa("janela", (2.2, .06, 2.0), (0, 5.38, 2.6), mat("#16224a", .3, emite=.25), .02, r); caixa("travessa", (2.3, .1, .08), (0, 5.33, 2.6), mat("#e8e0f0", .5), 0, r); caixa("montante", (.08, .1, 2.1), (0, 5.33, 2.6), mat("#e8e0f0", .5), 0, r)
    esfera("lua", .3, (.55, 5.3, 3.15), mat("#fff6d0", .4, emite=2), (1, .2, 1), r, 14)
    for k, (x, h) in enumerate(((-.8, .7), (-.35, 1.0), (.35, .6), (.8, .9))): caixa("predio", (.36, .03, h), (x, 5.31, 1.65 + h / 2), mat("#0c1430", .6), 0, r)
    caixa("cama", (1.7, 2.3, .45), (-2.0, 3.9, .32), mat("#e8e0f0", .8), .08, r); caixa("coberta", (1.74, 1.5, .5), (-2.0, 3.5, .34), mat("#ff4f8b", .8), .08, r); caixa("cabeceira", (1.8, .12, 1.2), (-2.0, 5.1, .6), mat("#21142e", .7), .04, r)
    esfera("travesseiro", .34, (-2.0, 4.7, .62), mat("#ffffff", .8), (1.3, .8, .4), r, 10)
    caixa("criado", (.7, .6, .7), (2.0, 4.6, .35), mat("#21142e", .7), .03, r); cil("abajur_pe", .04, .5, (2.0, 4.6, .95), mat("#c9a24a", .3, 1), pai=r, seg=8); cil("cupula", .28, .36, (2.0, 4.6, 1.35), mat("#ffd9a0", .5, emite=1.8), pai=r, seg=14, r2=.16)
    cil("tapete", 1.3, .02, (0, 1.6, .01), mat("#6a4a8e", .95), pai=r, seg=24)
    return dict(ceu="#1a1030", luzes=[("ponto", (2.0, 4.0, 1.6), "#ffc890", 20), ("ponto", (-.5, -1.4, 2.6), "#c0b0ff", 14)])


def mb_auditorio(r):
    """auditório visto do palco: degraus de madeira com carpete, painéis acústicos, spots na parede; a plateia entra como objeto"""
    Pa, Md, Ca, Ou = mat("#4b2f96", .85, tex="reboco", verniz=0), mat("#b8713e", .5, tex="madeira", verniz=.3), mat("#e2447f", .95, tex="pano"), mat("#ffb81f", .4, verniz=.6)
    plano("piso", 14, 9, (0, -1.9, 0), mat("#c98a52", .45, tex="tabuas", verniz=.35), r); caixa("carpete", (14, 1.4, .012), (0, 2.45, .004), mat("#5a36b0", .95, tex="pano"), 0, r); caixa("filete", (14, .07, .02), (0, 1.74, .008), Ou, .004, r)
    caixa("parede", (13, .2, 8), (0, 6.6, 4), Pa, 0, r)
    for x in (-1, 1): caixa("lateral", (.2, 12, 8), (x * 3.6, 1.0, 4), Pa, 0, r); caixa("lambri", (.06, 12, 1.5), (x * 3.47, 1.0, .75), mat("#8a4fd8", .6, tex="lambri", verniz=.2), 0, r); caixa("friso", (.12, 12, .08), (x * 3.45, 1.0, 1.54), Ou, .02, r)
    for j in range(4):
        z = .42 * j; caixa("degrau", (6.9, .74, .06 + z), (0, 3.12 + j * .72, z / 2), mat("#6a3fc4" if j % 2 else "#5a34ac", .9, tex="pano"), .01, r); caixa("quina", (6.9, .05, .05), (0, 2.76 + j * .72, z + .02), Ou if j else Ca, .01, r)
        for i in range(7 if j % 2 == 0 else 6):
            x = (i - (3 if j % 2 == 0 else 2.5)) * .60; caixa("assento", (.46, .42, .09), (x, 3.0 + j * .72, z + .37), Ca, .03, r); caixa("encosto", (.46, .08, .56), (x, 3.24 + j * .72, z + .66), Ca, .035, r); cil("pe", .035, .36, (x, 3.02 + j * .72, z + .17), mat("#2a1c4a", .4, .5), pai=r, seg=12)
    for k in range(-5, 6):  # painéis acústicos em relevo
        for q in range(3): caixa("painel", (.86, .12, .86), (k * .96, 6.46, 2.6 + q * .96), mat(("#7a4fd8", "#e2447f", "#3a9fd8", "#8f5fe0")[(k * 3 + q * 2) % 4], .85, tex="pano"), .08, r)
    for x in (-2.1, 0, 2.1): torno("cupula", [(.06, .22), (.1, .2), (.30, 0), (.29, -.01), (.08, .17)], Ou, (x, 4.2, 4.5), pai=r, seg=32); cil("fio", .012, 2, (x, 4.2, 5.7), mat("#2a1c4a", .5), pai=r, seg=8); esfera("lampada", .10, (x, 4.2, 4.52), mat("#fff0c0", .3, emite=2.2), pai=r, seg=16)
    return dict(ceu="#5a3aa8", luzes=[("ponto", (-1.8, 3.0, 3.6), "#ffd0a0", 7), ("ponto", (1.8, 3.0, 3.6), "#ff9ac8", 7)])


def mb_porta(r):
    """quarto de um lado, cozinha do outro, e a passagem baixa no meio, vista em corte"""
    import porteiro
    return porteiro.mb_porta(r)


def mb_corredor(r):
    """corredor da faculdade do lado de fora do auditório: porta dupla com luz vazando por baixo, armários, mural, banco"""
    Pa, Az, Ou, Es = mat("#2f8fb0", .85, tex="reboco", verniz=0), mat("#fff0d8", .4, tex="azulejo", cor2="#ff9ac0", verniz=.5), mat("#ffb81f", .4, verniz=.6), mat("#2a1c4a", .5)
    plano("piso", 14, 14, (0, 0, 0), mat("#f2c98a", .4, tex="hexagono", cor2="#c98a5a", verniz=.4), r); Y = 3.9
    for x in (-1, 1): caixa("parede", (4, .2, 6), (x * 2.72, Y, 3), Pa, 0, r); caixa("azulejos", (4, .06, 1.1), (x * 2.72, Y - .12, .55), Az, 0, r); caixa("friso", (4, .1, .07), (x * 2.72, Y - .13, 1.13), Ou, .02, r)
    caixa("verga", (1.5, .2, 3.6), (0, Y, 4.24), Pa, 0, r); caixa("dentro", (1.5, .05, 2.5), (0, Y + .16, 1.2), mat("#fff0a8", .5, emite=1.3), 0, r)
    for x in (-1, 1): caixa("batente", (.10, .3, 2.5), (x * .74, Y - .03, 1.25), Ou, .02, r); caixa("folha", (.68, .08, 2.34), (x * .345, Y - .04, 1.25), mat("#d8386f", .45, tex="vinil", verniz=.6), .02, r); caixa("vidro", (.24, .09, .62), (x * .345, Y - .045, 1.72), mat("#fff0a8", .3, emite=.9), .03, r); caixa("barra", (.5, .07, .06), (x * .345, Y - .12, 1.12), mat("#dfe6f2", .25, 1), .02, r); caixa("chapa", (.60, .09, .26), (x * .345, Y - .045, .26), mat("#c8d0dc", .3, 1), .01, r)
    caixa("batente_t", (1.58, .3, .10), (0, Y - .03, 2.47), Ou, .02, r); plano("vaza", 1.36, .8, (0, Y - .52, .006), mat("#fff0a8", 1, emite=.9, alfa=.45), r)
    for sx in (-1, 1):
        for k in range(4): x = sx * (1.05 + k * .36); caixa("armario", (.34, .36, 1.7), (x, Y - .28, .93), mat(("#ff7a1f", "#7a4fd8", "#12b5a6")[(k + (sx > 0)) % 3], .45, tex="vinil", verniz=.5), .02, r); caixa("trinco", (.03, .03, .14), (x + .11, Y - .48, .95), mat("#dfe6f2", .25, 1), .01, r); [caixa("fresta", (.20, .02, .018), (x, Y - .465, 1.52 + q * .06), Es, .003, r) for q in range(3)]; caixa("pe_a", (.34, .34, .08), (x, Y - .28, .04), Es, 0, r)
        for q in range(5): caixa("cartaz", (.42, .02, .54), (sx * (1.1 + (q % 3) * .52), Y - .115, 2.25 + (q // 3) * .66), mat(("#fff4dc", "#ffd23c", "#ff9ac0", "#9fe0ff", "#c9f07a")[q], .8, tex="papel"), .005, r, (0, .06 * (-1) ** q, 0)); caixa("linha", (.28, .02, .05), (sx * (1.1 + (q % 3) * .52), Y - .13, 2.36 + (q // 3) * .66), mat("#d8386f", .7), .005, r); caixa("linha", (.22, .02, .03), (sx * (1.1 + (q % 3) * .52), Y - .13, 2.22 + (q // 3) * .66), Es, .005, r)
    for x in (-1, 1): caixa("lateral", (.2, 9, 6), (x * 2.7, -.3, 3), Pa, 0, r); caixa("azulejos", (.06, 9, 1.1), (x * 2.58, -.3, .55), Az, 0, r); caixa("friso", (.1, 9, .07), (x * 2.56, -.3, 1.13), Ou, .02, r)
    return dict(ceu="#4aa8c8", luzes=[("ponto", (0, 2.9, 2.6), "#ffe0a0", 6), ("ponto", (-1.6, .6, 3.4), "#ffd9c0", 6)])


def mb_palco(r):
    piso(r, "#5a3a22"); caixa("fundo", (13, .2, 7), (0, 5.6, 3.5), mat("#1a0a10", .9), 0, r)
    for k in range(-6, 7): caixa("tabua", (.02, 14, .012), (k * .9, 1.5, .004), mat("#3f2a18", .9), 0, r)
    for sx in (-1, 1):
        for k in range(6): cil("cortina", .34, 6.5, (sx * (1.5 + k * .55), 5.0 - k * .1, 3.25), mat("#b8202a" if k % 2 else "#d02a36", .85), pai=r, seg=10)
    for k in range(13): cil("sanefa", .4, 1.1, (-3.6 + k * .6, 4.6, 5.3), mat("#a01a24" if k % 2 else "#c8242e", .85), pai=r, seg=10)
    cil("foco", 1.25, .012, (0, 1.0, .008), mat("#fff2c8", .5, emite=.9), pai=r, seg=28)
    for k in range(9): esfera("plateia", .3, (-2.6 + k * .65, -1.5 - (k % 2) * .3, -.05), mat("#0c0810", .9), pai=r, seg=8)
    return dict(ceu="#12080c", luzes=[("foco", (0, .5, 6.5), "#fff2c8", 60), ("ponto", (0, -1.6, 2.4), "#ffd9c0", 12)])


def mb_cerebro(r):
    """dentro da cabeça: dobras de massa rosa, dois olhos-janela por onde se vê o auditório aceso, fios de neurônio"""
    rd = random.Random(11); P1, P2, P3 = mat("#f58aac", .6, tex="pele", verniz=.35), mat("#dc5a86", .6, tex="pele", verniz=.35), mat("#a8306a", .7, tex="pele", verniz=.2)
    plano("chao", 16, 12, (0, 2, 0), mat("#c94a7c", .6, tex="pele", verniz=.3), r); esfera("tapete", 1.7, (0, .4, -1.66), P1, (1, 1, 1), r, 48); caixa("fundo", (12, .2, 8), (0, 4.9, 4), P3, 0, r)
    for sx in (-1, 1): caixa("lado", (.2, 10, 8), (sx * 2.9, 0, 4), P3, 0, r)
    def dobra(x0, z0, y, l, m, raio, f): n = 9; tubo("dobra", [(x0 + l * (k / (n - 1) - .5), y + .10 * math.cos(k * 1.9 + f), z0 + .20 * math.sin(k * 1.55 + f)) for k in range(n)], raio, m, r, lados=16, passos=7)
    for k, z in enumerate((.35, .95, 3.35, 3.95, 4.55, 5.15)): dobra(0, z, 4.55, 6.4, (P1, P2)[k % 2], .34, k * 1.3)
    for sx in (-1, 1):
        for k, z in enumerate((1.55, 2.15, 2.75)): dobra(sx * 2.35, z, 4.5, 1.5, (P1, P2)[k % 2], .34, k * 1.7 + sx)
        for k in range(8): tubo("dobra_l", [(sx * (2.62 + .08 * math.sin(q + k)), -2.4 + q * .95, .35 + k * .62 + .16 * math.sin(q * 1.4 + k)) for q in range(8)], .33, (P2, P1)[k % 2], r, lados=14)
        x = sx * .70 - .36; tubo("palpebra", [(x + .66 * math.cos(a), 4.35, 2.15 + .52 * math.sin(a)) for a in [k * W2 / 18 for k in range(18)]], .13, P1, r, True, lados=16)  # olho-janela
        malha("vista", [(x, 4.42, 2.15)] + [(x + .66 * math.cos(k * W2 / 40), 4.42, 2.15 + .52 * math.sin(k * W2 / 40)) for k in range(40)], [(0, 1 + k, 1 + (k + 1) % 40) for k in range(40)], [mat("#ffe9a0", .5, emite=1.0)], r)
        for k in range(7): u = x - .42 + (k % 4) * .28 + (k // 4) * .14; w = 1.92 + (k // 4) * .30; esfera("gente", .105, (u, 4.36, w + .10), mat(("#7a4fd8", "#e2447f", "#3a6fd8")[k % 3], .7), (1, .3, 1.05), r, 18); torno("ombro", [(0, .03), (.09, .01), (.14, -.14)], mat(("#5a34ac", "#b02f6a", "#2f5ab0")[k % 3], .7), (u, 4.38, w), pai=r, seg=18); [esfera("oi", .022, (u + q * .036, 4.325, w + .11), mat("#ffffff", .3, emite=.8), (1, .4, 1.1), r, 10) for q in (-1, 1)]
    N, F = mat("#ffe27a", .3, emite=2.4), mat("#7fe4ff", .4, emite=1.0); nos = [(rd.uniform(-1.9, 1.9), rd.uniform(2.6, 3.7), rd.uniform(3.0, 4.3)) for _ in range(9)]
    for n in nos: esfera("neuronio", .075, n, N, pai=r, seg=16)
    for a, b in zip(nos, nos[1:] + nos[:1]): tubo("fio", [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2 + .25), b], .014, F, r)
    torno("talo", [(.42, 0), (.30, .12), (.22, .40), (.20, .80), (.23, 1.2), (.27, 1.7), (.33, 2.3), (.42, 3.0), (.60, 4.2)], P2, (.98, .28, 0), pai=r, seg=40)  # o tronco onde fica a tomada
    for k in range(5): tubo("anel_t", [(.98 + (.245 + .02 * (k > 2) * (k - 2)) * math.cos(a), .28 + (.245 + .02 * (k > 2) * (k - 2)) * math.sin(a), .30 + k * .28) for a in [q * W2 / 14 for q in range(14)]], .035, P1, r, True, lados=12) if k != 2 else None
    return dict(ceu="#ff8fb8", luzes=[("ponto", (-.7, 3.6, 2.2), "#fff0b0", 6), ("ponto", (.7, 3.6, 2.2), "#fff0b0", 6), ("ponto", (0, .5, 3.4), "#ffd0e0", 6)])


def mb_rua(r):
    plano("asfalto", 30, 40, (0, 12, 0), mat("#1a1c24", .12, .35), r)
    for k in range(8): caixa("faixa", (.14, 1.1, .004), (0, -1 + k * 2.3, .006), mat("#d8d8c8", .5), 0, r)
    for sx in (-1, 1):
        caixa("calcada", (1.6, 40, .14), (sx * 3.0, 12, .07), mat("#3a3c48", .8), 0, r)
        for k in range(5):
            y = 2.2 + k * 3.2; caixa("fachada", (.5, 3.0, 6), (sx * 3.9, y, 3), mat(("#1e2030", "#262840", "#1a1c2c")[k % 3], .8), 0, r)
            caixa("vitrine", (.06, 2.0, 1.4), (sx * 3.62, y, 1.2), mat("#ffd9a0", .4, emite=.8), 0, r)
            caixa("neon", (.06, 1.9, .3), (sx * 3.6, y, 2.6 + (k % 2) * .9), mat("#ff4f8b" if (k + (sx > 0)) % 2 else "#5ff0ff", .3, emite=2.6), 0, r)
    for sx, y in ((-1, 3.0), (1, 6.5)): cil("poste", .05, 3.4, (sx * 2.4, y, 1.7), mat("#22262b", .5), pai=r, seg=8); esfera("luz", .16, (sx * 2.4, y, 3.45), mat("#fff0c8", .3, emite=2.5), pai=r, seg=8)
    predio(r, 0, 18, 6, 11, "#161826", "#ff9ac0", 5)
    return dict(ceu="#0c0a1c", luzes=[("ponto", (-2.4, 3.0, 3.2), "#ff6aa0", 26), ("ponto", (2.4, 6.0, 3.2), "#5ff0ff", 22), ("ponto", (0, -1.6, 2.6), "#d8d0ff", 14)])


# ------------------------------------------------------------ Corte das Coisas (30/12: amostra do visual novo)
def bancada(r, tampo, frente, puxador, H=.50, y0=.20, y1=1.10, portas=9, larg=1.0):
    """ilha de trabalho de ponta a ponta: o objeto pousa nela (forno.BANCADA) e quem apresenta fica na frente, ao lado"""
    caixa("corpo_b", (portas * larg, y1 - y0 - .10, H - .09), (0, (y0 + y1) / 2 + .03, (H - .05) / 2 + .02), frente, .01, r); caixa("rodape_b", (portas * larg, .05, .07), (0, y0 + .10, .035), mat("#3a2418", .7), 0, r)
    caixa("tampo_b", (portas * larg + .2, y1 - y0, .055), (0, (y0 + y1) / 2, H - .0275), tampo, .016, r)
    for k in range(portas): x = (k - (portas - 1) / 2) * larg; caixa("porta_b", (larg - .06, .03, H - .19), (x, y0 + .065, H / 2 - .0), frente, .018, r); caixa("almofada_b", (larg - .22, .02, H - .30), (x, y0 + .048, H / 2 - .0), frente, .014, r); tubo("puxador_b", [(x - .09, y0 + .04, H - .125), (x - .07, y0 + .005, H - .125), (x + .07, y0 + .005, H - .125), (x + .09, y0 + .04, H - .125)], .011, puxador, r, lados=10)


def cdc_cozinha(r):
    """cozinha de casa: azulejo creme com faixa verde, janela aberta para o dia, fogão com panela, prateleira de potes, panelas penduradas, ilha verde com tampo de madeira, piso xadrez"""
    Az, Ve, Ou, Ma, Br = mat("#fff3dc", .22, tex="azulejo", verniz=.6), mat("#127a5a", .5, tex="lambri", verniz=.35), mat("#ffc23d", .35, .3, verniz=.6), mat("#c98a4e", .45, tex="tabuas", verniz=.4), mat("#fffaf0", .5); Y = 3.7
    piso(r, "#fff3dc", "#f08a34", 24); X0, X1, Z0, Z1 = -.55, 1.45, 1.45, 3.25
    def peca(x0, x1, z0, z1, y, e, m): caixa("parede", (x1 - x0, e, z1 - z0), ((x0 + x1) / 2, y, (z0 + z1) / 2), m, 0, r)
    Me = mat("#8fd3bb", .85, tex="papel", verniz=0); peca(-6.5, 6.5, 0, Z0 - .02, Y + .08, .2, Az)
    for q in ((-6.5, X0, 1.4, 8), (X1, 6.5, 1.4, 8), (X0, X1, Z1, 8)): peca(*q, Y + .1, .2, Me)
    peca(-6.5, X0 - .1, 1.38, 1.50, Y - .03, .07, Ve); peca(X1 + .1, 6.5, 1.38, 1.50, Y - .01, .05, Ve)
    for x in (-1, 1): caixa("lateral", (.2, 8, 8), (x * 4.4, 0, 4), Az, 0, r)
    plano("dia_j", 8, 6, (.45, 7.5, 3.0), mat("#ffffff", 1, emite=1.0, ceu=dict(cores=("#e8f6ff", "#a8dcfb", "#4aa8f0"), nuvem=.9, semente=6)), r, (math.pi / 2, 0, 0)); esfera("morro", 2.2, (-.2, 7.0, .3), mat("#5fc46a", .9, tex="grama"), (1.5, .3, 1), r, 40); esfera("morro", 1.8, (2.4, 7.1, .2), mat("#3fa858", .9, tex="grama"), (1.4, .3, 1), r, 40)
    for x in (X0, X1): caixa("batente", (.11, .3, Z1 - Z0 + .1), (x, Y + .02, (Z0 + Z1) / 2), Br, .02, r)
    for z in (Z0, Z1): caixa("batente", (X1 - X0 + .3, .36, .11), ((X0 + X1) / 2, Y, z), Br, .02, r)
    caixa("cruz", (.05, .08, Z1 - Z0), ((X0 + X1) / 2, Y + .05, (Z0 + Z1) / 2), Br, .01, r); caixa("cruz", (X1 - X0, .08, .05), ((X0 + X1) / 2, Y + .05, Z1 - .65), Br, .01, r)
    for sx, x in ((-1, X0), (1, X1)): torno("cortina", [(.10, 0), (.16, .3), (.13, 1.0), (.09, 1.75)], mat("#ff7a1c", .9, tex="pano"), (x + sx * .06, Y - .22, Z0 - .02), pai=r, seg=20)
    tubo("varao", [(X0 - .4, Y - .22, Z1 + .02), (X1 + .4, Y - .22, Z1 + .02)], .022, Ou, r, lados=10, passos=1)
    for x, c1 in ((-.25, "#ff8c42"), (1.15, "#ffd166")): torno("vasinho", [(0, 0), (.09, 0), (.13, .19), (.11, .19)], mat(c1, .5, verniz=.6), (x, Y - .14, Z0 + .05), pai=r, seg=24); [folha(r, (x, Y - .14, Z0 + .22), k * 1.3, .22, .13, "#3fb45a" if k % 2 else "#5fd070", .5) for k in range(5)]
    f = vazio("fogao", (-2.0, 3.15, 0), r); caixa("fg", (1.05, .9, .98), (0, 0, .49), Br, .03, f); caixa("fg_v", (.74, .03, .42), (0, -.46, .42), mat("#1c2430", .15, verniz=1), .02, f); caixa("fg_t", (1.05, .9, .04), (0, 0, 1.0), mat("#2a3240", .3, .5), .01, f); [cil("fg_b", .045, .05, (-.36 + k * .24, -.47, .84), mat("#ff8c42", .4, verniz=.6), (math.pi / 2, 0, 0), f, 20) for k in range(4)]
    torno("panela", [(0, 0), (.24, 0), (.27, .05), (.27, .30), (.29, .31), (.27, .33), (0, .33)], mat("#e8413c", .3, verniz=.9), (0, 0, 1.02), pai=f, seg=40); torno("tampa_p", [(0, .13), (.12, .10), (.27, .02), (.28, 0)], mat("#ff6a5c", .3, verniz=.9), (0, 0, 1.35), pai=f, seg=40); esfera("bico_p", .045, (0, 0, 1.50), Ou, pai=f, seg=20)
    torno("coifa", [(.62, 0), (.62, .10), (.24, .55), (.22, 1.9)], mat("#e9eef4", .3, .4), (-2.0, 3.35, 2.45), pai=r, seg=4)
    for z in (2.45, 3.15):
        caixa("prat", (1.7, .34, .06), (2.75, Y - .16, z), mat("#a8683a", .55, tex="madeira", verniz=.3), .012, r)
        for k in range(5): c1 = ("#ff8c42", "#ffd166", "#127a5a", "#e8413c", "#7ec8e8")[(k + int(z)) % 5]; torno("pote", [(0, 0), (.11, 0), (.13, .04), (.13, .24), (.10, .30), (.10, .34), (0, .35)], mat(c1, .3, verniz=.8), (2.1 + k * .32, Y - .17, z + .03), pai=r, seg=28); cil("tampa_pt", .105, .05, (2.1 + k * .32, Y - .17, z + .39), Ou, pai=r, seg=24)
    tubo("trilho", [(-3.6, 2.6, 3.62), (3.6, 2.6, 3.62)], .025, Ou, r, lados=10, passos=1)
    for k, x in enumerate((-1.15, -.75, 1.75, 2.15)): cil("cabo_f", .02, .42, (x, 2.6, 3.36), mat("#2a3240", .5), pai=r, seg=12); cil("frigideira", .19 + .03 * (k % 2), .05, (x, 2.6, 2.98), mat(("#e08a4a", "#c8d0dc")[k % 2], .25, .8), (math.pi / 2, 0, 0), r, 36)
    bancada(r, Ma, mat("#f7a066", .5, tex="lambri", verniz=.35), Ou)
    return dict(ceu="#cfe8f0", luzes=[("ponto", (.4, 2.6, 3.0), "#fff4e0", 4), ("ponto", (-2.0, 1.8, 2.8), "#ffe2b0", 3)])


def cdc_oficina(r):
    """oficina da Dona Lupa: painel furado com ferramentas, planta do forno na parede, luminárias laranja, morsa e gavetas, bancada grossa, piso de tábua"""
    Pa, Fu, Ma, Es, Ac, Ou, Lj = mat("#34457f", .85, tex="reboco", verniz=0), mat("#e2b878", .8, tex="papel"), mat("#a8683a", .5, tex="madeira", verniz=.35), mat("#5a3218", .6, tex="madeira", verniz=.2), mat("#d4dbe8", .22, 1), mat("#ffc23d", .35, .3, verniz=.6), mat("#ff8c42", .45, verniz=.6); Y = 3.4
    plano("piso", 14, 10, (0, -1, 0), mat("#d09a5c", .5, tex="tabuas", verniz=.3), r); caixa("parede", (13, .2, 8), (0, Y + .1, 4), Pa, 0, r); caixa("rodape", (13, .1, .2), (0, Y - .04, .1), Es, .02, r)
    for x in (-1, 1): caixa("lateral", (.2, 8, 8), (x * 4.3, -.4, 4), Pa, 0, r)
    caixa("painel_f", (3.5, .06, 1.9), (-1.15, Y - .04, 2.35), Fu, .02, r); [caixa("mold", (3.62, .10, .09), (-1.15, Y - .05, 2.35 + sz * .97), Ma, .015, r) for sz in (-1, 1)]; [caixa("mold", (.09, .10, 2.02), (-1.15 + sx * 1.77, Y - .05, 2.35), Ma, .015, r) for sx in (-1, 1)]
    for k in range(14 * 7): cil("furo", .014, .02, (-2.78 + (k % 14) * .25, Y - .072, 1.60 + (k // 14) * .25), mat("#7a5630", .9), (math.pi / 2, 0, 0), r, 8)
    y = Y - .13
    def ferr(x, z, g): q = vazio("ferr", (x, y, z), r); q.rotation_euler = (0, g, 0); return q
    q = ferr(-2.5, 2.45, .1); caixa("c", (.09, .06, .75), (0, 0, -.1), mat("#e8413c", .5, verniz=.5), .03, q); caixa("m", (.42, .10, .17), (0, 0, .33), Ac, .02, q)
    q = ferr(-1.85, 2.45, -.05); caixa("c", (.10, .04, .7), (0, 0, 0), Ac, .02, q); [tubo("b", [(sx * .13, 0, .52), (sx * .14, 0, .40), (0, 0, .30)], .045, Ac, q, lados=10) for sx in (-1, 1)]; tubo("a", [(.10 * math.cos(k * W2 / 12), 0, -.42 + .10 * math.sin(k * W2 / 12)) for k in range(12)], .035, Ac, q, True, lados=10)
    q = ferr(-1.05, 2.5, 1.45); malha("serra", [(-.13, 0, -.45), (.13, 0, -.45), (.05, 0, .45), (-.13, 0, .45)], [(0, 1, 2, 3)], [Ac], q); caixa("c", (.30, .07, .26), (0, 0, -.55), Lj, .05, q)
    q = ferr(-.25, 2.5, 0); [tubo("al", [(sx * .13, 0, -.45), (sx * .09, 0, -.1), (-sx * .02, 0, .12), (-sx * .05, 0, .34)], .040, mat("#127a5a", .5, verniz=.6), q, lados=10) for sx in (-1, 1)]; cil("pino", .05, .08, (0, 0, .06), Ac, (math.pi / 2, 0, 0), q, 20)
    q = ferr(.28, 2.5, 0); cil("cf", .07, .34, (0, 0, .2), mat("#ffd166", .4, verniz=.7), pai=q, seg=20); cil("hf", .022, .5, (0, 0, -.2), Ac, pai=q, seg=12)
    p = vazio("planta", (2.55, Y - .05, 2.5), r); p.rotation_euler = (0, .03, 0); caixa("pl", (1.5, .02, 1.25), (0, 0, 0), mat("#1f5fb8", .8, tex="papel"), .005, p); Li = mat("#e8f4ff", .6, emite=.35)  # a planta do forno
    for x, z, w, h in ((-.12, 0, 1.0, .62), (-.24, 0, .62, .46), (.28, .0, .16, .5)): [caixa("li", (w, .01, .012), (x, -.015, z + s_ * h / 2), Li, 0, p) for s_ in (-1, 1)]; [caixa("li", (.012, .01, h), (x + s_ * w / 2, -.015, z), Li, 0, p) for s_ in (-1, 1)]
    tubo("li", [(-.52 + k * .055, -.018, .06 + .07 * (-1) ** k) for k in range(11)], .008, Li, p, lados=6, passos=3); [esfera("tacha", .03, (sx * .68, -.02, .55), Lj, pai=p, seg=14) for sx in (-1, 1)]
    g = vazio("gaveteiro", (2.7, 2.7, 0), r); caixa("gv", (1.3, .7, 1.45), (0, 0, .72), Lj, .03, g)
    for k in range(4): caixa("gvt", (1.16, .04, .28), (0, -.36, .24 + k * .33), mat("#ffa766", .45, verniz=.6), .015, g); caixa("gvp", (.34, .05, .04), (0, -.40, .27 + k * .33), Ac, .012, g)
    b = vazio("caixa_f", (2.7, 2.6, 1.46), r); caixa("cf", (.8, .42, .30), (0, 0, .15), mat("#e8413c", .4, verniz=.7), .03, b); tubo("cfa", [(-.22, 0, .30), (-.2, 0, .44), (.2, 0, .44), (.22, 0, .30)], .025, Ac, b, lados=10)
    estante(r, -3.45, 2.95, 1.1, 1.35, 3, "#b9773a", ("#ff8c42", "#127a5a", "#ffd166", "#fff0d2", "#7ec8e8"), 9)
    for x in (-1.5, 1.5): cil("fio", .012, 1.6, (x, 1.6, 4.6), mat("#231a1a", .5), pai=r, seg=8); torno("cupula", [(.05, .26), (.10, .23), (.36, 0), (.35, -.01), (.08, .2)], Lj, (x, 1.6, 3.65), pai=r, seg=36); esfera("lamp", .11, (x, 1.6, 3.68), mat("#fff6dc", .3, emite=2.4), pai=r, seg=18)
    bancada(r, mat("#d9a066", .45, tex="tabuas", verniz=.35), Ma, Ac)
    return dict(ceu="#bfe0d8", luzes=[("ponto", (-1.5, 1.5, 3.3), "#fff0d0", 5), ("ponto", (1.5, 1.5, 3.3), "#fff0d0", 5)])


def cdc_microondas(r):
    """dentro do forno, do tamanho de uma formiga: esmalte creme claro de canto redondo (a roupa verde, o gelo azul e o prato branco saltam dele), grade de furinhos, saída da onda na direita, lâmpada, piso liso"""
    Cr, C2, Ac, Fu = mat("#ffdcc6", .4, verniz=.5), mat("#f3c0a6", .45, verniz=.4), mat("#d4dbe8", .22, 1), mat("#6a2f3a", .8); Y, X = 3.9, 3.0
    plano("chao", 14, 12, (0, 1, 0), mat("#eab094", .35, verniz=.5), r); caixa("fundo", (13, .2, 7), (0, Y + .1, 3.5), Cr, 0, r); caixa("teto", (13, 9, .2), (0, 0, 7.1), C2, 0, r)
    for sx in (-1, 1):
        caixa("lado", (.2, 9, 7), (sx * X, 0, 3.5), C2, 0, r); cil("canto", .42, 7, (sx * (X - .06), Y - .02, 3.5), Cr, pai=r, seg=36)
    tubo("quina", [(-X, Y, 0), (X, Y, 0)], .30, C2, r, lados=20, passos=1)
    caixa("grade", (2.5, .05, 1.5), (-.95, Y - .02, 1.95), Ac, .06, r); [cil("furo", .052, .03, (-2.0 + (k % 11) * .21, Y - .05, 1.38 + (k // 11) * .19 + 0), Fu, (math.pi / 2, 0, 0), r, 16) for k in range(77)]
    esfera("lampada", .26, (1.15, Y - .12, 2.0), mat("#fff4c8", .3, emite=2.2), (1, .6, 1), r, 32); tubo("aro_l", [(1.15 + .34 * math.cos(k * W2 / 24), Y - .08, 2.0 + .34 * math.sin(k * W2 / 24)) for k in range(24)], .05, Ac, r, True, lados=12)
    caixa("saida", (.08, 1.5, 1.3), (X - .12, 1.9, 2.0), Ac, .05, r); [caixa("fresta", (.04, 1.2, .10), (X - .17, 1.9, 1.62 + k * .25), mat("#ffb02a", .5, emite=1.3), .02, r) for k in range(4)]
    return dict(ceu="#ffe4d2", luzes=[("ponto", (1.5, 2.6, 3.5), "#fff0c0", 9), ("ponto", (2.2, 1.6, 2.0), "#ffb860", 5)])


def cdc_lasanha(r):
    """por dentro da lasanha, do tamanho de uma molécula: chão e teto de massa com beira ondulada, parede de molho com pedaços de carne, queijo que escorre"""
    Ma, M2, Mo, M3, Q, Ca = mat("#ffd98a", .6, tex="pele", verniz=.25), mat("#f2bd62", .6, tex="pele", verniz=.25), mat("#b8200f", .35, verniz=.8), mat("#8f140a", .4, verniz=.7), mat("#ffc03a", .35, verniz=.8), mat("#7a3a1c", .8, tex="reboco"); Y = 2.5
    plano("chao", 14, 9, (0, 0, 0), Ma, r); caixa("fundo", (12, .2, 7), (0, Y + .1, 3), Mo, 0, r)
    for sx in (-1, 1): caixa("lado", (.2, 8, 7), (sx * 2.7, 0, 3), M3, 0, r)
    for z, e, y, m_ in ((.20, .42, 0, M2), (2.28, .34, .1, Ma), (3.55, .40, .0, M2)):  # lâminas de massa que saem da parede, com beira ondulada
        caixa("lamina", (12, .9, e), (0, Y - .25 + y, z), m_, .12, r); tubo("beira_m", [(-5 + k * .25, Y - .72 + y + .07 * math.sin(k * 1.9), z + .10 * math.sin(k * 1.3)) for k in range(41)], e * .36, m_, r, lados=14, passos=3)
    for k in range(26): x, z = -2.6 + (k * 1.37 % 5.2), .75 + (k * .53 % 1.3); esfera("molho_b", .16 + .09 * (k % 3), (x, Y - .02, z), Mo if k % 2 else M3, (1.3, .5, 1), r, 20)
    for k, (x, z, q) in enumerate(((-1.75, 1.55, .27), (1.55, 1.75, .24), (-.65, 1.85, .17), (2.1, .95, .22), (-2.2, .85, .20))): esfera("carne", q, (x, Y - .12, z), Ca, (1.2, .8, .9), r, 18)
    for k in range(9): x = -2.4 + k * .6; tubo("queijo_e", [(x, Y - .62, 2.2), (x + .02, Y - .66, 1.95), (x, Y - .64, 1.80 - .22 * (k * 5 % 3))], .075, Q, r, lados=14, fim=1.25)
    for x, y, q in ((-2.0, .9, .22), (2.1, 1.2, .26), (1.7, .2, .13), (-1.7, 1.7, .16)): esfera("poca_m", q, (x, y, .0), Mo, (1.7, 1.3, .30), r, 24)
    return dict(ceu="#ffd9a8", luzes=[("ponto", (-1.2, .6, 2.9), "#ffd9a0", 7), ("ponto", (1.6, .4, 2.6), "#ffb070", 6)])


# ------------------------------------------------------------ Tiny Big Facts (amostra 3D)
def copa(r, x, y, z, e, cores=("#2f9a4a", "#3fb55a", "#57c96a"), semente=1):
    """copa de árvore em bolas de folha, com tufos na borda"""
    rd = random.Random(semente)
    for k in range(8): a = k * W2 / 7; q = 0 if k == 7 else .62; esfera("copa", (.66 if k < 7 else .85) * e, (x + q * e * math.cos(a), y + .4 * q * e * math.sin(a), z + (.32 * math.sin(a * 2 + 1) + (.25 if k == 7 else 0)) * e), mat(rd.choice(cores), .85, tex="grama"), (1, .9, .86), r, 24)


def casinha(r, x, y, larg, alt, cor, telha, porta="#c8402f", semente=1):
    """casa de bairro: tábuas, telhado de duas águas, janelas acesas, porta e varandinha"""
    h = vazio("casa", (x, y, 0), r); caixa("casa_c", (larg, 1.6, alt), (0, 0, alt / 2), mat(cor, .8, tex="lambri"), .02, h); T = mat(telha, .7, tex="tijolo", cor2="#3a2440"); d = larg / 2 + .22; ang = .62; c = d / math.cos(ang)
    for sx in (-1, 1): caixa("telhado", (c + .06, 2.0, .11), (sx * d / 2, 0, alt + d * math.tan(ang) / 2 - .06), T, .02, h, (0, sx * ang, 0))
    malha("oitao", [(-larg / 2, -.80, alt - .02), (larg / 2, -.80, alt - .02), (0, -.80, alt + larg / 2 * math.tan(ang))], [(0, 1, 2)], [mat(cor, .8)], h); caixa("chamine", (.24, .24, .7), (larg * .27, .2, alt + .62), mat("#b8542f", .85, tex="tijolo", cor2="#f0d0a0"), .02, h)
    Br, J = mat("#fff6e4", .6), mat("#ffe08a", .3, emite=.55)
    for sx in (-1, 1):
        for z in ((.95, alt - .62) if alt > 2.1 else (.95,)): caixa("jan_m", (.56, .07, .66), (sx * larg * .28, -.81, z), Br, .02, h); caixa("jan_v", (.44, .075, .54), (sx * larg * .28, -.815, z), J, .01, h); caixa("jan_t", (.44, .08, .035), (sx * larg * .28, -.82, z), Br, 0, h); caixa("jan_t", (.035, .08, .54), (sx * larg * .28, -.82, z), Br, 0, h)
    caixa("porta_c", (.52, .07, 1.12), (0, -.81, .56), mat(porta, .5, tex="madeira", verniz=.4), .03, h); esfera("macan", .03, (.17, -.87, .55), mat("#ffc23d", .3, 1), pai=h, seg=12); caixa("degrau", (.8, .4, .12), (0, -1.0, .06), mat("#d8c8c0", .8), .02, h); esfera("jan_o", .17, (0, -.79, alt + .18), J, (1, .2, 1), h, 24)
    return h


def cerca(r, y, x0=-6.0, x1=6.0, alt=.98, cor="#fffaf0"):
    """cerca branca de ripas com ponta e duas travessas; o alto é poleiro"""
    M = mat(cor, .6, tex="madeira"); n = int((x1 - x0) / .25)
    for k in range(n): x = x0 + (k + .5) * .25; caixa("ripa", (.17, .05, alt - .10), (x, y, (alt - .10) / 2), M, .012, r); cil("ponta_r", .120, .11, (x, y, alt - .05), M, (0, 0, .785), r, 4, 0).scale = (1, .32, 1)
    for z in (.30, .74): caixa("travessa_c", (x1 - x0, .05, .10), (0, y + .05, z), M, .012, r)
    caixa("mao_c", (x1 - x0, .13, .045), (0, y, alt + .025), M, .012, r)


def tbf_quintal(r):
    """quintal da história: gramado com tufos, cerca branca que serve de poleiro, árvore com casinha de passarinho, girassóis e as casas do bairro"""
    plano("grama", 60, 50, (0, 18, 0), mat("#5cc552", .9, tex="grama"), r); rd = random.Random(3)
    for k in range(46):  # tufos
        x, y = rd.uniform(-3.4, 3.4), rd.uniform(-1.2, 2.4)
        if abs(x) < .9 and y < 1.2: continue
        for q in (-1, 0, 1): tubo("tufo", [(x + q * .02, y, 0), (x + q * .04, y, .07), (x + q * .08, y - .01, .12)], .011, mat("#3f9e3c", .8), r, lados=6, passos=2, fim=.2)
    for k in range(16): x, y = rd.uniform(-3, 3), rd.uniform(-.8, 2.3); cil("flor_t", .008, .12, (x, y, .06), mat("#3f9e3c", .8), pai=r, seg=6); esfera("flor", .032, (x, y, .13), mat(rd.choice(("#ffffff", "#ff8fc0", "#ffd23f")), .6), (1, 1, .6), r, 10)
    for k in range(5): cil("laje", .30, .03, (-.55 + .22 * math.sin(k * 2.2), -1.3 + k * .85, .012), mat("#d9cdbf", .85, tex="reboco"), pai=r, seg=9)
    cerca(r, 2.62)
    for k in range(9): esfera("sebe", .62, (-5.2 + k * 1.3, 3.5, .45), mat("#2f8f45" if k % 2 else "#3aa352", .9, tex="grama"), (1.25, .8, 1), r, 22)
    casinha(r, -2.9, 6.4, 2.7, 2.3, "#ffb38a", "#7a4a8a", "#2f8a8a"); casinha(r, .9, 7.4, 2.8, 2.5, "#9fd8e8", "#c8543f", "#ffb400"); casinha(r, 4.6, 6.6, 2.7, 2.2, "#ffe08a", "#4a5aa8", "#e2447f")
    tubo("tronco", [(2.25, 2.0, -.05), (2.18, 2.02, .9), (2.28, 2.06, 1.9), (2.20, 2.05, 3.0)], .20, mat("#8a5a3a", .85, tex="madeira"), r, lados=16, fim=.62); tubo("galho", [(2.22, 2.02, 1.75), (1.75, 1.95, 2.15), (1.25, 1.9, 2.30)], .085, mat("#8a5a3a", .85, tex="madeira"), r, lados=12, fim=.5); copa(r, 2.30, 2.2, 3.55, 1.15)
    for k in range(5): a = k * 1.25; tubo("raiz", [(2.25 + .12 * math.cos(a), 2.0 + .12 * math.sin(a), .16), (2.25 + .36 * math.cos(a), 2.0 + .3 * math.sin(a), .03), (2.25 + .52 * math.cos(a), 2.0 + .42 * math.sin(a), -.03)], .07, mat("#7a4f33", .85, tex="madeira"), r, lados=10, fim=.4)
    b = vazio("casinha_p", (1.45, 1.80, 1.72), r); cil("cp_fio", .010, .50, (0, .05, .42), mat("#fff3df", .7), pai=b, seg=8); caixa("cp_c", (.30, .26, .30), (0, 0, 0), mat("#ff5a4a", .6, tex="madeira", verniz=.3), .015, b); cil("cp_f", .058, .02, (0, -.132, .03), mat("#2a1a2a", .8), (math.pi / 2, 0, 0), b, 20); cil("cp_p", .012, .10, (0, -.17, -.06), mat("#fff3df", .6), (math.pi / 2, 0, 0), b, 10)
    for sx in (-1, 1): caixa("cp_t", (.27, .34, .03), (sx * .085, 0, .20), mat("#3bceac", .6, tex="madeira"), .008, b, (0, sx * .7, 0))
    for x, y, h in ((-2.55, 2.2, 1.55), (-2.15, 2.35, 1.25), (-2.9, 2.3, 1.15)):  # girassóis
        tubo("gs_c", [(x, y, 0), (x + .04, y, h * .5), (x, y - .03, h)], .025, mat("#3f9e3c", .7), r, lados=8); g = vazio("gs", (x, y - .06, h), r); g.rotation_euler = (.12, 0, 0); cil("gs_m", .10, .05, (0, -.02, 0), mat("#6a3a1a", .9, tex="trico"), (math.pi / 2, 0, 0), g, 22)
        for k in range(12): a = k * W2 / 12; e = esfera("gs_p", .06, (.165 * math.cos(a), 0, .165 * math.sin(a)), mat("#ffc81f", .6), (1.55, .25, .75), g, 12); e.rotation_euler = (0, -a, 0)
        for sx in (-1, 1): e = esfera("gs_f", .09, (x + sx * .11, y, h * .45), mat("#3f9e3c", .7), (1.4, .25, .6), r, 12); e.rotation_euler = (0, -sx * .4, 0)
    return dict(ceu="#a8dcfb", fora=True, luzes=[])


def tbf_rua(r):
    """rua do bairro que foge para o fundo: casas dos dois lados e postes com fios atravessados (o poleiro dos corvos) em quatro distâncias"""
    plano("grama_r", 60, 70, (0, 26, -.01), mat("#5cb85a", .9, tex="grama"), r); plano("asfalto", 2.9, 60, (0, 25, 0), mat("#6a6488", .85, tex="asfalto"), r)
    for sx in (-1, 1): caixa("calcada", (.95, 60, .10), (sx * 1.92, 25, .03), mat("#efdcc8", .75, tex="azulejo", cor2="#cbb39a"), .02, r)
    for k in range(14): caixa("faixa", (.10, .9, .008), (0, -1.6 + k * 1.9, .004), mat("#fff0b8", .7), 0, r)
    Md = mat("#8a5a3a", .8, tex="madeira")
    for j, y in enumerate((2.6, 6.8, 11.0, 15.2)):
        for sx in (-1, 1): x = sx * (2.05 if j == 0 else 2.25); cil("poste", .085, 3.9, (x, y + .06, 1.95), Md, pai=r, seg=16, r2=.065); [caixa("cruzeta", (.62, .10, .10), (x - sx * .1, y + .06, z), Md, .015, r) for z in (1.80, 2.52, 3.24)]; [cil("isolador", .035, .10, (x - sx * .3, y, z + .07), mat("#7ad8e8", .2, verniz=1), pai=r, seg=12) for z in (1.80, 2.52, 3.24)]
        for z in (1.80, 2.52, 3.24):
            q_ = r
            if j == 0 and z == 1.80: q_ = vazio("fio_baixo", (0, 0, 0), r); r.mexe2 = [q_]  # some no plano em que cruzaria o rosto de quem passa (cena.py)
            tubo("fio_r", [(q * .33 * (2.1 / 2), y, z - .03 * math.cos(q * .33 * .9)) for q in range(-6, 7)], .017 if j == 0 else .022, mat("#1c1630", .6), q_, lados=8, passos=2)
    cs = (("#ffb38a", "#7a4a8a"), ("#9fd8e8", "#c8543f"), ("#ffe08a", "#4a5aa8"), ("#c8f0b8", "#b0439a"), ("#ffc0d8", "#3a7a8a"))
    for k in range(5):
        for sx in (-1, 1): c = cs[(k * 2 + (sx > 0)) % 5]; h = casinha(r, sx * 4.3, 4.6 + k * 4.2, 2.6, 2.1 + .25 * (k % 2), *c, ("#e2447f", "#ffb400", "#2f8a8a")[k % 3]); h.rotation_euler = (0, 0, -sx * .95)
    for sx, y, e in ((-1, 3.6, .55), (1, 8.6, .8), (-1, 12.8, .8), (1, 17, .9)): cil("tr", .09, 1.4, (sx * 2.9, y, .7), Md, pai=r, seg=12); copa(r, sx * 2.95, y, 1.9, e, semente=int(y))
    q = vazio("correio", (-1.75, 4.6, .08), r); cil("cr_p", .035, .78, (0, 0, .39), Md, pai=q, seg=12); caixa("cr_c", (.24, .42, .24), (0, 0, .88), mat("#ff5a4a", .4, verniz=.7), .06, q); caixa("cr_b", (.02, .05, .16), (.14, .02, .98), mat("#ffd23f", .4), .004, q)
    predio(r, 0, 34, 5, 5.5, "#8a7ac8", semente=3); copa(r, -4, 31, 2.6, 2.6); copa(r, 4.5, 30, 2.2, 2.4, semente=5)
    return dict(ceu="#a8dcfb", fora=True, luzes=[])


def tbf_campus(r):
    """campus do experimento: praça de tijolo, gramado, prédio antigo de arcos e torre, cerejeiras floridas e lampiões"""
    plano("grama_c", 60, 50, (0, 20, -.01), mat("#66c25a", .9, tex="grama"), r); plano("praca", 7.4, 8.4, (0, 1.6, 0), mat("#d98a62", .8, tex="tijolo", cor2="#f0cfae"), r); caixa("guia", (7.6, .14, .10), (0, 5.85, .03), mat("#f0e2cc", .8), .02, r)
    Pd, Pe, J = mat("#c8745a", .85, tex="tijolo", cor2="#f0cfae"), mat("#f4e4c8", .8, tex="reboco"), mat("#ffdf8a", .3, emite=.5); y = 11.5
    caixa("ala", (13, 2.0, 4.2), (0, y, 2.1), Pd, .02, r); caixa("cornija_c", (13.2, 2.2, .24), (0, y, 4.2), Pe, .04, r); caixa("torre", (2.6, 2.4, 7.2), (0, y - .3, 3.6), Pd, .02, r); cil("agulha", 2.1, 2.6, (0, y - .3, 8.5), mat("#4a5a9a", .6), (0, 0, .785), r, 4, 0); caixa("t_corn", (2.9, 2.7, .22), (0, y - .3, 7.2), Pe, .04, r)
    cil("relog", .62, .10, (0, y - 1.53, 5.9), Pe, (math.pi / 2, 0, 0), r, 36); caixa("rl1", (.07, .05, .42), (0, y - 1.6, 6.06), mat("#2a1a3a", .5), .01, r); caixa("rl2", (.32, .05, .07), (.12, y - 1.6, 5.9), mat("#2a1a3a", .5), .01, r)
    caixa("portal", (1.32, .3, 1.9), (0, y - 1.60, .95), mat("#6a3a22", .6, tex="madeira"), .03, r); cil("arco_p", .65, .2, (0, y - 1.52, 1.9), J, (math.pi / 2, 0, 0), r, 32); tubo("arco_m", [(.74 * math.cos(a), y - 1.72, 1.9 + .74 * math.sin(a)) for a in [k * math.pi / 8 for k in range(9)]], .09, Pe, r); [caixa("umbral", (.18, .2, 1.95), (sx * .74, y - 1.72, .97), Pe, .03, r) for sx in (-1, 1)]
    for k in range(4):
        for sx in (-1, 1): x = sx * (2.1 + k * 1.15); caixa("jan_c", (.62, .10, 1.3), (x, y - 1.02, 1.75), J, .02, r); cil("jan_a", .31, .10, (x, y - 1.02, 2.4), J, (math.pi / 2, 0, 0), r, 24); caixa("peit", (.78, .22, .10), (x, y - 1.05, 1.05), Pe, .02, r); caixa("jan_m2", (.05, .12, 1.6), (x, y - 1.05, 1.85), Pe, 0, r)
    Ro = ("#ff9cc4", "#ffb8d6", "#ff86b4")
    for x, y2, e in ((-3.1, 4.6, .95), (3.2, 5.0, 1.0), (-4.6, 8.2, 1.1), (4.7, 8.4, 1.1)): tubo("cj_t", [(x, y2, 0), (x + .06, y2, .8), (x - .04, y2, 1.7)], .14, mat("#6a4238", .85, tex="madeira"), r, lados=12, fim=.7); copa(r, x, y2, 2.35, e, Ro, int(y2 * 3))
    rd = random.Random(8)
    for k in range(40): e = esfera("petala", .028, (rd.uniform(-3.2, 3.2), rd.uniform(-.8, 5.4), .012), mat(rd.choice(Ro), .7), (1.4, 1, .22), r, 8)
    for x in (-2.15, 2.15): cil("lamp_p", .045, 2.5, (x, 3.6, 1.25), mat("#2f4a5a", .5, verniz=.4), pai=r, seg=14); cil("lamp_b", .13, .16, (x, 3.6, .08), mat("#2f4a5a", .5), pai=r, seg=18, r2=.08); esfera("lamp_g", .17, (x, 3.6, 2.62), mat("#fff3cf", .3, emite=.8), pai=r, seg=22)
    for x in (-1, 1): b = vazio("banco", (x * 2.55, 2.5, 0), r); b.rotation_euler = (0, 0, -x * .5); [caixa("bc_r", (1.1, .09, .035), (0, k * .11 - .11, .42), mat("#c98a52", .6, tex="madeira"), .008, b) for k in range(3)]; [caixa("bc_e", (1.1, .03, .09), (0, .20, .58 + k * .13), mat("#c98a52", .6, tex="madeira"), .008, b) for k in range(2)]; [caixa("bc_p", (.05, .36, .42), (q * .46, 0, .21), mat("#2f4a5a", .5), .01, b) for q in (-1, 1)]
    return dict(ceu="#a8dcfb", fora=True, luzes=[])


def _bairro_casas():
    """(x, y, giro, tamanho) das casinhas do bairro visto do alto: quadras de duas fileiras com rua no meio"""
    return [(x + .10 * math.sin(j * 5 + x * 3), 1.0 + j * 1.75 + (.22 if j % 2 else 0), 0, .98 + .08 * math.sin(j * 7 + x * 5)) for j in range(9) for x in (-3.45, -2.30, -.95, .95, 2.30, 3.45)]


def tbf_bairro(r):
    """bairro inteiro visto do alto: quadras de casas pequenas, ruas com faixa, árvores, piscinas e carrinhos"""
    plano("grama_b", 60, 60, (0, 12, -.01), mat("#66c25a", .9, tex="grama"), r); As, Ca, Fx = mat("#6a6488", .85, tex="asfalto"), mat("#efdcc8", .8), mat("#fff0b8", .7)
    for x, w in ((0, .62), (-4.45, .5), (4.45, .5)): plano("rua_v", w + .22, 40, (x, 12, .002), Ca, r); plano("rua_v", w, 40, (x, 12, .006), As, r); [caixa("fx", (.05, .34, .004), (x, -4 + k * .8, .010), Fx, 0, r) for k in range(34)]
    for y in (.02, 3.75, 7.25, 10.75, 14.2, 17.7): plano("rua_h", 30, .66, (0, y, .003), Ca, r); plano("rua_h", 30, .46, (0, y, .008), As, r); [caixa("fx", (.32, .045, .004), (-7 + k * .75, y, .012), Fx, 0, r) for k in range(20)]
    cs = (("#ffb38a", "#7a4a8a"), ("#9fd8e8", "#c8543f"), ("#ffe08a", "#4a5aa8"), ("#c8f0b8", "#b0439a"), ("#ffc0d8", "#3a7a8a")); J, Br = mat("#ffe08a", .3, emite=.55), mat("#fff6e4", .6); rd = random.Random(9)
    for k, (x, y, g, e) in enumerate(_bairro_casas()):
        h = vazio("mini", (x, y, 0), r); h.scale = (e,) * 3; c, t = cs[(k * 2 + k // 6) % 5]; caixa("mn_c", (.86, .74, .56), (0, 0, .28), mat(c, .8), .015, h); T = mat(t, .7, tex="tijolo", cor2="#3a2440")
        for sx in (-1, 1): caixa("mn_t", (.62, .90, .06), (sx * .235, 0, .70), T, .012, h, (0, sx * .62, 0))
        malha("mn_o", [(-.43, -.37, .55), (.43, -.37, .55), (0, -.37, .86)], [(0, 1, 2)], [mat(c, .8)], h); caixa("mn_p", (.17, .03, .34), (0, -.375, .17), mat("#c8402f", .5), .01, h); [caixa("mn_j", (.17, .03, .17), (sx * .27, -.375, .33), J, .008, h) for sx in (-1, 1)]; caixa("mn_h", (.10, .10, .26), (.25, .16, .80), mat("#b8542f", .85), .01, h)
        if k % 3 == 1: esfera("mn_a", .24, (x + .60, y + .30, .42), mat(rd.choice(("#2f9a4a", "#3fb55a")), .85, tex="grama"), (1, 1, 1.05), r, 16); cil("mn_tr", .045, .25, (x + .60, y + .30, .12), mat("#8a5a3a", .8), pai=r, seg=8)
        if k % 7 == 3: caixa("mn_pi", (.42, .26, .02), (x - .10, y - .56, .012), mat("#4fd0f0", .1, verniz=1), .01, r)
    for x, y, c, g in ((.14, 2.4, "#ff5a4a", 0), (-.14, 6.1, "#ffd23f", 0), (.14, 9.4, "#3bceac", 0), (2.9, 3.66, "#ff8fc0", 1), (-2.2, 7.16, "#ff8a2a", 1)): q = vazio("carro", (x, y, .03), r); q.rotation_euler = (0, 0, g * math.pi / 2); caixa("cr_a", (.17, .34, .09), (0, 0, .06), mat(c, .3, verniz=.8), .03, q); caixa("cr_b", (.14, .18, .08), (0, 0, .13), mat("#bfe8ff", .2, verniz=1), .03, q)
    return dict(ceu="#a8dcfb", fora=True, luzes=[])


NINHO_Z = -1.5  # o gramado visto do ninho: galho baixo, para quem está no chão aparecer grande e de pé


def tbf_ninho(r):
    """no alto da árvore: galho grosso, ninho de gravetos com penas e, logo abaixo, o gramado e as casas do bairro"""
    Md, Me = mat("#8a5a3a", .85, tex="madeira"), mat("#74482c", .85, tex="madeira"); rd = random.Random(4)
    tubo("galhao", [(-4.2, .75, -.62), (-1.6, .5, -.44), (0, .45, -.42), (1.7, .55, -.40), (3.2, 1.2, .5), (3.8, 1.6, 2.4)], .42, Md, r, lados=22, fim=.75); tubo("galho2", [(2.2, .7, -.2), (2.05, .9, 1.0), (1.75, 1.2, 2.2), (1.9, 1.5, 3.6)], .19, Md, r, lados=14, fim=.6); tubo("galho3", [(-2.3, .6, -.35), (-2.2, .9, .8), (-2.0, 1.1, 1.9)], .13, Md, r, lados=12, fim=.45)
    for x, y, z, e in ((-2.7, 1.6, 2.3, .85), (2.5, 1.9, 3.1, 1.0), (-3.4, 1.4, .6, .7), (3.6, 1.8, .9, .8), (0, 3.2, 3.5, 1.1), (-1.4, 2.6, 2.75, .8), (1.0, 2.4, 2.55, .7), (-2.4, 2.2, 1.3, .6)): copa(r, x, y, z, e, semente=int(e * 10 + x * 3))
    for k in range(58):  # ninho: anéis de gravetos
        a, h = rd.uniform(0, W2), rd.random(); R = .62 + .14 * h + rd.uniform(-.04, .04); da = rd.uniform(.35, .6); z = .02 + .27 * h; P = [(.42 + R * math.cos(a + q * da), .30 + .72 * R * math.sin(a + q * da), z + rd.uniform(-.03, .04)) for q in (0, .5, 1)]
        tubo("graveto", P, rd.uniform(.018, .030), rd.choice((Md, Me, mat("#b98a5a", .85, tex="madeira"))), r, lados=7, passos=3, fim=.6)
    esfera("fundo_n", .60, (.42, .30, .06), Me, (1, .72, .28), r, 26)
    plano("chao_n", 90, 70, (0, 34, NINHO_Z), mat("#66bf58", .9, tex="grama"), r)
    for k, (x, y, c, t) in enumerate(((-3.6, 9, "#ffb38a", "#7a4a8a"), (-1.3, 10.5, "#9fd8e8", "#c8543f"), (4.2, 9.5, "#ffe08a", "#4a5aa8"), (-6.4, 15, "#c8f0b8", "#b0439a"), (-1.9, 16, "#ffc0d8", "#3a7a8a"), (2.8, 16, "#ffb38a", "#c8543f"), (7.4, 15, "#9fd8e8", "#7a4a8a"))): casinha(r, x, y, 2.7, 2.2, c, t).location = (x, y + 4.5, NINHO_Z)
    return dict(ceu="#a8dcfb", fora=True, luzes=[])


CENARIOS = {k: v for k, v in globals().items() if callable(v) and "_" in k and k.split("_")[0] in ("ptm", "ss", "mt", "mb", "tbf", "cdc", "cg")}

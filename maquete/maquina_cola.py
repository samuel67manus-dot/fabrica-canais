"""maquina_cola.py: a máquina vermelha que só engole moeda de 5 centavos (canal price-time-machine). Um mundo só, em metros; cada plano pede uma cena pelo nome ('rotulo'). Sem marca: a garrafa e a máquina são genéricas."""
import math, random
import numpy as np
from kit import mat, caixa, esfera, cil, tubo, texto, vazio, torno
from dobra import juntas
S, C = math.sin, math.cos
sua = lambda k: max(0, min(1, k)) ** 2 * (3 - 2 * max(0, min(1, k)))
def mola(t): return 1 - math.exp(-7 * t) * C(13 * t) if t > 0 else 0
VERM, CREME = "#e0262f", "#fff3dc"


def garrafa(pai, pos=(0, 0, 0), cheia=True, e=1.0, nome="garrafa"):
    """garrafinha de vidro de 22 cm; vazia = só o vidro claro"""
    g = vazio(nome, pos, pai); g.scale = (e,) * 3; V_ = mat("#e2fff6" if not cheia else "#bfe9d8", .08, alfa=.66 if not cheia else .12, verniz=1, emite=.12 if not cheia else 0); P = [(0, 0), (.034, 0), (.037, .012), (.036, .055), (.030, .085), (.036, .118), (.033, .145), (.018, .175), (.013, .200), (.015, .212), (0, .214)]
    if cheia: torno("liq", [(0, .006), (.032, .006), (.033, .055), (.027, .085), (.033, .118), (.030, .143), (.015, .172), (0, .172)], mat("#4a1a0a", .15, verniz=1), pai=g, seg=30); cil("tampa", .017, .013, (0, 0, .214), mat(VERM, .35, .3), pai=g, seg=22)
    torno("vidro", P, V_, pai=g, seg=30)
    if cheia: cil("rot", .0375, .030, (0, 0, .034), mat(CREME, .6), pai=g, seg=30)
    return g


def moeda(pai, valor="5¢", pos=(0, 0, 0), e=1.0, cor=None, nome="moeda"):
    """disco de 1 m de diâmetro x e, de frente para a câmera"""
    g = vazio(nome, pos, pai); g.scale = (e,) * 3; a, b = {"5¢": ("#dbe2ec", "#9aa6b8"), "10¢": ("#eef3fa", "#a9b6c8")}.get(valor, ("#ffc83a", "#d98a1c")); R_ = (math.pi / 2, 0, 0)
    cil("d", .46, .09, (0, 0, 0), mat(cor or a, .28, .35, emite=.06), R_, g, 56); cil("aro", .50, .07, (0, 0, 0), mat(b, .3, .7), R_, g, 56)
    for v in (0, 1): w = vazio("f", (0, 0, 0), g); w.rotation_euler = (0, 0, math.pi * v); texto("v", valor, .40 if len(valor) < 4 else .30, (0, -.055, 0), mat("#26304a" if valor != "7½¢" else "#7a3010", .5), prof=.03, pai=w, casa=True)
    return g


def gente(pai, casaco="#2f7fe0", chapeu="#3a2c33", pele="#f2bd94", gravata=None, nome="gente", bigode=False, careca=False):
    """boneco de 1,70 m; braços e cabeça mexem; olha para -y (a câmera)"""
    g = vazio(nome, (0, 0, 0), pai); K, P, E = mat(casaco, .7), mat(pele, .6), mat("#1a1018", .5)
    for s in (-1, 1): cil("perna", .085, .78, (s * .11, 0, .40), mat("#3a4058", .8), pai=g, seg=16); esfera("sap", .11, (s * .12, -.06, .06), mat("#3a2018", .4, verniz=.6), (1, 1.5, .65), g, 16)
    torno("tronco", [(0, .72), (.22, .72), (.25, .95), (.235, 1.22), (.13, 1.38), (0, 1.40)], K, pai=g, seg=28); esfera("gola", .10, (0, -.13, 1.28), mat("#ffffff", .7), (.9, .6, 1.2), g, 16)
    if gravata: caixa("grav", (.065, .03, .30), (0, -.225, 1.10), mat(gravata, .6), .012, g)
    h = vazio("cab", (0, 0, 1.42), g); esfera("cabeca", .205, (0, -.01, .16), P, (1, .95, 1.06), h, 30); esfera("nariz", .034, (0, -.215, .135), mat("#e8a47c", .6), pai=h, seg=14)
    for s in (-1, 1): esfera("orelha", .045, (s * .205, .0, .15), P, (.5, .9, 1.2), h, 12)
    ol = []
    for s in (-1, 1): o = vazio("olho", (s * .075, -.18, .185), h); esfera("b", .042, (0, 0, 0), mat("#ffffff", .25, verniz=1), (1, .6, 1.15), o, 18); esfera("p", .022, (0, -.022, 0), E, (1, .6, 1.1), o, 14); ol.append(o)
    so = vazio("sobr", (0, -.205, .255), h); [tubo("s", [(s * .035, 0, 0), (s * .115, .02, .012)], .010, E, so, lados=8) for s in (-1, 1)]
    bo = vazio("boca", (0, -.205, .065), h); esfera("m", .034, (0, 0, 0), mat("#7a1a26", .6), (1.3, .5, .8), bo, 16)
    if bigode: tubo("big", [(-.09, -.205, .085), (0, -.235, .108), (.09, -.205, .085)], .018, mat("#e8e2dc", .8), h, lados=10)
    if chapeu: cil("aba", .29, .022, (0, 0, .29), mat(chapeu, .8), pai=h, seg=36); torno("copa", [(.185, .29), (.19, .36), (.16, .44), (.10, .455), (0, .43)], mat(chapeu, .8), pai=h, seg=30); cil("fita", .192, .04, (0, 0, .325), mat("#f4e6c8", .7), pai=h, seg=30)
    elif careca: tubo("cab_l", [(-.20, .02, .17), (-.14, .15, .21), (0, .20, .22), (.14, .15, .21), (.20, .02, .17)], .045, mat("#e8e2dc", .9), h, lados=12)
    else: esfera("cabelo", .215, (0, .02, .20), mat("#5a3420", .8), (1, .98, .88), h, 26); 
    bs = []
    for s in (-1, 1): b = vazio("braco", (s * .235, 0, 1.28), g); tubo("b", [(0, 0, 0), (s * .07, -.01, -.24), (s * .08, -.05, -.47)], .062, K, b, lados=14); esfera("mao", .068, (s * .08, -.06, -.52), P, pai=b, seg=16); bs.append(b)
    return dict(g=g, cab=h, olhos=ol, sobr=so, boca=bo, bracos=bs, mexe=[g, h, *ol, so, bo, *bs])


def atua(v, x, y, rumo=0, t=0, bracos=(0, 0), abre=(0, 0), cab=(0, 0, 0), fala=False, susto=0, z=0):
    """bracos = quanto cada braço sobe para a frente (rad); abre = para o lado; cab = (x, y, z)"""
    v["g"].location = (x, y, z + .008 * abs(S(t * 3))); v["g"].rotation_euler = (0, 0, math.radians(rumo)); v["cab"].rotation_euler = (cab[0] + .03 * S(t * 2.1), cab[1] + .03 * S(t * 1.7), cab[2])
    for k, b in enumerate(v["bracos"]): b.rotation_euler = (-bracos[k] + .03 * S(t * 3 + k), (-1 if k else 1) * abre[k], 0)
    for o in v["olhos"]: o.scale = (1, 1, .1) if (t * .41 + .2) % 1 < .04 else (1 + .25 * susto,) * 3
    v["sobr"].location = (0, -.205, .255 + .035 * susto); v["boca"].scale = (1, 1, .5 + abs(S(t * 11)) * 1.1) if fala else (1 - .3 * susto, 1, .30 + 1.3 * susto)


def refri(pai, pos=(0, 0, 0), preco="5¢"):
    """máquina de 1,7 m: fenda redonda iluminada, janela com garrafas, boca de saída. peças: placa do preço"""
    g = vazio("refri", pos, pai); Ve, Cr, Cb, Es = mat(VERM, .25, verniz=1), mat(CREME, .5, verniz=.4), mat("#d8dde6", .2, .9), mat("#1c1420", .6)
    caixa("corpo", (.92, .62, 1.62), (0, 0, .89), Ve, .10, g); caixa("pe", (.80, .5, .10), (0, .02, .05), Es, .02, g); caixa("faixa", (.94, .64, .10), (0, 0, 1.28), Cr, .03, g); texto("nome", "ICE COLD", .13, (0, -.335, 1.50), mat("#ffffff", .4, emite=.5), prof=.02, pai=g, casa=True)
    caixa("jan_m", (.44, .05, .74), (-.17, -.30, .80), Cb, .03, g); caixa("jan_f", (.38, .06, .68), (-.17, -.30, .80), mat("#fff6df", .5, emite=.55), .02, g)
    for i in range(3):
        for j in range(3): garrafa(g, (-.28 + i * .11, -.36, .49 + j * .22), True, .88)
        caixa("prat", (.38, .09, .012), (-.17, -.35, .485 + i * .22), Cb, .003, g)
    caixa("painel", (.26, .05, .50), (.25, -.30, .98), Cb, .025, g); cil("fenda_m", .075, .05, (.25, -.33, 1.06), mat("#ffd24a", .3, .6), (math.pi / 2, 0, 0), g, 36); caixa("fenda", (.018, .06, .085), (.25, -.345, 1.06), Es, .004, g)
    caixa("so", (.22, .03, .06), (.25, -.335, .93), Cr, .01, g); texto("so_t", "NICKELS ONLY", .024, (.25, -.353, .93), mat(VERM, .6), prof=.004, pai=g, casa=True); caixa("bot", (.10, .05, .05), (.25, -.345, .83), Ve, .015, g)
    caixa("saida_m", (.30, .05, .20), (.25, -.30, .50), Cb, .025, g); caixa("saida", (.24, .06, .15), (.25, -.305, .50), Es, .02, g)
    p = vazio("preco", (0, -.34, 1.28), g); caixa("pm", (.40, .03, .22), (0, -.01, 0), mat("#ffffff", .4), .03, p); pf = {}
    for v in dict.fromkeys((preco, "5¢", "10¢")): w = vazio("v", (0, 0, 0), p); texto("p", v, .19, (0, -.032, 0), mat(VERM, .5), prof=.02, pai=w, casa=True); pf[v] = w
    return dict(g=g, preco=p, v=pf, mexe=[g, p, *pf.values()])


def _rua(r):
    """parede de tijolo claro, toldo listrado, calçada; anos 50"""
    juntas("calc", [(x, 1.2, -.05, 1.18, 9, .056) for x in np.arange(-9.6, 9.7, 1.2)], mat("#ffd9a8", .9, tex="neve"), r); caixa("parede", (16, .2, 6), (0, 1.3, 3), mat("#39b5b0", .85), 0, r)
    juntas("tijolo", [(-7.8 + i * .62 + (j % 2) * .31, 1.19, .55 + j * .24, .58, .03, .20) for j in range(18) for i in range(26)], mat("#4cc7c0", .85), r); caixa("rodape", (16, .3, .5), (0, 1.22, .25), mat("#fff3dc", .7), .02, r)
    juntas("toldo_v", [(-7.6 + k * .9, .75, 2.55, .45, .95, .10) for k in range(18)], mat(VERM, .7), r); juntas("toldo_b", [(-7.15 + k * .9, .75, 2.55, .45, .95, .10) for k in range(18)], mat("#ffffff", .7), r)
    caixa("porta", (1.0, .1, 2.1), (-2.2, 1.17, 1.1), mat("#ffb52e", .6), .03, r); caixa("porta_v", (.7, .12, .9), (-2.2, 1.16, 1.5), mat("#bfeaf6", .2, emite=.3), .02, r)


def _sala(r):
    """sala do presidente: parede creme, bandeira, mesa de madeira e janela em arco"""
    caixa("chao", (16, 12, .06), (0, 3, -.025), mat("#2f6fd0", .9, tex="neve"), 0, r); caixa("parede", (16, .2, 6), (0, 2.6, 3), mat("#ffe9c0", .85), 0, r); caixa("rod", (16, .3, .9), (0, 2.52, .45), mat("#ffffff", .7), .02, r)
    for x in (-1.25, 1.25): caixa("jan", (.95, .1, 1.7), (x, 2.5, 2.2), mat("#9fe0ff", .2, emite=.6), .02, r); caixa("cort", (.28, .16, 2.2), (x - .55, 2.42, 2.1), mat("#ffb52e", .8), .06, r); caixa("cort", (.28, .16, 2.2), (x + .55, 2.42, 2.1), mat("#ffb52e", .8), .06, r)
    cil("selo", .42, .06, (0, 2.46, 2.35), mat("#1f3f8f", .5), (math.pi / 2, 0, 0), r, 48); cil("selo2", .33, .08, (0, 2.45, 2.35), mat("#ffd24a", .3, .5), (math.pi / 2, 0, 0), r, 48); texto("us", "U.S.", .22, (0, 2.39, 2.35), mat("#1f3f8f", .5), prof=.02, pai=r, casa=True)
    caixa("mesa", (1.7, .75, .10), (.25, .35, .84), mat("#a85a2a", .35, tex="madeira", verniz=.6), .03, r); caixa("mesa_f", (1.5, .5, .76), (.25, .40, .42), mat("#8a4520", .5, tex="madeira"), .02, r)


CENAS = ("vazia", "niquel", "seis", "dez", "nove", "suspiro", "canada", "pedido", "nao", "fim", "fenda")


def mundo(r, c, nome=None, estrago=0):
    nome = nome if nome in CENAS else "vazia"; D, mexe = {}, []; sala = nome in ("pedido", "nao"); (_sala if sala else _rua)(r)
    def mais(*o): mexe.extend(o); return o[0]
    if nome in ("vazia", "niquel", "seis", "dez", "suspiro", "canada", "fim"): D["m"] = refri(r, (.28, .55, 0)); mexe += D["m"]["mexe"]
    if nome in ("vazia", "suspiro", "niquel"): D["p"] = gente(r, "#2f7fe0", "#8a5a34"); mexe += D["p"]["mexe"]
    if nome == "vazia": D["g"] = mais(garrafa(r, cheia=False, e=2.9)); D["n"] = mais(moeda(r, "5¢", e=.11))
    if nome == "suspiro": D["g"] = mais(garrafa(r, cheia=False, e=1.7)); D["n"] = mais(moeda(r, "5¢", e=.13)); D["g2"] = mais(garrafa(r, cheia=True, e=1.7))
    if nome == "niquel": D["n"] = mais(moeda(r, "5¢", e=.13)); D["g"] = mais(garrafa(r, cheia=True, e=1.7))
    if nome == "seis": D["n"] = mais(moeda(r, "5¢", e=.30)); D["u"] = mais(moeda(r, "1¢", e=.24, cor="#ee8a4c")); D["x"] = mais(vazio("x", (0, 0, 0), r)); [caixa("b", (.62, .05, .13), (0, 0, 0), mat("#ff2740", .4, emite=.5), .03, D["x"], (0, s * .785, 0)) for s in (-1, 1)]
    if nome == "dez": D["ps"] = [gente(r, a, b, p_) for a, b, p_ in (("#ffb52e", "#3a2c33", "#c98a5c"), ("#7a4fd0", None, "#f2bd94"))]; mexe += [m for v in D["ps"] for m in v["mexe"]]
    if nome == "nove":
        D["gs"] = []
        for k in range(9): a, b = garrafa(r, e=1.9), garrafa(r, cheia=False, e=1.9); D["gs"].append((a, b)); mexe += [a, b]
        caixa("balcao", (4.2, .8, .9), (0, .25, .45), mat("#ffffff", .4, verniz=.5), .04, r); caixa("balcao_f", (4.3, .84, .10), (0, .25, .92), mat(VERM, .35, verniz=.6), .03, r); D["n9"] = mais(moeda(r, "5¢", e=.20))
    if nome == "canada":
        f = mais(vazio("band", (-.62, .35, 0), r)); cil("h", .025, 2.6, (-.30, 0, 1.3), mat("#d8dde6", .3, .8), pai=f, seg=12); D["pano"] = mais(vazio("pano", (-.28, 0, 2.18), f)); caixa("v1", (.22, .03, .62), (.11, 0, 0), mat("#f0283a", .7), 0, D["pano"]); caixa("b", (.40, .03, .62), (.42, 0, 0), mat("#ffffff", .7), 0, D["pano"]); caixa("v2", (.22, .03, .62), (.73, 0, 0), mat("#f0283a", .7), 0, D["pano"]); D["f"] = f
        for k in range(3): a = -math.pi / 2 + (k - 1) * .9; esfera("fo", .10, (.42 + .07 * C(a + math.pi / 2 + 1.57 * 0) * (k - 1), -.02, .03 + (.05 if k == 1 else 0)), mat("#f0283a", .7), (.8 if k == 1 else 1, .15, 1.3 if k == 1 else .7), D["pano"], 14)
        caixa("cabo_f", (.025, .03, .16), (.42, -.02, -.12), mat("#f0283a", .7), 0, D["pano"]); D["g"] = mais(vazio("gg", (0, 0, 0), r)); garrafa(D["g"], cheia=False, e=2.0)
        D["tam"] = mais(vazio("tab", (.62, -.30, 1.02), r)); caixa("t", (.66, .05, .40), (0, 0, 0), mat("#ffffff", .5), .03, D["tam"]); texto("tt", "TEST OVER", .095, (0, -.04, 0), mat("#d3122e", .5), prof=.012, pai=D["tam"], casa=True)
    if sala: D["a"] = gente(r, "#c8202c", None, "#f2bd94", "#ffffff", bigode=False); D["b"] = gente(r, "#2a3a66", None, "#f6c8a4", "#d3122e", careca=True); D["n"] = mais(moeda(r, "7½¢", e=.34 if nome == "pedido" else .40)); mexe += D["a"]["mexe"] + D["b"]["mexe"]
    if nome == "nao": D["car"] = mais(vazio("car", (0, 0, 0), r)); caixa("c", (1.15, .05, .50), (0, 0, 0), mat("#d3122e", .5), .04, D["car"]); caixa("c2", (1.05, .06, .40), (0, 0, 0), mat("#ffffff", .5), .03, D["car"]); texto("n", "NO.", .34, (0, -.05, 0), mat("#d3122e", .5), prof=.02, pai=D["car"], casa=True)
    if nome == "fenda":
        caixa("pp", (3.2, .3, 3.4), (0, .5, 1.1), mat(VERM, .25, verniz=1), .06, r); caixa("pc", (1.55, .2, 1.75), (0, .33, 1.05), mat("#d8dde6", .22, .85), .08, r); cil("fm", .42, .12, (0, .22, 1.15), mat("#ffd24a", .3, .6), (math.pi / 2, 0, 0), r, 56); caixa("ff", (.085, .16, .56), (0, .18, 1.15), mat("#1c1420", .7), .02, r); caixa("so", (1.2, .1, .22), (0, .22, .46), mat(CREME, .5), .03, r); texto("sot", "NICKELS ONLY", .125, (0, .155, .46), mat(VERM, .6), prof=.012, pai=r, casa=True); D["n"] = mais(moeda(r, "5¢", e=.50)); D["d"] = mais(moeda(r, "10¢", e=.42)); D["s"] = mais(moeda(r, "7½¢", e=.58))
    if nome == "fim": D["p5"] = mais(vazio("p5", (0, 0, 0), r)); caixa("pm", (.40, .03, .22), (0, 0, 0), mat("#ffffff", .4), .03, D["p5"]); texto("p", "5¢", .19, (0, -.022, 0), mat(VERM, .5), prof=.02, pai=D["p5"], casa=True); D["g"] = mais(garrafa(r, cheia=True, e=2.0))
    D["perto"] = estrago & 1
    r.dobra = [nome, D]; r.mexe2 = mexe


def anima(r, tl, d, q=0, ate=1):
    nome, D = r.dobra; u = tl / d; m = D.get("m"); p = D.get("p")
    def preco(v):
        for k, w in m["v"].items(): w.scale = (1, 1, 1) if k == v else (0, 0, 0)
    def em(o, x, y, z, e=None, rot=(0, 0, 0)):
        o.location = (x, y, z); o.rotation_euler = rot
        if e is not None: o.scale = (max(0, e),) * 3
    FX, FY, FZ = .53, .20, 1.06  # fenda na cena; a boca de saída fica em (.53, .2, .5)
    if m: m["g"].location = (.28 + .010 * S(tl * 55) * (nome in ("vazia", "suspiro", "niquel") and .10 < u < .24), .55, 0); preco("5¢")
    if nome == "vazia":  # garrafa vazia cai na boca; a pessoa ergue, olha por dentro, vira de cabeça para baixo
        k = 1; em(D["n"], 0, 0, 0, 0); gx, gz = .53 - .55 * k, .46 + .74 * k; vira = sua((u - .48) / .16); em(D["g"], gx + .03 * S(tl * 22) * (.66 < u), .12 - .60 * k, gz + .62 * vira + .03 * S(tl * 22) * (.66 < u), 2.9, (0, .10 * S(tl * 6) * (1 - vira) + vira * 3.0, 0))
        atua(p, -.42, -.02, 22, tl, (1.55 + .25 * vira, 1.1 * (u < .2)), (0, .15), (.10 - .3 * vira, 0, .15), susto=.35 + .65 * (u > .48))
        p["bracos"][1].rotation_euler = (-(1.75 + .45 * vira) * max(k, .7 * (u < .2)), 0, .15)
    if nome == "niquel":
        k = sua(u / .28); em(D["n"], -.05 + .58 * k, -.1 + .28 * k, 1.02 + .04 * k, .13 if k < .98 else 0); c_ = sua((u - .42) / .2); em(D["g"], .53 - .50 * c_, .12 - .45 * c_, .46 + .75 * c_, 1.7 if u > .36 else 0); atua(p, -.45, .0, 20, tl, (.1, 1.5), (0, 0), (0, 0, .1), fala=u > .7)
    if nome == "seis":  # uma moeda de 5 e uma de 1 tentam entrar juntas; não cabe
        k = mola(max(0, tl - .05)); t_ = sua((u - .30) / .22); b = max(0, S(min(1, max(0, u - .50) / .18) * math.pi)); em(D["n"], -.42 + .62 * t_ - .25 * b, -.35 + .2 * t_, 1.25 - .1 * t_, .36 * k, (0, 0, .2 * S(tl * 3))); em(D["u"], -.10 + .46 * t_ + .30 * b, -.40 + .1 * t_, .88 + .08 * t_ - .30 * sua((u - .52) / .2), .28 * k, (0, 0, tl * 4 if u > .5 else 0)); em(D["x"], .10, -.72, 1.16, mola(max(0, tl - .60 * d)) * 1.15)
        m["g"].location = (.28 + .02 * S(tl * 60) * (.48 < u < .60), .55, 0)
    if nome == "dez":  # o preço vira 10 e os dois fregueses levam um susto
        preco("10¢" if u > .30 else "5¢"); e = 1 + .5 * math.exp(-max(0, tl - .30 * d) * 5) * (u > .30); m["preco"].scale = (e * 1.25,) * 3; s = 1.0 * (u > .34)
        atua(D["ps"][0], -.52, -.35, 30, tl, (.2 + 2.3 * s, .2 + 2.3 * s), (.3, .3), (0, 0, .3 - .3 * s), susto=s, z=.10 * abs(S(max(0, tl - .34 * d) * 9)) * math.exp(-3 * max(0, tl - .34 * d)) * s); atua(D["ps"][1], .82, -.55, -28, tl + 1, (.2, .2 + 1.9 * s), (.1, .3), (0, 0, -.2), susto=s)
        if D["perto"]: [setattr(v["g"], "scale", (0, 0, 0)) for v in D["ps"]]
    if nome == "nove":  # nove garrafas no balcão; a moeda passa por cima e a última fica vazia
        for k, (a, b) in enumerate(D["gs"]): x, y = -.60 + .30 * (k % 5) + .15 * (k // 5), .0 + .34 * (k // 5); v = k == 3 and u > .58; e = mola(max(0, tl + .25 - k * .07)) * 1.9; em(a, x, y, .97, 0 if v else e); em(b, x, y, .97 + .10 * abs(S(max(0, tl - .58 * d) * 10)) * math.exp(-4 * max(0, tl - .58 * d)), e * 1.12 if v else 0)
        i = min(8, int(max(0, u - .08) / .055)); j = (0, 1, 2, 4, 5, 6, 7, 8, 3)[i]; x = -.60 + .30 * (j % 5) + .15 * (j // 5); em(D["n9"], x, -.12 + .30 * (j // 5), 1.62 + .05 * abs(S(tl * 14)), .22, (0, 0, 0))
    if nome == "suspiro":  # tira a vazia, suspira, põe outra moeda, sai a cheia
        k = sua((u - .02) / .16); c2 = sua((u - .74) / .16); em(D["g"], .53 - .60 * k - .15 * sua((u - .5) / .1), .12 - .5 * k, .46 + .80 * k - .9 * sua((u - .46) / .14), 1.7 if u < .62 else 0, (0, .5 * S(tl * 7) * (.2 < u < .45), 0)); n_ = sua((u - .50) / .16); em(D["n"], -.02 + .55 * n_, -.15 + .33 * n_, 1.0 + .06 * n_, .13 if .48 < u < .665 else 0); em(D["g2"], .53 - .52 * c2, .12 - .5 * c2, .46 + .80 * c2, 1.7 if u > .70 else 0)
        atua(p, -.46, -.02, 20, tl, (.1, 1.55 + .1 * S(tl * 7) * (u < .45)), (0, 0), (.30 * (.24 < u < .5), 0, .1), susto=.5 * (u < .3))
    if nome == "canada":
        D["pano"].rotation_euler = (0, .03 * S(tl * 4), .18 * S(tl * 5)); D["f"].scale = (1, 1, 1); em(D["g"], .0 + .02 * S(tl * 30) * (u < .5), -.45, .02, 1.6, (0, 0, 0)); em(D["tam"], .58, -.35, 1.06 + 1.2 * (1 - mola(max(0, tl - .50 * d))), 1 if u > .48 else 0, (0, .06 * S(tl * 5) * (u < .8), 0))
    if nome == "pedido":  # o chefe da bebida mostra a moeda nova para o amigo presidente
        k = mola(max(0, tl - .18 * d)); atua(D["a"], -.52, -.25, 32, tl, (.15, 2.05), (0, .1), (0, 0, .25), fala=True); atua(D["b"], .55, .95, -12, tl + 1, (.9, .3 + .5 * (u > .6)), (0, 0), (0, .12 * (u > .6), -.25), susto=.6 * (u > .25)); em(D["n"], -.10, -.62, 1.72 + .03 * S(tl * 4), .36 * k, (0, 0, .5 * S(tl * 2.2)))
    if nome == "nao":
        k = max(0, tl - .22 * d); ca = mola(k); atua(D["b"], .45, .95, -10, tl, (1.9, .6), (0, .1), (0, 0, .25 * S(tl * 9) * (u > .25)), fala=u < .5); atua(D["a"], -.55, -.25, 30, tl, (.1, .2), (0, 0), (.35 * (u > .4), 0, .2), susto=.7 * (u > .25)); em(D["car"], .16, -.30, 1.60 + .9 * (1 - ca), 1 if k > 0 else 0, (0, -.10, 0)); em(D["n"], -.25, -.60, max(.20, 1.35 - 6 * max(0, tl - .34 * d) ** 2), .34, (0, 0, tl * 5 if .34 < u < .7 else .4))
    if nome == "fim":  # a placa de 5 centavos solta, balança e cai
        preco("10¢"); t_ = tl - .30 * d; g_ = (1.2 * (1 - math.exp(-5 * t_) * C(9 * t_))) if t_ > 0 else 0; cai = max(0, tl - .62 * d); em(D["p5"], .28, .185 - .05 * (cai > 0), max(.14, 1.28 - .03 * g_ - 5 * cai * cai), 1.0, (0, g_ + cai * 4 * (1.28 - 5 * cai * cai > .14), 0)); em(D["g"], -.38, -.35, .0, 2.0)
    if nome == "fenda":  # a de 7½ bate e cai; a de 10 não gira; a de 5 entra
        a, b, c = u / .30, (u - .30) / .26, (u - .58) / .30; bate = lambda k: sua(k / .5) - .9 * sua((k - .5) / .5)
        em(D["s"], -1.15 + 1.0 * bate(a) , -.25, 1.15 - .9 * sua((a - .55) / .45), .58 if a < 1 else 0, (0, tl * 3 * (a > .5), 0)); em(D["d"], 1.1 - .9 * bate(b), -.25, 1.15 - .9 * sua((b - .55) / .45), .42 if 0 < b < 1 else 0, (0, tl * 3 * (b > .5), 0)); k = sua(c / .55); em(D["n"], -.9 * (1 - k), -.30 + .55 * sua((c - .6) / .4), 1.15, .50 if 0 < c < .98 else 0, (0, 0, 1.45 * k))

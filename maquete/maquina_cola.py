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
    g = vazio(nome, pos, pai); g.scale = (e,) * 3; V_ = mat("#8fe0c8" if not cheia else "#bfe9d8", .05, alfa=.20 if not cheia else .12, verniz=1); P = [(0, 0), (.034, 0), (.037, .012), (.036, .055), (.030, .085), (.036, .118), (.033, .145), (.018, .175), (.013, .200), (.015, .212), (0, .214)]
    if cheia: torno("liq", [(0, .006), (.032, .006), (.033, .055), (.027, .085), (.033, .118), (.030, .143), (.015, .172), (0, .172)], mat("#4a1a0a", .15, verniz=1), pai=g, seg=30); cil("tampa", .017, .013, (0, 0, .214), mat(VERM, .35, .3), pai=g, seg=22)
    torno("vidro", P, V_, pai=g, seg=30)
    if cheia: cil("rot", .0375, .030, (0, 0, .034), mat(CREME, .6), pai=g, seg=30)
    else:  # aros verdes no gargalo, na cintura e no fundo, e dois brilhos: lê como vidro sem nada dentro
        Ar = mat("#3fb592", .15, verniz=1)
        for z, q in ((.212, .0145), (.006, .0355), (.085, .0305), (.118, .0362)): tubo("aro", [(q * C(a), q * S(a), z) for a in np.linspace(0, 6.2832, 25)], .0022, Ar, g, lados=6)
        for x, z0, z1 in ((-.022, .095, .140), (-.020, .020, .070)): tubo("bri", [(x, -.030, z0), (x - .002, -.031, z1)], .0024, mat("#ffffff", .2, emite=1.2), g, lados=6)
    return g


def moeda(pai, valor="5¢", pos=(0, 0, 0), e=1.0, cor=None, nome="moeda"):
    """disco de 1 m de diâmetro x e, de frente para a câmera"""
    g = vazio(nome, pos, pai); g.scale = (e,) * 3; a, b = {"5¢": ("#dbe2ec", "#9aa6b8"), "10¢": ("#eef3fa", "#a9b6c8")}.get(valor, ("#ffc83a", "#d98a1c")); R_ = (math.pi / 2, 0, 0)
    cil("d", .46, .09, (0, 0, 0), mat(cor or a, .28, .35, emite=.06), R_, g, 56); cil("aro", .50, .07, (0, 0, 0), mat(b, .3, .7), R_, g, 56)
    for v in (0, 1): w = vazio("f", (0, 0, 0), g); w.rotation_euler = (0, 0, math.pi * v); texto("v", valor, .56 if len(valor) < 4 else .36, (0, -.055, 0), mat("#26304a" if valor != "7½¢" else "#7a3010", .5), prof=.03, pai=w, casa=True)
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
    so = vazio("sobr", (0, -.205, .255), h); sbs = [vazio("sb", (s * .075, 0, 0), so) for s in (-1, 1)]; [tubo("s", [(-.040, .008 if s < 0 else 0, 0), (0, 0, .006), (.040, .008 if s > 0 else 0, 0)], .011, E, q, lados=8) for s, q in zip((-1, 1), sbs)]; ri = vazio("ri", (0, -.200, .075), h); tubo("r", [(-.065, .018, .018), (0, -.012, -.022), (.065, .018, .018)], .012, mat("#5a1a20", .5), ri, lados=8); tr = vazio("tr", (0, -.205, .055), h); tubo("r", [(-.055, .012, -.016), (0, -.008, .016), (.055, .012, -.016)], .012, mat("#5a1a20", .5), tr, lados=8)
    bo = vazio("boca", (0, -.205, .065), h); esfera("m", .034, (0, 0, 0), mat("#7a1a26", .6), (1.3, .5, .8), bo, 16)
    if bigode: tubo("big", [(-.09, -.205, .085), (0, -.235, .108), (.09, -.205, .085)], .018, mat("#e8e2dc", .8), h, lados=10)
    if chapeu: cil("aba", .29, .022, (0, 0, .29), mat(chapeu, .8), pai=h, seg=36); torno("copa", [(.185, .29), (.19, .36), (.16, .44), (.10, .455), (0, .43)], mat(chapeu, .8), pai=h, seg=30); cil("fita", .192, .04, (0, 0, .325), mat("#f4e6c8", .7), pai=h, seg=30)
    elif careca: tubo("cab_l", [(-.20, .02, .17), (-.14, .15, .21), (0, .20, .22), (.14, .15, .21), (.20, .02, .17)], .045, mat("#e8e2dc", .9), h, lados=12)
    else: esfera("cabelo", .215, (0, .02, .20), mat("#5a3420", .8), (1, .98, .88), h, 26); 
    bs = []
    for s in (-1, 1): b = vazio("braco", (s * .235, 0, 1.28), g); tubo("b", [(0, 0, 0), (s * .07, -.01, -.24), (s * .08, -.05, -.47)], .062, K, b, lados=14); esfera("mao", .068, (s * .08, -.06, -.52), P, pai=b, seg=16); bs.append(b)
    return dict(sbs=sbs, ri=ri, tr=tr, g=g, cab=h, olhos=ol, sobr=so, boca=bo, bracos=bs, mexe=[*sbs, ri, tr, g, h, *ol, so, bo, *bs])


def atua(v, x, y, rumo=0, t=0, bracos=(0, 0), abre=(0, 0), cab=(0, 0, 0), fala=False, susto=0, z=0, cara=None):
    """bracos = quanto cada braço sobe para a frente (rad); abre = para o lado; cab = (x, y, z)"""
    v["g"].location = (x, y, z + .008 * abs(S(t * 3))); v["g"].rotation_euler = (0, 0, math.radians(rumo)); v["cab"].rotation_euler = (cab[0] + .03 * S(t * 2.1), cab[1] + .03 * S(t * 1.7), cab[2])
    for k, b in enumerate(v["bracos"]): b.rotation_euler = (-bracos[k] + .03 * S(t * 3 + k), (-1 if k else 1) * abre[k], 0)
    for o in v["olhos"]: o.scale = (1, 1, .1) if (t * .41 + .2) % 1 < .04 else (1 + .25 * susto,) * 3
    cara = cara or "calmo"; a_ = {"calmo": 0, "feliz": .10, "triste": .42, "bravo": -.38, "esperto": -.22}[cara]; [setattr(q, "rotation_euler", (0, s * a_, 0)) for s, q in zip((-1, 1), v["sbs"])]; v["ri"].scale = (1, 1, 1) if cara in ("feliz", "esperto") and not fala and susto < .3 else (0, 0, 0); v["tr"].scale = (1, 1, 1) if cara in ("triste", "bravo") and not fala and susto < .3 else (0, 0, 0)
    v["sobr"].location = (0, -.205, .255 + .035 * susto); v["boca"].scale = (1, 1, .5 + abs(S(t * 11)) * 1.1) if fala else (0, 0, 0) if cara != "calmo" and susto < .3 else (1 - .3 * susto, 1, .30 + 1.3 * susto)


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


def _rua(r, cor=None):
    """parede de tijolo claro, toldo listrado, calçada; anos 50"""
    juntas("calc", [(x, 1.2, -.05, 1.18, 9, .056) for x in np.arange(-9.6, 9.7, 1.2)], mat("#ffd9a8", .9, tex="neve"), r); caixa("parede", (16, .2, 6), (0, 1.3, 3), mat(cor or "#39b5b0", .85), 0, r)
    juntas("tijolo", [(-7.8 + i * .62 + (j % 2) * .31, 1.19, .55 + j * .24, .58, .03, .20) for j in range(18) for i in range(26)], mat({"#ff9f6b": "#ffb285", "#5f86d8": "#7398e6"}.get(cor, "#4cc7c0"), .85), r); caixa("rodape", (16, .3, .5), (0, 1.22, .25), mat("#fff3dc", .7), .02, r)
    juntas("toldo_v", [(-7.6 + k * .9, .75, 2.55, .45, .95, .10) for k in range(18)], mat(VERM, .7), r); juntas("toldo_b", [(-7.15 + k * .9, .75, 2.55, .45, .95, .10) for k in range(18)], mat("#ffffff", .7), r)
    caixa("porta", (1.0, .1, 2.1), (-2.2, 1.17, 1.1), mat("#ffb52e", .6), .03, r); caixa("porta_v", (.7, .12, .9), (-2.2, 1.16, 1.5), mat("#bfeaf6", .2, emite=.3), .02, r)


def _sala(r):
    """sala do presidente: parede creme, bandeira, mesa de madeira e janela em arco"""
    caixa("chao", (16, 12, .06), (0, 3, -.025), mat("#2f6fd0", .9, tex="neve"), 0, r); caixa("parede", (16, .2, 6), (0, 2.6, 3), mat("#ffe9c0", .85), 0, r); caixa("rod", (16, .3, .9), (0, 2.52, .45), mat("#ffffff", .7), .02, r)
    for x in (-1.25, 1.25): caixa("jan", (.95, .1, 1.7), (x, 2.5, 2.2), mat("#9fe0ff", .2, emite=.6), .02, r); caixa("cort", (.28, .16, 2.2), (x - .55, 2.42, 2.1), mat("#ffb52e", .8), .06, r); caixa("cort", (.28, .16, 2.2), (x + .55, 2.42, 2.1), mat("#ffb52e", .8), .06, r)
    cil("selo", .42, .06, (0, 2.46, 2.35), mat("#1f3f8f", .5), (math.pi / 2, 0, 0), r, 48); cil("selo2", .33, .08, (0, 2.45, 2.35), mat("#ffd24a", .3, .5), (math.pi / 2, 0, 0), r, 48); texto("us", "U.S.", .22, (0, 2.39, 2.35), mat("#1f3f8f", .5), prof=.02, pai=r, casa=True)
    caixa("mesa", (1.7, .75, .10), (.25, .35, .84), mat("#a85a2a", .35, tex="madeira", verniz=.6), .03, r); caixa("mesa_f", (1.5, .5, .76), (.25, .40, .42), mat("#8a4520", .5, tex="madeira"), .02, r)


def liga(c_, a, b):
    """braço: cilindro de comprimento 1 esticado do ombro (a) até a mão (b)"""
    v_ = [b[i] - a[i] for i in range(3)]; L_ = math.sqrt(sum(k * k for k in v_)); c_.location = a; c_.rotation_euler = (0, math.acos(v_[2] / L_), math.atan2(v_[1], v_[0])); c_.scale = (1, 1, L_)
def ombro(v, x, y, rumo, s): a = math.radians(rumo); return (x + s * .225 * C(a), y + s * .225 * S(a), 1.27)
def numero(pai, s, pos, tam=.3, cor="#ffffff", fundo="#1f3f8f", larg=1.0):
    g = vazio("num", pos, pai); caixa("m", (larg + .08, .05, tam * 1.7 + .08), (0, .02, 0), mat("#ffffff", .5), .04, g); caixa("f", (larg, .07, tam * 1.7), (0, 0, 0), mat(fundo, .6), .03, g); texto("n", s, tam, (0, -.045, 0), mat(cor, .5, emite=.3), prof=.02, pai=g, casa=True); return g


def _botica(r):
    """1886: balcão de madeira, prateleiras de vidros coloridos, lustre"""
    caixa("chao", (16, 12, .06), (0, 3, -.025), mat("#b8814a", .8, tex="madeira"), 0, r); caixa("parede", (16, .2, 6), (0, 1.5, 3), mat("#ffcf8a", .85), 0, r); caixa("bal", (4.4, .6, .95), (.3, .35, .47), mat("#8a4520", .5, tex="madeira"), .03, r); caixa("tam", (4.6, .74, .08), (.3, .35, .98), mat("#f4e6d0", .3, verniz=.6), .02, r)
    for j in range(3): caixa("prat", (3.4, .28, .05), (.2, 1.28, 1.45 + j * .48), mat("#8a4520", .6, tex="madeira"), .01, r)
    cs_ = ("#3fa7d6", "#e0554a", "#5cb85c", "#ffc83a", "#9a6ad8"); [torno("fr", [(0, 0), (.07, 0), (.07, .18), (.03, .24), (.03, .30), (0, .30)], mat(cs_[(k + j) % 5], .2, verniz=1), (-1.3 + k * .30, 1.24, 1.475 + j * .48), pai=r, seg=18) for j in range(3) for k in range(11)]


def _neve_ca(r):
    juntas("chao", [(0, 3, -.05, 40, 24, .056)], mat("#eef5ff", .9, tex="neve"), r)
    for x, y, a, h in ((-3.5, 8, 3.2, 5), (3.8, 9, 3.6, 6), (.4, 11, 4, 7)): cil("m", a, h, (x, y, h / 2), mat("#7f93c4", .95), pai=r, seg=8, r2=.05); cil("mn", a * .45, h * .45, (x, y, h * .777), mat("#ffffff", .9), pai=r, seg=8, r2=.02)
    for x, y, e in ((-1.5, 2.2, 1.5), (-.9, 3.2, 1.3), (1.5, 2.4, 1.6), (1.0, 3.6, 1.3), (2.2, 3.0, 1.4)): cil("t", .07 * e, .4 * e, (x, y, .2 * e), mat("#7a4a2a", .85), pai=r, seg=10); [(cil("p", (.44 - j * .11) * e, .56 * e, (x, y, (.54 + j * .33) * e), mat("#1f8f6a", .9), pai=r, seg=16, r2=0), cil("n", (.44 - j * .11) * e * .62, .36 * e, (x, y, (.66 + j * .33) * e), mat("#ffffff", .8), pai=r, seg=16, r2=0)) for j in range(3)]


def bracos2(r, cor, pele, dedos=True):
    """par de braços soltos: cada um vai do ombro até onde a mão tem que estar"""
    out = []
    for s in (-1, 1):
        b, h = vazio("b2", (0, 0, 0), r), vazio("h2", (0, 0, 0), r); cil("b", .060, 1, (0, 0, .5), mat(cor, .7), pai=b, seg=16); esfera("mm", .070, (0, .02, 0), mat(pele, .6), pai=h, seg=18)
        if dedos: [tubo("dedo", [(s * -.045, .03, k * .042), (s * -.015, -.045, k * .042), (s * .040, -.055, k * .042)], .023, mat(pele, .6), h, lados=10) for k in (-1, 0, 1)]
        out.append((b, h))
    return out
def pega(v, bs, x, y, rumo, pos):
    """esconde os braços do boneco e leva as mãos a pos (esquerda, direita na tela)"""
    for b in v["bracos"]: b.scale = (0, 0, 0)
    for s, (b, h), m_ in zip((-1, 1), bs, pos): liga(b, ombro(v, x, y, rumo, s), m_); h.location = m_; h.scale = (1, 1, 1)


CENAS = ("antes", "plano", "anos", "vazia", "niquel", "seis", "dez", "nove", "suspiro", "canada", "pedido", "nao", "fim", "fenda")


def mundo(r, c, nome=None, estrago=0):
    e1, e2 = estrago & 1, estrago & 2
    nome = nome if nome in CENAS else "vazia"; D, mexe = {}, []; sala = nome in ("pedido", "nao"); (_sala if sala or nome == "plano" else _botica if nome in ("antes", "nove") else _neve_ca if nome == "canada" else _rua)(r, *(["#ff9f6b"] if nome == "seis" else ["#5f86d8"] if nome in ("anos", "fim") else []))
    def mais(*o): mexe.extend(o); return o[0]
    if nome in ("vazia", "niquel", "seis", "dez", "suspiro", "canada", "fim", "anos"): D["m"] = refri(r, (.28, .55, 0)); mexe += D["m"]["mexe"]
    if nome in ("vazia", "suspiro", "niquel"): D["p"] = gente(r, "#2f7fe0", "#8a5a34"); mexe += D["p"]["mexe"]
    if nome in ("vazia", "suspiro"): D["br"] = mais(vazio("br", (0, 0, 0), r)); cil("b", .060, 1, (0, 0, .5), mat("#2f7fe0", .7), pai=D["br"], seg=16); D["mao"] = mais(vazio("mao", (0, 0, 0), r)); esfera("mm", .074, (.03, .04, 0), mat("#f2bd94", .6), (1, .9, 1.15), D["mao"], 18); [tubo("dedo", [(.070, .05, k * .050), (.035, -.02, k * .050), (-.045, -.030, k * .050)], .027, mat("#f2bd94", .6), D["mao"], lados=12) for k in (-1, 0, 1)]
    if nome == "antes":
        D["p"] = gente(r, "#7a4fd0", "#2a2028", bigode=True); mexe += D["p"]["mexe"]; D["g"] = mais(garrafa(r, cheia=True, e=2.3)); D["n"] = mais(moeda(r, "5¢", e=.42)); D["s2"] = mais(numero(r, "1886: 5¢", (.04, .9, 2.35), .36, "#ffd21f", "#7a1f2c", 1.42))
    if nome == "plano":
        D["a"] = gente(r, "#c8202c", None, "#f2bd94", "#ffffff"); mexe += D["a"]["mexe"]; D["g"] = mais(garrafa(r, cheia=False, e=2.6)); D["s2"] = mais(numero(r, "1951", (.42, 1.6, 2.15), .40, "#ffffff", "#c8202c", 1.25)); D["br"] = mais(vazio("br", (0, 0, 0), r)); cil("b", .060, 1, (0, 0, .5), mat("#c8202c", .7), pai=D["br"], seg=16); D["mao"] = mais(vazio("mao", (0, 0, 0), r)); esfera("mm", .074, (.03, .04, 0), mat("#f2bd94", .6), (1, .9, 1.15), D["mao"], 18); [tubo("dedo", [(.070, .05, k * .050), (.035, -.02, k * .050), (-.045, -.030, k * .050)], .027, mat("#f2bd94", .6), D["mao"], lados=12) for k in (-1, 0, 1)]
    if nome == "anos": D["ano"] = [mais(numero(r, str(a), (.28, .25, 2.12), .34, "#ffd21f", "#1f3f8f", 1.1)) for a in (1886, 1905, 1925, 1945, 1959)] + [mais(numero(r, "70 YEARS", (.14, .25, 2.12), .29, "#ffffff", "#c8202c", 1.36))]; D["g"] = mais(garrafa(r, cheia=True, e=2.6))
    if nome == "vazia": D["gota"] = mais(esfera("gota", .030, (0, 0, 0), mat("#4a1a0a", .15, verniz=1), (1, 1, 1.5), r, 16)); D["g"] = mais(garrafa(r, cheia=False, e=2.9)); D["n"] = mais(moeda(r, "5¢", e=.11))
    if nome == "suspiro": D["g"] = mais(garrafa(r, cheia=False, e=2.3)); D["n"] = mais(moeda(r, "5¢", e=.13)); D["g2"] = mais(garrafa(r, cheia=True, e=2.3))
    if nome == "niquel": D["n"] = mais(moeda(r, "5¢", e=.13)); D["g"] = mais(garrafa(r, cheia=True, e=1.7))
    if nome == "seis": D["p"] = gente(r, "#3aa84a", "#5a3420", "#c98a5c"); mexe += D["p"]["mexe"]; D["b2"] = bracos2(r, "#3aa84a", "#c98a5c"); mexe += [o for q in D["b2"] for o in q]; D["s6"] = mais(numero(r, "6¢", (.28, .02, 1.54), .50, "#d3122e", "#ffffff", .84)); D["n"] = mais(moeda(r, "5¢", e=.30)); D["u"] = mais(moeda(r, "1¢", e=.24, cor="#ee8a4c")); D["x"] = mais(vazio("x", (0, 0, 0), r)); [caixa("b", (.62, .05, .13), (0, 0, 0), mat("#ff2740", .4, emite=.5), .03, D["x"], (0, s * .785, 0)) for s in (-1, 1)]
    if nome == "dez": D["ps"] = [gente(r, a, b, p_) for a, b, p_ in (("#ffb52e", "#3a2c33", "#c98a5c"), ("#7a4fd0", None, "#f2bd94"))]; mexe += [m for v in D["ps"] for m in v["mexe"]]; D["b2"] = bracos2(r, "#ffb52e", "#c98a5c", False); mexe += [o for q in D["b2"] for o in q]
    if nome == "dez" and e1: cil("fio", .012, .9, (-.62, .5, 2.45), mat("#2a2230", .6), pai=r, seg=8); cil("cup", .17, .14, (-.62, .5, 2.02), mat("#2a2230", .5), pai=r, seg=24, r2=.05); esfera("lamp", .085, (-.62, .5, 1.95), mat("#ffe08a", .3, emite=4), pai=r, seg=18)
    if nome == "nove":
        D["gs"] = []
        for k in range(9): a, b = garrafa(r, e=1.9), garrafa(r, cheia=False, e=1.9); D["gs"].append((a, b)); mexe += [a, b]
        caixa("balcao", (4.2, .8, .9), (0, .25, .45), mat("#ffffff", .4, verniz=.5), .04, r); caixa("balcao_f", (4.3, .84, .10), (0, .25, .92), mat(VERM, .35, verniz=.6), .03, r); D["n9"] = mais(moeda(r, "5¢", e=.24)); D["s9"] = mais(numero(r, "1 IN 9", (0, .95, 1.98), .34, "#ffffff", "#c8202c", 1.2))
    if nome == "canada":
        f = mais(vazio("band", (-.62, .35, 0), r)); cil("h", .025, 2.6, (-.30, 0, 1.3), mat("#d8dde6", .3, .8), pai=f, seg=12); D["pano"] = mais(vazio("pano", (-.28, 0, 2.18), f)); caixa("v1", (.22, .03, .62), (.11, 0, 0), mat("#f0283a", .7), 0, D["pano"]); caixa("b", (.40, .03, .62), (.42, 0, 0), mat("#ffffff", .7), 0, D["pano"]); caixa("v2", (.22, .03, .62), (.73, 0, 0), mat("#f0283a", .7), 0, D["pano"]); D["f"] = f
        for k in range(3): a = -math.pi / 2 + (k - 1) * .9; esfera("fo", .10, (.42 + .07 * C(a + math.pi / 2 + 1.57 * 0) * (k - 1), -.02, .03 + (.05 if k == 1 else 0)), mat("#f0283a", .7), (.8 if k == 1 else 1, .15, 1.3 if k == 1 else .7), D["pano"], 14)
        caixa("cabo_f", (.025, .03, .16), (.42, -.02, -.12), mat("#f0283a", .7), 0, D["pano"]); D["g"] = mais(vazio("gg", (0, 0, 0), r)); garrafa(D["g"], cheia=False, e=2.0)
        D["tam"] = mais(vazio("tab", (.62, -.30, 1.02), r)); caixa("t", (.66, .05, .40), (0, 0, 0), mat("#ffffff", .5), .03, D["tam"]); texto("tt", "TEST OVER", .095, (0, -.04, 0), mat("#d3122e", .5), prof=.012, pai=D["tam"], casa=True)
    if sala: D["a"] = gente(r, "#c8202c", None, "#f2bd94", "#ffffff", bigode=False); D["b"] = gente(r, "#2a3a66", None, "#f6c8a4", "#d3122e", careca=True); D["n"] = mais(moeda(r, "7½¢", e=.34 if nome == "pedido" else .40)); mexe += D["a"]["mexe"] + D["b"]["mexe"]; D["b2"] = bracos2(r, "#2a3a66", "#f6c8a4"); mexe += [o for q in D["b2"] for o in q]; [setattr(o, "scale", (0, 0, 0)) for q in D["b2"] for o in q]
    if nome == "nao": D["car"] = mais(vazio("car", (0, 0, 0), r)); caixa("c", (1.15, .05, .50), (0, 0, 0), mat("#d3122e", .5), .04, D["car"]); caixa("c2", (1.05, .06, .40), (0, 0, 0), mat("#ffffff", .5), .03, D["car"]); texto("n", "NO.", .34, (0, -.05, 0), mat("#d3122e", .5), prof=.02, pai=D["car"], casa=True)
    if nome == "fenda":
        D["u"] = mais(moeda(r, "1¢", e=.44, cor="#ee8a4c")); D["x"] = mais(vazio("x", (0, 0, 0), r)); [caixa("b", (.95, .05, .17), (0, 0, 0), mat("#ff2740", .4, emite=.5), .03, D["x"], (0, s * .785, 0)) for s in (-1, 1)]
        caixa("pp", (3.2, .3, 3.4), (0, .5, 1.1), mat(VERM, .25, verniz=1), .06, r); caixa("pc", (1.55, .2, 1.75), (0, .33, 1.05), mat("#d8dde6", .22, .85), .08, r); cil("fm", .42, .12, (0, .22, 1.15), mat("#ffd24a", .3, .6), (math.pi / 2, 0, 0), r, 56); caixa("ff", (.085, .16, .56), (0, .18, 1.15), mat("#1c1420", .7), .02, r); caixa("so", (1.2, .1, .22), (0, .22, .46), mat(CREME, .5), .03, r); texto("sot", "NICKELS ONLY", .125, (0, .155, .46), mat(VERM, .6), prof=.012, pai=r, casa=True); D["n"] = mais(moeda(r, "5¢", e=.50)); D["d"] = mais(moeda(r, "10¢", e=.42)); D["s"] = mais(moeda(r, "7½¢", e=.58))
    if nome == "fim": D["p5"] = mais(vazio("p5", (0, 0, 0), r)); caixa("pm", (.40, .03, .22), (0, 0, 0), mat("#ffffff", .4), .03, D["p5"]); texto("p", "5¢", .19, (0, -.022, 0), mat(VERM, .5), prof=.02, pai=D["p5"], casa=True); D["g"] = mais(garrafa(r, cheia=True, e=2.0))
    D["perto"] = e1; D["e2"] = e2
    r.dobra = [nome, D]; r.mexe2 = mexe


def anima(r, tl, d, q=0, ate=1):
    nome, D = r.dobra; u = tl / d; m = D.get("m"); p = D.get("p")
    def preco(v):
        for k, w in m["v"].items(): w.scale = (1, 1, 1) if k == v else (0, 0, 0)
    def em(o, x, y, z, e=None, rot=(0, 0, 0)):
        o.location = (x, y, z); o.rotation_euler = rot
        if e is not None: o.scale = (max(0, e),) * 3
    FX, FY, FZ = .53, .20, 1.06  # fenda na cena; a boca de saída fica em (.53, .2, .5)
    if m: m["g"].location = ((.46 if nome == "vazia" else .28) + .010 * S(tl * 55) * (nome in ("vazia", "suspiro", "niquel") and .10 < u < .24), .55, 0); preco("5¢")
    if nome == "vazia":  # já na mão: olha, vira de cabeça para baixo, sacode; cai uma gota só
        vira = sua((u - .44) / .16); em(D["n"], 0, 0, 0, 0); sac = S(tl * 24) * (.62 < u < .92); gx, gy, gz = -.08 + .02 * sac, -.52, 1.12 + .66 * vira + .03 * sac; em(D["g"], gx, gy, gz, 2.9, (0, .08 * S(tl * 5) * (1 - vira) + 3.05 * vira, 0)); mz = 1.36 + .22 * vira + .03 * sac; em(D["mao"], gx + .065, gy - .085, mz, 1.0)
        rm = 16; atua(p, -.44, .02, rm, tl, (.15, 0), (0, 0), (.06 - .22 * vira, 0, .22), susto=.30 if u < .44 else 1.0); p["bracos"][1].scale = (0, 0, 0); liga(D["br"], ombro(p, -.44, .02, rm, 1), (gx + .125, gy + .01, mz)); q_ = max(0, tl - .70 * d); em(D["gota"], gx, gy, max(.03, 1.14 - 4.5 * q_ * q_), 1 if q_ > 0 else 0)
    if nome == "antes":  # 1886: a garrafa no balcão, a moeda de 5 pula para o lado dela
        k = mola(max(0, tl + .15)); D["s2"].scale = (k,) * 3; em(D["g"], .38, .15, 1.02, 2.3); q_ = sua((u - .10) / .35); em(D["n"], .02 + .0 * q_, -.02, 1.24 + .55 * (1 - q_) + .10 * abs(S(tl * 9)) * (u > .45) * math.exp(-3 * max(0, tl - .45 * d)), .42, (0, 0, .4 * S(tl * 3))); atua(p, -.52, .95, 16, tl, (.2, 1.0 * (u > .3)), (0, 0), (0, 0, .2), cara="feliz")
    if nome == "plano":  # a ideia esperta: ergue a garrafa vazia e sorri de lado
        D["s2"].scale = (mola(max(0, tl + .15)),) * 3; gx, gy, gz = .20, -.68, 1.10 + .03 * S(tl * 5); em(D["g"], gx, gy, gz, 2.6, (0, .14 * S(tl * 4), 0)); em(D["mao"], gx + .060, gy - .080, gz + .22, 1.0); rm = 10; atua(D["a"], -.40, -.26, rm, tl, (1.9 + .1 * S(tl * 12), 0), (-.1, 0), (0, .10, .30 - .55 * sua((u - .5) / .15)), cara="esperto"); D["a"]["bracos"][1].scale = (0, 0, 0); liga(D["br"], ombro(D["a"], -.40, -.26, rm, 1), (gx + .10, gy + .01, gz + .22))
    if nome == "anos":  # os anos viram e o preço não muda
        i = min(5, int(u * 9)); [setattr(a, "scale", ((1 + .15 * math.exp(-8 * ((u * 9) % 1))) if k == i else 0,) * 3) for k, a in enumerate(D["ano"])]; em(D["g"], 0, 0, -5, 0); m["preco"].scale = (1.5 + .06 * S(tl * 6),) * 3
    if nome == "niquel":
        k = sua(u / .28); em(D["n"], -.05 + .58 * k, -.1 + .28 * k, 1.02 + .04 * k, .13 if k < .98 else 0); c_ = sua((u - .42) / .2); em(D["g"], .53 - .50 * c_, .12 - .45 * c_, .46 + .75 * c_, 1.7 if u > .36 else 0); atua(p, -.45, .0, 20, tl, (.1, 1.5), (0, 0), (0, 0, .1), fala=u > .7)
    if nome == "seis":  # uma moeda de 5 e uma de 1 tentam entrar juntas; não cabe
        k = mola(max(0, tl + .15)); nao_ = u > .62; preco("-"); D["s6"].scale = (k * (1 + .05 * S(tl * 8)),) * 3; D["s6"].rotation_euler = (0, .04 * S(tl * 5), 0); atua(D["p"], -.46, -.20, 24, tl, (1.5, 1.5) if not nao_ else (.5, .5), (0, 0) if not nao_ else (.5, .5), (0, 0, .15 if not nao_ else .30 * S(tl * 9)), cara="feliz" if not nao_ else "triste", susto=0)
        q_ = max(0, tl - .62 * d); cai_ = 5 * q_ * q_; h1, h2 = (-.58, -.64, 1.12 + .03 * S(tl * 6)), (-.20, -.62, 1.10 + .03 * S(tl * 6 + 1)); pega(D["p"], D["b2"], -.46, -.20, 24, (h1, h2)); em(D["n"], -.55, -.70, max(.14, h1[2] + .13 - cai_), .28); em(D["u"], -.19, -.70, max(.11, h2[2] + .11 - cai_), .22); em(D["x"], .28, -.18, 1.54, mola(max(0, tl - .62 * d)) * 1.15)
        m["g"].location = (.28 + .02 * S(tl * 60) * (.48 < u < .60), .55, 0)
    if nome == "dez":  # o preço vira 10 e os dois fregueses levam um susto
        t_d = .02 * d; preco("10¢" if tl > t_d else "5¢"); e = 1 + .5 * math.exp(-max(0, tl - t_d) * 5) * (tl > t_d); m["preco"].scale = (e * 1.25,) * 3; s = 1.0 * (u > .06)
        atua(D["ps"][0], -.52, -.35, 30, tl, (.2 + 2.3 * s, .2 + 2.3 * s), (.3, .3), (0, 0, .3 - .3 * s), susto=s, z=.10 * abs(S(max(0, tl - .06 * d) * 9)) * math.exp(-3 * max(0, tl - .06 * d)) * s); atua(D["ps"][1], .82, -.55, -28, tl + 1, (.2, .2 + 1.9 * s), (.1, .3), (0, 0, -.2), susto=s)
        if not D["perto"]: z_ = D["ps"][0]["g"].location[2]; k_ = sua((u - .06) / .10); pega(D["ps"][0], D["b2"], -.52, -.35, 20, ((-.74, -.50 + .04 * k_, .85 + .70 * k_ + z_), (-.28, -.54 + .04 * k_, .85 + .70 * k_ + z_))); D["ps"][0]["g"].rotation_euler = (0, 0, math.radians(20))
        if D["perto"]: m["preco"].scale = (1.9 + .10 * S(tl * 7),) * 3; D["ps"][1]["g"].scale = (0, 0, 0); g_ = .10 * S(tl * 9); atua(D["ps"][0], -.36, -.30, 24, tl, (0, 0), (0, 0), (0, 0, -.10 + g_), susto=1.0); pega(D["ps"][0], D["b2"], -.36, -.30, 24, ((-.60, -.40, 1.55), (-.14, -.44, 1.55)))
    if nome == "nove":  # nove garrafas no balcão; a moeda passa por cima e a última fica vazia
        for k, (a, b) in enumerate(D["gs"]): x, y = -.48 + .24 * (k % 5) + .12 * (k // 5), -.05 + .36 * (k // 5); v = k == 2 and u > .58; e = mola(max(0, tl + .45 - k * .05)) * 1.75;  em(a, x, y, .97, 0 if v else e); em(b, x, y, .97 + .10 * abs(S(max(0, tl - .58 * d) * 10)) * math.exp(-4 * max(0, tl - .58 * d)), e * 1.12 if v else 0)
        i = min(8, int(max(0, u - .08) / .055)); j = (0, 1, 3, 4, 5, 6, 7, 8, 2)[i]; D["s9"].scale = (mola(max(0, tl + .15)) * (1 + .12 * (.56 < u < .75) * abs(S(tl * 12))),) * 3; x = -.48 + .24 * (j % 5) + .12 * (j // 5); em(D["n9"], x, -.12 + .30 * (j // 5), 1.62 + .05 * abs(S(tl * 14)), .24, (0, 0, 0))
    if nome == "suspiro":  # puxa a vazia, olha triste, suspira; outra moeda; sai a cheia e ele fica bravo
        B_ = (.53, .10, .46); M_ = (.10, -.42, 1.06); k = sua((u - .01) / .12); c2 = sua((u - .80) / .12); larga = sua((u - .50) / .08); pos = lambda q: tuple(B_[i] + (M_[i] - B_[i]) * q for i in range(3)); a_, b_ = pos(k), pos(c2)
        em(D["g"], a_[0] - .55 * larga, a_[1] - .2 * larga, max(.02, a_[2] - 1.04 * larga), 2.3 if u < .80 else 2.3, (0, .10 * S(tl * 6) * (u < .5) + 1.45 * larga, 0)); em(D["g2"], *b_, 2.3 if u > .78 else 0); n_ = sua((u - .60) / .13); alvo = a_ if u < .50 else b_ if u > .79 else (.02 + .46 * n_, -.20 + .36 * n_, 1.04); em(D["n"], alvo[0] + .06, alvo[1] - .03, alvo[2] + .02, .16 if .56 < u < .745 else 0)
        mx = (alvo[0] + .08, alvo[1] - .07, alvo[2] + (.20 if u < .50 or u > .79 else 0)); em(D["mao"], *mx, 1.0); rm = 18; sus = .22 * S(min(1, max(0, (u - .26) / .22)) * math.pi); atua(p, -.46, .0, rm, tl, (.1, 0), (0, 0), (.16 + .9 * sus if u < .55 else 0, 0, .30 if u < .55 else .1), cara="triste" if u < .55 else "bravo", susto=.5 if u < .10 else 0, z=-.05 * sus); p["bracos"][1].scale = (0, 0, 0); liga(D["br"], ombro(p, -.46, .0, rm, 1), (mx[0] + .03, mx[1] + .04, mx[2]))
    if nome == "canada":
        D["pano"].rotation_euler = (0, .03 * S(tl * 4), .18 * S(tl * 5)); D["f"].scale = (1, 1, 1); em(D["g"], .0 + .02 * S(tl * 30) * (u < .5), -.45, .02, 1.6, (0, 0, 0)); em(D["tam"], .14, -.50, 1.12 + 1.2 * (1 - mola(max(0, tl - .40 * d))), 1.25 if u > .38 else 0, (0, .06 * S(tl * 5) * (u < .8), 0))
    if nome == "pedido":  # o chefe da bebida mostra a moeda nova para o amigo presidente
        k = mola(max(0, tl - .18 * d)); atua(D["a"], -.52, -.25, 32, tl, (.15, 2.05), (0, .1), (0, 0, .25), fala=True, cara="feliz"); atua(D["b"], .55, .95, -12, tl + 1, (.9, .3 + .5 * (u > .6)), (0, 0), (0, .12 * (u > .6), -.25), susto=.6 * (u > .25)); em(D["n"], -.10, -.62, 1.72 + .03 * S(tl * 4), .36 * k, (0, 0, .5 * S(tl * 2.2)))
    if nome == "pedido" and not D["perto"]: [setattr(o, "scale", (0, 0, 0)) for q_ in D["b2"] for o in q_]
    if nome == "nao": [setattr(o, "scale", (0, 0, 0)) for q_ in D["b2"] for o in q_]
    if nome == "pedido" and D["perto"]:  # o presidente pega a moeda estranha, olha de um lado, olha do outro
        D["a"]["g"].scale = (0, 0, 0); cz = .03 * S(tl * 4); atua(D["b"], .06, .84, -6, tl + 1, (0, 0), (0, 0), (.10, .10 * S(tl * 2.5), .42), susto=.45, cara="calmo"); pega(D["b"], D["b2"], .06, .84, -6, ((-.30, .46, 1.34 + cz), (.44, .62, 1.05))); em(D["n"], -.28, .36, 1.60 + cz, .46, (0, 0, .55 * S(tl * 3.2)))
    if nome == "nao":
        k = max(0, tl - .22 * d); ca = mola(k); atua(D["b"], .45, .95, -10, tl, (1.9, .6), (0, .1), (0, 0, .25 * S(tl * 9) * (u > .25)), fala=u < .5); atua(D["a"], -.55, -.25, 30, tl, (.1, .2), (0, 0), (.35 * (u > .4), 0, .2), susto=.7 * (u > .25)); em(D["car"], .16, -.30, 1.60 + .9 * (1 - ca), 1 if k > 0 else 0, (0, -.10, 0)); em(D["n"], -.25, -.60, max(.20, 1.35 - 6 * max(0, tl - .34 * d) ** 2), .34, (0, 0, tl * 5 if .34 < u < .7 else .4))
    if nome == "fim":  # a placa de 5 centavos solta de um prego, balança e despenca; só então aparece o 10
        t_ = tl - .12 * d; g_ = (1.1 * (1 - math.exp(-5 * t_) * C(9 * t_))) if t_ > 0 else 0; cai = max(0, tl - .46 * d); z5 = 1.28 - .03 * g_ - 5 * cai * cai; preco("10¢" if z5 < .9 else "-"); m["preco"].scale = ((1.5 if z5 < .9 else 0),) * 3; em(D["p5"], .28, .10 - .25 * min(1, cai * 4), max(.16, z5), 1.5, (0, g_ + cai * 4 * (z5 > .16), 0)); em(D["g"], 0, 0, -5, 0)
    if nome == "fenda":
        zz = (D["n"], D["d"], D["s"], D["u"], D["x"]); [setattr(z, "scale", (0, 0, 0)) for z in zz]
        if D["perto"]:  # só a de 5 entra: uma atrás da outra
            v_ = (u * 2.0) % 1; k = sua(v_ / .5); em(D["n"], -.55 * (1 - k), -.32 + .58 * sua((v_ - .6) / .34), 1.15, .47 if v_ < .96 else 0, (0, 0, .25 + 1.20 * k))
        elif D["e2"]:  # a de 5 entra, a de 1 bate e volta: X
            k = sua(u / .24); em(D["n"], -.50 * (1 - k) - .06, -.32 + .58 * sua((u - .26) / .14), 1.20, .62 if u < .40 else 0, (0, 0, 1.3 * k)); b = (u - .10) / .30; q_ = abs(S(max(0, b) * 4.2)) * math.exp(-1.0 * max(0, b)); em(D["u"], .62 - .46 * q_, -.34, .98 + .05 * S(tl * 7), .56, (0, .25 * S(tl * 13), .3 * S(tl * 5))); em(D["x"], .0, -.55, 1.15, mola(max(0, tl - .50 * d)) * 1.0)
        else:  # a de 7½ bate, grande demais, três vezes; cai; a de 5 escorrega para dentro
            b = abs(S(min(1, u / .34) * 2 * math.pi)); sai = sua((u - .34) / .12); em(D["s"], .12 * sai + .05 * S(tl * 40) * (b > .9), -.72 + .38 * b * (1 - sai), 1.15 + .60 * sai, .86 - .24 * sai, (0, .12 * S(tl * 6), 1.15 * (1 - sai))); em(D["x"], .30, -.80, 1.58, .26 * mola(max(0, tl - .46 * d)) if u > .46 else 0); k = sua((u - .36) / .14); g5 = sua((u - .50) / .08); em(D["n"], -.60 * (1 - k) - .24 * (1 - g5), -.40 + .58 * sua((u - .60) / .30), 1.15, .47 if u > .34 else 0, (0, 0, .15 + 1.15 * g5))

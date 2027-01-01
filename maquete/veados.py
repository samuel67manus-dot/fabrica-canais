"""veados.py: a floresta cortada por uma cerca que já não existe (canal mind-bugs). Um mundo só, em metros; cada plano pede uma cena pelo nome ('rotulo')."""
import math, random
import numpy as np
from kit import mat, caixa, esfera, cil, tubo, texto, vazio, torno
from dobra import juntas
import maquina_cola as MC
S, C = math.sin, math.cos
sua = lambda k: max(0, min(1, k)) ** 2 * (3 - 2 * max(0, min(1, k)))
def mola(t): return 1 - math.exp(-7 * t) * C(13 * t) if t > 0 else 0


def veado(pai, nome="veado", chifre=False, filhote=False, colar=False):
    """corça de brinquedo, 1 m de altura; olha para +x. patas[4], cabeça e rabo mexem"""
    g = vazio(nome, (0, 0, 0), pai); Pe, Cl, Ca, Br, Pr = mat("#c8743a" if not filhote else "#d98a4a", .75), mat("#ffe6c4", .8), mat("#4a2a1c", .5), mat("#ffffff", .25, verniz=1), mat("#1a1018", .2, verniz=1)
    esfera("corpo", .24, (0, 0, .74), Pe, (1.55, .78, .86), g, 36); esfera("barriga", .19, (.02, 0, .66), Cl, (1.5, .72, .75), g, 28); esfera("anca", .20, (-.24, 0, .76), Pe, (1, .85, 1), g, 28); r_ = vazio("rabo", (-.42, 0, .84), g); esfera("r", .075, (-.02, 0, .01), Cl, (.8, .7, 1.25), r_, 18)
    if filhote:
        rd = random.Random(4)
        for _ in range(16): a, x = rd.uniform(-.2, 1.0), rd.uniform(-.34, .22); esfera("pinta", .020, (x, -.17 * C(a) * (1 - .6 * abs(x)), .76 + .17 * S(a)), Cl, (1, .5, 1), g, 10)
    ps = []
    for x, y in ((.20, -.10), (.20, .10), (-.27, -.10), (-.27, .10)):
        p = vazio("pata", (x, y, .62), g); tubo("perna", [(0, 0, .05), (.01 if x > 0 else -.03, 0, -.26), (0, 0, -.55)], .042, Pe, p, lados=12); esfera("casco", .052, (.012, 0, -.585), Ca, (1.2, .95, .7), p, 16); ps.append(p)
    h = vazio("cab", (.30, 0, .88), g); tubo("pescoco", [(-.08, 0, -.10), (.02, 0, .08), (.07, 0, .26)], .095, Pe, h, lados=18); esfera("peito", .09, (.02, 0, .0), Cl, (.8, .8, 1.5), h, 20)
    c = vazio("c", (.09, 0, .34), h); esfera("cabeca", .145, (0, 0, .02), Pe, (1.05, .95, 1), c, 32); torno("foc", [(0, 0), (.060, .01), (.072, .10), (.098, .22), (.10, .26), (0, .27)], Pe, (.315, 0, -.055), (0, -1.50, 0), c, 24); esfera("queixo", .062, (.235, 0, -.085), Cl, (1.35, .9, .55), c, 20); esfera("nariz", .042, (.325, 0, -.040), Pr, (.8, 1.15, .9), c, 18); pl_ = vazio("pelo", (0, 0, 0), g); [cil("esp", .030, .16, (-.34 + k * .085, (k % 3 - 1) * .07, .98 - .012 * abs(k - 4)), Pe, (0, -.25, 0), pl_, 8, r2=.002) for k in range(9)]
    ol, pus, sob = [], [], []; bo_ = vazio("bo", (.265, 0, -.098), c); esfera("bb", .060, (0, 0, -.018), mat("#5a1226", .5), (1.15, 1.05, .9), bo_, 22); esfera("lg", .036, (.030, 0, -.040), mat("#ff6b86", .5), (1.1, .9, .5), bo_, 14); fe_ = vazio("fe", (.245, 0, -.082), c); tubo("sm", [(.060, -.055, .016), (-.02, -.078, -.020), (-.085, -.082, .010)], .010, Ca, fe_, lados=8); tubo("sm", [(.060, .055, .016), (-.02, .078, -.020), (-.085, .082, .010)], .010, Ca, fe_, lados=8)
    for s in (-1, 1):
        o = vazio("olho", (.075, s * .098, .062), c); ol.append(o); esfera("b", .050, (0, 0, 0), Br, (.9, .8, 1.15), o, 24); pu = vazio("pu", (.018, s * .020, 0), o); esfera("p", .034, (0, 0, 0), Pr, (.8, .8, 1.1), pu, 20); pus.append(pu); so_ = vazio("so", (.085, s * .105, .135), c); tubo("sb", [(-.045, 0, 0), (0, s * .012, .012), (.045, 0, .004)], .011, Ca, so_, lados=8); sob.append(so_); esfera("g", .010, (.040, s * .034, .016), Br, pai=o, seg=10)
        q = vazio("orelha", (-.05, s * .09, .12), c); w_ = vazio("w", (-.02, s * .02, .01), q); w_.rotation_euler = (s * -.95, 0, 0); esfera("o", .085, (0, 0, .13), Pe, (.38, .68, 1.75), w_, 24); esfera("i", .060, (.022, 0, .13), mat("#ffc9b8", .8), (.28, .62, 1.75), w_, 20); ol.append(q)
        if chifre:
            H_ = mat("#9a6a40", .6); tubo("ch", [(-.02, s * .05, .12), (-.10, s * .15, .26), (-.08, s * .25, .42), (.02, s * .26, .60)], .026, H_, c, lados=10, fim=.45)
            for p0, p1, p2 in (((-.07, s * .11, .20), (.05, s * .13, .25), (.10, s * .14, .36)), ((-.10, s * .19, .33), (.03, s * .24, .36), (.10, s * .27, .46)), ((-.08, s * .25, .42), (-.14, s * .32, .50), (-.13, s * .33, .60))): tubo("ch2", [p0, p1, p2], .018, H_, c, lados=8, fim=.4)
    if colar: tubo("colar", [(.02 + .11 * C(a), .11 * S(a), .10 + .05 * C(a)) for a in np.linspace(0, 6.283, 20)], .022, mat("#1f6fe0", .4), h, True, lados=10); luz = vazio("luz", (.13, 0, .10), h); caixa("gps", (.07, .09, .08), (-.01, 0, .0), mat("#1a2a50", .4), .02, h); luz.location = (.15, 0, .13); esfera("l", .032, (0, 0, 0), mat("#ff3a3a", .3, emite=2.5), pai=luz, seg=14)
    else: luz = None
    if filhote: g.scale = (.62,) * 3
    return dict(boca=bo_, feliz=fe_, pup=pus, sob=sob, pelo=pl_, g=g, patas=ps, cab=h, c=c, rabo=r_, olhos=ol, luz=luz, esc=.62 if filhote else 1, mexe=[bo_, fe_, *pus, *sob, g, pl_, *ps, h, c, r_, *ol, *([luz] if luz else [])])


def poe(v, x, y, rumo=0, anda=0, cab=0, vira=0, t=0, pula=0, treme=0, grande=1, sobe_pata=0, dz=0, pelo=0, cara=None, duro=0):
    """anda = passos por segundo x t (fase); cab = cabeça para baixo (+) ou para cima (-); vira = olha para a câmera (1)"""
    e = v["esc"] * grande * .80; g = v["g"]; rumo = -24 if rumo == 0 else rumo; g.scale = (e,) * 3; g.location = (x + .012 * treme * S(t * 61), y, dz + pula + .03 * e * abs(S(anda * math.pi)) * (1 if anda else 0)); g.rotation_euler = (0, 0, math.radians(rumo))
    for k, p in enumerate(v["patas"]): p.rotation_euler = (0, (.48 * S(anda * math.pi + (0, math.pi, math.pi, 0)[k])) if anda else 0, 0)
    v["pelo"].scale = (1, 1, 1) if pelo else (0, 0, 0)
    if sobe_pata: v["patas"][0].rotation_euler = (0, -.9 * sobe_pata, 0)
    v["cab"].rotation_euler = (0, cab + .04 * S(t * 3.1), -vira * .55); v["c"].rotation_euler = (0, -cab * .5 + .05 * S(t * 2.3), -vira * .75); v["rabo"].rotation_euler = (0, .3 * S(t * 9) if not treme else -1.3, 0)
    for k, o in enumerate(v["olhos"]):
        if k % 2 == 0: o.scale = (1, 1, .08) if (t * .43 + .1) % 1 < .045 else (1, 1, 1 + .25 * (treme > 0))
        else: o.rotation_euler = (.25 * S(t * 5 + k) * ((t * .7) % 1 < .2), 0, 0)
    cara = cara or ("susto" if treme else "calmo"); gr = {"susto": 1.32, "medo": 1.18, "feliz": 1.0, "calmo": 1.0, "choque": 1.50}[cara]; pp = {"susto": .62, "medo": .75, "feliz": 1.15, "calmo": 1.0, "choque": .30}[cara]; ab = {"susto": .85, "medo": .0, "feliz": 0, "calmo": 0, "choque": 1.45}[cara]
    for k, o in enumerate(v["olhos"]):
        if k % 2 == 0: z_ = o.scale[2]; o.scale = (gr, gr, gr if z_ > .5 else .08)
    for q_ in v["pup"]: q_.scale = (pp,) * 3
    for k, q_ in enumerate(v["sob"]): q_.rotation_euler = (0, {"susto": .1, "medo": .45, "feliz": -.15, "calmo": 0, "choque": .1}[cara], 0); q_.location = (.085, (-1, 1)[k] * .105, .135 + {"susto": .035, "medo": .02, "feliz": .018, "calmo": 0, "choque": .05}[cara])
    v["boca"].scale = (ab * (1 + .12 * S(t * 23)),) * 3; v["feliz"].scale = (1, 1, 1) if cara == "feliz" else (0, 0, 0)
    if duro:
        for k, p in enumerate(v["patas"]): p.rotation_euler = ((-.35, .35, -.35, .35)[k] * duro, (-.75, -.75, .75, .75)[k] * duro, 0)
    fr_ = abs(rumo + 88) < 12  # de frente para quem assiste: os olhos vêm para a frente da cara
    for k, o in enumerate(v["olhos"]):
        if k % 2 == 0: sg = (-1, 1)[k // 2]; o.location = (.112, sg * .074, .066) if fr_ else (.075, sg * .098, .062)
    for k, q_ in enumerate(v["pup"]): q_.location = (.047 - .018 * pp, (-1, 1)[k] * -.004, 0) if fr_ else (.018, (-1, 1)[k] * .020, 0)
    if fr_:
        for k, q_ in enumerate(v["sob"]): q_.location = (.122, (-1, 1)[k] * .080, q_.location[2] + .004); q_.rotation_euler = (0, 0, math.pi / 2)
    if v["luz"]: v["luz"].scale = (1, 1, 1) if t % .5 < .28 else (.15,) * 3


def _cerca(pai, x, cor="#aab4c8", fantasma=False):
    """20 m de cerca elétrica ao longo de y, 1,9 m de altura"""
    g = vazio("cerca", (x, 0, 0), pai); P = mat("#8fe6ff", .4, emite=1.0, alfa=.38) if fantasma else mat("#e9eef8", .7); W_ = mat("#c8f4ff", .3, emite=1.5, alfa=.50) if fantasma else mat(cor, .3, .7); I = mat("#8a5a2c", .4)
    juntas("poste", [(0, y, 0, .11, .11, 1.95) for y in np.arange(-3.4, 13, 1.7)], P, g); juntas("fio", [(-.07, 4.6, z, .020, 16.6, .020) for z in (.35, .65, .95, 1.25, 1.55, 1.85)], W_, g)
    if not fantasma: juntas("isol", [(-.06, y, z - .03, .07, .09, .08) for y in np.arange(-3.4, 13, 1.7) for z in (.35, .65, .95, 1.25, 1.55, 1.85)], I, g); juntas("farpa", [(-.07, y, z - .025, .07, .012, .07) for y in np.arange(-3.3, 12, .55) for z in (.65, 1.25, 1.85)], W_, g)
    return g


def _balao(pai, e=1.0):
    """balão de pensamento com a cerca dentro: a cerca só existe na cabeça de quem parou"""
    g = vazio("bal", (0, 0, 0), pai); B = mat("#ffffff", .9, emite=.25); [esfera("nv", q, (x, .10, z), B, (1, .35, 1), g, 24) for x, z, q in ((0, 0, .33), (-.30, -.03, .25), (.30, -.02, .26), (-.16, .17, .25), (.17, .18, .26), (-.14, -.16, .22), (.17, -.16, .22))]; esfera("b1", .085, (-.24, .10, -.43), B, (1, .5, 1), g, 16); esfera("b2", .050, (-.31, .10, -.58), B, (1, .5, 1), g, 14)
    P, W_ = mat("#5a6478", .6), mat("#2a3044", .4); [caixa("pp", (.050, .05, .42), (x, -.06, 0), P, .008, g) for x in (-.30, -.10, .10, .30)]; [caixa("ff", (.74, .03, .022), (0, -.09, z), W_, 0, g) for z in (-.11, .01, .13)]
    tubo("rz", [(.03, -.13, .24), (-.06, -.13, .05), (.05, -.13, .03), (-.03, -.13, -.20)], .026, mat("#ffb800", .3, emite=1.6), g, lados=6, passos=1); g.scale = (e,) * 3; return g


def _pegadas(pai, cor):
    """dezenas de trilhas de casco que chegam à mesma linha e dão meia-volta; do outro lado, chão sem pisada"""
    rd, cs = random.Random(12), []
    for k in range(9):
        y = -1.15 + k * .66; x0 = -3.2; n = 12; fim = -.10 - rd.uniform(0, .05)
        for i in range(n): x = x0 + (fim - x0) * i / (n - 1); cs += [(x, y + .05 * (i % 2) + .05 * S(x * 2 + k), .006, .075, .042, .012)]
        for i in range(5): a = -1.2 + i * .6; cs.append((fim - .10 + .12 * C(a), y + .14 + .12 * S(a), .006, .07, .05, .012))
        for i in range(n): x = fim - .12 - (fim - x0) * i / (n - 1); cs.append((x, y + .24 + .04 * (i % 2), .006, .075, .042, .012))
    juntas("peg", cs, mat(cor, .95), pai)


def _raio(pai):
    g = vazio("raio", (0, 0, 0), pai); A = mat("#fff27a", .3, emite=3); rd = random.Random(1)
    for k in range(7): a = k * .9; pts = [(0, 0, 0)]; [pts.append((pts[-1][0] + .13 * C(a) + rd.uniform(-.06, .06), pts[-1][1] - .03, pts[-1][2] + .13 * S(a) + rd.uniform(-.06, .06))) for _ in range(4)]; tubo("z", pts, .016, A, g, lados=6, passos=1)
    esfera("n", .08, (0, 0, 0), mat("#ffffff", .3, emite=3), pai=g, seg=14); return g


def _placa(pai, s, sub, pos, cor="#1f3f8f", larg=1.5):
    g = vazio("placa", pos, pai); caixa("poste", (.09, .07, 1.2), (0, .06, -.75), mat("#8a5a34", .8, tex="madeira"), .01, g); caixa("m", (larg + .1, .08, .78), (0, .02, 0), mat("#ffffff", .5), .05, g); caixa("f", (larg, .1, .68), (0, 0, 0), mat(cor, .6), .04, g)
    texto("s", sub, .20 if len(sub) < 11 else .17, (0, -.06, .20), mat("#ffe08a", .5, emite=.2), prof=.02, pai=g, casa=True); texto("n", s, .40 if len(s) < 6 else .32, (0, -.06, -.09), mat("#ffffff", .5, emite=.25), prof=.025, pai=g, casa=True); return g


ANO = {"gps": ("#d9b45a", "#e6c46a", "#e0762a", "#c8502a"), "idade": ("#d9b45a", "#e6c46a", "#e0762a", "#e8a02e"), "filha": ("#eef4ff", "#e2ecfc", "#2f7a6a", "#3a8a78"), "final": ("#eef4ff", "#e2ecfc", "#2f7a6a", "#3a8a78")}  # outono e inverno: os anos passam e a linha fica
CENAS = ("casa", "voce", "para", "pata", "tres", "choque", "cai", "gps", "idade", "mae", "filha", "final")


def _guarda(pai, cor, e=1.0):
    """guarda-chuva: fechado (pano enrolado) e aberto; a ponta para cima, o cabo na origem"""
    g = vazio("gc", (0, 0, 0), pai); K = mat("#3a2a20", .5); cil("h", .014, .95, (0, 0, .33), K, pai=g, seg=12); tubo("cabo", [(0, 0, -.12), (0, 0, -.19), (.05, 0, -.22), (.09, 0, -.17)], .018, K, g, lados=10); fc, ab = vazio("fc", (0, 0, .26), g), vazio("ab", (0, 0, .60), g)
    torno("f", [(0, .54), (.018, .52), (.055, .10), (.045, .0), (0, .0)], mat(cor, .7), pai=fc, seg=18); P = [(0, .22), (.20, .19), (.40, .09), (.52, -.05), (.50, -.05), (.39, .07), (0, .20)]; torno("a", P, mat(cor, .7), pai=ab, seg=8); [tubo("v", [(0, 0, .225), (.40 * C(a), .40 * S(a), .095), (.53 * C(a), .53 * S(a), -.05)], .008, mat("#ffffff", .6), ab, lados=6) for a in np.arange(0, 6.2, 6.2832 / 8)]
    g.scale = (e,) * 3; return g, fc, ab


def _casa(r, estrago):
    """sala com janela de chuva; o adulto quase abre o guarda-chuva, a cerca de luz acende em volta e ele fecha; a criança faz igual"""
    D, mexe = {"e": estrago}, []; caixa("chao", (12, 9, .06), (0, 2, -.025), mat("#d9a066", .7, tex="madeira"), 0, r); caixa("parede", (12, .2, 6), (0, 1.9, 3), mat("#ff9db0", .85), 0, r); caixa("rod", (12, .3, .22), (0, 1.84, .11), mat("#ffffff", .7), .02, r); cil("tapete", 1.15, .03, (-.1, -.1, .02), mat("#7a5fd0", .9), pai=r, seg=48)
    caixa("jm", (1.5, .12, 1.5), (.75, 1.78, 1.85), mat("#ffffff", .6), .03, r); caixa("jv", (1.34, .14, 1.34), (.75, 1.77, 1.85), mat("#5f86b8", .25, emite=.35), .01, r); caixa("jc", (.06, .16, 1.34), (.75, 1.76, 1.85), mat("#ffffff", .6), .01, r); caixa("jc", (1.34, .16, .06), (.75, 1.76, 1.85), mat("#ffffff", .6), .01, r); D["ch"] = [caixa("gota", (.012, .01, .12), (0, 0, 0), mat("#dff4ff", .3, emite=.7), 0, r, (0, .15, 0)) for _ in range(26)]; mexe += D["ch"]
    caixa("porta", (.95, .1, 2.15), (-1.05, 1.8, 1.07), mat("#3f9fc8", .6), .03, r); esfera("mac", .045, (-.70, 1.70, 1.05), mat("#ffd24a", .3, .6), pai=r, seg=14)
    D["pai"], D["fi"] = MC.gente(r, "#8a4fd0", None, "#c98a5c"), MC.gente(r, "#2f7fe0", None, "#c98a5c"); [esfera("coque", q, p_, mat("#5a3420", .8), (1, 1, 1), D["pai"]["cab"], 18) for q, p_ in ((.11, (0, .10, .43)), (.10, (-.19, .08, .02)), (.10, (.19, .08, .02)))]; D["bm"], D["mm"] = vazio("bm", (0, 0, 0), r), vazio("mm", (0, 0, 0), r); cil("b", .058, 1, (0, 0, .5), mat("#8a4fd0", .7), pai=D["bm"], seg=16); esfera("m", .070, (0, 0, 0), mat("#c98a5c", .6), pai=D["mm"], seg=18); mexe += [D["bm"], D["mm"]]; mexe += D["pai"]["mexe"] + D["fi"]["mexe"]; D["g1"], D["g2"] = _guarda(r, "#e8352e"), _guarda(r, "#3ac47a", .62); mexe += [*D["g1"], *D["g2"]]
    D["bal"] = [_balao(r)]; mexe += D["bal"]; D["v"] = veado(r, filhote=True); mexe += D["v"]["mexe"]; D["luz"] = mais = vazio("cl", (0, 0, 0), r); mexe.append(mais); Q = mat("#8fe6ff", .4, emite=1.0, alfa=.38); W_ = mat("#c8f4ff", .3, emite=1.5, alfa=.5)
    for x in np.arange(-1.35, 1.4, .54): caixa("pc", (.06, .06, 1.9), (x, .95, .95), Q, 0, mais)
    for z in (.45, .95, 1.45): caixa("fc", (2.9, .02, .025), (0, .95, z), W_, 0, mais)
    r.dobra = ["casa", D]; r.mexe2 = mexe


def mundo(r, c, nome=None, estrago=0):
    if nome == "casa": return _casa(r, estrago)
    nome = nome if nome in CENAS else "para"; rd = random.Random(9); mexe, D = [], {}; antigo = nome in ("tres", "choque")
    juntas("chao", [(-60, 40, -.05, 120, 120, .056)], mat("#9fb0a8" if antigo else ANO[nome][0] if nome in ANO else "#9be36a", .95, tex="neve"), r); juntas("chao2", [(60, 40, -.05, 120, 120, .056)], mat("#aab8b0" if antigo else (ANO[nome][0] if nome in ANO else "#9be36a") if nome in ("para", "filha", "final") else ANO[nome][1] if nome in ANO else "#b6f07a", .95, tex="neve"), r)
    V1, V2 = ("#2f9a5a", "#3fb56a") if not antigo else ("#3f6a62", "#4a7a70")
    if nome in ANO: V1, V2 = ANO[nome][2:]
    frio = nome in ("filha", "final")
    for k in range(46):  # pinheiros dos dois lados e no fundo, com o corredor da cerca limpo
        s = -1 if k % 2 else 1; x, y = s * rd.uniform(1.5, 9), rd.uniform(3.6, 17); e = rd.uniform(1.5, 2.7)
        cil("tr", .10 * e, .6 * e, (x, y, .3 * e), mat("#7a4a2a", .85), pai=r, seg=10)
        for j in range(3):
            cil("pi", (.62 - j * .15) * e, .78 * e, (x, y, (.78 + j * .46) * e), mat(V1 if k % 3 else V2, .9), pai=r, seg=18, r2=0)
            if frio: cil("ne", (.62 - j * .15) * e * .66, .52 * e, (x, y, (.93 + j * .46) * e), mat("#ffffff", .8), pai=r, seg=18, r2=0)
    for _ in range(60):
        x, y = rd.uniform(-3.4, 3.4), rd.uniform(-1.6, 3.4)
        if (x < .12 if nome not in ("para", "filha", "final") else y > -.05) and nome not in ("tres", "choque", "cai", "idade"): continue
        if antigo or frio: esfera("pedra", rd.uniform(.03, .07), (x, y, .01), mat("#b8c2c8", .9), (1.2, 1, .6), r, 10)
        else: cil("h", .010, .14, (x, y, .07), mat("#4fae4a", .8), pai=r, seg=6); esfera("fl", .045, (x, y, .15), mat(rd.choice(("#ffffff", "#ffd84a", "#ff8fb0", "#b79bff")), .7), (1, 1, .6), r, 12)
    if not antigo and nome != "cai" and not frio:  # do outro lado, morangos enormes: o que ela quer
        for x, y, e in (((-.36, -.50, 1.25), (.40, -.62, 1.3)) if nome == "para" else ((.30, -.15, 1.05), (.34, .95, 1), (.60, 1.9, 1.1))):
            m = vazio("mor", (x, y, 0), r); m.scale = (e,) * 3; torno("m", [(0, .02), (.08, .06), (.15, .18), (.14, .27), (.06, .31), (0, .31)], mat("#ff2f45", .35, verniz=.8), pai=m, seg=26)
            for k in range(5): esfera("f", .07, (.07 * C(k * 1.257), .07 * S(k * 1.257), .315), mat("#3aa84a", .7), (1.1, .6, .25), m, 12)
            for k in range(18): a, z = k * 2.4, .08 + (k % 6) * .035; q = float(np.interp(z, [.02, .06, .18, .27, .31], [0, .08, .15, .14, .06])); esfera("s", .008, (q * C(a), q * S(a), z), mat("#ffe08a", .5), pai=m, seg=6)
    if nome in ("tres", "choque"): D["cercas"] = [_cerca(r, x) for x in ((0, .9, 1.8) if nome == "tres" else (0, .9, 1.8))]; mexe += D["cercas"]
    if nome == "cai": D["cercas"] = [_cerca(r, x) for x in (0, .9, 1.8)]; mexe += D["cercas"]
    if nome in ("voce", "para", "pata", "gps", "mae", "filha", "final"): qg = vazio("qg", (0, 0, 0), r); qg.rotation_euler = (0, 0, -math.pi / 2 if nome in ("para", "filha", "final") else 0); _pegadas(qg, "#9db4d6" if frio else "#a8742a" if nome in ANO else "#5f9a3c"); D["bal"] = [_balao(r) for _ in range(3)]; mexe += D["bal"]
    if nome == "choque": D["raio"] = _raio(r); mexe.append(D["raio"])
    if nome == "tres":
        t_ = vazio("torre", (4.2, 8.5, 0), r)
        for sx in (-.6, .6):
            for sy in (-.6, .6): cil("p", .07, 3.6, (sx, sy, 1.8), mat("#4a4038", .8), pai=t_, seg=8)
        caixa("cab", (1.7, 1.7, 1.1), (0, 0, 4.1), mat("#6a5a4a", .8), .03, t_); caixa("jan", (1.3, .06, .5), (0, -.86, 4.2), mat("#ffe08a", .3, emite=1.6), .01, t_); cil("tel", 1.45, .7, (0, 0, 5.0), mat("#3a3038", .8), (0, 0, .785), t_, 4, r2=0)
        D["sinal"] = _placa(r, "3 FENCES", "COLD WAR", (-.50, 2.4, 1.75), "#7a1f2c", 1.75);
        if not estrago & 1: D["sinal"].scale = (0, 0, 0); mexe.append(D["sinal"]); D["p1"] = _placa(r, "GERMANY", "", (-.45, 1.5, 2.45), "#1f3f8f", 1.35); D["p1"].scale = (.72,) * 3; D["p2"] = _placa(r, "CZECHOSLOVAKIA", "", (1.62, 1.5, 2.45), "#7a1f2c", 2.3); D["p2"].scale = (.66,) * 3
    vs = []
    if nome in ("para", "pata", "choque", "cai"): vs = [veado(r, chifre=True)]
    if nome == "voce": vs = [veado(r, filhote=True)]; D["pai"] = MC.gente(r, "#2f7fe0", None, "#c98a5c"); D["fi"] = MC.gente(r, "#ffb52e", None, "#c98a5c"); mexe += D["pai"]["mexe"] + D["fi"]["mexe"]
    if nome == "gps": vs = [veado(r, colar=True), veado(r, colar=True, chifre=True), veado(r, colar=True)]; D["sinal"] = _placa(r, "300", "GPS COLLARS", (-.75, 2.9, 2.25), "#1f3f8f", 1.5); mexe.append(D["sinal"])
    if nome == "tres": vs = [veado(r, chifre=True)]
    if nome == "idade": vs = [veado(r, colar=True, filhote=True), veado(r, colar=True)]; D["sinal"] = _placa(r, "1989", "FENCE GONE", (-.62, 1.5, 1.75), "#7a1f2c", 1.5); mexe += [D["sinal"]]
    if nome == "mae": vs = [veado(r), veado(r, filhote=True)]
    if nome == "filha": vs = [veado(r), veado(r), veado(r, filhote=True)]
    if nome == "final": vs = [veado(r, filhote=True)]
    D["e"] = estrago; D["vs"] = vs; mexe += [m for v in vs for m in v["mexe"]]; r.dobra = [nome, D]; r.mexe2 = mexe


def _vive_casa(D, tl, d, u):
    for k, g in enumerate(D["ch"]): g.location = (.12 + (k * .379) % 1.26, 1.68, 2.46 - ((tl * 2.6 + k * .231) % 1.22))
    def um(v, gc, x, y, e, t0, rumo):  # começa a abrir em t0, trava, fecha
        ab = sua((tl - t0) / .16) * .55 * (1 - sua((tl - t0 - .62) / .12)); susto = 1.0 if t0 + .40 < tl else 0; A = MC.atua; A(v, x, y, rumo, tl, (.1, 1.45), (.05, .22), (.12 * (not susto), 0, .25 * S(tl * 6) * susto), susto=susto); v["g"].scale = (e,) * 3; a = math.radians(rumo); px, py = x + e * (.30 * C(a) + .52 * S(a)), y + e * (.30 * S(a) - .52 * C(a)); z = 1.22 * e; g, fc, pa = gc; g.location = (px, py, z); g.rotation_euler = (.16, .10 * S(tl * 20) * (.3 < tl - t0 < .8), 0); fc.scale = (1, 1, 1) if ab < .05 else (0, 0, 0); pa.scale = (max(.001, .25 + ab * 1.3),) * 2 + (1.0,) if ab >= .05 else (0, 0, 0)
    A = MC.atua; so = D["e"] & 1; [setattr(q_, "scale", (0, 0, 0)) for q_ in (D["luz"], D["g2"][0], D["v"]["g"], D["bal"][0])]; ab = 0; k2 = sua((u - .05) / .22) if not so else 0; fe = .62
    # a criança (você) segura o guarda-chuva fechado; 1º plano: toda feliz, pronta para abrir; 2º: a mão da mãe desce e trava
    x, y = .26, -.10; tr = S(tl * 40) * (not so and .26 < u < .45) * .010; A(D["fi"], x, y, -14, tl, (1.5, .9), (0, .1), (0, 0, .25 * (not so and u > .5) * -1), cara="feliz" if so or u < .24 else "calmo", susto=0 if so or u < .24 else .9 if u < .6 else .3); D["fi"]["g"].scale = (fe * 1.08,) * 3
    gx, gy, gz = -.06 + tr, -.44, .86 + (.05 * abs(S(tl * 9)) if so else 0); g, fc, pa = D["g1"]; g.location = (gx, gy, gz); g.rotation_euler = (.05, -.10 + .10 * S(tl * 9) * so, 0); fc.scale = (1, 1, 1); pa.scale = (0, 0, 0); g.scale = (.80,) * 3
    A(D["pai"], -.56, .12, 26, tl, (.1, .1), (0, 0), (.10, 0, .30 + .22 * S(tl * 10) * (u > .5)), cara="calmo" if so else "bravo" if u < .4 else "esperto", fala=False); D["pai"]["bracos"][1].scale = (0, 0, 0) if not so else (1, 1, 1)
    if so: D["bm"].scale = D["mm"].scale = (0, 0, 0)
    else: a_ = MC.ombro(D["pai"], -.56, .12, 26, 1); m_ = (gx - .02, gy - .03 + .10 * (1 - k2), 1.28 + .42 * (1 - k2)); MC.liga(D["bm"], a_, m_); D["mm"].location = m_; D["mm"].scale = (1, 1, 1)
    if not so: k = mola(max(0, tl - .42 * d)); b = D["bal"][0]; b.location = (x - .04, .20, 1.84 + .02 * S(tl * 3)); b.scale = (.80 * max(.001, k),) * 3


def anima(r, tl, d, q=0, ate=1):
    nome, D = r.dobra; u = tl / d
    if nome == "casa": return _vive_casa(D, tl, d, u)
    vs = D["vs"]; f = D.get("fant")
    for b in D.get("bal", []): b.scale = (0, 0, 0)
    def pensa(i, x, y, z, t0, e=1.0, t1=9e9): k = mola(max(0, tl - t0)) * (1 - sua((tl - t1) / .12)); b = D["bal"][i]; b.location = (x, y, z + .02 * S(tl * 3 + i)); b.scale = (e * max(.001, k),) * 3
    if nome == "para":  # vem de frente para quem assiste, feliz, atrás dos morangos; freia em cima da linha das pegadas e arregala os olhos
        k = sua((u + .04) / .40); fr = max(0, tl - .36 * d); y = 1.15 - .74 * k + .12 * (1 - mola(fr)) * (fr > 0); poe(vs[0], 0, y, -84, (y + 2.3) * 6 if k < 1 else 0, .10 if k < 1 else -.22, 0, tl, treme=1 if 0 < fr < .6 else 0, cara="feliz" if fr == 0 else "susto")
    if nome == "pata":  # estica o focinho para o morango, não há nada, e recua; no balão aparece a cerca
        k = sua((u - .02) / .20) - sua((u - .50) / .08); poe(vs[0], -.60 + .06 * k - .20 * sua((u - .50) / .10), 0, -10, 0, .42 * k, 0, tl, treme=1 if .50 < u < .70 else 0, cara="calmo" if u < .48 else "medo"); pensa(0, .06, .22, 1.66, .46 * d, 1.0)
    if nome == "voce":  # a pessoa chega à mesma linha, para, e ganha o mesmo balão da cerca
        k = sua(u / .34); A = MC.atua; A(D["pai"], -.80 + .37 * k, .30, 62 - 44 * sua((u - .34) / .16), tl, (.5 * S(tl * 9), -.5 * S(tl * 9)) if k < 1 else (.9 + .1 * S(tl * 6), .9), cab=(0, 0, .25 * S(tl * 5) * (u > .5)), susto=0 if k < 1 else .9, cara="feliz" if k < 1 else "calmo", z=.05 * abs(S(tl * 11)) * (k < 1))
        D["fi"]["g"].scale = (0, 0, 0); poe(vs[0], .42, -.35, -128 + 50 * sua((u - .62) / .12), 0, -.25, 0, tl, grande=1.25, cara="feliz" if u > .6 else "calmo"); pensa(0, .12, .10, 2.12, .36 * d, .92)
    if nome == "tres":
        for i, c_ in enumerate(D["cercas"]): k = mola(max(0, tl + .30 - i * .30)) if D["e"] & 1 else 1; c_.scale = (1, 1, max(.001, k))
        poe(vs[0], -.95 if D["e"] & 1 else -.66, -.2 if D["e"] & 1 else .25, 0, 0, -.1, .3 * S(tl * 1.5) if not D["e"] & 1 else 0, tl, cara="susto" if D["e"] & 1 else "medo", treme=1 if D["e"] & 1 and .2 < tl < .9 else 0)
    if nome == "choque":  # encosta o nariz no fio: choque na palavra 'shock', pelo em pé, pulo para trás
        so = D["e"] & 1; [setattr(z, "scale", (0, 0, 0) if so else (1, 1, 1)) for z in D["cercas"][1:]]; t0 = 9e9 if so else .70 * d; c_ = tl - t0; x = -1.25 + .50 * sua(u / .75) if so else -.75 + .13 * sua((u - .30) / .38) - (.34 * sua(c_ / .25) if c_ > .16 else 0); z = .85 + .3 * S(tl * 50)
        poe(vs[0], x, 0, 0, (x + 1.5) * 3.4 if so and u < .74 else 0, (.1 if so else .25 * sua((u - .30) / .38)) if c_ < 0 else -.35, 0, tl, pula=.30 * max(0, S(min(1, max(0, c_ - .10) / .40) * math.pi)) if c_ > .1 else 0, treme=1 if c_ > 0 or so and u > .76 else 0, pelo=c_ > 0, cara="choque" if c_ > 0 else "medo", duro=min(1, max(0, c_) / .08) if c_ > 0 else 0); D["raio"].location = (-.10, -.30, .92); D["raio"].scale = (z,) * 3 if 0 < c_ < .50 else (0, 0, 0); D["raio"].rotation_euler = (0, int(tl * 24) * 1.1, 0)
    if nome == "cai":  # no 1º plano elas tombam; no 2º já sumiram no gramado e ele estica o pescoço, esperançoso
        so = D["e"] & 1
        for i, c_ in enumerate(D["cercas"]): k = min(1, max(0, (tl - .12 - .32 * i) / .5)) ** 2 if so else 1; c_.rotation_euler = (0, 1.53 * k, 0); c_.location = ((0, .9, 1.8)[i], 0, -.06 if so else -.10)
        k = 0 if so else sua((u - .30) / .40); poe(vs[0], -.95 + .30 * k, -.1, 0, k * 3 if 0 < k < 1 else 0, -.10 if so else -.25, .7 * (not so and u > .78), tl, treme=1 if so and u < .5 else 0, cara="susto" if so else "feliz")
    if nome == "gps":  # três chegam juntos; no plano seguinte a cerca lembrada acende e os três dão meia-volta
        so = D["e"] & 1
        for i, v in enumerate(vs):
            y = (-.60, .50, 1.60)[i]
            if so: k = sua((u - .05 * i) / .8); x = -1.55 + .80 * k; poe(v, x, y, -24, (x + 9) * 3 if 0 < k < 1 else 0, .05, 0, tl + i)
            else: a = .30 + .09 * i; volta = sua((u - a) / .14); sai = max(0, u - a - .15); x = -.78 + .10 * sua(u / .22) - .55 * sai; poe(v, x, y, -24 - 125 * volta, (x + 9) * 3.4 if u < .22 or sai > 0 else 0, .05 - .3 * (.20 < u < a), .5 * (sai > .1), tl + i, treme=1 if .20 < u < a else 0, cara="susto" if u > .18 else "feliz")
        D["sinal"].scale = (1.45,) * 3 if so else (0, 0, 0)

    if nome == "idade":
        poe(vs[0], .08, -.55, -74, 0, 0, .35 * S(tl * 3), tl, grande=1.35, pula=.08 * abs(S(tl * 7)) * (u < .5), cara="feliz"); poe(vs[1], -.62, .25, -40, 0, -.05, .25 * S(tl * 2), tl + .6, grande=1.05, cara="calmo"); a = mola(max(0, tl + .1)); D["sinal"].scale = (max(.001, a) * 1.15,) * 3; D["sinal"].location = (-.10, 1.5, 1.95)
    if nome == "mae":  # a mãe para na linha; o filhote passa por ela e ela barra com o focinho
        poe(vs[0], -.56, .42, 0, 0, .55 * sua((u - .45) / .12), .0, tl); k = sua(u / .45); b = sua((u - .50) / .10); x = -1.0 + .72 * k - .34 * b; poe(vs[1], x, -.25, 0, (x + 3) * 5 if k < 1 else 0, -.15, .8 * (u > .68), tl + .3, treme=1 if .48 < u < .60 else 0); pensa(0, -.02, .30, 1.62, .42 * d, .66)
    if nome == "filha":  # de frente, lado a lado: avó, mãe e filhote chegam à mesma linha e cada um ganha a cerca no balão
        for i, (v, x) in enumerate(zip(vs, (-.56, .02, .52))): k = sua((u + .35 - .12 * i) / .32); y = .42 + .9 * (1 - k); poe(v, x, y, -90 + (8, 0, -8)[i], (y + 4) * (3 if i < 2 else 5) if 0 < k < 1 else 0, .05, 0, tl + i * .7, cara="medo" if u > .36 + .13 * i else "calmo", grande=(1.12, 1.0, 1.0)[i]); pensa(i, (-.58, .02, .46)[i], .55, (1.95, 1.72, 1.20)[i], (.36 + .13 * i) * d, (.62, .56, .46)[i])
    if nome == "final":  # o filhote encosta o focinho no nada, a cerca lembrada acende, e ele encara quem assiste
        so = D["e"] & 1; k = sua((u - .05) / .25) * (1 - sua((u - .46) / .08)) if so else 0; poe(vs[0], 0, .40 - .12 * k, -88, 0, .25 * k if so else -.34 * sua(u / .35) * (1 - sua((u - .6) / .2)), 0, tl, grande=1.3, treme=1 if so and .48 < u < .66 else 0, cara=("calmo" if u < .46 else "susto") if so else "medo"); pensa(0, .02, .45, 1.42, .52 * d if so else -1, .62 if so else .62 + .16 * sua(u / .5))

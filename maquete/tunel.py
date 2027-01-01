"""tunel.py: a cidade do Alasca que tem uma estrada só, e ela é um túnel de uma faixa que o trem também usa (canal map-twist). Um mundo só; cada plano pede uma cena pelo nome ('rotulo')."""
import math, random
import numpy as np
from kit import mat, caixa, esfera, cil, tubo, texto, vazio, torno, malha
from dobra import juntas
S, C = math.sin, math.cos
sua = lambda k: max(0, min(1, k)) ** 2 * (3 - 2 * max(0, min(1, k)))
def mola(t): return 1 - math.exp(-7 * t) * C(13 * t) if t > 0 else 0


def carro(pai, cor="#ff5a2a", nome="carro", dono=True):
    """carrinho de 1,1 m de comprimento que anda para +x; farol aceso; quem dirige aparece na janela"""
    g = vazio(nome, (0, 0, 0), pai); A, V_, P = mat(cor, .3, verniz=.9), mat("#dff4ff", .12, alfa=.05, verniz=1), mat("#1a1c26", .6)
    caixa("c", (1.12, .56, .24), (0, 0, .26), A, .08, g); caixa("teto", (.60, .50, .05), (-.06, 0, .775), A, .03, g)
    for x in (-.33, .20):
        for y in (-.23, .23): caixa("col", (.045, .045, .41), (x, y, .57), A, .01, g)
    caixa("v", (.52, .48, .38), (-.06, 0, .565), V_, .02, g); caixa("para", (.05, .58, .10), (.56, 0, .20), mat("#d8dde6", .25, .8), .02, g); caixa("para2", (.05, .58, .10), (-.56, 0, .20), mat("#d8dde6", .25, .8), .02, g)
    rs = []
    for x in (-.33, .34):
        for y in (-.27, .27): w = vazio("roda", (x, y, .135), g); cil("r", .135, .10, (0, 0, 0), P, (math.pi / 2, 0, 0), w, 24); cil("k", .07, .115, (0, 0, 0), mat("#e8ecf4", .3, .6), (math.pi / 2, 0, 0), w, 16); caixa("t", (.02, .118, .10), (0, 0, 0), P, 0, w); rs.append(w)
    for y in (-.18, .18): esfera("farol", .055, (.56, y, .29), mat("#fff6c8", .2, emite=2.6), (.6, 1, 1), g, 16); esfera("lant", .04, (-.56, y, .30), mat("#ff2a2a", .3, emite=1.4), (.5, 1.2, .8), g, 12)
    d = None
    if dono:  # cabeça com gorro azul, olhando pela janela
        d = vazio("dono", (-.04, -.08, .545), g); torno("tr", [(0, -.24), (.11, -.24), (.12, -.14), (.07, -.07), (0, -.06)], mat("#3fb0f0", .7), pai=d, seg=18); esfera("cab", .146, (0, 0, .015), mat("#9a6644", .6, emite=.16), pai=d, seg=26); esfera("gorro", .153, (0, .012, .070), mat("#1f8fe0", .7, emite=.12), (1, 1, .70), d, 24); esfera("pom", .045, (0, 0, .175), mat("#ffffff", .8), pai=d, seg=12)
        o_ = [vazio("o", (s * .052, -.122, .030), d) for s in (-1, 1)]; [(esfera("b", .034, (0, 0, 0), mat("#ffffff", .25, emite=.35), (1, .6, 1.15), o, 14), esfera("p", .018, (0, -.016, 0), mat("#1a1018", .2), pai=o, seg=10)) for o in o_]; b_ = vazio("b", (0, -.134, -.045), d); esfera("m", .026, (0, 0, 0), mat("#5a1226", .5), (1.3, .5, .8), b_, 12); K_ = mat("#2a1410", .5); sb_ = [vazio("s", (s * .052, -.136, .078), d) for s in (-1, 1)]; [tubo("s", [(-.026, .004, 0), (0, 0, .005), (.026, .004, 0)], .008, K_, q, lados=6) for q in sb_]; tr_, ri_ = vazio("tr", (0, -.140, -.050), d), vazio("ri", (0, -.140, -.045), d); tubo("t", [(-.040, .010, -.016), (0, 0, .010), (.040, .010, -.016)], .009, K_, tr_, lados=6); tubo("t", [(-.045, .010, .012), (0, 0, -.014), (.045, .010, .012)], .009, K_, ri_, lados=6); d = (d, o_, b_, sb_, tr_, ri_)
    return dict(g=g, rodas=rs, dono=d, mexe=[g, *rs, *([d[0], *d[1], d[2], *d[3], d[4], d[5]] if d else [])])


def roda(v, x, y, t, rumo=0, vel=0, susto=0, sono=0, z=0, e=1, cara=None):
    v["g"].location = (x, y, z + .008 * abs(S(t * 22)) * (vel > 0)); v["g"].rotation_euler = (0, 0, math.radians(rumo)); v["g"].scale = (e,) * 3
    for w in v["rodas"]: w.rotation_euler = (0, t * vel * 7, 0)
    if v["dono"]:
        d, os_, b, sb_, tr_, ri_ = v["dono"]; cara = cara or ("susto" if susto > .3 else "sono" if sono else "calmo"); [setattr(q, "rotation_euler", (0, s_ * {"triste": .50, "susto": .22}.get(cara, 0), 0)) for s_, q in zip((-1, 1), sb_)]; [setattr(q, "location", (s_ * .052, -.136, .078 + (.020 if cara == "susto" else 0))) for s_, q in zip((-1, 1), sb_)]; tr_.scale = (1, 1, 1) if cara == "triste" else (0, 0, 0); ri_.scale = (1, 1, 1) if cara == "feliz" else (0, 0, 0); d.rotation_euler = (.25 * sono, .35 * sono, -math.radians(rumo) * .9 + .15 * S(t * 2)); [setattr(o, "scale", (1, 1, .12) if sono or (t * .5 + .4) % 1 < .05 else (1 + .35 * susto,) * 3) for o in os_]; b.scale = (1, 1, .5 + 1.4 * susto) if cara not in ("triste", "feliz") else (0, 0, 0)


def trem(pai):
    """locomotiva azul e amarela com um vagão; anda para +x"""
    g = vazio("trem", (0, 0, 0), pai); A, Y, P = mat("#1f5fd0", .3, verniz=.9), mat("#ffc928", .4, verniz=.5), mat("#1a1c26", .6)
    for x0, loco in ((0, True),):
        caixa("b", (1.35, .52, .62), (x0, 0, .50), A if loco else Y, .07, g); caixa("f", (1.37, .54, .12), (x0, 0, .40), Y if loco else A, .02, g)
        for k in range(3 if loco else 4): caixa("j", (.20, .55, .18), (x0 - .42 + k * .30, 0, .64), mat("#ffeeb0", .3, emite=1.0), .02, g)
        for k in (-.42, -.14, .14, .42): cil("w", .11, .58, (x0 + k, 0, .12), P, (math.pi / 2, 0, 0), g, 20)
    esfera("farol", .09, (.69, 0, .62), mat("#fff6c8", .2, emite=3), (.6, 1, 1), g, 18); caixa("limpa", (.10, .50, .16), (.70, 0, .16), Y, .03, g); return g


def _pinheiro(r, x, y, e):
    cil("t", .07 * e, .4 * e, (x, y, .2 * e), mat("#7a4a2a", .85), pai=r, seg=10)
    for j in range(3): cil("p", (.44 - j * .11) * e, .56 * e, (x, y, (.54 + j * .33) * e), mat("#1f8f6a", .9), pai=r, seg=16, r2=0); cil("n", (.44 - j * .11) * e * .62, .36 * e, (x, y, (.66 + j * .33) * e), mat("#ffffff", .8), pai=r, seg=16, r2=0)


def _relogio(pai, pos, e=1.0):
    """relógio digital da beira da estrada: várias horas, uma acesa de cada vez"""
    g = vazio("rel", pos, pai); g.scale = (e,) * 3; caixa("m", (1.30, .12, .56), (0, .03, 0), mat("#ffffff", .5), .05, g); caixa("f", (1.18, .14, .44), (0, 0, 0), mat("#141a30", .5), .03, g); return g
def _hora(pai, s, cor="#ffd21f"): w = vazio("h", (0, 0, 0), pai); texto("h", s, .34, (0, -.085, 0), mat(cor, .4, emite=1.1), prof=.015, pai=w, casa=True); return w


def _neve(r, n=70, lx=3.2, seed=3):
    rd = random.Random(seed); fs = []
    for _ in range(n): o = esfera("floco", rd.uniform(.014, .030), (0, 0, 0), mat("#ffffff", .5, emite=.6), pai=r, seg=8); fs.append((o, rd.uniform(-lx, lx), rd.uniform(-1.6, 1.6), rd.uniform(0, 4.2), rd.uniform(.5, 1.0)))
    return fs


def _portal(r, noite=True):
    """a boca do túnel: paredão de rocha com neve, arco de concreto, portão que desce, semáforo, relógio; a estrada com trilho vem na direção da câmera"""
    D = {}; rd = random.Random(2); R1, R2 = mat("#5a6fa8" if noite else "#7f93c4", .95), mat("#6d84bd" if noite else "#93a8d6", .95); Nv = mat("#eaf2ff" if not noite else "#cfe0ff", .9, tex="neve")
    juntas("chao", [(0, 0, -.05, 40, 30, .056)], Nv, r); juntas("estr", [(0, -3.0, .004, 1.9, 9.6, .012)], mat("#4a5068", .9), r)
    for s in (-.42, .42): juntas("tr", [(s, -3.0, .012, .05, 9.6, .03)], mat("#c8d0e0", .25, .9), r)
    juntas("dorm", [(0, -7.6 + k * .38, .008, 1.15, .13, .016) for k in range(25)], mat("#7a5a44", .8), r)
    for x, y, a, h, m in ((-3.0, 4.2, 2.6, 4.6, R1), (2.9, 4.4, 2.8, 5.2, R2), (0, 6.2, 4.0, 7.0, R1), (-5.5, 6.5, 3.2, 5.6, R2), (5.8, 6.8, 3.4, 6.0, R1)): cil("m", a, h, (x, y, h / 2), m, pai=r, seg=8, r2=.05); cil("mn", a * .46, h * .46, (x, y, h * .772), Nv, pai=r, seg=8, r2=.02)
    for k in range(26): a = rd.uniform(0, 6.28); x = rd.choice((-1, 1)) * rd.uniform(1.25, 2.6); z = rd.uniform(.2, 2.6); esfera("roc", rd.uniform(.35, .7), (x, 2.3 + rd.uniform(-.1, .5), z), R1 if k % 2 else R2, (1.1, .7, 1), r, 7)
    for x in np.linspace(-1.3, 1.3, 7): esfera("roc", .55, (x, 2.35, 2.75 - .25 * abs(x)), R2, (1.1, .7, .8), r, 7); esfera("ne", .42, (x, 2.15, 3.08 - .25 * abs(x)), Nv, (1.3, .7, .45), r, 12)
    Co = mat("#d5dbe8", .8); esc = mat("#0a0d1c", .9); caixa("fundo", (1.7, .05, 1.9), (0, 2.35, .95), esc, 0, r)
    for s in (-1, 1): caixa("bat", (.30, .5, 1.75), (s * .98, 1.72, .87), Co, .04, r)
    tubo("arco", [(-.98 * C(a), 1.72, 1.70 + .62 * S(a)) for a in np.linspace(0, math.pi, 15)], .17, Co, r, lados=10); esfera("esc", .84, (0, 1.98, 1.68), esc, (1, .2, .66), r, 30)
    D["portao"] = p = vazio("portao", (0, 1.62, 0), r)
    for k in range(8): caixa("lam", (1.68, .07, .19), (0, 0, .11 + k * .215), mat("#ff4a2a" if k % 2 else "#ffffff", .45, verniz=.4), .02, p)
    D["verm"], D["verde"] = vazio("v", (1.36, 1.30, 1.50), r), vazio("g", (1.36, 1.30, 1.24), r); caixa("sem", (.24, .16, .62), (1.36, 1.40, 1.37), mat("#1a1c26", .6), .04, r); cil("semp", .04, 1.1, (1.36, 1.42, .55), mat("#1a1c26", .6), pai=r, seg=10)
    esfera("l", .085, (0, 0, 0), mat("#ff2a2a", .3, emite=3), pai=D["verm"], seg=16); esfera("l", .085, (0, 0, 0), mat("#3aff7a", .3, emite=3), pai=D["verde"], seg=16)
    for x, y, e in ((-1.9, .6, 1.3), (2.1, .2, 1.2), (-2.4, -1.0, 1.1), (-1.7, 1.6, 1.0)): _pinheiro(r, x, y, e)
    for s in (-1, 1): esfera("banco", .6, (s * 1.75, -1.2, -.15), Nv, (1, 4.5, .6), r, 24)
    D["rel"] = _relogio(r, (0, 1.28, 2.62), 1.0); return D


def _predio(pai, pos=(0, 0, 0), e=1.0):
    """a torre de 14 andares, três blocos colados, janelas acesas"""
    g = vazio("predio", pos, pai); g.scale = (e,) * 3; cs = ("#ffd9a0", "#ffb46a", "#ffd9a0"); J1, J2, T = [], [], []; rd = random.Random(6)
    for b, c in enumerate(cs):
        caixa("b", (.80, .62, 3.5), ((b - 1) * .80, 0, 1.75), mat(c, .8), .02, g)
        for a in range(14):
            for k in range(3): (J1 if rd.random() < .8 else J2).append(((b - 1) * .80 - .24 + k * .24, -.315, .12 + a * .24, .15, .03, .13))
    juntas("j1", J1, mat("#fff0a0", .3, emite=1.3), g); juntas("gente_j", [(x + .02 * ((k * 7) % 3 - 1), y - .012, z, .055, .012, .085) for k, (x, y, z, *_) in enumerate(J1) if k % 5 < 3], mat("#a8502a", .8), g); juntas("j2", J2, mat("#5a78b8", .3, emite=.15), g); caixa("teto", (2.46, .68, .08), (0, 0, 3.53), mat("#ffffff", .8), .03, g); caixa("porta", (.34, .06, .30), (0, -.33, .15), mat("#e0362f", .5), .02, g); return g


def _torre(pai):
    """a fachada de perto: 14 andares de janelões abertos e acesos, com gente de verdade da cintura para cima dentro de quase todos"""
    g = vazio("torre", (0, 1.2, 0), pai); A, P_, L = .78, .74, mat("#fff0b0", .4, emite=1.0); cs_, rd, mo = ("#e0362f", "#1f8fe0", "#7a4fd0", "#3ac47a", "#ff8a2a", "#ff6fa8"), random.Random(5), []; W = mat("#ffb46a", .8); Br = mat("#ffffff", .7)
    juntas("fundo", [(0, .62, 0, 4 * P_ + .3, .06, 14 * A + .3)], L, g); juntas("lajes", [(0, .28, a * A - .10, 4 * P_ + .34, .62, .22) for a in range(15)], W, g); juntas("pilar", [(-2 * P_ + k * P_, .28, 0, .20, .62, 14 * A) for k in range(5)], mat("#ffd9a0", .8), g); juntas("peit", [((-1.5 + k) * P_, -.05, a * A + .12, .60, .10, .05) for a in range(14) for k in range(4)], Br, g)
    for a in range(14):
        for k in range(4):
            if rd.random() < .82: mo.append((_boneco(g, 0, 0, 0, cs_[(a * 3 + k) % 6], (1, -1, 0)[(a + k) % 3]), (-1.5 + k) * P_ + rd.uniform(-.06, .06), a * A + .10, rd.uniform(0, 1)))
    caixa("teto", (4 * P_ + .5, .9, .16), (0, .28, 14 * A + .18), Br, .04, g); return g, mo


def _corte(r, noite=True):
    """a montanha cortada ao meio: o túnel atravessa de lado a lado; a cidade do lado direito, a estrada do esquerdo"""
    D = {}; Nv = mat("#dfeaff", .9, tex="neve"); juntas("chao", [(0, 2.2, -.45, 40, 6, .45)], Nv, r)
    vs, fs, n = [], [], 40; alto = lambda x: max(0, 2.55 * (1 - abs(x / 1.35) ** 1.55) + .10 * S(x * 13) + .07 * S(x * 29))
    xs = [-1.35 + 2.7 * k / n for k in range(n + 1)]
    for x in xs: h = alto(x); base = .86 if abs(x) < 1.33 else 0; vs += [(x, -.40, min(base, h + .01)), (x, -.40, max(base, h))]
    for k in range(n): a = 2 * k; fs.append((a, a + 2, a + 3, a + 1))
    malha("corte", vs, fs, [mat("#8a78c8", .95)], r); vn, fn = [], []
    for x in xs: h = alto(x); vn += [(x, -.42, max(h - .16 - .10 * abs(S(x * 9)), 0)), (x, -.42, h + .02)]
    for k in range(n): a = 2 * k; fn.append((a, a + 2, a + 3, a + 1))
    malha("nevec", vn, fn, [mat("#ffffff", .8, emite=.1)], r)
    for k in range(7): x = -1.0 + k * .33; h = alto(x); cil("tras", .9, max(.3, h), (x, 1.75, max(.3, h) * .46), mat("#6f5fb4", .95), pai=r, seg=9, r2=.1)
    juntas("fundo_t", [(0, .30, 0, 2.75, .06, .86)], mat("#2a2148", .9), r); juntas("teto_t", [(0, -.05, .86, 2.72, .72, .06)], mat("#4a3c80", .9), r); juntas("pista", [(0, -.06, .0, 12, .74, .03)], mat("#4a5068", .9), r)
    for k in range(6): esfera("lamp", .04, (-1.1 + k * .44, .18, .76), mat("#ffe08a", .3, emite=2.5), pai=r, seg=10)
    for s in (-.18, .10): juntas("trilho", [(0, s - .05, .03, 12, .03, .025)], mat("#c8d0e0", .25, .9), r)
    for x, y, e in ((-2.1, .9, 1.0), (-1.75, 1.3, .8), (-2.7, 1.1, .9)): _pinheiro(r, x, y, e)
    return D


CENAS = ("voa", "sonho", "tranca", "corte", "vez", "jantar", "corre", "dorme", "predio", "dentro", "final")


def mundo(r, c, nome=None, estrago=0):
    nome = nome if nome in CENAS else "tranca"; mexe, D = [], {}
    def mais(o): mexe.append(o); return o
    if nome in ("tranca", "corre", "dorme", "sonho"):
        D = _portal(r); mexe += [D["portao"], D["verm"], D["verde"]]; hs = {"tranca": ("10:44", "10:45"), "corre": ("10:49", "10:50"), "dorme": ("10:51",) if estrago & 1 else ("2:14", "4:37"), "sonho": ("4:37",)}[nome]; D["hs"] = [mais(_hora(D["rel"], h)) for h in hs]; D["carro"] = carro(r); mexe += D["carro"]["mexe"]; D["fl"] = _neve(r, 60); mexe += [o for o, *_ in D["fl"]]
    if nome in ("dorme", "sonho"):
        D["z"] = [mais(vazio("z", (0, 0, 0), r)) for _ in range(3)]; [texto("z", "Z", .30, (0, 0, 0), mat("#ffffff", .5, emite=.6), prof=.03, pai=z, casa=True) for z in D["z"]]; D["capa"] = mais(vazio("capa", (0, 0, 0), D["carro"]["g"])); esfera("n1", .30, (-.06, 0, .81), mat("#ffffff", .8, tex="neve"), (1.05, .85, .28), D["capa"], 24); esfera("n2", .24, (.40, 0, .39), mat("#ffffff", .8, tex="neve"), (.75, 1.05, .22), D["capa"], 20)
    if nome == "sonho":  # balão de pensamento com o prédio aceso
        b = D["bal"] = mais(vazio("bal", (.10, -.75, 1.72), r)); N_ = mat("#ffffff", .8, emite=.25)
        for x, z, e in ((0, 0, .50), (-.38, -.06, .34), (.38, -.04, .36), (-.20, .26, .34), (.22, .27, .34), (-.16, -.27, .32), (.20, -.27, .32)): esfera("nu", e, (x, .22, z), N_, (1, .22, 1), b, 26)
        for x, z, e in ((-.34, -.60, .10), (-.30, -.80, .065)): esfera("nu", e, (x, .10, z), N_, (1, .5, 1), b, 18)
        D["rel"].scale = (0, 0, 0)
        if estrago & 1: w_ = vazio("cm", (0, .02, -.10), b); caixa("cama", (.66, .20, .13), (0, 0, 0), mat("#ffffff", .7), .04, w_); caixa("cob", (.40, .22, .09), (.12, -.01, .07), mat("#1f8fe0", .8), .04, w_); caixa("trav", (.16, .18, .09), (-.22, -.01, .09), mat("#fff0c8", .8), .03, w_); caixa("cabec", (.05, .24, .36), (-.35, 0, .08), mat("#8a4520", .6), .02, w_); [caixa("pe", (.05, .18, .12), (x, 0, -.11), mat("#8a4520", .6), .01, w_) for x in (-.30, .30)]
        else: _predio(b, (0, -.02, -.40), .24)
    if nome == "voa":  # de lado: o carro voando na estrada, pinheiros passando
        juntas("chao", [(0, 2, -.05, 60, 30, .056)], mat("#cfe0ff", .9, tex="neve"), r); juntas("rua", [(0, -.1, .0, 60, 1.5, .012)], mat("#4a5068", .9), r); D["fx"] = [mais(vazio("fx", (0, 0, 0), r)) for _ in range(8)]; [caixa("f", (.5, .07, .01), (0, -.1, .012), mat("#ffd84a", .7), 0, g) for g in D["fx"]]
        for x, y, a, h in ((-4, 9, 3.6, 5), (4.2, 10, 4, 6), (0, 12, 5, 7)): cil("m", a, h, (x, y, h / 2), mat("#5a6fa8", .95), pai=r, seg=8, r2=.05); cil("mn", a * .45, h * .45, (x, y, h * .777), mat("#dfeaff", .9), pai=r, seg=8, r2=.02)
        D["ps"] = [mais(vazio("ps", (0, 0, 0), r)) for _ in range(7)]; [_pinheiro(g, 0, 1.2 + (k % 3) * .6, 1.0 + .25 * (k % 2)) for k, g in enumerate(D["ps"])]; D["rel"] = _relogio(r, (0, .55, 2.35), 1.05); D["hs"] = [mais(_hora(D["rel"], h)) for h in ("10:36", "10:41", "10:47")]; D["carro"] = carro(r); mexe += D["carro"]["mexe"]; D["fl"] = _neve(r, 60); mexe += [o for o, *_ in D["fl"]]; D["vt"] = [mais(caixa("vt", (.7, .012, .018), (0, 0, 0), mat("#ffffff", .5, emite=.5, alfa=.7), 0, r)) for _ in range(6)]
    if nome in ("corte", "vez"): D = _corte(r); D["trem"] = mais(trem(r)); D["cs"] = [carro(r, c_, dono=c_ == "#ff5a2a") for c_ in (("#ff5a2a", "#3ac47a") if nome == "corte" else ("#ff5a2a", "#ffc928", "#3ac47a", "#ff6fa8"))]; mexe += [m for v in D["cs"] for m in v["mexe"]]
    if nome == "vez": D["seta"] = mais(vazio("seta", (0, -.55, 1.55), r)); w = D["seta"]; caixa("h", (.80, .09, .17), (-.05, 0, 0), mat("#ffd21f", .4, emite=.9), .03, w); [caixa("p", (.44, .09, .17), (.25, 0, j * .13), mat("#ffd21f", .4, emite=.9), .03, w, (0, j * .80, 0)) for j in (-1, 1)]
    if nome == "jantar":
        juntas("chao", [(0, 2, -.05, 40, 20, .056)], mat("#dfeaff", .9, tex="neve"), r); juntas("rua", [(0, -.3, .0, 40, 1.5, .012)], mat("#4a5068", .9), r); juntas("fx", [(-9 + k * .9, -.3, .01, .45, .07, .008) for k in range(21)], mat("#ffd84a", .7), r); rd = random.Random(8)
        for k in range(9): x, h = -4.4 + k * 1.1, rd.uniform(1.8, 4.2); caixa("pr", (1.0, .9, h), (x, 2.9 + (k % 2) * .5, h / 2), mat(rd.choice(("#5f7fd0", "#8a6ad8", "#3f9fc8", "#c86aa8")), .8), .03, r); juntas("jn", [(x - .28 + i * .28, 2.43 + (k % 2) * .5, .35 + j * .36, .15, .03, .18) for i in range(3) for j in range(int((h - .5) / .36))], mat("#ffe79a", .3, emite=1.2), r)
        q = vazio("lanch", (.05, 1.25, 0), r); caixa("l", (2.1, 1.0, 1.15), (0, 0, .58), mat("#ff5a4a", .5, verniz=.5), .05, q); caixa("lj", (1.7, .06, .50), (0, -.50, .68), mat("#fff0b0", .3, emite=1.2), .02, q); caixa("lt", (2.3, 1.2, .12), (0, 0, 1.2), mat("#ffffff", .6), .04, q); caixa("lb", (1.75, .10, .46), (0, -.48, 1.56), mat("#2a1a4a", .5), .05, q); texto("t", "DINER", .34, (0, -.56, 1.56), mat("#ffd21f", .4, emite=1.4), prof=.05, pai=q, casa=True)
        D["pl"] = mais(vazio("pl", (0, 0, 0), r)); caixa("m", (1.5, .09, .86), (0, .02, 0), mat("#ffffff", .5), .05, D["pl"]); caixa("f", (1.38, .11, .74), (0, 0, 0), mat("#12703f", .6), .04, D["pl"]); texto("a", "LAST WAY HOME", .125, (0, -.07, .22), mat("#ffffff", .5, emite=.3), prof=.012, pai=D["pl"], casa=True); texto("c", "WINTER HOURS", .085, (0, -.07, -.30), mat("#ffffff", .5, emite=.3), prof=.01, pai=D["pl"], casa=True); texto("b", "10:30", .42, (0, -.07, -.05), mat("#ffd21f", .5, emite=.6), prof=.02, pai=D["pl"], casa=True); D["carro"] = carro(r, dono=not estrago & 1); mexe += D["carro"]["mexe"]
        if estrago & 1:  # jantando na janela, gorro azul e hambúrguer
            Pl = mat("#8a5a3c", .6); D["come"] = h_ = mais(vazio("come", (-.15, -.62, .66), q)); esfera("cab", .21, (0, 0, .02), Pl, pai=h_, seg=26); esfera("gorro", .215, (0, .02, .145), mat("#1f8fe0", .7), (1, 1, .62), h_, 22); esfera("pom", .07, (0, 0, .31), mat("#ffffff", .8), pai=h_, seg=12); torno("tr", [(0, -.42), (.24, -.42), (.24, -.28), (.10, -.17), (0, -.16)], mat("#3fb0f0", .7), pai=h_, seg=22)
            [(esfera("b", .048, (s_ * .075, -.175, .045), mat("#ffffff", .25), (1, .6, 1.2), h_, 14), esfera("p", .027, (s_ * .070, -.205, .040), mat("#1a1018", .2), pai=h_, seg=10), esfera("bo", .032, (s_ * .135, -.155, -.035), mat("#ff8f7a", .7), (1, .5, .7), h_, 12)) for s_ in (-1, 1)]; tubo("riso", [(-.075, -.185, -.055), (0, -.212, -.095), (.075, -.185, -.055)], .014, mat("#3a1018", .5), h_, lados=8)
            D["bu"] = mais(vazio("bu", (0, 0, 0), q)); esfera("p1", .12, (0, 0, .05), mat("#e8a04a", .6), (1.1, .9, .65), D["bu"], 20); cil("al", .135, .03, (0, 0, .01), mat("#4fc04a", .6), pai=D["bu"], seg=20); cil("ca", .125, .045, (0, 0, -.025), mat("#6a3018", .7), pai=D["bu"], seg=20); cil("p2", .12, .045, (0, 0, -.07), mat("#e8a04a", .6), pai=D["bu"], seg=20); [esfera("mao", .062, (s_ * .135, -.03, -.02), Pl, pai=D["bu"], seg=16) for s_ in (-1, 1)]; caixa("bal", (1.7, .34, .07), (.05, -.72, .30), mat("#ffffff", .5), .02, q); cil("prato", .19, .02, (-.15, -.78, .345), mat("#dfeaff", .3), pai=q, seg=30)
    D["e"] = estrago
    if nome == "predio":
        juntas("chao", [(0, 4, -.05, 40, 30, .056)], mat("#cfe0ff", .9, tex="neve"), r)
        for x, y, a, h in ((-4, 9, 3.6, 6), (4.2, 10, 4, 7), (0, 12, 5, 8)): cil("m", a, h, (x, y, h / 2), mat("#5a6fa8", .95), pai=r, seg=8, r2=.05); cil("mn", a * .45, h * .45, (x, y, h * .777), mat("#dfeaff", .9), pai=r, seg=8, r2=.02)
        D["p"], D["mo"] = _torre(r); mexe += [g for g, *_ in D["mo"]]; q_ = vazio("nome", (0, 1.05, 14 * .78 + .72), r); caixa("m", (2.9, .10, .74), (0, .02, 0), mat("#ffffff", .5), .05, q_); caixa("f", (2.76, .12, .62), (0, 0, 0), mat("#12703f", .6), .04, q_); texto("n", "WHITTIER, ALASKA", .25, (0, -.08, 0), mat("#ffd21f", .5, emite=.5), prof=.02, pai=q_, casa=True); [_pinheiro(r, x, y, e) for x, y, e in ((-2.5, .8, 1.5), (2.5, .6, 1.4), (-3.1, .2, 1.3), (3.2, 1.2, 1.7))]; D["fl"] = _neve(r, 60, 2.4); mexe += [o for o, *_ in D["fl"]]
    if nome == "dentro":
        A = [("NEIGHBORS", "#ff8fb0"), ("STORE", "#3ac47a"), ("POST OFFICE", "#3f8fe8"), ("YOUR BED", "#ffb52e")]; juntas("par", [(0, .9, -.2, 2.6, .1, 4.6)], mat("#ffe9c8", .8), r)
        for k, (s, c_) in enumerate(A):
            z = .06 + k * 1.02; caixa("laje", (1.74, .95, .08), (-.39, .45, z - .04), mat("#c98a5a", .7, tex="madeira"), .01, r); caixa("fundo", (1.62, .06, .92), (-.36, .84, z + .47), mat(c_, .8), 0, r); caixa("pl", (1.30, .05, .22), (-.36, .78, z + (.72 if k else .61)), mat("#ffffff", .5), .03, r); texto("t", s, .15 if len(s) < 10 else .135, (-.36, .745, z + (.72 if k else .61)), mat("#26304a", .5), prof=.01, pai=r, casa=True)
        z = .06; [(_boneco(r, -.85 + i * .48, .35, z, c_)) for i, c_ in enumerate(("#e0362f", "#1f8fe0", "#7a4fd0"))]; z = 1.08; caixa("prat", (1.2, .22, .05), (-.40, .55, z + .42), mat("#ffffff", .6), .01, r); [caixa("it", (.14, .14, .18), (-.85 + k * .22, .52, z + .54), mat(c_, .5), .02, r) for k, c_ in enumerate(("#e0362f", "#ffd21f", "#1f8fe0", "#ff8a2a", "#7a4fd0"))]; [cil("lt", .07, .18, (-.80 + k * .25, .45, z + .10), mat(c_, .4), pai=r, seg=16) for k, c_ in enumerate(("#3f8fe8", "#e0362f", "#ffd21f", "#ffffff"))]
        z = 2.10; [caixa("cx", (.28 + .05 * (k % 2), .24, .22), (-.92 + k * .36, .45, z + .11), mat("#d9a066", .8), .015, r) for k in range(4)]; [caixa("env", (.20, .03, .13), (-.7 + k * .3, .50, z + .42), mat("#ffffff", .6), .005, r) for k in range(3)]
        z = 3.12; caixa("cama", (.95, .5, .18), (-.45, .42, z + .14), mat("#ffffff", .7), .05, r); caixa("cob", (.62, .54, .12), (-.28, .41, z + .24), mat("#1f8fe0", .8), .05, r); caixa("trav", (.20, .36, .12), (-.82, .42, z + .28), mat("#fff6df", .8), .05, r); caixa("cab", (.06, .54, .48), (-.96, .42, z + .24), mat("#8a4520", .6), .02, r)
        caixa("poco", (.70, .05, 4.3), (.85, .86, 1.95), mat("#3a3458", .9), 0, r); D["elev"] = e = mais(vazio("elev", (.85, .45, 0), r)); caixa("ch", (.62, .6, .05), (0, 0, .03), mat("#d8dde6", .3, .7), .01, e); caixa("tt", (.62, .6, .05), (0, 0, .92), mat("#d8dde6", .3, .7), .01, e); [caixa("lt", (.04, .6, .9), (s * .30, 0, .47), mat("#ffd21f", .4, .3), .01, e) for s in (-1, 1)]; D["bo"] = _boneco(e, 0, -.02, .05, "#3ac47a")
    if nome == "final":
        D = _corte(r); D["p"] = mais(_predio(r, (1.95, .35, 0), .60)); D["carro"] = carro(r); mexe += D["carro"]["mexe"]; D["capa"] = mais(vazio("capa", (0, 0, 0), D["carro"]["g"])); esfera("n1", .30, (-.06, 0, .81), mat("#ffffff", .8, tex="neve"), (1.05, .85, .28), D["capa"], 24); esfera("n2", .24, (.40, 0, .39), mat("#ffffff", .8, tex="neve"), (.75, 1.05, .22), D["capa"], 20); D["pp"] = mais(vazio("pp", (-1.20, -.44, 0), r)); D["rl"] = _relogio(r, (0, -.55, 3.35), 1.55); _hora(D["rl"], "7:30"); texto("op", "GATE OPENS", .27, (0, -.60, 4.02), mat("#ffffff", .4, emite=.8), prof=.02, pai=r, casa=True); esfera("lua", .22, (1.35, 3, 4.6), mat("#fff6d0", .4, emite=1.6), pai=r, seg=24); [caixa("l", (.07, .74, .10), (0, .36, .06 + k * .11), mat("#ff4a2a" if k % 2 else "#ffffff", .5), .01, D["pp"]) for k in range(7)]; D["fl"] = _neve(r, 60, 2.6); mexe += [o for o, *_ in D["fl"]]
    D["e"] = estrago; r.dobra = [nome, D]; r.mexe2 = mexe


def _boneco(pai, x, y, z, cor, aceno=0):
    g = vazio("bo", (x, y, z), pai); torno("t", [(0, 0), (.11, 0), (.12, .18), (.08, .34), (0, .36)], mat(cor, .7), pai=g, seg=20); esfera("c", .10, (0, 0, .44), mat("#f2bd94", .6, emite=.30), pai=g, seg=20); tubo("so", [(-.030, -.090, .412), (0, -.100, .398), (.030, -.090, .412)], .006, mat("#7a2a24", .5), g, lados=6); esfera("g", .105, (0, .012, .475), mat("#4a2c20", .8), (1, 1, .7), g, 16)
    for s in (-1, 1): esfera("o", .016, (s * .036, -.092, .445), mat("#1a1018", .3), pai=g, seg=8)
    if aceno: tubo("br", [(aceno * .09, -.02, .27), (aceno * .18, -.06, .32), (aceno * .20, -.07, .44)], .030, mat(cor, .7), g, lados=8); esfera("ma", .042, (aceno * .20, -.07, .49), mat("#f2bd94", .6, emite=.30), pai=g, seg=14)
    return g


def anima(r, tl, d, q=0, ate=1):
    nome, D = r.dobra; u = tl / d; v = D.get("carro")
    for o, x, y, z0, vel in D.get("fl", ()): o.location = (x + .15 * S(tl * 1.3 + z0 * 5), y - .4, (z0 - tl * vel) % 4.2)
    def hora(i): [setattr(h, "scale", (1, 1, 1) if k == i else (0, 0, 0)) for k, h in enumerate(D["hs"])]
    def luz(ver): D["verm"].scale = (1, 1, 1) if ver and tl % .6 < .42 else (.5,) * 3 if ver else (.25,) * 3; D["verde"].scale = (1, 1, 1) if not ver else (.25,) * 3
    if nome == "tranca":  # o portão desce num tranco bem na cara do carro, e o relógio vira 11:00
        t0 = -.10 if not D["e"] & 1 else .10 * d; c_ = tl - t0; z = .95 * (1 - min(1, max(0, c_) / .26) ** 2) + (.10 * abs(S((c_ - .20) * 16)) * math.exp(-7 * (c_ - .20)) if c_ > .26 else 0); z = 0 if D["e"] & 1 else z; D["portao"].location = (0, 1.62 + .012 * S(tl * 70) * (0 < c_ - .2 < .3), z); hora(1); luz(True); k = sua((u + .10) / .40); ru = 34 - 26 * k; roda(v, -.34 + .30 * k, -1.20 + .42 * k, tl, ru, 1.2 if k < 1 else 0, susto=1.0, z=0); v["g"].rotation_euler = (.10 * math.exp(-max(0, tl - .3 * d) * 5) * S(tl * 20) * (k > .8), 0, math.radians(ru))
    if nome == "corte":  # o trem entra, e o carro vai atrás, na mesma faixa
        if D["e"] & 1:  # parado do lado de fora, quem dirige vê o trem sair espremido do túnel, na mesma faixa
            x = .55 - 1.05 * u; D["trem"].location = (x, -.08, .03); D["trem"].rotation_euler = (0, 0, math.pi); D["trem"].scale = (.82,) * 3; roda(D["cs"][0], -1.02, -.95, tl, 16, 0, susto=.9 if u > .15 else 0, e=.86, z=-.02); D["cs"][1]["g"].scale = (0, 0, 0)
        else: D["trem"].scale = (0, 0, 0); roda(D["cs"][0], -1.05 + 1.5 * u, -.10, tl, 0, 1.6, e=.82, z=.03, cara="feliz"); D["cs"][1]["g"].scale = (0, 0, 0)
    if nome == "vez":  # de um lado passam, depois o outro lado; o trem espera na fila
        k1, k2 = sua(u / .45), sua((u - .50) / .45); D["trem"].scale = (0, 0, 0)
        for i, c in enumerate(D["cs"][:2]): roda(c, -.10 - i * .92 + 1.9 * min(1, u / .46), -.10, tl, 0, 1.6, e=.72 if u < .47 else 0, z=.03)
        for i, c in enumerate(D["cs"][2:]): roda(c, .55 + i * .92 - 1.9 * max(0, (u - .47) / .53), -.10, tl, 180, 1.6, e=.72 if u > .47 else 0, z=.03)
        D["seta"].rotation_euler = (0, 0 if u < .47 else math.pi * min(1, (u - .47) / .08), 0); D["seta"].location = (.10 * S(tl * 9), -.55, 1.55)
    if nome == "jantar" and D["e"] & 1:
        roda(v, .66, -.45, tl, 0, 0); D["pl"].scale = (0, 0, 0); k = max(0, S(tl * 3.2 - .6)); D["bu"].location = (-.15 + .05 * (1 - k), -.90 - .05 * k, .44 + .13 * k); D["come"].rotation_euler = (.14 * k, .05 * S(tl * 2.2), 0)
    elif nome == "jantar":
        k = sua((u - .45) / .5); roda(v, -.25 + .0 + 2.6 * k ** 2, -.35, tl, 0 if k > 0 else 0, 1.5 * (k > 0), susto=.8 * (u > .42)); D["pl"].location = (-.02, -.10, 2.45 + 1.4 * (1 - mola(max(0, tl - .36 * d)))); D["pl"].scale = (1, 1, 1) if u > .35 else (0, 0, 0)
    if nome == "corre":  # chega correndo e dá de cara com o portão fechado
        k = sua((u + .05) / .48); c_ = tl - .43 * d; D["portao"].location = (0, 1.62, 0); hora(0 if u < .40 else 1); luz(True); y = -2.1 + 1.45 * k; roda(v, -.75 + .72 * k, y, tl, 60 - 52 * sua((k - .3) / .7), 2.4 * (k < 1), susto=1.0 * (c_ > 0)); v["g"].rotation_euler = (0, .10 * math.exp(-max(0, c_) * 5) * C(c_ * 12) * (c_ > 0), v["g"].rotation_euler[2])
    if nome == "dorme":  # a neve cobre o carro; dorme; o relógio pula madrugada adentro
        D["portao"].location = (0, 1.62, 0); ac = D["e"] & 1; hora(0 if ac or u < .5 else 1); luz(True); roda(v, .05, -.55, tl, -8, 0, sono=0 if ac else 1, cara="triste" if ac else None); e = 0 if ac else sua(.25 + u); ac and setattr(v["dono"][0], "rotation_euler", (0, .10 * S(tl * 9), .9 * S(tl * 4.2))); D["capa"].scale = (e, e, 1) if e > .03 else (0, 0, 0); D["capa"].location = (0, 0, -.12 * (1 - e))
        for i, z in enumerate(D["z"]): k = (tl * .55 + i / 3) % 1; z.location = (.10 + .35 * k + .08 * S(k * 9), -.70, 1.0 + .85 * k); z.scale = (.5 + .8 * k,) * 3 if k < .92 and not D["e"] & 1 else (0, 0, 0); z.rotation_euler = (0, .3 * S(tl * 3 + i), 0)
    if nome == "predio":  # a cidade inteira aparece nas janelas, acenando
        for k, (g, x, z, f_) in enumerate(D["mo"]): e = mola(tl + .4) if k % 3 else mola(max(0, tl - .05 - .04 * (k % 12))); g.location = (x, .18, z - .12 * (1 - e) + .03 * abs(S(tl * 6 + k))); g.rotation_euler = (0, .16 * S(tl * 7 + k * 2), .3 * S(k * 5)); g.scale = (.98 * max(.001, e),) * 3
    if nome == "voa":
        v_ = 7.5; roda(v, -.05 + .10 * S(tl * 3), -.25, tl, 0, 2.6, susto=.55, z=.05 * abs(S(tl * 9))); v["g"].rotation_euler = (0, -.05 + .05 * S(tl * 9), 0); hora(min(2, int(u * 3)))
        for k, g in enumerate(D["ps"]): g.location = (5.6 - (tl * v_ * .62 + k * 1.6) % 11.2, 0, 0)
        for k, g in enumerate(D["fx"]): g.location = (4.0 - (tl * v_ + k * 1.1) % 8.8, 0, 0)
        for k, g in enumerate(D["vt"]): g.location = (2.2 - (tl * 11 + k * .9) % 5.4, .35 + .1 * (k % 3), .25 + .17 * k)
    if nome == "sonho": D["portao"].location = (0, 1.62, 0); hora(0); luz(True); roda(v, -.18, -.62, tl, -8, 0, sono=0 if D["e"] & 1 else 1, cara="triste" if D["e"] & 1 else None); D["capa"].scale = (1, 1, 1); D["bal"].scale = (max(.001, mola(max(0, tl - .08))),) * 3; D["bal"].location = (.10, -.75, 1.72 + .03 * S(tl * 2.4)); [setattr(z, "scale", (0, 0, 0)) for z in D["z"]]
    if nome == "dentro": k = sua(u / .30) + sua((u - .36) / .24) + sua((u - .68) / .24); D["elev"].location = (.85, .45, .02 + 1.02 * k)
    if nome == "final": roda(v, -1.78, -.12, tl, 0, 0, sono=0, cara="triste", e=.78, z=.03, susto=0); D["e"] & 1 and setattr(v["dono"][0], "rotation_euler", (.10, .16, .12 * S(tl * 1.5)))

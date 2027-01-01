"""dobra.py: um floco de neve que dobra a cada minuto (canal scale-shock). O monte fica no meio e o mundo encolhe em volta dele, tudo no tamanho real:
moeda, xícara, bola, gente, táxi, prédios, Empire State e a ilha de Manhattan. Um floco pesa 3 mg; neve solta tem 100 kg/m³, então cada um ocupa 3e-8 m³."""
import math, random
import numpy as np
from kit import mat, caixa, esfera, cil, tubo, texto, vazio, torno, malha
PEGA = ((-.90, -.12, .85), (-.64, -.055, .45))  # onde as luvas seguram o cabo da pá
V1, ALT = 3e-8, .9  # volume de um floco (m³) e altura do monte em raios


def raio(n): return (V1 * 2 ** n / (math.pi * .375 * ALT)) ** (1 / 3)
def minuto(n0, n1, u):
    """dobra aos pulos: cada minuto é um salto curto e um respiro"""
    x = n0 + (n1 - n0) * max(0, min(1, u)); i = math.floor(x); f = min(1, (x - i) / .55); return i + f * f * (3 - 2 * f) if x < n1 else n1


def juntas(nome, cs, m, pai):
    """muitas caixas numa malha só: (x, y, z de baixo, lx, ly, lz)"""
    vs, fs = [], []
    for x, y, z, a, b, h in cs:
        k = len(vs); vs += [(x + i * a / 2, y + j * b / 2, z + l * h) for l in (0, 1) for j in (-1, 1) for i in (-1, 1)]
        fs += [(k, k + 1, k + 5, k + 4), (k + 1, k + 3, k + 7, k + 5), (k + 3, k + 2, k + 6, k + 7), (k + 2, k, k + 4, k + 6), (k + 4, k + 5, k + 7, k + 6)]
    return malha(nome, vs, fs, [m], pai)


def _monte(r):
    """raio 1, altura ALT; encosta com calombos, pé espalhado"""
    rd = random.Random(3); na, nr = 120, 26; fa = [(rd.randint(2, 11), rd.uniform(0, 6.3), rd.uniform(.4, 1)) for _ in range(9)]; vs, fs = [(0, 0, ALT * .99)], []
    for i in range(1, nr + 1):
        t = i / nr; h = ALT * (.75 * (1.06 - math.sqrt(t * t + .08 ** 2) - .06 * t) + .25 * (1 - t * t)) * (1 if t < .99 else 0) - (.02 if i == nr else 0)
        for j in range(na):
            a = j / na * 2 * math.pi; w = sum(p * math.sin(k * a + f + t * 5) for k, f, p in fa) / 6; q = t * 1.12 * (1 + .055 * w * min(1, t * 2)); vs.append((q * math.cos(a), q * math.sin(a), h + .035 * ALT * w * math.sin(math.pi * t)))
    for j in range(na): fs.append((0, 1 + j, 1 + (j + 1) % na))
    for i in range(nr - 1):
        for j in range(na): a, b = 1 + i * na + j, 1 + i * na + (j + 1) % na; fs += [(a, a + na, b + na), (a, b + na, b)]
    return malha("monte", vs, fs, [mat("#f4f9ff", .75, tex="neve", emite=.05)], r, True)


def _rosto(r):
    """a neve tem cara: miúda é fofa (carinha 0), grande fica com fome (carinha 1)"""
    ex = []; E, B, R_ = mat("#141a30", .25, verniz=1), mat("#ffffff", .3, emite=.5), mat("#ff9db4", .7); gs = []
    for j in (0, 1):
        c_ = vazio("cara", (0, 0, 0), r); gs.append(c_); g = vazio("c", (0, .06, -.045), c_); g.scale = (1.3, 1.3, 1.3)
        for s in (-1, 1):
            x = s * (.20 if j == 0 else .23); esfera("olho", .070 if j == 0 else .080, (x, -.50, .47), E, (1, .6, 1.25), g, 24); esfera("brilho", .024, (x - .018, -.552, .505), B, pai=g, seg=12); esfera("bochecha", .06, (s * .33, -.53, .35), R_, (1.1, .4, .7), g, 16)
            if j: tubo("sobr", [(s * .12, -.47, .555), (s * .34, -.45, .635)], .020, E, g, lados=8)
        if j == 0: tubo("boca", [(-.065, -.585, .375), (0, -.61, .345), (.065, -.585, .375)], .014, E, g, lados=8)
        else:
            bo = vazio("bo", (0, -.60, .29), g); ex.append(bo); esfera("bocona", .15, (0, 0, 0), mat("#5a1226", .6), (1.25, .45, .80), bo, 28); esfera("lingua", .085, (0, -.055, -.055), mat("#ff6b86", .5), (1.3, .35, .6), bo, 20)
            for k in range(4): caixa("dente", (.055, .03, .05), (-.10 + k * .067, -.058, .075), B, .01, bo)
    c_ = vazio("cara", (0, 0, 0), r); gs.append(c_); g = vazio("c", (0, .06, -.045), c_); g.scale = (1.3, 1.3, 1.3); D_ = mat("#5a1226", .6)  # cara 2: olhos esbugalhados e um riso de orelha a orelha
    for s in (-1, 1): esfera("globo", .115, (s * .19, -.47, .48), B, (1, .6, 1.1), g, 28); esfera("pup", .040, (s * .17, -.545, .475), E, (1, .6, 1.1), g, 16); tubo("sobr", [(s * .06, -.47, .600), (s * .20, -.45, .655), (s * .34, -.42, .640)], .022, E, g, lados=8)
    bo = vazio("bo2", (0, -.62, .25), g); ex.append(bo); tubo("riso", [(-.27, .11, .13), (-.15, .02, .03), (0, -.02, -.01), (.15, .02, .03), (.27, .11, .13)], .062, D_, bo, lados=14); [caixa("dente", (.060, .03, .055), (x, -.062 + abs(x) * .32, .035 + abs(x) * .30), B, .01, bo, (0, 0, x * 1.5)) for x in (-.17, -.10, -.033, .033, .10, .17)]
    gs.extend(ex)
    return gs


def _gente(r):
    """1,75 m, casaco vermelho, gorro amarelo; de frente"""
    g = vazio("gente", (0, 0, 0), r); R, Az, P = mat("#e8352e", .7), mat("#24407a", .8), mat("#f2bd94", .6); Am, E = mat("#ffc928", .7), mat("#1a1018", .5)
    ps = []
    for s in (-1, 1): q = vazio("p", (s * .11, 0, .78), g); cil("perna", .085, .75, (0, 0, -.36), Az, pai=q, seg=16); esfera("bota", .12, (s * .01, -.05, -.71), E, (1, 1.5, .7), q, 16); ps.append(q)
    torno("casaco", [(.0, .70), (.25, .70), (.27, .95), (.22, 1.30), (.12, 1.42), (0, 1.44)], R, pai=g, seg=24); hd = vazio("hd", (0, 0, 1.44), g); esfera("cabeca", .185, (0, -.01, .14), P, (1, .95, 1.05), hd, 24); esfera("gorro", .195, (0, .01, .22), Am, (1, 1, .75), hd, 24); esfera("pompom", .07, (0, 0, .39), mat("#ffffff", .8), pai=hd, seg=14); cil("cachecol", .15, .08, (0, 0, 1.42), Am, pai=g, seg=20)
    for s in (-1, 1): esfera("olho", .030, (s * .065, -.175, .15), E, pai=hd, seg=12)
    oo = vazio("oo", (0, -.178, .065), hd); esfera("boca", .035, (0, 0, 0), E, (1, .5, 1.1), oo, 12); so = vazio("so", (0, -.184, .075), hd); tubo("sor", [(-.06, .012, .012), (0, 0, -.022), (.06, .012, .012)], .011, E, so, lados=8); bs = []
    for s in (-1, 1): b = vazio("braco", (s * .24, 0, 1.30), g); tubo("b", [(0, 0, 0), (s * .10, -.02, -.25), (s * .14, -.08, -.48)], .07, R, b, lados=12); esfera("luva", .085, (s * .14, -.09, -.53), Am, pai=b, seg=14); bs.append(b)
    return g, bs + ps + [hd, oo, so]


def _taxi(r, x, y, rumo):
    g = vazio("taxi", (x, y, 0), r); g.rotation_euler = (0, 0, rumo); A, P, V_ = mat("#ffc21a", .35, verniz=.8), mat("#1a1c26", .6), mat("#7fb4d8", .15, verniz=1)
    caixa("corpo", (4.6, 1.8, .62), (0, 0, .62), A, .16, g); caixa("teto", (2.3, 1.6, .58), (.1, 0, 1.18), V_, .2, g); caixa("capota", (2.0, 1.55, .10), (.1, 0, 1.48), A, .05, g); caixa("luz", (.7, .25, .22), (.1, 0, 1.64), mat("#fff3c4", .4, emite=.8), .04, g); texto("t", "TAXI", .2, (.1, -.14, 1.64), mat("#1a1c26", .6), prof=.01, pai=g)
    for sx in (-1.45, 1.45):
        for sy in (-1, 1): cil("roda", .36, .22, (sx, sy * .84, .36), P, (math.pi / 2, 0, 0), g, 24); cil("calota", .18, .24, (sx, sy * .84, .36), mat("#d8dce6", .3, .8), (math.pi / 2, 0, 0), g, 16)
    for k in range(9): caixa("xadrez", (.2, .02, .1), (-1.7 + k * .42, -.905, .78), P, 0, g)
    return g


def _rua(r):
    """calçada de placas, prédios de tijolo, postes e árvores de uma rua de Nova York; o monte fica no meio da rua"""
    g = vazio("rua", (0, 0, 0), r); rd = random.Random(11)
    juntas("faixa", [(x, -3.6, .002, 1.6, .16, .01) for x in np.arange(-80, 80, 3.4)] + [(x, 5.2, .002, 1.6, .16, .01) for x in np.arange(-80, 80, 3.4)], mat("#ffd84a", .7), g)
    juntas("calcada", [(x, 11.2, 0, 1.94, 3.9, .16) for x in np.arange(-80, 80, 2)], mat("#c9ced9", .9), g); cores = ("#b5533c", "#d98a4e", "#8f4a3a", "#c9694a", "#e0a868"); janelas = []
    for q, c in enumerate(cores):
        cs = [(-78 + k * 7.6, 18.2, .1, 7.3, 9, 13 + ((k * 7) % 5) * 1.3) for k in range(21) if k % 5 == q]; juntas("predio", cs, mat(c, .9), g); janelas += cs
    juntas("janela", [(x + i * 2.1, 13.66, 2.4 + j * 3.1, 1.1, .12, 1.7) for x, _, _, _, _, h in janelas for i in (-1, 0, 1) for j in range(int((h - 2) / 3.1))], mat("#ffe7a0", .4, emite=.55), g); juntas("beiral", [(x, 13.5, h, 7.5, .7, .5) for x, _, _, _, _, h in janelas], mat("#3a2c33", .8), g)
    for x in range(-60, 61, 15): cil("poste", .09, 5.6, (x + 5, 9.8, 2.8), mat("#2a3040", .5), pai=g, seg=12); esfera("globo", .32, (x + 5, 9.8, 5.7), mat("#fff0c0", .3, emite=1.2), pai=g, seg=16)
    return g


def _cidade(r, n0=0):
    """Manhattan em tamanho real: 3,7 km de largura, quarteirões de 80 x 270 m, Empire State (443 m) ao lado do monte, rios dos dois lados"""
    g = vazio("cidade", (0, 0, 0), r); rd = random.Random(5); cores = ("#f2857f", "#6fb7e8", "#f4c95a", "#b9a6ea", "#7fd0b8", "#f0e6d8"); L = {c: [] for c in cores}
    for iy in range(-90, 150):
        for ix in range(-7, 7):
            x, y = ix * 265 + 132, iy * 82 + 41
            if abs(x) > 1850 or (abs(x) < 720 and -640 < y < 75): continue
            centro = math.exp(-((y - 300) / 1100) ** 2) + .8 * math.exp(-((y + 6300) / 700) ** 2)
            for k in range(3): h = rd.uniform(14, 48) + centro * rd.uniform(0, 210) * (rd.random() ** 1.3); c_ = rd.choice(cores); c_ = "#f4f9ff" if n0 >= 57 and rd.random() < 1.25 - (math.hypot(x, y) - 2900) / 1700 else c_; L.setdefault(c_, []).append((x - 78 + k * 78, y, 0, rd.uniform(50, 70), 58, h))
    for c, cs in L.items(): juntas("bloco", cs, mat(c, .85), g)
    if 34 <= n0 < 46: juntas("jcid", [(x - a / 2 + a * (i + .5) / 4, y - b / 2 - .6, 6 + k * 13, 8, 1, 7) for cs in L.values() for x, y, _, a, b, h in cs if abs(x) < 420 and 75 < y < 620 for i in range(4) for k in range(int((h - 6) / 13))], mat("#fff0b0", .4, emite=.5), g)
    juntas("lado", [(x, 74, 0, 24, 30, 15 + (k * 37 % 5) * 5) for k, x in enumerate(np.arange(-230, 240, 27))], mat("#c9694a", .9), g); juntas("jlado", [(x - 12 + 24 * (i + .5) / 4, 58.6, 3 + j * 4.2, 3.2, .8, 2.3) for k, x in enumerate(np.arange(-230, 240, 27)) for i in range(4) for j in range(int((12 + (k * 37 % 5) * 5) / 4.2))], mat("#ffe7a0", .4, emite=.5), g)
    E, B = mat("#ffb83a", .45, .1, emite=.22), vazio("empire", (545, -60, 0), g)
    for a, b, z, h in ((129, 57, 0, 30), (100, 50, 30, 55), (70, 42, 85, 175), (56, 36, 260, 60), (30, 26, 320, 30)): juntas("e", [(0, 0, z, a, b, h)], E, B)
    juntas("ef", [(i * 9 - 27, -21.4, 92, 3.2, 1.2, 222) for i in range(7)], mat("#7a3a1e", .6), B); cil("domo", 11, 32, (0, 0, 366), mat("#b9c2e0", .3, .6), pai=B, seg=20, r2=6); cil("antena", 6, 62, (0, 0, 412), mat("#8a90b8", .3, .7), pai=B, seg=10, r2=2)
    juntas("chao_ilha", [(0, 6000, .05, 3900, 28000, .1)], mat("#8a93a6", .9), g)
    juntas("rio", [(-9000, 0, 1, 14300, 240000, 2), (3100, 0, 1, 2500, 240000, 2), (0, -68000, 1, 3900, 120000, 2), (0, 70000, 1, 3900, 100000, 2)], mat("#3aa0dc", .25, .15, verniz=1), g); juntas("margem", [(-20000, 0, 0, 9000, 240000, 12), (9000, 0, 0, 9300, 240000, 12)], mat("#9fd08a", .9), g)
    juntas("bairro", [(sx * rd.uniform(4700, 11000) if sx > 0 else -rd.uniform(16500, 20000), rd.uniform(-3000, 16000), 0, 160, 120, rd.uniform(20, 70)) for _ in range(260) for sx in (1,)], mat("#e0b090", .9), g)
    return g


def conta(n):
    v = 2 ** n
    for k, nome in ((18, "quintillion"), (15, "quadrillion"), (12, "trillion"), (9, "billion")):
        if v >= 10 ** k: return f"{v / 10 ** k:.3g} {nome}"
    return f"{v:,}"


def tamanho(n):
    """altura do monte em medidas americanas; no começo, quantos flocos"""
    if n < 7: return f"{2 ** n} flake" + ("s" if n else "")
    p = raio(n) * ALT / .0254
    return f"{p:.1f} inches" if p < 9.95 else f"{p:.0f} inches" if p < 24 else f"{p / 12:,.0f} ft" if p < 63360 else f"{p / 63360:.1f} miles"


def _horizonte(r):
    """a cidade atrás do floco, em medida de cena: uma avenida entre prédios altos, com o Empire State no fim"""
    g = vazio("hz", (0, 0, 0), r); rd = random.Random(8); cs = {c: [] for c in ("#d9744a", "#e8a85a", "#b5533c", "#6f8fc9", "#8f7fd0")}; jan = []
    for s in (-1, 1):
        for k in range(9):
            h, y, x = rd.uniform(4.2, 8.5), 5.5 + k * 3.1, s * (3.3 + rd.uniform(0, .5)); cs[list(cs)[(k * 2 + (s > 0)) % 5]].append((x, y, 0, 3.0, 2.9, h)); jan += [(x - s * 1.52, y + i * .8, .7 + j * .75, .06, .42, .45) for i in (-1, 0, 1) for j in range(int((h - .9) / .75))] + [(x + i * .8, y - 1.47, .7 + j * .75, .42, .06, .45) for i in (-1, 0, 1) for j in range(int((h - .9) / .75))]
    for c, v in cs.items(): juntas("pr", v, mat(c, .85), g)
    juntas("jn", jan, mat("#ffe7a0", .4, emite=.6), g); juntas("fx", [(0, y, .002, .10, .9, .006) for y in np.arange(3, 34, 1.9)], mat("#ffd84a", .7), g); juntas("cl", [(s * 2.0, 18, 0, .5, 30, .06) for s in (-1, 1)], mat("#c9ced9", .9), g)
    E = mat("#ffae2a", .45, .1, emite=.35); q = vazio("esb", (.10, 17, 0), g); q.scale = (.50, .50, .40); juntas("es", [(0, 0, z, a, a, h) for a, z, h in ((3.6, 0, 2), (2.8, 2, 3), (2.0, 5, 3.4), (1.3, 8.4, 1.2), (.7, 9.6, .8))], E, q); cil("an", .12, 2.0, (0, 0, 11.3), mat("#8a90b8", .3, .7), pai=q, seg=10, r2=.03)
    juntas("esj", [(-a / 2 + a * (k + .5) / n, -a / 2 - .02, z + .2, .16, .05, h - .4) for a, z, h, n in ((3.6, 0, 2, 8), (2.8, 2, 3, 6), (2.0, 5, 3.4, 5)) for k in range(n)], mat("#8a3c18", .6), q)
    for x, y, q in ((-.85, 6.5, 0), (.9, 10, 1)): t_ = _taxi(g, x, y, math.pi / 2); t_.scale = (.30,) * 3


def _floco(pai, pos, e):
    """o floco da abertura, com ramos e carinha"""
    f_ = vazio("fl2", pos, pai); f_.scale = (e,) * 3; G, E_ = mat("#ffffff", .3, emite=.6), mat("#141a30", .25, verniz=1)
    for k in range(6):
        a = k * math.pi / 3 + .52; d = lambda q, b: (q * math.cos(a + b), 0, q * math.sin(a + b)); tubo("p", [(0, 0, 0), d(1, 0)], .075, G, f_, lados=6)
        for q in (.52, .72):
            for s in (-1, 1): p0 = d(q, 0); tubo("p2", [p0, (p0[0] + .28 * math.cos(a + s * .9), 0, p0[2] + .28 * math.sin(a + s * .9))], .058, G, f_, lados=6)
    cil("miolo", .46, .14, (0, 0, 0), G, (math.pi / 2, 0, 0), f_, 30); [esfera("olho", .13, (s * .19, -.10, .08), E_, (1, .6, 1.25), f_, 16) for s in (-1, 1)]; tubo("boca", [(-.13, -.10, -.16), (0, -.11, -.23), (.13, -.10, -.16)], .032, E_, f_, lados=6); return f_


def neve_dobra(r, c, nome=None, estrago=0):
    """nome = 'n0_n1': do minuto n0 ao n1 dentro do plano. estrago 1 = sem placar"""
    n0, n1 = (int(v) for v in (nome or "0_10").split("_")); w = vazio("mundo", (0, 0, 0), r); m = vazio("neve", (0, 0, 0), w); _monte(m); cs_ = _rosto(m); fl = vazio("floco", (0, 0, 0), w)
    fs_ = []
    if n0 < 4:  # os primeiros: seis pontas, 4 mm, em pé, com carinha
        G, E_ = mat("#ffffff", .3, emite=.5), mat("#141a30", .25, verniz=1)
        for x_, y_ in ((0, 0), (-.0046, .0012), (.0044, .0016), (-.0004, -.0046)):
            f_ = vazio("f", (x_, y_, 0), fl); fs_.append(f_)
            for k in range(6):
                a = k * math.pi / 3; d = lambda q, b: (q * math.cos(a + b), 0, q * math.sin(a + b) + .0022); tubo("p", [(0, 0, .0022), d(.0021, 0)], .00016, G, f_, lados=6)
                for q in (.0011, .0015):
                    for s in (-1, 1): p0 = d(q, 0); tubo("p2", [p0, (p0[0] + .0006 * math.cos(a + s * .9), 0, p0[2] + .0006 * math.sin(a + s * .9))], .00012, G, f_, lados=6)
            for s in (-1, 1): esfera("olho", .00030, (s * .00042, -.0003, .0024), E_, (1, .6, 1.25), f_, 16)
            cil("miolo", .00105, .0003, (0, 0, .0022), G, (math.pi / 2, 0, 0), f_, 30); tubo("boca", [(-.0003, -.00028, .0018), (0, -.00030, .00165), (.0003, -.00028, .0018)], .00007, mat("#141a30", .4), f_, lados=6)
    coisas = []  # (grupo, tamanho em m): some quando fica pequeno ou grande demais na tela
    if n1 <= 10: _horizonte(r)
    if 2 < n0 < 18:
        q = vazio("moeda", (.0062, .0085, .0097), w); cil("m", .0095, .0015, (0, 0, 0), mat("#d9733a", .3, .6), (math.pi / 2, 0, 0), q, 40); cil("m2", .0078, .0018, (0, 0, 0), mat("#f09050", .35, .4), (math.pi / 2, 0, 0), q, 40); texto("v", "1¢", .009, (0, -.0012, 0), mat("#7a3014", .6), prof=.0004, pai=q); coisas.append((q, .019))
        q = vazio("xicara", (-.036, .100, 0), w); torno("x", [(0, .004), (.030, .004), (.041, .095), (.037, .095), (.028, .012), (0, .012)], mat("#e8352e", .35, verniz=.8), pai=q, seg=36); cil("cafe", .036, .004, (0, 0, .084), mat("#5a3018", .3), pai=q, seg=30); tubo("asa", [(-.040, 0, .078), (-.066, 0, .070), (-.066, 0, .038), (-.036, 0, .026)], .006, mat("#e8352e", .35), q, lados=12); coisas.append((q, .095 if n0 > 6 else 1e-9)); q = vazio("pingue", (.036, -.018, .02), w); esfera("b", .02, (0, 0, 0), mat("#ff8a2a", .45, verniz=.3), pai=q, seg=36); coisas.append((q, .04))
    if n0 < 27:
        q = vazio("bola", (.34, .02, .11), w); esfera("b", .11, (0, 0, 0), mat("#ffffff", .4, verniz=.5), pai=q, seg=36); rd = random.Random(2)
        for v in ((0, -1, 0), (.85, -.45, .25), (-.8, -.5, .33), (.3, -.55, .78), (-.35, -.55, -.75), (.5, -.5, -.7)): L_ = math.sqrt(sum(a * a for a in v)); esfera("g", .034, tuple(a / L_ * .083 for a in v), mat("#1a1c26", .5), pai=q, seg=12)
        coisas.append((q, .22))
    ge, bs = _gente(w) if n1 > 12 and n0 < 38 and not estrago & 8 else (None, None)
    if n1 > 19 and n0 < 48: coisas += [(_rua(w), 14), (_taxi(w, *((2.7, -.8, .12) if n0 > 24 else (.2, 1.55, .10))), 4.6), (_taxi(w, 8.5, 2.2, -.08), 4.6)]
    pa = None
    if estrago & 2:  # pá de neve larga, com o monte em cima
        pa = vazio("pa", (0, 0, 0), w); Az_ = mat("#2f7fe0", .35, .3); caixa("lam", (.80, .66, .025), (0, 0, .012), Az_, .01, pa); caixa("lam2", (.025, .66, .16), (-.40, 0, .08), Az_, .01, pa); tubo("cabo", [(-.40, 0, .10), (-.62, -.05, .42), (-.92, -.12, .88)], .022, mat("#c98d3a", .6, tex="madeira"), pa, lados=12); cil("pun", .03, .22, (-.92, -.12, .88), mat("#e8352e", .4), (math.pi / 2, 0, 0), pa, 14)
        for q_ in PEGA: esfera("luva", .075, q_, mat("#ffc928", .7), (1, 1, 1), pa, 16)
        est = _floco(pa, (0, -.02, .40), .13); mg = [vazio("mg", (0, 0, 0), w) for _ in PEGA]; [cil("m", .070, 1, (0, 0, .5), mat("#e8352e", .7), pai=x_, seg=14) for x_ in mg]
    if False:
        q = vazio("pa", (.62, .0, 0), w); q.rotation_euler = (-.10, .16, -.3); cil("cabo", .018, 1.0, (0, 0, .78), mat("#c98d3a", .6, tex="madeira"), pai=q, seg=14); tubo("punho", [(-.08, 0, 1.34), (-.07, 0, 1.28), (0, 0, 1.25), (.07, 0, 1.28), (.08, 0, 1.34), (-.08, 0, 1.34)], .016, mat("#e8352e", .4), q, lados=10); caixa("lamina", (.34, .03, .40), (0, 0, .18), mat("#2f7fe0", .35, .3), .012, q); coisas.append((q, 1.3))
    if n1 > 36: coisas.append((_cidade(w, n0), 3000))
    ext = []; r.av = r.x2 = None
    if n0 >= 57:  # um jato passa na frente da montanha
        av = vazio("av", (0, 0, 0), r); W_ = mat("#ffffff", .3, verniz=.6); esfera("f", .050, (0, 0, 0), W_, (3.4, .8, .8), av, 20); caixa("a", (.075, .34, .014), (.0, 0, 0), mat("#e8352e", .4), .004, av); caixa("l", (.05, .014, .09), (-.14, 0, .05), mat("#e8352e", .4), .004, av); caixa("l2", (.045, .13, .010), (-.14, 0, .02), mat("#e8352e", .4), .004, av); tubo("t", [(-.18, 0, 0), (-1.6, 0, 0)], .010, mat("#ffffff", .6, emite=.5, alfa=.7), av, lados=8); r.av = av; ext.append(av)
    if estrago & 4:
        x2 = vazio("x2", (0, 0, 0), r); texto("x", "x2", .46, (0, 0, 0), mat("#ffffff", .4, emite=.9), prof=.06, pai=x2, casa=True); r.x2 = x2; ext.append(x2)
    tb = vazio("placar", (0, 0, 0), r); ts = []
    if not estrago & 1:
        caixa("fundo", (1.36, .03, .50), (0, .05, .06), mat("#131c3c", .6), .10, tb)
        for n in range(n0, n1 + 1):
            t = vazio("t", (0, 0, 0), tb); s = tamanho(n); texto("min", "1 HOUR LEFT" if n1 < 7 else f"MINUTE {n}", .19, (0, 0, .19), mat("#ffd21f", .5, emite=.5), prof=.02, pai=t, casa=True); texto("q", s, .22, (0, 0, -.06), mat("#ffffff", .5, emite=.5), prof=.02, pai=t, casa=True); ts.append(t)
    r.dobra = [fs_, cs_, w, m, fl, tb, ts, coisas, ge, bs, n0, n1, pa]; r.mexe2 = [*([pa, est, *mg] if pa else []), *ext, w, m, *fs_, *cs_, fl, tb, *ts, *(g for g, _ in coisas), *([ge, *bs] if ge else [])]


def anima(r, tl, d, q, ate, larg=.80, alto=3.0, az=0, el=0, ini=.62, esc=1, foge=False, cx=0):
    """larg = raio do monte na cena no fim do plano; alto = altura do placar; az/el da câmera, para o placar ficar de frente"""
    fs_, cs_, w, m, fl, tb, ts, coisas, ge, bs, n0, n1, pa = r.dobra; u = (tl - q * d) / max(.01, (ate - q) * d); n = minuto(n0, n1, u); R = raio(n); k = max(0, min(1, u)); K = larg * (ini + (1 - ini) * k) / R
    w.scale = (K,) * 3; f = (n % 1) if u < 1 else 0; pulo = 1 + .05 * math.sin(math.pi * min(1, f * 1.0)); pulo += .012 * math.sin(tl * 7) * (u >= 1); pulo *= 1 + (.13 if n0 > 48 and n0 < 57 else .05) * max(0, min(1, u - 1)) * (n1 > n0); m.scale = (R * pulo, R * pulo, R * pulo) if n > 2.5 else (0, 0, 0)
    for j, x in enumerate(fs_): e = 0 if n > 2.9 else 1 if j == 0 else max(0, min(1, (n - (0 if j == 1 else 1)) * 1.6)); x.scale = (e,) * 3; x.rotation_euler = (0, .10 * math.sin(tl * 7 + j), .5 * math.sin(tl * 1.6 + j))
    qual = 0 if n <= 24.5 else 1 if n < 44 else 2; [setattr(g, 'scale', (1, 1, 1) if j == qual and n > 2.6 else (0, 0, 0)) for j, g in enumerate(cs_[:3])]; fome = 1 if not (n0 == 25) else 1 + 1.0 * max(0, min(1, (n - 27) / .8)) * max(0, min(1, (1.22 - u) / .10)); cs_[3].scale = (fome * (1 + .06 * math.sin(tl * 9)), 1, fome * (1 + .16 * math.sin(tl * 9))); cs_[4].scale = (1, 1, 1 + .10 * math.sin(tl * 8))
    for g, t in coisas:
        v_ = 9 if t == 4.6 else 60 if t < 1000 else 9e9; e = max(0, min(1, (v_ - t * K) / 2)) if t * K > .05 else 0; g.scale = (e, e, e)
        if t == 4.6 and n0 > 24 and g.location[1] < 0:  # o táxi empina e fica preso na neve, de frente para cima
            j = max(0, min(1, (n - 27.0) / 1.5)); j = j * j * (3 - 2 * j); en = max(0, min(1, (u - .98) / .16)); g.rotation_euler = (0, -.10 * j + .05 * math.sin(tl * 15) * j, .12 - 1.05 * j); L_ = (1 - j); q_ = (.44 * R, -1.05 * R, .14 * R); dentro = (.10 * R, -.45 * R, .14 * R); g.location = tuple((2.7, -.8, 0)[i_] * L_ + (q_[i_] * (1 - en) + dentro[i_] * en) * j + (1.3 * math.sin(math.pi * j) if i_ == 2 else 0) for i_ in range(3)); g.scale = (e * (1 - .55 * en) * (n0 < 30),) * 3
    if ge:
        x = max(.75, R * 1.12 + .55) if n > 24.5 else 0; h = 1.75 * K; on = .05 < h < 9; ge.scale = (1, 1, 1) if on else (0, 0, 0); ge.location = (x, -.25 * min(1, R) if n > 24.5 else .14 + .1 * R, .02 * abs(math.sin(tl * 9))); ge.rotation_euler = (0, 0, -.5 if n > 24.5 else .45); a = 2.5 + .3 * math.sin(tl * 13) if R > 1.0 else .25 + .1 * math.sin(tl * 5); bs[0].rotation_euler = (0, a, 0); bs[1].rotation_euler = (0, -a, 0); g_ = .7 * math.sin(tl * 15) if n > 24.5 else 0; bs[2].rotation_euler = (g_, 0, 0); bs[3].rotation_euler = (-g_, 0, 0); fofo = n < 20.9; bs[4].rotation_euler = (.42 if fofo else 0, .10 * math.sin(tl * 3), 0); bs[5].scale = (0, 0, 0) if fofo else (1, 1, 1); bs[6].scale = (1, 1, 1) if fofo else (0, 0, 0)
        if fofo and not pa: ge.rotation_euler = (0, 0, .15 * math.sin(tl * 2.2)); [setattr(bs[i_], 'rotation_euler', (-1.15 + .12 * math.sin(tl * 6), (-1) ** i_ * .25, 0)) for i_ in (0, 1)]
        if pa: ge.scale = (1, 1, 1) if on else (0, 0, 0); bs[0].scale = bs[1].scale = (0, 0, 0); bs[4].rotation_euler = (.30, 0, 0)
        if foge: e = .80 / 1.75 / K; ge.scale = (e,) * 3; bs[0].rotation_euler = (1.5 * math.sin(tl * 15), .45, 0); bs[1].rotation_euler = (-1.5 * math.sin(tl * 15), -.45, 0); ge.location = ((-.74 - .06 * u) / K, (-.85 - .25 * u) / K, (.05 * abs(math.sin(tl * 15))) / K); ge.rotation_euler = (.12, .06 * math.sin(tl * 15), -.25)
    if pa:  # a pá entra por baixo e ergue o monte inteiro; as luvas vão presas no cabo e os braços ligam ombro e luva
        v = tl / d if ge else 1; a = max(0, min(1, v / .24)); b = max(0, min(1, (v - .28) / .26)); a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); px, pz = -.50 * (1 - a), .44 * b; pa.location = (px, 0, pz); m.location = (0, 0, pz + .03 * a + .008 * abs(math.sin(tl * 6))); r.mexe2[1].scale = (.13,) * 3 if a > .9 else (0, 0, 0); r.mexe2[1].rotation_euler = (0, .25 * math.sin(tl * 3), az)
        if ge:
            gx, gy, rz = -1.24 + .62 * px, .02, .95; ge.location = (gx, gy, 0); ge.rotation_euler = (0, 0, rz)
            for s_, q_, x_ in zip((-1, 1), PEGA, r.mexe2[2:4]): o_ = (gx + s_ * .22 * math.cos(rz), gy + s_ * .22 * math.sin(rz), 1.28); v_ = [q_[i_] + (px, 0, pz)[i_] - o_[i_] for i_ in range(3)]; L_ = math.sqrt(sum(k_ * k_ for k_ in v_)); x_.location = o_; x_.rotation_euler = (0, math.acos(v_[2] / L_), math.atan2(v_[1], v_[0])); x_.scale = (1, 1, L_)
        else: m.rotation_euler = (0, 0, az); [setattr(x_, 'scale', (0, 0, 0)) for x_ in r.mexe2[2:4]]
    if foge: m.location = (.10 * R, .62 * R, 0)
    if r.av: r.av.location = (-1.5 + 3.0 * tl / d, -larg * 1.05, larg * .50 + .10 * tl / d); r.av.rotation_euler = (0, -.05, 0)
    if r.x2: k_ = math.exp(-3.2 * f) if u < 1 else 0; e_ = (.35 + .95 * k_) if n > n0 + .02 and u < 1 and f < .75 else 0; r.x2.location = (.12 + cx, -larg * .95, alto - .60); r.x2.rotation_euler = (0, -.12, 0); r.x2.scale = (e_,) * 3
    i = int(math.floor(n + .5)) - n0; tb.location = (cx, -min(.9, larg * 1.2), alto); tb.rotation_euler = (-el, 0, az); tb.scale = (esc,) * 3
    for j, t in enumerate(ts): e = 1 + .10 * max(0, 1 - f * 3) * (n1 > n0); t.scale = (e, 1, e) if j == max(0, min(len(ts) - 1, i)) else (0, 0, 0)

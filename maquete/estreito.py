"""estreito.py: o estreito de Bering de brinquedo: duas ilhas, a linha da data no gelo, placas de dia, bola de neve e urso polar (canal map-twist)"""
import math, random
from kit import mat, caixa, esfera, cil, tubo, texto, vazio, plano, malha
S = math.sin


def _mesa(r, x, y, rx, ry, h, semente):
    """ilha de pedra com o alto chato e neve em cima, como as de verdade"""
    rd = random.Random(semente); n = 22; g = vazio("ilha", (x, y, 0), r)
    raio = [1 + rd.uniform(-.13, .13) for _ in range(n)]
    anel = lambda k, q, z: [(rx * q * raio[i] * math.cos(6.2832 * i / n), ry * q * raio[i] * math.sin(6.2832 * i / n), z + rd.uniform(-.05, .05) * h * (k in (1, 2))) for i in range(n)]
    A = [anel(0, 1.12, -.05), anel(1, .98, h * .35), anel(2, .86, h * .72), anel(3, .78, h)]; vs = [v for a in A for v in a]
    fs = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)]
    malha("rocha", vs, fs, [mat("#5d6f8f", .9), mat("#74869f", .9), mat("#4c5c7c", .9)], g, False, [rd.randrange(3) for _ in fs])
    topo = anel(3, .80, h * .96); alto = anel(3, .62, h * 1.10); N = mat("#ffffff", .7, tex="neve"); vs = topo + alto + [(0, 0, h * 1.14)]
    malha("neve", vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n, 2 * n) for i in range(n)], [N], g, True)
    for i in range(0, n, 2): a = 6.2832 * (i + rd.random()) / n; q = .90 + .16 * rd.random(); esfera("neve_c", h * .10, (rx * 1.08 * q * math.cos(a), ry * 1.08 * q * math.sin(a), h * .02), N, (1.6, 1, .8), g, 14)
    return g


def casinha(r, x, y, z, s, cor):
    g = vazio("casinha", (x, y, z), r); g.scale = (s, s, s); caixa("c", (.9, .8, .6), (0, 0, .3), mat(cor, .7), .02, g)
    for sx in (-1, 1): caixa("t", (.66, .92, .07), (sx * .26, 0, .76), mat("#ffffff", .7, tex="neve"), .02, g, (0, sx * .62, 0))
    caixa("j", (.22, .03, .22), (.2, -.41, .34), mat("#ffd86a", .4, emite=1.1), .01, g); caixa("p", (.2, .03, .36), (-.2, -.41, .18), mat("#3a2418", .7), .01, g)


def mt_estreito(r):
    """gelo do mar partido ao meio pela linha vermelha: de um lado o hoje morno, do outro o amanhã azul; uma ilha de cada lado no fundo"""
    plano("gelo_a", 120, 400, (-60, 190, 0), mat("#eaf2ff", .7, tex="neve", verniz=.1), r); plano("gelo_b", 120, 400, (60, 190, 0), mat("#6fbcf2", .35, tex="neve", verniz=.4), r)
    for k, (y0, cor) in enumerate(((17, "#86c8f5"), (21, "#9dd3f7"), (26, "#b3def9"), (33, "#c8e8fb"), (44, "#dcf1fd"), (62, "#eaf6ff"))): plano("bruma", 120, 400, (60, y0 + 200, .004 + .004 * k), mat(cor, .9), r)  # o azul se desfaz na neblina: sem quina dura no horizonte
    Vm, Br = mat("#ff2740", .45, emite=.35, verniz=.5), mat("#ffffff", .5)
    for k in range(-3, 44): caixa("linha", (.13, .50, .014), (0, -1.2 + k * .5, .010), Vm if k % 2 else Br, .004, r)
    rd = random.Random(4)
    for k in range(13):  # rachas do gelo, sem cruzar a linha
        sx = -1 if k % 2 else 1; x, y = sx * rd.uniform(.5, 3.6), rd.uniform(.6, 9); P = [(x, y, .008)]
        for _ in range(4): x = sx * max(.22, abs(x + rd.uniform(-.5, .5))); y += rd.uniform(.15, .5); P.append((x, y, .008))
        tubo("racha", P, .011, mat("#c3cfdd" if sx < 0 else "#3f8fd0", .6), r, lados=6)
    for k in range(18):
        sx = -1 if k % 2 else 1; x, y, q = sx * rd.uniform(1.5, 5), rd.uniform(3.2, 10), rd.uniform(.22, .62)
        caixa("bloco", (q * 1.2, q, q * .8), (x, y, q * .30), mat("#dfeefb" if sx < 0 else "#4fa9ea", .2, alfa=1, verniz=1), .07 * q, r, (rd.uniform(-.2, .2), rd.uniform(-.2, .2), rd.uniform(0, 1.5)))
    _mesa(r, -3.6, 15, 2.3, 2.0, 1.9, 3); _mesa(r, 4.3, 15.6, 3.0, 2.3, 3.2, 8)
    for x, y, z, s, c in ((-2.6, 12.5, .05, .95, "#e5533d"), (-3.8, 12.3, .05, .85, "#f2b233"), (-1.5, 12.9, .05, .8, "#3f9a8c"), (-3.1, 13.0, .5, .7, "#f4f6f7")): casinha(r, x, y, z, s, c)
    t = vazio("torre", (2.9, 12.9, 0), r); casinha(t, 0, 0, 0, 1.15, "#8792a8")  # do lado de lá só um posto da guarda de fronteira
    for sx in (-1, 1): tubo("perna", [(1.1 + sx * .28, 0, 0), (1.1 + sx * .05, 0, 2.3)], .055, mat("#e6ecf5", .4, 1), t)
    for k in range(4): tubo("x", [(1.1 - .25 + .05 * k, 0, .2 + k * .55), (1.1 + .25 - .05 * k, 0, .55 + k * .55)], .032, mat("#e6ecf5", .4, 1), t)
    esfera("luz", .10, (1.1, 0, 2.4), mat("#ff3b3b", .4, emite=2), pai=t, seg=16)
    return dict(ceu="#8fd0f5", fora=True, luzes=[])


def placa_dia(r, c, nome=None, alta=0):
    """placa de madeira de duas pernas com até 10 letras; lê de longe. alta (estrago): 1 = pernas altas, 4 = neve na borda de cima"""
    neve, alta = alta & 4, alta & 1
    Mo, Q = mat("#7a4a26", .8, tex="madeira"), mat(c or "#ff7a2f", .45, tex="vinil", verniz=.5); s = (nome or "TODAY").upper()
    if alta: g = vazio("alto", (0, 0, .36), r)
    for x in (-.2, .2): cil("perna", .022, .36 + .36 * bool(alta), (x, .02, -.13 + .18 * bool(alta)), Mo, pai=r, seg=12)
    if alta: r = g
    caixa("moldura", (.68, .045, .30), (0, 0, .14), mat("#ffffff", .5, verniz=.4), .03, r); caixa("chapa", (.63, .05, .25), (0, -.005, .14), Q, .025, r)
    tam = min(.19, .60 / (.60 * len(s))); texto("dia", s, tam, (0, -.036, .14 - tam * .0), mat("#ffffff", .4, emite=.30), prof=.014, pai=r)
    for k in range(7 if neve else 0): esfera("gelo", .035, (-.3 + k * .1, 0, .292), mat("#ffffff", .7, tex="neve"), (1.7, 1.1, .7), r, 14)


def bandeira_eua(r, c):
    cil("mastro", .016, .62, (-.24, 0, -.0), mat("#c9d3e2", .3, 1), pai=r, seg=12); esfera("ponta", .028, (-.24, 0, .32), mat("#ffc23a", .3, 1), pai=r, seg=14); h = .27 / 13
    for k in range(13): caixa("faixa", (.46, .015, h), (.0, 0, .295 - h * (k + .5)), mat("#8f1526" if k % 2 == 0 else "#ffffff", .9), 0, r)
    caixa("cantao", (.19, .018, h * 7), (-.135, -.001, .295 - h * 3.5), mat("#1f2a5c", .9), 0, r)
    for j in range(9):  # as 50 estrelas: fileiras de 6 e de 5, desencontradas
        for i in range(5 if j % 2 else 6): esfera("estrela", .0060, (-.213 + (i + .5 * (j % 2)) * .0312, -.011, .2835 - j * .0152), mat("#ffffff", .6), (1, .3, 1), r, 8)


def bola_neve(r, c):
    """bola de neve; mexe2: 10 cacos que saem dela na batida e 4 pontos de rastro"""
    N = mat("#ffffff", .6, tex="neve", emite=.10); m = vazio("bola", (0, 0, 0), r); esfera("b", .20, (0, 0, 0), N, pai=m, seg=32); rd = random.Random(2)
    for _ in range(9): a, b = rd.uniform(0, 6.28), rd.uniform(-1.2, 1.2); esfera("calombo", .07, (.15 * math.cos(a) * math.cos(b), .15 * S(a) * math.cos(b), .15 * S(b)), N, pai=m, seg=14)
    r.mexe2 = [m]
    for k in range(14): v = vazio("caco", (0, 0, 0), r); esfera("k", .06 if k < 10 else .05, (0, 0, 0), N, pai=v, seg=12); r.mexe2.append(v)


def anima_bola(r, tl, d, mov, q, ate, s, p0, p1, alto):
    """p0 -> p1 em arco entre q e ate; na chegada ela estoura em cacos. devolve a posição e a escala"""
    t0, t1 = q * d, ate * d; k = max(0, min(1, (tl - t0) / max(.08, t1 - t0))); k = .14 + .86 * k if mov == "cruza_dir" else k; m, cs = r.mexe2[0], r.mexe2[1:]; bateu = tl - t1
    P = [a + (b - a) * k for a, b in zip(p0, p1)]; P[2] += alto * 4 * k * (1 - k); m.rotation_euler = (tl * 9, tl * 5, 0)
    viva = bateu < 0; m.scale = (1, 1, 1) if viva else (0, 0, 0)
    for i, v in enumerate(cs):
        if i >= 10:  # rastro
            kk = k - .05 * (i - 9); on = viva and 0 < k < 1 and kk > 0
            if not on: v.scale = (0, 0, 0); continue
            Q = [a + (b - a) * kk for a, b in zip(p0, p1)]; Q[2] += alto * 4 * kk * (1 - kk); v.location = tuple((a - b) / s for a, b in zip(Q, P)); v.scale = (1.5 - .28 * (i - 9),) * 3; continue
        if viva or bateu > .7: v.scale = (0, 0, 0); continue
        a = i * 2.4; f = .30 + .07 * (i % 4); t_ = bateu; v.location = (f * math.cos(a) * 3.2 * t_, -.25 * t_ * (1 + i % 3), f * S(a) * 3.4 * t_ + .9 * t_ - 2.6 * t_ * t_); v.scale = (max(.01, 2.1 * (1 - t_ / .7)),) * 3
    return P


def urso(r, c):
    """urso polar em pé, gorducho, de gorro de pele; origem no meio, pés em z=-.3. mexe2: braço esq, braço dir, cabeça, bola na pata"""
    P_, Pe, Cl, Pr = mat("#fffdf6", .75, tex="pelo" if False else "vinil"), mat("#f3ead6", .8), mat("#ffffff", .3, verniz=1), mat("#141018", .35, verniz=1)
    esfera("corpo", .17, (0, .01, -.10), P_, (1.0, .86, 1.12), r, 36); esfera("barriga", .12, (0, -.075, -.11), mat("#ffffff", .8), (1, .6, 1.1), r, 28)
    for sx in (-1, 1): esfera("pe", .062, (sx * .085, -.05, -.262), P_, (1.05, 1.4, .68), r, 20); esfera("sola", .026, (sx * .085, -.138, -.258), mat("#4a3b44", .6), (1.2, .3, 1), r, 14)
    bs = []
    for sx in (-1, 1):
        b = vazio("braco", (sx * .128, -.01, -.02), r); esfera("ombro", .064, (0, 0, 0), P_, pai=b, seg=24); tubo("b", [(0, 0, 0), (sx * .045, -.015, -.06), (sx * .065, -.03, -.135)], .046, P_, b, lados=18); esfera("pata", .052, (sx * .067, -.033, -.15), P_, (1, 1, 1), b, 20)
        for k in (-1, 0, 1): esfera("garra", .010, (sx * .067 + k * .022, -.076, -.168), Pr, (1, 1.4, 1), b, 10)
        bs.append(b)
    h = vazio("cabeca_u", (0, -.01, .075), r); esfera("cabeca", .118, (0, 0, .07), P_, (1.06, .95, .95), h, 36); esfera("focinho", .062, (0, -.105, .045), mat("#ffffff", .7), (1.1, 1, .82), h, 28); esfera("nariz", .026, (0, -.162, .068), Pr, (1.25, .8, .85), h, 20)
    esfera("boca", .020, (0, -.152, .020), mat("#8f1a30", .5), (1.5, .6, .8), h, 16)
    for sx in (-1, 1):
        esfera("olho", .030, (sx * .046, -.092, .100), Cl, (1, .7, 1.12), h, 24); esfera("pupila", .015, (sx * .044, -.113, .099), Pr, (1, .5, 1.15), h, 16); esfera("brilho", .005, (sx * .044 + .006, -.121, .106), mat("#ffffff", .3, emite=1), pai=h, seg=8)
        caixa("sobr", (.05, .012, .012), (sx * .047, -.110, .139), Pr, .005, h, (0, -sx * .30, 0))
    for sx in (-1, 1): esfera("orelha", .042, (sx * .098, .0, .165), P_, (1, .6, 1), h, 20); esfera("orelha_d", .024, (sx * .098, -.022, .165), mat("#e8b9b4", .7), (1, .5, 1), h, 14)
    V, O_ = mat("#a3203a", .8, tex="trico"), mat("#6b4a34", .9); esfera("gorro", .088, (0, .012, .160), V, (1.0, 1, .72), h, 32); tubo("aba", [(.088 * math.cos(6.2832 * k / 16), .012 + .084 * S(6.2832 * k / 16), .162) for k in range(16)], .021, O_, h, True, lados=14)
    esfera("pom", .03, (0, .01, .232), mat("#ffffff", .8, tex="neve"), pai=h, seg=16)
    bo = vazio("na_pata", (.067, -.07, -.225), bs[1]); esfera("bp", .088, (0, 0, 0), mat("#ffffff", .6, tex="neve", emite=.1), pai=bo, seg=24)
    r.mexe2 = [bs[0], bs[1], h, bo]


def anima_urso(r, mov, tl, d, q, ate):
    """fica = respira e pisca o olho para a câmera; ergue = mostra a bola; ataca = arma e joga na hora 'q'; acena = dá tchau. devolve (dz, gira) em tamanho de objeto"""
    be, bd, h, bo = r.mexe2; t0 = q * d; resp = S(tl * 3.1); be.rotation_euler = (0, .10 + .05 * resp, 0); bd.rotation_euler = (0, -.10 - .05 * resp, 0); h.rotation_euler = (0, .06 * S(tl * 1.9), .14 * S(tl * 1.3)); bo.scale = (0, 0, 0); dz = .006 * resp; g = 0
    if mov == "sobe": t0 += .32
    if mov in ("ergue", "sobe"): k = min(1, max(0, tl - t0) / .22); k = 1 - (1 - k) ** 3; bd.rotation_euler = (-.5 * k, -2.5 * k + .08 * S(tl * 9), 0); bo.scale = (1, 1, 1); h.rotation_euler = (0, .12 * S(tl * 5), .10)
    if mov == "ataca":
        a = min(1, tl / max(.1, t0)); a = a * a * (3 - 2 * a); s_ = min(1, max(0, tl - t0) / .12); bd.rotation_euler = (1.1 * a - 2.3 * s_, -2.5 * a + 1.1 * s_, 0); be.rotation_euler = (-.9 * a + .7 * s_, .5 * a, 0); g = -.16 * a + .34 * s_ * math.exp(-3 * max(0, tl - t0)); bo.scale = (1, 1, 1) if tl < t0 + .05 else (0, 0, 0); h.rotation_euler = (-.1 * a, 0, 0); dz += .05 * S(math.pi * s_)
    if mov == "acena": bd.rotation_euler = (0, -2.35 + .38 * S(tl * 12), 0); dz += .012 * abs(S(tl * 6)); h.rotation_euler = (0, .15 * S(tl * 6), 0)
    return dz, g


def monte_neve(r, c):
    """monte de neve de onde alguém sai"""
    N = mat("#ffffff", .7, tex="neve"); rd = random.Random(6)
    for x, y, q in ((0, 0, .17), (-.17, .01, .13), (.17, .02, .13), (-.30, .03, .08), (.30, .0, .085), (-.06, -.08, .11), (.10, -.09, .09)): esfera("m", q, (x, y, -.3 + q * .42), N, (1.35, 1, .95), r, 26)

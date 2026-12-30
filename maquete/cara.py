"""Cara do canal: o que faz cada canal parecer feito por outra mão, em dados (yaml: motor_25d.cara; chega aqui em props["cara"]).
Sem `cara` tudo sai como sempre saiu. As placas de número por forma ficam aqui; boneco, letra, luz e acabamento leem os mesmos dados."""
from kit import *
import kit as KIT

DADOS = {}  # a cara do vídeo que está sendo montado


def usa(c):
    """liga a cara antes de montar qualquer peça (os materiais e as letras já nascem com ela)"""
    DADOS.clear(); DADOS.update(c or {})
    if DADOS.get("letra_3d"): KIT.troca_letra(DADOS["letra_3d"])
    a = DADOS.get("acabamento") or {}; KIT.BRILHO = a.get("verniz", 1); KIT.ASPERO = a.get("aspereza", 1)


def do(bloco, chave, padrao=None): return (DADOS.get(bloco) or {}).get(chave, padrao)


def _prisma(nome, borda, y0, y1, m, pai):
    """chapa recortada: contorno (x, z) no sentido anti-horário visto de frente, de y0 (frente) a y1 (fundo)"""
    n = len(borda); vs = [(x, y, z) for y in (y0, y1) for x, z in borda]; o = vazio(nome, (0, 0, 0), pai)
    cx, cz = sum(p[0] for p in borda) / n, sum(p[1] for p in borda) / n; vs += [(cx, y0, cz), (cx, y1, cz)]
    malha(nome + "_f", vs, [(2 * n, i, (i + 1) % n) for i in range(n)] + [(2 * n + 1, n + (i + 1) % n, n + i) for i in range(n)], [m], o)
    malha(nome + "_l", vs, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], [m], o); return o


def _cresce(borda, d):
    """o mesmo contorno (convexo) afastado d para fora"""
    n = len(borda); r = []
    for i in range(n):
        (ax, az), (bx, bz), (cx, cz) = borda[i - 1], borda[i], borda[(i + 1) % n]
        n1, n2 = V((bz - az, 0, ax - bx)).normalized(), V((cz - bz, 0, bx - cx)).normalized(); k = 1 + n1.x * n2.x + n1.z * n2.z; r.append((bx + d * (n1.x + n2.x) / k, bz + d * (n1.z + n2.z) / k))
    return r


def _letras(r, n, cor, cor2, z=0, sub=.33, y=0, prof=.03, emite=.12, zr=-.56, tam=1):
    """número e rótulo; devolve a largura do maior"""
    t = texto("num", n["texto"], tam, (0, y, z), mat(cor, .6, emite=emite, tex="liso"), prof=prof, pai=r); lg = t.dimensions.x
    if n["rotulo"].strip(): lg = max(lg, texto("rot", n["rotulo"], sub, (0, y, zr), mat(cor2, .6, emite=emite, tex="liso"), prof=.015, pai=r).dimensions.x)
    return lg


def _estrada(r, n, c):
    """marco de trilha: tábua com ponta de seta, letra entalhada clara, pendurada por duas hastes de ferro"""
    so = not n["rotulo"].strip(); lg = _letras(r, n, c.get("letra", "#fff3d2"), c.get("rotulo", "#ffc861"), y=.09, prof=.035, emite=.18); a, b = (.44, -.44) if so else (.46, -.82); w = lg / 2 + .22; m = (a + b) / 2
    borda = [(-w, b), (w, b), (w + .30, m), (w, a), (-w, a)]  # ponta na frente: aponta como placa de trilha
    _prisma("tab", borda, .14, .26, mat(c.get("fundo", "#6b3a1c"), .8, tex="madeira"), r)
    ks = _cresce(borda, -.055)
    for (x0, z0), (x1, z1) in zip(ks, ks[1:] + ks[:1]): tubo("filete", [(x0, .135, z0), (x1, .135, z1)], .014, mat(c.get("letra", "#fff3d2"), .7, emite=.12, tex="liso"), r, lados=6, passos=1)
    Fe = mat("#3a3f45", .4, 1)
    for x in (-w * .72, w * .72): cil("haste", .022, 1.4, (x, .2, a + .68), Fe, pai=r, seg=10); cil("preg", .045, .03, (x, .125, a - .12), Fe, (math.pi / 2, 0, 0), r, 14)
    return 2 * w + .42


def _neon(r, n, c):
    """letreiro de néon: letra acesa num fundo quase preto, moldura de tubo de vidro com as pontas soltas e o fio"""
    so = not n["rotulo"].strip(); A, B_ = c.get("letra", "#ff2f96"), c.get("rotulo", "#18dcf2"); a, b = (.42, -.42) if so else (.42, -.80); Pt = mat("#07030f", 1, tex="liso")
    t = texto("num", n["texto"], 1, (0, .06, 0), mat(_mistura(A, "#ffffff", .70), 1, emite=1.1, tex="liso"), prof=.03, pai=r); lg = t.dimensions.x
    texto("num_e", n["texto"], 1, (.0, .13, 0), mat(A, 1, emite=.55, tex="liso"), prof=.05, pai=r)
    if not so: lg = max(lg, texto("rot", n["rotulo"].lower(), .34, (0, .06, -.54), mat(B_, 1, emite=.80, tex="liso"), prof=.02, pai=r).dimensions.x)
    w = lg / 2 + .26; caixa("fundo", (2 * w + .10, .05, a - b + .10), (0, .22, (a + b) / 2), Pt, .02, r)
    brilha = lambda x, z, lx, lz, cor, f_: KIT.Obj("luz_neon", [KIT._faces([(x - lx, .185, z - lz), (x + lx, .185, z - lz), (x + lx, .185, z + lz), (x - lx, .185, z + lz)], [(0, 1, 2, 3)], True, 0, np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]]))], [mat(cor, 1, emite=f_, alfa=.80, tex="poca")], r)
    brilha(0, 0, w * 1.15, .56, _mistura(A, "#000000", .62), .06)  # a luz do tubo na chapa: segura o brilho sem lavar a cor da letra
    q = .16; arco = lambda cx, cz, a0: [(cx + q * math.cos(a0 + k * math.pi / 8), .12, cz + q * math.sin(a0 + k * math.pi / 8)) for k in range(5)]
    pts = [(.10, .12, b)] + arco(w - q, b + q, -math.pi / 2) + arco(w - q, a - q, 0) + arco(-w + q, a - q, math.pi / 2) + arco(-w + q, b + q, math.pi) + [(-.10, .12, b)]
    tubo("neon", pts, .026, mat(B_, 1, emite=.95, tex="liso"), r, lados=10, passos=3)
    for x in (-.10, .10): cil("ponta", .036, .10, (x, .14, b), mat("#2a2338", .4), (0, math.pi / 2, 0), r, 12)
    for x in (-w * .8, w * .8): tubo("fio", [(x, .24, a), (x * 1.02, .24, a + .5), (x * .98, .24, a + 1.3)], .016, mat("#0c0818", .6), r, lados=6)
    return 2 * w + .10


def _etiqueta(r, n, c):
    """etiqueta de papel de loja antiga: cantos cortados, ilhós, barbante e letra impressa em tinta escura"""
    so = not n["rotulo"].strip(); Pa, Ti = c.get("fundo", "#f3e3bd"), c.get("letra", "#2b2018"); lg = _letras(r, n, Ti, c.get("rotulo", "#9c2f22"), y=.128, prof=.012, emite=0, sub=.33, tam=1.06); a, b = (.46, -.46) if so else (.46, -.84); w = lg / 2 + .20; m = (a + b) / 2; k = .26
    borda = [(-w - .34, a - k), (-w - .34, b + k), (-w - .34 + k, b), (w, b), (w, a), (-w - .34 + k, a)]
    _prisma("pap", borda, .15, .19, mat(Pa, .95, emite=.30, tex="liso"), r); _prisma("pap2", _cresce(borda, -.055), .1475, .16, mat(c.get("rotulo", "#9c2f22"), .95, tex="liso"), r); _prisma("pap3", _cresce(borda, -.072), .145, .16, mat(Pa, .95, emite=.30, tex="liso"), r)
    torno("ilhos", [(.045, 0), (.05, .02), (.085, .02), (.095, 0)], mat("#b08a3a", .35, 1), (-w - .16, .148, m), (math.pi / 2, 0, 0), r, 24); cil("furo", .048, .01, (-w - .16, .143, m), mat("#1a1410", .9, tex="liso"), (math.pi / 2, 0, 0), r, 20)
    tubo("barbante", [(-w - .16, .13, m), (-w - .22, .06, m + .30), (-w * .55, .10, a + .35), (-w * .2, .16, a + 1.4)], .017, mat("#c9a86a", .95, tex="pano"), r, lados=8)
    return 2 * w + .44


def _regua(r, n, c):
    """fita de medição de obra: amarela, riscos pretos em cima e embaixo, pontas de aço com faixa de perigo; número gravado em preto"""
    so = not n["rotulo"].strip(); Am, Pr = c.get("fundo", "#ffc400"), mat(c.get("letra", "#12161c"), .6, tex="liso"); lg = _letras(r, {**n, "rotulo": n["rotulo"].upper()}, c.get("letra", "#12161c"), c.get("rotulo", "#12161c"), y=.10, prof=.02, emite=0, sub=.40, zr=-.60, z=-.06, tam=1.18); a, b = (.44, -.50) if so else (.44, -.88); w = lg / 2 + .30; h = a - b; m = (a + b) / 2
    caixa("fita", (2 * w, .05, h), (0, .16, m), mat(Am, .45, emite=.10, tex="liso"), .012, r); N = max(8, round(2 * w / .085))
    for i in range(1, N): x = -w + 2 * w * i / N; l = .13 if i % 5 == 0 else .075; caixa("risco", (.014 if i % 5 else .020, .008, l), (x, .132, a - l / 2 - .01), Pr, 0, r); caixa("risco", (.014, .008, .06), (x, .132, b + .04), Pr, 0, r)
    for s in (-1, 1):
        X = s * (w + .13); caixa("garra", (.26, .12, h + .16), (X, .16, m), mat("#1a1f26", .5, tex="liso"), .012, r)
        for k in range(4): z = b + (k + .5) * h / 4; malha("faixa", [(X - .13, .098, z - .11), (X + .13, .098, z + .03), (X + .13, .098, z + .13), (X - .13, .098, z - .01)], [(0, 1, 2, 3)], [mat(Am, .5, emite=.12, tex="liso")], r)
        for z in (a - .02, b + .02): cil("paraf", .035, .03, (X, .09, z), mat("#c8d0d8", .3, 1), (math.pi / 2, 0, 0), r, 6)
        tubo("cabo", [(X, .18, a + .05), (X, .18, a + 1.5)], .020, mat("#8a939c", .35, 1), r, lados=6)
    return 2 * w + .54


FORMAS = {"estrada": _estrada, "neon": _neon, "etiqueta": _etiqueta, "regua": _regua}


def placa(n):
    """placa de número na forma do canal; devolve (raiz, largura) ou None = a placa de sempre"""
    c = DADOS.get("placa") or {}; f = FORMAS.get(c.get("forma"))
    if not f: return None
    r = vazio("numero"); return r, f(r, n, c)


# ------------------------------------------------------------ luz: a mesma cena, outra mão no refletor
def _mistura(a, b, k): f = lambda c: [int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]; return "#%02x%02x%02x" % tuple(round(p + (q - p) * k) for p, q in zip(f(a), f(b)))


def trio(T):
    """luz de três pontos do cenário com a mão do canal: força de cada ponto e, se houver, a cor que puxa a chave e a contraluz"""
    L = DADOS.get("luz")
    if not L: return T
    (kc, kw, kd), (cc, cw, cd), (a1, a2, a3, af) = T["chave"], T["contra"], T["amb"]; t = L.get("tinge", .5)
    if L.get("cor_chave"): kc = _mistura(kc, L["cor_chave"], t)
    if L.get("cor_contra"): cc = _mistura(cc, L["cor_contra"], min(1, t * 1.4))
    return {**T, "chave": (kc, kw * L.get("chave", 1), kd), "contra": (cc, cw * L.get("contra", 1), cd), "amb": (a1, a2, a3, af * L.get("ambiente", 1)), "forca_rosto": L.get("rosto", 1)}


def ilumina(x, ja):
    """o que é do quadro inteiro: ambiente de dentro de casa, exposição e o brilho em volta do que é aceso"""
    L = DADOS["luz"]; x["amb"] *= 1 if ja else L.get("ambiente", 1); x["pos"] = {**x["pos"], "exposicao": x["pos"]["exposicao"] * L.get("exposicao", 1), "brilho": x["pos"]["brilho"] * L.get("halo", 1)}


# ------------------------------------------------------------ boneco: golas, mangas e rosto
def gola(nome, tipo, f, t, C, D, raio):
    """gola do apresentador: 'fina', 'lenco' (de explorador), 'camisa' (colarinho e gravata) ou 'alta' (macacão com zíper)"""
    W2 = 2 * math.pi; anel = lambda R, z, n=14: [(R * math.cos(k * W2 / n), R * math.sin(k * W2 / n), z) for k in range(n)]; cor = do("boneco", "cor_gola")
    if tipo == "fina": tubo(nome + "_gola", anel(.088, .372), .017, mat(cor or f["cor_detalhe"], .85, tex="pano"), t, True, lados=12); return
    if tipo == "lenco":
        m = mat(cor or "#c8321f", .9, tex="pano"); tubo(nome + "_gola", [(x, y * 1.05, z + .10 * y) for x, y, z in anel(.092, .378)], .024, m, t, True, lados=12)
        n = 9; vs = []; R = lambda z: raio(z) + .016  # a ponta do lenço desce no peito, colada na curva do tronco
        for j in range(6):
            z = .365 - .030 * j; la = .92 * (1 - j / 5.2)
            for i in range(n): a = la * (i / (n - 1) * 2 - 1); vs.append((R(z) * math.sin(a), -R(z) * math.cos(a) - .004, z))
        malha(nome + "_lenco", vs, [(j * n + i, (j + 1) * n + i, (j + 1) * n + i + 1, j * n + i + 1) for j in range(5) for i in range(n - 1)], [m], t, True)
        for i in range(-2, 3): esfera(nome + "_bola", .0085, (R(.325) * math.sin(i * .24), -R(.325) * math.cos(i * .24) - .006, .325 + .006 * (i % 2)), mat("#fff3d2", .8, tex="liso"), (1, .5, 1), t, 8)
        return
    if tipo == "camisa":
        B = mat("#f4efe2", .85, tex="pano"); G = mat(cor or "#7a2230", .7, tex="pano"); tubo(nome + "_gola", anel(.082, .385), .020, B, t, True, lados=12)
        for s in (-1, 1):
            b = malha(nome + "_aba", [(s * .004, -.108, .392), (s * .078, -.082, .398), (s * .080, -.128, .335), (s * .030, -.142, .328)], [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], [B], t); b = malha(nome + "_aba", [(s * .004, -.106, .392), (s * .078, -.080, .398), (s * .080, -.126, .335), (s * .030, -.140, .328)], [(3, 2, 1, 0) if s < 0 else (0, 1, 2, 3)], [B], t)
        R = lambda z: raio(z) + .012; esfera(nome + "_no", .021, (0, -.128, .352), G, (1, .7, 1), t, 16)
        L = [(.016, .335), (.030, .20), (.034, .12), (0, .075)]; vs = [(x_, -R(z) - .006, z) for w_, z in L for x_ in (-w_, w_)]; malha(nome + "_gravata", vs, [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(3)], [G], t, True); return
    if tipo == "alta":
        torno(nome + "_gola", [(.098, .30), (.112, .345), (.110, .40), (.104, .425), (.092, .425), (.088, .37)], C, pai=t, seg=32); tubo(nome + "_gola_f", anel(.110, .372, 20), .010, mat("#e8eef2", .25, .6), t, True, lados=8); tubo(nome + "_gola_z", [(0, -.108, .34), (0, -.114, .38), (0, -.108, .42)], .007, mat("#d4dbe8", .22, 1), t, lados=6)


def rosto(nome, h, tem_estampa=False):
    """sardas no lugar da bochecha, ou a olheira de quem não dorme"""
    tipo = do("boneco", "bochecha")
    if tipo == "sardas":
        S_ = mat(do("boneco", "cor_sarda", "#8a4a26"), .7, tex="liso")
        for s in (-1, 1):
            for x, z, q in ((.066, .080, .0062), (.092, .086, .0070), (.116, .078, .0062), (.080, .062, .0056), (.104, .060, .0060)): r = math.sqrt(max(0, .2 ** 2 - x * x - ((z - .13) / 1.02) ** 2)); esfera(nome + "_sarda", q, (s * x, -r * .96 - .0005, z), S_, (1, .35, 1), h, 8)
    if do("boneco", "olheira"):
        O_ = mat(do("boneco", "olheira"), .8, alfa=.55)
        for s in (-1, 1): tubo(nome + "_olheira", [(s * .073 + .040 * math.sin(a), -.183 + .20 * abs(.040 * math.sin(a)) + .010 * (1 - math.cos(a)), .137 - .066 * math.cos(a)) for a in (-.85, -.45, 0, .45, .85)], .0055, O_, h, lados=8)

"""A Lua e os países como faixa que dobra: a bola, a faixa por cima (Canadá ou os 48 estados), o rolo que desenrola, a sobra e o alce.
Tamanho de verdade ao longo da faixa: 1 raio = 1.737,4 km, então o Canadá (5.514 km) passa de uma beirada à outra (5.458 km) e os 48 estados (4.654 km) param 26,5 graus antes.
Para o lado (norte e sul) a faixa é apertada em 0,66 para a Lua aparecer; a sobra de 56 km também está no tamanho certo (14 vezes menor que o vão dos 48 estados): para ler, a câmera chega perto. Contornos: maquete/mapas_lua.json."""
import json, pathlib
from kit import *

ML = json.loads((pathlib.Path(__file__).parent / "mapas_lua.json").read_text(encoding="utf-8")); W2 = math.pi * 2
R, KM, LADO, TOMBO = .3, 1737.4, .66, dict(canada=math.radians(42), usa=math.radians(30), fita=math.radians(26))
SOBRA = 56 / KM * R  # 35 milhas de verdade: .0097, contra .139 do vão de 500 milhas
TINTA = dict(canada=("#e8202e", "#ff5c4d", "#fff0dc", "#c4122a"), usa=("#2467f0", "#ffc23d", "#f3f7ff", "#ff5a5a"), fita=("#ffd23c",) * 4)
FIM = dict(canada=5514 / KM, usa=4654 / KM, fita=math.pi)


def esf(a, b, r): return (-r * math.cos(b) * math.cos(a), r * math.sin(b), r * math.cos(b) * math.sin(a))


def _dobra(nome, col, m, pai, plano_=False, esc=1.0, alt=1.035):
    """uma coluna da faixa, dobrada sobre a bola ou deitada na folha"""
    g = []; c = ML[nome]["cx"]; mx, my = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2; H, B = R * alt, R * .992
    pt = lambda q, r: (((q[0] - mx) / KM * R * esc, -.016 if r > R else .016, (q[1] - my) / KM * R * esc) if plano_ else esf(q[0] / KM, q[1] / KM * LADO, r))
    nr = lambda q: ((0, -1, 0) if plano_ else esf(q[0] / KM, q[1] / KM * LADO, 1))
    for f in col["f"]:
        P = f["p"] if not plano_ else f["p"]; T = np.array([pt(q, H) for q in P], float).reshape(-1, 3, 3); N = np.array([nr(q) for q in P], float).reshape(-1, 3, 3)
        g.append((T, N, f["c"], None))
    vs, fs = [], []
    for w in col["w"]:
        b = len(vs); n = len(w); vs += [pt(q, H) for q in w] + [pt(q, B) for q in w]; fs += [(b + k, b + n + k, b + n + k + 1, b + k + 1) for k in range(n - 1)]
    if fs: a = _faces_(vs, fs, 4); b = _faces_(vs, [f[::-1] for f in fs], 4); g += [a, b]
    usa = sorted({x[2] for x in g}); return Obj("faixa", [(x[0], x[1], usa.index(x[2]), x[3]) for x in g], [m[k] for k in usa], pai)


def _faces_(vs, fs, q):
    C = np.asarray(vs, float)[np.asarray(fs, int)]; N = np.cross(C, np.roll(C, -1, 1)).sum(1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); return C, np.repeat(N[:, None], 4, 1), q, None


def _tomba(p, t):
    """gira em torno de X (o tombo da faixa), do espaço da faixa para o da Lua; t negativo desfaz"""
    c, s = math.cos(t), math.sin(t); return p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c


def na_faixa(p, nome):
    """ângulo ao longo da faixa e para o lado, de um ponto (ou direção) no espaço da Lua"""
    x, y, z = _tomba(p, -TOMBO[nome]); l = math.sqrt(x * x + y * y + z * z); return math.atan2(z, -x), math.asin(max(-1, min(1, y / l)))


def cume(nome, a):
    """ângulo na linha do contorno (vista de frente) por onde passa a faixa em `a`"""
    b = math.atan(math.sin(a) * math.tan(TOMBO[nome])); return math.acos(max(-1, min(1, math.cos(b) * math.cos(a))))


def altura(nome, p, ang, alt=1.035):
    """raio de verdade embaixo de uma direção: em cima do mapa já desenrolado (até ang) ou na Lua nua"""
    if nome not in ML: return R * (1.04 if nome else 1)
    a, b = na_faixa(p, nome); x, y = a * KM, b * KM / LADO; i = int(math.degrees(a) // 3)
    if a > ang or a < 0: return R
    for col in ML[nome]["cols"]:
        if abs(col["i"] - i) > 1: continue
        for f in col["f"]:
            T = np.array(f["p"], float).reshape(-1, 3, 2); d = [(T[:, (k + 1) % 3, 0] - T[:, k, 0]) * (y - T[:, k, 1]) - (T[:, (k + 1) % 3, 1] - T[:, k, 1]) * (x - T[:, k, 0]) for k in range(3)]
            if (((d[0] >= 0) & (d[1] >= 0) & (d[2] >= 0)) | ((d[0] <= 0) & (d[1] <= 0) & (d[2] <= 0))).any(): return R * alt
    return R


def bola(r, c=None, nome=None, baixa=.3, letreiro=False):
    """a Lua inteira, com crateras em relevo na curva dela; embaixo da faixa a borda da cratera é baixa, senão ela rasga o mapa"""
    lat = [q[1] / KM * LADO for col in ML[nome]["cols"] for f in col["f"] for q in f["p"]] if nome in ML else [0]; lat = (min(lat), max(lat))
    Cl, Me, Es = mat(c or "#d9d6e6", .92, tex="regolito"), mat("#eceaf6", .9, tex="regolito"), mat("#8f8aa8", .95, tex="regolito"); esfera("lua", R, (0, 0, 0), Cl, pai=r, seg=72)
    for lo, la, q in ((-38, 30, .075), (20, 8, .05), (48, 44, .06), (-15, -20, .085), (35, -32, .07), (-55, -8, .055), (4, 52, .06), (66, 2, .05), (-30, 62, .05), (8, -52, .06), (-62, -40, .05), (-4, 22, .034), (28, 28, .03), (-28, 4, .03), (14, -8, .026), (52, -14, .028), (100, 20, .07), (-100, 15, .07), (80, -40, .06), (-80, 45, .05)):
        k = 1
        if letreiro and -52 < lo < 52 and -50 < la < -10: continue  # a cratera escura comia as letras de MOON
        if nome in ML: a, b = na_faixa((math.cos(math.radians(la)) * math.sin(math.radians(lo)), -math.cos(math.radians(la)) * math.cos(math.radians(lo)), math.sin(math.radians(la))), nome); e = 1.3 * q / R; k = baixa if -e < a < FIM[nome] + e + SOBRA / R and lat[0] - e < b < lat[1] + e else 1
        if k < 1 and a > FIM[nome] - .75: continue  # na ponta leste, onde a história acontece, o fundo escuro da cratera no meio das ilhas virava caco
        g = vazio("crat", (0, 0, 0), r); g.rotation_euler = (math.radians(90 - la), 0, math.radians(lo)); z = lambda p, h: (p, math.sqrt(R * R - p * p) + h * k)
        torno("beira", [z(q * .74, .0005), z(q * .84, .006), z(q * .93, .009), z(q * 1.04, .006), z(q * 1.25, -.001)], Me, pai=g, seg=36); torno("fundo", [z(.0008, .0016), z(q * .3, .0016), z(q * .55, .0016), z(q * .8, .0016)], Es, pai=g, seg=32)


def alce(r, c=None, susto=0):
    """alce de brinquedo: focinho comprido, galhada larga, olhos enormes; origem no meio, cascos em z=-.3"""
    Pe, Cl, Ga, Ca = mat(c or "#8a4520", .7, tex="vinil", verniz=.15), mat("#c98248", .7, tex="vinil", verniz=.15), mat("#ffe2a0", .5, verniz=.4), mat("#2a1810", .5); Br, Pr = mat("#ffffff", .25, verniz=1), mat("#140d18", .2, verniz=1); r.mexe2 = []
    esfera("corpo", .15, (.07, .02, .0), Pe, (1.25, .85, .95), r, 32); esfera("corcova", .11, (-.03, .01, .085), Pe, (1.1, .85, .8), r, 28); esfera("rabo", .035, (.26, .03, .05), Cl, pai=r, seg=14)
    for x, y in ((-.03, -.07), (-.03, .08), (.17, -.07), (.17, .08)):
        p = vazio("pata", (x, y, -.07), r); r.mexe2.append(p); tubo("perna", [(0, 0, .03), (.004, 0, -.09), (0, 0, -.19)], .027, Pe, p, lados=12); esfera("casco", .038, (-.006, -.004, -.208), Ca, (1.1, 1.2, .62), p, 16)
    h = vazio("cabeca_a", (-.14, -.05, .13), r); r.mexe2.append(h); tubo("pescoco", [(.1, .05, -.08), (.03, .03, -.02), (0, 0, .03)], .062, Pe, h, lados=16)
    esfera("cabeca", .088, (0, -.01, .05), Pe, (1, .95, 1), h, 28); esfera("focinho", .075, (-.055, -.075, -.015), Cl, (1.1, 1.15, .85), h, 28); esfera("papo", .03, (-.0, -.03, -.085), Pe, (.8, .8, 1.5), h, 16)
    for x in (-.085, -.045): esfera("venta", .011, (x, -.155, .0), Ca, (1, .6, 1.2), h, 12)
    esfera("boca", .024, (-.062, -.143, -.045), mat("#7a1226", .5), (1.3, .6, .9 if susto else .45), h, 16)
    for sx in (-1, 1):
        esfera("olho", .042, (sx * .043 - .012, -.078, .088), Br, (1, .75, 1.1), h, 24); esfera("pupila", .019, (sx * .043 - .016, -.108, .086), Pr, (1, .5, 1.1), h, 16); esfera("brilho", .006, (sx * .043 - .009, -.119, .094), mat("#ffffff", .3, emite=1), pai=h, seg=8)
        esfera("orelha", .03, (sx * .098, .0, .105), Cl, (1.3, .5, .7), h, 14)
        tubo("haste", [(sx * .035, 0, .12), (sx * .085, -.005, .165), (sx * .13, -.005, .185)], .017, Ga, h, lados=10); esfera("palma", .075, (sx * .175, -.005, .215), Ga, (1.05, .28, .72), h, 24)
        for k, (dx, dz) in enumerate(((-.05, .062), (0, .078), (.05, .068), (.085, .03))): tubo("ponta", [(sx * (.175 + dx * .7), -.005, .215 + dz * .55), (sx * (.175 + dx * 1.15), -.005, .215 + dz * 1.25)], .0125, Ga, h, lados=8, fim=.5)


def _bandeirola(r, s, a):
    """marco de milhas espetado na Lua nua, abaixo da faixa (nunca tapa o mapa), de frente para a câmera; anda para o lado junto com a ponta"""
    lo, la = (a - math.pi / 2) * .55, math.radians(-40); g = vazio("marco", (R * math.cos(la) * math.sin(lo), -R * math.cos(la) * math.cos(lo) - .13, R * math.sin(la) - .005), r); cil("haste", .008, .09, (0, .04, 0), mat("#ffffff", .3), (math.pi / 2, 0, 0), g, 10); caixa("pl_m", (.31, .012, .11), (0, 0, 0), mat("#0a1f44", .5), .008, g); caixa("pl_f", (.294, .016, .094), (0, -.001, 0), mat("#ffb400", .4, emite=.1, verniz=.6), .006, g); texto("et_g", s, .064, (0, -.011, 0), mat("#0a1f44", .5), prof=.004, pai=g); return g


def _rolo(g, b0, b1, q, rr, m):
    """o mapa enrolado: a estampa dos estados continua na volta do rolo e cada ponta mostra a espiral do papel"""
    nb, na = 26, 24; P = lambda j, k: (rr * math.cos(W2 * k / na), (q + rr * math.sin(W2 * k / na)) * math.sin(b0 + (b1 - b0) * j / nb), (q + rr * math.sin(W2 * k / na)) * math.cos(b0 + (b1 - b0) * j / nb))
    rd = np.random.default_rng(7); S = [(rd.uniform(0, nb), rd.uniform(0, na), int(rd.choice([0, 1, 2, 0, 1] if len(m) < 5 or m[0] is m[1] else [0, 1, 2, 3, 1]))) for _ in range(16)]; fs, ql = [], []
    for j in range(nb):
        for k in range(na): fs.append((j * (na + 1) + k, j * (na + 1) + k + 1, (j + 1) * (na + 1) + k + 1, (j + 1) * (na + 1) + k)); ql.append(min(S, key=lambda s: ((s[0] - j) * 1.1) ** 2 + min(abs(s[1] - k), na - abs(s[1] - k)) ** 2)[2])
    malha("rolo_t", [P(j, k) for j in range(nb + 1) for k in range(na + 1)], fs, m[:4], g, True, ql); Pa, Li = mat("#fff0dc", .7, tex="papel"), mat("#3a1220", .6)
    for b, sg in ((b0, -1), (b1, 1)):
        c, n, t = V(esf(math.pi / 2, b, q)), V((0, math.sin(b), math.cos(b))), V((0, math.cos(b) * sg, -math.sin(b) * sg)); X = V((1, 0, 0)); o = c + t * .002
        vs = [tuple(o)] + [tuple(o + X * (rr * .99 * math.cos(W2 * k / na)) + n * (rr * .99 * math.sin(W2 * k / na))) for k in range(na)]; malha("rolo_p", vs, [((0, 1 + k, 1 + (k + 1) % na) if sg < 0 else (0, 1 + (k + 1) % na, 1 + k)) for k in range(na)], [Pa], g)
        tubo("rolo_e", [tuple(c + t * .004 + X * (rr * (.12 + .78 * k / 40) * math.cos(W2 * 2.6 * k / 40)) + n * (rr * (.12 + .78 * k / 40) * math.sin(W2 * 2.6 * k / 40))) for k in range(41)], rr * .07, Li, g, lados=6, passos=1)


def lua_mapa(r, c, nome=None, extra=0):
    """nome: 'canada', 'usa', 'fita' (só a trena amarela) ou nada (Lua nua). extra: 1 = alce no rolo ou na sobra; 2 = o vão até a beirada escuro, com contorno amarelo tracejado; 4 = sobra para fora da beirada; 8 = detalhe: mapa fino e alce miúdo, para a câmera chegar perto da sobra"""
    nome = (nome or "").lower(); L = r.lm = dict(nome=nome, extra=extra, cols=[], letras=[], marcos=[], vao=[], rolo=None, sobra=None, alce=None, desliza=None, alt=1.005 if extra & 8 else 1.012 if extra & 4 else 1.035, esc=.058 if extra & 8 else .36 if extra & 4 else .46); let_ = nome in ("usa", "fita") or extra & 4 and not extra & 8; bola(r, c, nome, .08 if extra & 8 else .3, let_); alt = L["alt"]
    Fe, Az = mat("#ffb400", .3, .5, verniz=.6), mat("#12e0c8", .35, verniz=.7)
    if let_:  # 01/01: sem o nome, quem vê no mudo lia a bola como uma pedra
        for k, ch in enumerate("MOON"): g = vazio("letra_l", (0, 0, 0), r); g.rotation_euler = (math.radians(27), 0, math.radians(-30 + 20 * k)); texto("nome", ch, .15, (0, -R * 1.02, 0), mat("#ffc21a", .35, emite=.45, verniz=.5), prof=.016, pai=g, casa=True)
    if not nome: return
    t = vazio("tomba", (0, 0, 0), r); t.rotation_euler = (TOMBO[nome], 0, 0); d = L["desliza"] = vazio("desliza", (0, 0, 0), t); m = [mat(x, .5, tex="vinil", verniz=.45) for x in TINTA[nome]] + [mat("#4a0a18" if nome == "canada" else "#0c1f52", .6)]
    br_ = m[2]
    if extra & 8: m[2], m[4] = mat("#f23a3a", .5, tex="vinil", verniz=.45), mat("#9a1022", .6)  # de perto a ponta clara parecia tinta descascada: o Canadá é todo vermelho
    if nome == "fita":
        n = 60
        for k in range(n):
            a, b = math.pi * k / n, math.pi * (k + 1) / n; vs = [esf(a, -.15, R * 1.04), esf(b, -.15, R * 1.04), esf(b, .15, R * 1.04), esf(a, .15, R * 1.04), esf(a, -.15, R), esf(b, -.15, R)]; o = vazio("trecho", (0, 0, 0), d); malha("fita", vs, [(0, 1, 2, 3), (4, 5, 1, 0)], [mat("#ffd23c", .4, emite=.25, verniz=.6)], o); L["cols"].append((b, o))
            if k == 0:  # a ponta solta da trena, levantada até as mãos de quem puxa
                g = L["rolo"] = vazio("rolo", (0, 0, 0), d); pf = [(.20 * u, R * 1.04 + .17 * u ** 1.6) for u in (0, .2, .4, .6, .8, 1)]; am = mat("#ffd23c", .4, emite=.25, verniz=.6); vs = [(x, y, z) for x, z in pf for y in (-.13, .13)]; fs = [(2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1) for j in range(5)]
                malha("aba", vs, fs, [am], g, True); malha("aba_c", [(x, y, z - .004) for x, y, z in vs], [f[::-1] for f in fs], [am], g, True); caixa("aba_p", (.022, .28, .04), (.205, 0, R * 1.04 + .172), mat("#0a1f44", .4, verniz=.5), .006, g)
            if k % 3 == 0: h = .08 if k % 15 == 0 else -.05; malha("risco", [esf(a, -.148, R * 1.043), esf(a + .012, -.148, R * 1.043), esf(a + .012, h, R * 1.043), esf(a, h, R * 1.043)], [(0, 1, 2, 3)], [mat("#0a1f44", .5)], o)
    else:
        for col in ML[nome]["cols"]:
            a = (col["i"] + 1) * 3 / 180 * math.pi
            if col["i"] * 3 / 180 * math.pi < FIM[nome] - .001 and a < math.pi + .06: L["cols"].append((a, _dobra(nome, col, m, d, alt=alt)))
        if nome == "canada" and extra == 0:  # o nome do canto que vai no gancho, escrito nele
            for k, ch in enumerate("YUKON"): a = math.radians(27 + 7.5 * k); g = vazio("letra", (0, 0, 0), d); g.rotation_euler = (0, a - math.pi / 2, 0); q = vazio("letra2", (0, 0, 0), g); q.rotation_euler = (math.radians(4), 0, 0); texto("nome", ch, .075, (0, 0, R * 1.05), mat("#0a1f44", .4, verniz=.4), (0, 0, 0), .010, q, casa=True); L["letras"].append((a, g))
        s, n = dict(canada="CANADA", usa="LOWER 48")[nome], 0; ang, fi = (dict(canada=(47, 122), usa=(38, 108))[nome]), dict(canada=-21, usa=-24)[nome]
        for k, ch in enumerate(s if nome == "canada" and extra else ""):  # nos 48 estados o desenho já diz qual país é
            a = math.radians((62 if extra & 4 and not extra & 8 else ang[0]) + (ang[1] - (62 if extra & 4 and not extra & 8 else ang[0])) * k / (len(s) - 1)); g = vazio("letra", (0, 0, 0), d); g.rotation_euler = (0, a - math.pi / 2, 0); q = vazio("letra2", (0, 0, 0), g); q.rotation_euler = (math.radians(-fi), 0, 0)
            if ch != " ": texto("nome", ch, .098 if extra & 4 and not extra & 8 else .12 if nome == "canada" else .10, (0, 0, R * (alt + .015)), mat("#ffffff" if nome == "canada" else "#0a1f44", .4, emite=.35 if nome == "canada" else 0, verniz=.4), (0, 0, 0), .012, q, casa=True)
            L["letras"].append((a + .1, g))
    # gancho na beirada de onde a faixa sai e marco verde na beirada aonde ela tem que chegar
    for sx, M_ in ((-1, Fe), (1, Az)):
        if sx > 0 and extra & 4: g = vazio("beirada", (R, -.021, -.007) if extra & 8 else (R, -.128, -.034), r); g.scale = (.16 if extra & 8 else 1,) * 3; cil("pino", .012, .07, (-.022, 0, 0), M_, (0, math.pi / 2, 0), g, 20); esfera("bolinha", .021, (.014, 0, 0), M_, pai=g, seg=20); continue  # com a sobra, o pino verde fica na frente e logo abaixo dela: a ponta listrada passa dele
        l = .045 if sx > 0 else .07; g = vazio("beirada", (sx * R, 0, 0), r); cil("pino", .014, l + .005, (sx * (l / 2 - .01), 0, 0), M_, (0, math.pi / 2, 0), g, 20); esfera("bolinha", .027, (sx * l, 0, 0), M_, pai=g, seg=20)
        if sx < 0: tubo("gancho", [(-.035, -.02, .0), (-.03, -.05, .03), (.0, -.05, .05), (.03, -.045, .03)], .012, Fe, g, lados=10)
    if extra & 2:  # 01/01: o que falta, medido como em desenho técnico (a caixa preta de antes parecia um buraco na Lua)
        a0 = FIM[nome] + .03 if FIM[nome] < 3 else .833 * FIM[nome] + .16; a9 = math.pi - .02; n = 6; Ve, h = mat("#ff1f35", .4, emite=.55), R * 1.07; pt = lambda a, b: esf(a, b, h)
        for k in range(n):
            o = vazio("vao", (0, 0, 0), t); a, b = a0 + (a9 - a0) * k / n, a0 + (a9 - a0) * (k + 1) / n; tubo("cota", [pt(a + (b - a) * j / 2, 0) for j in range(3)], .0095, Ve, o, lados=10, passos=1)
            for x, sg in ((a0, 1),) * (k == 0 and nome == "usa") + ((a9, -1),) * (k == n - 1):
                tubo("cota_s", [pt(x + sg * .10, -.10), pt(x, 0), pt(x + sg * .10, .10)], .0095, Ve, o, lados=10, passos=1)
            L["vao"].append(o)
    if nome == "canada":
        L["marcos"] = [(k * 1000 / 3426 * FIM[nome], _bandeirola(r, f"{k},000 MILES", k * 1000 / 3426 * FIM[nome])) for k in (1, 2, 3)]
        g = L["sobra"] = vazio("sobra", (R * alt - .0004, 0, 0), r); det = extra & 8; w = L["l_sobra"] = SOBRA * (1 if det else 9); L["e_sobra"] = .0022 if det else .022  # de longe a tira é engrossada para os cascos terem onde pisar (o mapa não muda de escala); de perto ela está no tamanho certo
        h_ = L["ponta"] = vazio("ponta", (w * 3 / 5, 0, -L["e_sobra"] * .55), g)  # as duas últimas tábuas dobram para baixo; o toco de dentro fica
        for k in range(5): caixa("tabua", (w / 5, .030 if det else .16, L["e_sobra"]), (w * (k + .5) / 5 - (w * 3 / 5 if k > 2 else 0), 0, L["e_sobra"] * .55 if k > 2 else 0), m[0] if k % 2 == 0 else br_, .0003 if det else .002, h_ if k > 2 else g)
        q_ = vazio("liga", (0, 0, 0), r); L["liga"] = q_; a_, lb, n_ = (.07, .055, 5) if det else (.34, .20, 8); ed = []  # 01/01: a língua vermelha que liga o mapa à tira; sem ela a tira parecia uma prancha solta
        for k in range(n_ + 1):
            u = k / n_; a = math.pi - a_ * (1 - u); w_ = .015 if det else .08; h2 = R * alt + (.0004 if det else .006)
            e0, e1 = (_tomba(esf(a, -.03 + sg * lb * (.75 + .25 * u), h2), TOMBO[nome]) for sg in (-1, 1)); f0, f1 = (R * alt + .002, -w_, L["e_sobra"] * .5), (R * alt + .002, w_, L["e_sobra"] * .5); v = max(0, (u - .45) / .55) ** 1.5
            ed += [tuple(e0[i] + (f0[i] - e0[i]) * v for i in range(3)), tuple(e1[i] + (f1[i] - e1[i]) * v for i in range(3))]
        fs = [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(n_)]; malha("liga_m", ed, fs, [m[0]], q_, True); malha("liga_v", ed, [f[::-1] for f in fs], [m[0]], q_, True)
        if extra & 1 and not det: L["pisa"] = [cil("pisa", .021, .0012, (0, 0, 0), mat("#1a0a10", .9, alfa=.45), pai=g, seg=20) for _ in range(2)]
    if nome in ("canada", "usa"):
        g = L["rolo"] = vazio("rolo", (0, 0, 0), d); b0, b1 = (-.62, .72) if nome == "canada" else (-.72, .33); rr = L["r_rolo"] = .044 if nome == "canada" else .02; q = L["q_rolo"] = R * 1.035 + rr - .002  # o do Canadá é grosso: dá para empurrar com as mãos e para o alce ficar em cima
        _rolo(g, b0, b1, q, rr, m)
    if extra & 1: g = L["alce"] = vazio("alce_g", (0, 0, 0), r); q = vazio("alce_v", (0, 0, 0), g); q.scale = (L["esc"],) * 3; q.rotation_euler = (0, 0, .35); alce(q, None, 1); L["patas"] = q.mexe2


def folha_mapa(r, c, nome=None, extra=0):
    """o mesmo país sem dobrar, na mesma escala da Lua (tam igual = comparação de verdade). extra 1: deitado no chão, como tapete"""
    nome = (nome or "usa").lower(); g = vazio("folha_g", (0, 0, 0), r); m = [mat(x, .5, tex="vinil", verniz=.45) for x in TINTA[nome]] + [mat("#4a0a18" if nome == "canada" else "#0c1f52", .6)]; e = 1.0
    if extra == 1: g.rotation_euler = (-math.pi / 2, 0, 0); g.location = (0, 0, -.28)
    if extra == 2: g.location = (((FIM["canada"] - FIM["usa"]) / 2 + .012) * R, 0, 0)  # alinhado pela beirada oeste com o dos 48 estados: o que passa a leste é a sobra
    for col in ML[nome]["cols"]: _dobra(nome, col, m, g, True, e)
    if extra in (0, 4, 12):
        for x in (-.15, .13): cil("pe", .012, .26, (x, .035, -.17), mat("#ffb400", .3, .5), pai=g, seg=16); cil("pe_b", .055, .02, (x, .035, -.29), mat("#0a1f44", .5), pai=g, seg=24)
    if extra == 2:  # o de cima tem poste próprio até o chão: nada fica solto no ar
        for x in (-.40, .40):  # os postes marcam as duas pontas dos 48 estados e sobem na frente do Canadá
            cil("pe", .011, 1.12, (x, -.03, -.34), mat("#ffb400", .3, .5), pai=r, seg=16); esfera("pe_t", .022, (x, -.03, .22), mat("#ffb400", .3, .5), pai=r, seg=16); cil("pe_b", .055, .02, (x, -.03, -.89), mat("#0a1f44", .5), pai=r, seg=24)
        Ve, x0, x1, zs = mat("#ff1f35", .4, emite=.55), .415, .40 + (FIM["canada"] - FIM["usa"]) * R, -.34  # a sobra a leste do poste, medida
        tubo("cota", [(x0, -.05, zs), (x1, -.05, zs)], .015, Ve, r, lados=10, passos=1)
        for x, q in ((x0, 1), (x1, -1)): tubo("cota_s", [(x + q * .045, -.05, zs + .045), (x, -.05, zs), (x + q * .045, -.05, zs - .045)], .015, Ve, r, lados=10, passos=1)
    if extra in (4, 12):  # a sobra dos dois lados da Lua, medida: da beirada dela à ponta do mapa
        Am = mat("#ffd23c", .4, emite=.7); meia = FIM[nome] * R / 2
        for sx in (-1, 1):  # uma seta de cada lado, igual à que mede o que falta
            x0, x1 = sx * (R + .004), sx * meia; tubo("med_h", [(x0, -.05, .235), (x1, -.05, .235)], .013, Am, g, lados=10, passos=1)
            for x, q in ((x0, sx), (x1, -sx)): tubo("med_s", [(x + q * .035, -.05, .270), (x, -.05, .235), (x + q * .035, -.05, .200)], .013, Am, g, lados=10, passos=1)
    if extra not in (1, 12): caixa("nome_p", (.50, .012, .12), (0, -.014, .01 if nome == "usa" else -.05), mat("#0a1f44", .5), .006, g)
    if extra not in (1, 12): texto("nome", dict(canada="CANADA", usa="LOWER 48")[nome], .10 if nome == "canada" else .088, (0, -.022, .01 if nome == "usa" else -.05), mat("#ffffff" if nome == "canada" else "#ffd23c", .4, emite=.3, verniz=.4), prof=.012, pai=g)

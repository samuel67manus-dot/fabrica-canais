"""Micro-ondas por dentro (Corte das Coisas): forno com olhos e parede que sai, magnetron, onda de contas, água com rosto que sacode,
lasanha de borda fervendo e meio com gelo em cima de um prato de óculos escuros, corte com a régua de 3 cm, pontos quentes e frios, prato que gira.
Mesma caixa de 0,6 m dos outros objetos, base em z=-0,3. O que se mexe fica em r.mexe2; r.mente guarda quem é quem."""
from kit import *
from kit import _grade, _objetos
from precos import olhos, Vz, PR, BR
W2, S, SAI = math.pi * 2, math.sin, .28  # SAI: quanto a parede arrancada anda para o lado
back_ = lambda u: 0 if u <= 0 else 1 + .25 * math.exp(-5 * u) * math.sin(9 * u) if u >= 1 else u * (2 - u) * 1.05
suave = lambda u: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, u)))
BANCADA = {"cdc_cozinha": .50, "cdc_oficina": .50}  # altura do tampo: estes objetos pousam nele, não no chão
AM, LJ, AZ = "#ffc800", "#ff8a00", "#1f8fff"


def no(r, pai, pos=(0, 0, 0)): n = vazio("vm", pos, pai); r.mexe2.append(n); return n
def some(n, k=0): n.scale = (max(0, k),) * 3


def boca(r, x, y, z, l, tipo, e=.011):
    if tipo == "treme": tubo("boca", [(x - l + 2 * l * k / 6, y, z + (.35 * l if k % 2 else -.1 * l)) for k in range(7)], e, PR(), r, lados=10, passos=1)
    elif tipo == "o": esfera("boca", l * .55, (x, y, z), mat("#5a1016", .5), (1, .4, 1.15), r, 22)
    elif tipo == "triste": tubo("boca", [(x - l, y, z - l * .4), (x, y - .004, z), (x + l, y, z - l * .4)], e, PR(), r, lados=10)
    elif tipo == "reta": tubo("boca", [(x - l, y, z), (x + l, y, z + .1 * l)], e, PR(), r, lados=10, passos=1)
    elif tipo == "maroto": tubo("boca", [(x - l, y, z - .1 * l), (x - .2 * l, y - .004, z - .28 * l), (x + l, y, z + .35 * l)], e, PR(), r, lados=10)
    else: tubo("boca", [(x - l, y, z + .25 * l), (x, y - .006, z - .3 * l), (x + l, y, z + .25 * l)], e, PR(), r, lados=10)


# ------------------------------------------------------------ luz quente, buraco frio, floco
def floco(g, q, m_=None):
    """floco de seis pontas, de frente para a câmera; q = raio"""
    m_ = m_ or mat("#e6f7ff", .3, emite=.8)
    for j in range(3):
        a = j * math.pi / 3; caixa("floco", (2 * q, .012, .20 * q), (0, 0, 0), m_, .003, g, (0, a, 0))
        for s_ in (-1, 1): [caixa("floco_r", (.42 * q, .010, .15 * q), (s_ * .66 * q * math.cos(a), 0, -s_ * .66 * q * S(a)), m_, .002, g, (0, a + d_, 0)) for d_ in (.9, -.9)]


def nuvem(n, q=1, cor="#ffffff"): [esfera("vapor", r_ * q, tuple(v * q for v in p_), mat(cor, .9, alfa=.42, emite=.3), pai=n, seg=16) for r_, p_ in ((.050, (0, 0, 0)), (.038, (.034, 0, .050)), (.027, (-.012, 0, .092)))]


def facho(r, pai, x, y, z, R, H=2.8, base=1.0):
    """facho macio de luz quente que desce do teto: cascas abertas, uma dentro da outra, sem tampa (com tampa parece copo)"""
    n = no(r, pai, (x, y, z))
    for f, a in ((1, .018), (.93, .020), (.86, .024), (.78, .028), (.70, .030), (.61, .034), (.52, .036), (.42, .040), (.30, .045)): torno("luz_f", [(R * f, 0), (R * f * .62, H)], mat("#ffb648", .5, emite=1.0, alfa=a * .6), pai=n, seg=48)
    if base: [cil("luz_p", R * f * base, .006, (0, 0, .004 * k), mat(c_, .6, emite=.9, alfa=a), pai=n, seg=48) for k, (f, c_, a) in enumerate(((1.25, "#ff5a10", .35), (1.0, "#ff7a18", .55), (.72, "#ffa030", .7), (.42, "#ffe08a", .85)))]
    return n


def buraco(r, x, y, z, R):
    """ponto frio: buraco azul de miolo escuro, beira de geada e pedras de gelo"""
    n = no(r, r, (x, y, z)); Ne, Ge = mat("#ffffff", .85, tex="pano"), mat("#9fe2ff", .08, alfa=.85, verniz=1)
    for k, (f, c_) in enumerate(((1, "#5fb8ff"), (.84, "#2f7fe8"), (.62, "#1a4fb8"), (.36, "#0d2a78"))): cil("fundo_f", R * f, .008, (0, 0, .004 * k), mat(c_, .5, emite=.45), pai=n, seg=44)
    for k in range(12): a = k * W2 / 12; esfera("neve_b", R * (.11 + .03 * (k * 5 % 3)), (R * math.cos(a), R * S(a), .008), Ne, (1.4, 1.4, .45), n, 14)
    for k, (dx, dy, q) in enumerate(((-.38, .1, .52), (.34, .25, .46), (.10, -.36, .50))): caixa("gelo_c", (R * q,) * 3, (R * dx, R * dy, R * q * .5), Ge, .012, n, (.2 * k, .15, k * 1.1))
    return n


# ------------------------------------------------------------ lasanha e prato
def lamina(nome, L, P, e, m, pai, pos, amp=.006, sem=0, f=14, beira=.012, nx=40, nc=18):
    """folha comprida de massa, molho ou queijo: sobe e desce em onda, beirada irregular, canto redondo"""
    u = np.linspace(-1, 1, nx); x = u * L / 2; k = np.minimum(1, np.sqrt(np.maximum(0, 1 - np.abs(u) ** 26)) + .02); a = np.arange(nc) * W2 / nc; pw = lambda v, q: np.sign(v) * np.abs(v) ** q
    X = np.repeat(x[:, None], nc, 1); Y = k[:, None] * pw(np.cos(a), .30)[None] * (P / 2 + beira * np.sin(1.7 * f * X + sem * 2.1) * .6 + beira * .4 * np.sin(3.1 * f * X + sem)); Z = k[:, None] * pw(np.sin(a), .75)[None] * e / 2 * (1 + .18 * np.sin(1.3 * f * X + sem))
    Z = Z + amp * np.sin(f * X + 5 * Y + sem) + .45 * amp * np.sin(2.3 * f * X - 7 * Y + 2 * sem); X = X + beira * np.sign(X) * (np.abs(u)[:, None] > .9) * np.sin(17 * Y + sem)
    o = malha(nome, np.stack([X, Y, Z], 2).reshape(-1, 3), _grade(nx, nc), [m], pai, liso=True); o.location = V(pos); return o


def pinga(g, x, y, z, c, r_, m):
    """fio de queijo ou molho que escorre e engrossa na ponta"""
    tubo("pinga", [(x, y + .03, z + .004), (x, y, z - .006), (x + .004, y - .002, z - c * .6), (x, y, z - c)], r_, m, g, lados=12, passos=3, fim=1.25); esfera("gota_p", r_ * 1.32, (x, y - .001, z - c), m, (1, .85, 1.15), g, 14)


def gelo_meio(r, pai, pos, q=1, est=0):
    """O gelo do vídeo: um torrão torto AFUNDADO no miolo, num poço de molho com beirada de queijo e geada em volta; é o mesmo na lasanha inteira, no corte e na comprida. Devolve só a parte que derrete"""
    n = vazio("poco", pos, pai); n.scale = (q,) * 3; Ge, G2, Ne, Q = mat("#7fd2ff", .08, alfa=.86, verniz=1, emite=.10), mat("#c9efff", .06, alfa=.80, verniz=1, emite=.12), mat("#ffffff", .85, tex="pano"), mat("#ffb52e", .4, verniz=.6)
    esfera("poco_m", .150, (0, 0, .004), mat("#8f1a10", .4, verniz=.7), (1.12, .84, .10), n, 30); a_ = [k * W2 / 26 for k in range(26)]
    tubo("poco_q", [((.170 + .012 * S(3 * a + 1)) * math.cos(a), (.126 + .010 * S(4 * a)) * S(a), .010 + .006 * S(5 * a)) for a in a_], .026, Q, n, True, lados=12, passos=2)
    G = no(r, n, (0, 0, 0))
    for k in range(13): a = k * W2 / 13 + .2 * S(k * 2.9); esfera("geada", .020 + .012 * abs(S(k * 1.7)), (.140 * math.cos(a), .100 * S(a), .018), Ne, (1.4, 1.2, .7), G, 12)
    for k, (x, y, z, w, a) in enumerate(((-.012, .0, .030, .150, .25), (-.088, .018, .012, .100, .75), (.088, .012, .016, .108, -.4), (.030, -.062, .008, .088, .95), (-.045, -.058, .006, .078, .3), (.030, .055, .018, .090, .5))): caixa("gelo_c", (w, w * .92, w), (x, y, z), G2 if k % 2 else Ge, .014, G, (.16 * a, .28 * a, a))
    for x, y, z, l in ((-.045, -.070, .078, .050), (-.015, -.074, .070, .030), (.075, -.050, .052, .030)): caixa("brilho_g", (.012, .010, l), (x, y, z), mat("#ffffff", .3, emite=1.2), .003, G, (0, .6, 0))
    return G


def comida(r, g, est, humor=None, L=.46, dois=False):
    """lasanha em camadas com rosto, base em z=0 de g, L de largura. est: 2 gelo no meio, 4 borda fervendo, 8 falta um pedaço. humor 'sem' = de costas, 'alivio' = treme e depois sorri.
    dois: a comprida, que ferve só na metade esquerda e tem gelo só na direita"""
    M, Mo, Q = mat("#ffd98a", .55, tex="pele", verniz=.3), mat("#d8301c", .4, verniz=.7), mat("#ffc03a", .4, verniz=.6); P_ = .32; m = r.mente; f_ = L / .46
    corta = est & 8; l, x0 = (L * .66, -L * .17) if corta else (L, 0); ne = round(5 * f_)
    Cr, To, T2, Er = mat("#fff0cf", .5, verniz=.4), mat("#b8621c", .6, verniz=.3), mat("#e08a24", .5, verniz=.5), mat("#3fa04a", .7)
    for k in range(4):
        z = .016 + k * .046; lamina("molho", l + .006, P_ + .010, .040, Mo, g, (x0, 0, z + .023), .007, k * 2.3 + 1, 15, .020); lamina("massa", l + .012, P_ + .014, .024, M, g, (x0, 0, z), .008, k * 1.7, 13, .010)
        if k in (0, 2): lamina("creme", l - .004, P_ + .012, .012, Cr, g, (x0, 0, z + .020), .008, k * 1.7 + .3, 13, .016)
    lamina("queijo", l + .030, P_ + .034, .040, Q, g, (x0, 0, .203), .007, .8, 11, .014)
    np_ = round(7 * f_)
    for i in range(np_):
        x = x0 - l * .46 + (i + .5 + .30 * S(i * 5.1)) * l * .92 / np_; c_ = (.030, .085, .045, .120, .035, .070, .025)[i % 7]; pinga(g, x, -P_ / 2 - .018, .196, c_ * (.35 if abs(x - x0) < .12 and humor != "sem" else 1), .014 + .004 * (i % 3), Q)
    for sx in (-1, 1): [pinga(g, x0 + sx * (l / 2 + .016), y, .196, c_, .015, Q) for y, c_ in ((-.09, .07), (.02, .10), (.10, .05))]
    for i in range(round(15 * f_)):  # gratinado: manchas tostadas sem fila
        x, y = x0 + l * .45 * S(i * 2.4 + .7), P_ * .43 * S(i * 3.9 + 1.3); esfera("tostado", .017 + .012 * abs(S(i * 1.9)), (x, y, .222 + .003 * S(i)), (To, T2, T2)[i % 3], (1.5 + .5 * S(i * 2), 1.1, .22), g, 14)
    for i in range(round(7 * f_)): esfera("erva", .009, (x0 + l * .42 * S(i * 4.4), P_ * .40 * S(i * 2.7 + 2), .226), Er, (1.8, .8, .4), g, 10)
    h = humor or ("treme" if est & 2 else "o" if est & 4 else "riso"); m["cara_a"] = m["cara_b"] = None
    if h == "alivio":
        for nome, b_, s_ in (("cara_a", "treme", .40), ("cara_b", "riso", None)): c_ = no(r, g); m[nome] = c_; olhos(c_, x0, -P_ / 2 - .028, .150, .070, .046, s_, dx=0); boca(c_, x0, -P_ / 2 - .038, .066, .060 if b_ == "riso" else .050, b_, .014)
    elif h != "sem": olhos(g, x0, -P_ / 2 - .028, .150, .070, .046, None if h == "riso" else .40, dx=0); boca(g, x0, -P_ / 2 - .038, .066, .050, h)
    m["bolhas"], m["vapor"], m["gelo"], m["poca"] = [], [], None, None
    if est & 16: [(lambda n, x: (nuvem(n, .60), m["vapor"].append((n, k / 5, (x, -.06, .225)))))(no(r, g, (0, 0, 0)), -.16 + .08 * k) for k in range(5)]  # pronta: só vapor
    if est & 2:
        m["gelo"] = gelo_meio(r, g, (x0, 0, .216))
    if est & 4:
        B = no(r, g); m["quente"] = B; Fo, Br = mat("#ff5a10", .35, emite=.35, verniz=.4), mat("#ffa000", .35, emite=.35, verniz=.4); a, b = l / 2, P_ / 2; nb = 26 if dois else 18
        if dois: tubo("beira", [(x0 - .02, -b, .212), (x0 - a, -b, .212), (x0 - a, 0, .212), (x0 - a, b, .212), (x0 - .02, b, .212)], .014, Fo, B, lados=12); caixa("brasa", (a - .03, P_ - .02, .014), (x0 - a / 2, 0, .212), Fo, .006, B)
        else: tubo("beira", [(x0 - a, -b, .212), (x0, -b, .214), (x0 + a, -b, .212), (x0 + a, 0, .212), (x0 + a, b, .212), (x0, b, .212), (x0 - a, b, .212), (x0 - a, 0, .212)], .013, Fo, B, True, lados=12)
        for k in range(nb):
            u = k / nb * 4; i = int(u); f = u - i; x, y = (x0 - a * (.08 + .9 * (k * 7 % 13) / 12), b * (-.85 + 1.7 * (k * 5 % 11) / 10)) if dois else [(x0 - a + 2 * a * f, -b), (x0 + a, -b + 2 * b * f), (x0 + a - 2 * a * f, b), (x0 - a, b - 2 * b * f)][i]
            n = no(r, B, (x, y, .222)); esfera("bolha", .019 + .010 * (k * 5 % 3), (0, 0, .008), Fo if k % 3 else Br, pai=n, seg=16); m["bolhas"].append((n, k * .37))
        for k in range(6): n = no(r, B, (x0 - a * (.15 + .14 * k) if dois else x0 + a * (-1 if k % 2 else 1) * (.95 - .12 * (k % 3)), -.02 + .05 * (k % 3 - 1), .25)); [esfera("vapor", q, p_, mat("#ffffff", .9, alfa=.42, emite=.25), pai=n, seg=16) for q, p_ in ((.034, (0, 0, 0)), (.025, (.022, 0, .034)), (.018, (-.008, 0, .064)))]; m["vapor"].append((n, k / 6, tuple(n.location)))


def prato_vivo(r, g, humor="reta", R=.33, H=.128, ang=0, f=1, frio=True):
    """prato branco e grosso, de parede alta: óculos escuros e sorriso pintados na própria louça, na parede da frente. Base em z=0, a comida pousa em .42 H; ang gira o rosto em volta da borda; frio = louça azulada com geada na borda"""
    B = mat("#e4f2ff" if frio else "#fffdf8", .14, verniz=1, emite=.08); torno("prato", [(0, 0), (.80 * R, 0), (.85 * R, .02 * H), (.88 * R, .12 * H), (.94 * R, .55 * H), (R, .92 * H), (R * .995, H), (R * .96, H * 1.02), (R * .91, H * .95), (.84 * R, .62 * H), (.76 * R, .44 * H), (0, .42 * H)], B, pai=g, seg=72)
    volta = lambda q, z: [(q * math.cos(k * W2 / 48), q * S(k * W2 / 48), z) for k in range(48)]
    tubo("filete", volta(R * .985, H * .985), .010 * f, Vz("#ff8c42"), g, True, lados=10, passos=1); p = vazio("rosto_p", (0, 0, 0), g); p.rotation_euler = (0, 0, math.radians(ang)); Pt = mat("#14101c", .05, verniz=1)
    onde = lambda x, u: -math.sqrt(max(.01, (R * (.87 + .13 * u)) ** 2 - x * x))
    for sx in (-1, 1):
        x = sx * .082 * f; y = onde(x, .62); caixa("lente", (.140 * f, .022, .54 * H), (x, y - .010, .60 * H), Pt, .016, p, (.18, 0, sx * .22)); caixa("reflexo", (.018 * f, .006, .20 * H), (x - .030 * f, y - .026, .66 * H), mat("#ffffff", .3, emite=.8), .003, p, (.18, .5, sx * .22))
        x2 = sx * .155 * f; tubo("haste", [(x2 * .97, onde(x2, .7) - .012, .74 * H), (sx * .235 * f, onde(sx * .235 * f, .8) - .004, .84 * H)], .010 * f, Pt, p, lados=8, passos=2); esfera("rubor", .022 * f, (sx * .135 * f, onde(sx * .135 * f, .16) - .002, .19 * H), mat("#ff9d8a", .6), (1.3, .3, .8), p, 16)
    tubo("ponte", [(-.020 * f, onde(0, .7) - .016, .74 * H), (.020 * f, onde(0, .7) - .016, .74 * H)], .011 * f, Pt, p, lados=8, passos=1)
    if frio:  # geada em manchas soltas na borda, sem fila
        for k in range(11): a_ = k * W2 / 11 + .35 * S(k * 3.7); esfera("geada_p", R * (.050 + .035 * abs(S(k * 2.3))), (R * .965 * math.cos(a_), R * .965 * S(a_), H * .99), mat("#ffffff", .85, tex="pano"), (1.5, 1.3, .30), g, 14)
    l = .070 * f; pts = {"maroto": [(-l, .20), (-.3 * l, .12), (l, .27)]}.get(humor, [(-.8 * l, .20), (0, .19), (.8 * l, .205)]); tubo("boca", [(x, onde(x, z) - .006, z * H) for x, z in pts], .011 * f, PR(), p, lados=10)


def prato_corte(r):
    """o MESMO prato do vídeo (mesma parede, filete laranja, óculos e boca) sem a metade da frente: a seção é uma peça de louça de contorno curvo e liso, com a beira do esmalte em volta; a onda passa por dentro dela, embaixo do rosto, e sai igual"""
    m = r.mente; R, H, yc = .56, .30, .10; g = vazio("pc", (0, yc, -.2995), r); Lo, Mi = mat("#e4f2ff", .14, verniz=1, emite=.08), mat("#f1f7ff", .30, verniz=.6, emite=.16); W_ = 60
    fora = [(0, 0), (.48, 0), (.62, .025), (.74, .11), (.84, .26), (.91, .46), (.965, .70), (1, .93), (.995, 1), (.965, 1.02), (.925, .98), (.86, .89), (.77, .83), (.66, .80), (0, .80)]  # a parede de fora do prato_vivo; o fundo é mais grosso para o corte ter onde mostrar a onda
    def liso(ps, n=5):  # curva que passa pelos pontos, com os cantos arredondados
        q = [V((x, 0, z)) for x, z in ps]; r_ = []
        for i in range(len(q) - 1):
            p0, p1, p2, p3 = q[max(0, i - 1)], q[i], q[i + 1], q[min(len(q) - 1, i + 2)]
            if i in (0, len(q) - 2): r_ += [p1]; continue
            r_ += [(p1 * 2 + (p2 - p0) * u + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * u ** 2 + (p1 * 3 - p0 - p2 * 3 + p3) * u ** 3) * .5 for u in (k / n for k in range(n))]
        return [(v.x, max(0, v.z)) for v in r_ + [q[-1]]]
    pf = [(x * R, z * H) for x, z in liso(fora)]; n_ = len(pf); vs = [(x * math.cos(math.pi * k / W_), x * S(math.pi * k / W_), z) for k in range(W_ + 1) for x, z in pf]
    malha("prato_m", vs, [(k * n_ + i, (k + 1) * n_ + i, (k + 1) * n_ + i + 1, k * n_ + i + 1) for k in range(W_) for i in range(n_ - 1)], [Lo], g, liso=True)
    lado = [(x, z) for x, z in pf] + [(-x, z) for x, z in pf[-2:0:-1]]; N = len(lado); ce = (0, .45 * H)
    def face(nome, dx, y, m_):  # a seção: leque a partir do meio de cada coluna
        nm = lambda i: V((lado[(i + 2) % N][1] - lado[i - 2][1], 0, lado[i - 2][0] - lado[(i + 2) % N][0])).normalized(); top = [(x - nm(i).x * dx, z - nm(i).z * dx) for i, (x, z) in enumerate(lado)]; meio_ = [(max(-.78 * R, min(.78 * R, x)), ce[1]) for x, _ in top]
        malha(nome, [(x, y, z) for x, z in top] + [(x, y, z) for x, z in meio_], [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)], [m_], g)
    face("secao_b", 0, -.001, mat("#a9d3fb", .2, verniz=1, emite=.10)); face("secao", .013, -.004, Mi)
    tubo("filete", [(R * .985 * math.cos(math.pi * k / 48), R * .985 * S(math.pi * k / 48), H * .985) for k in range(49)], .027, Vz("#ff8c42"), g, lados=12, passos=1)
    for sx in (-1, 1): esfera("filete_p", .031, (sx * R * .975, -.004, H * .985), Vz("#ff8c42"), (1, .6, 1), g, 20)
    for k in range(6): a_ = .22 + 2.7 * k / 5; esfera("geada_p", R * (.036 + .022 * abs(S(k * 2.3))), (R * .965 * math.cos(a_), R * .965 * S(a_), H), mat("#ffffff", .85, tex="pano"), (1.5, 1.3, .30), g, 14)
    Pt = mat("#14101c", .05, verniz=1); f = 1.62; zo = .655 * H
    for sx in (-1, 1):
        caixa("lente", (.140 * f, .030, .42 * H), (sx * .082 * f, -.020, zo), Pt, .024, g, (.12, 0, sx * .10)); caixa("reflexo", (.018 * f, .006, .18 * H), (sx * .082 * f - .030 * f, -.040, zo + .05 * H), mat("#ffffff", .3, emite=.8), .003, g, (0, .5, sx * .10))
        tubo("haste", [(sx * .150 * f, -.018, zo + .15 * H), (sx * .230 * f, -.012, zo + .20 * H)], .010 * f, Pt, g, lados=8, passos=2); esfera("rubor", .020 * f, (sx * .175 * f, -.006, .40 * H), mat("#ff9d8a", .6), (1.3, .3, .8), g, 16)
    tubo("ponte", [(-.020 * f, -.026, zo + .15 * H), (.020 * f, -.026, zo + .15 * H)], .011 * f, Pt, g, lados=8, passos=1); l = .056 * f; tubo("boca", [(-l, -.012, .330 * H), (-.2 * l, -.014, .285 * H), (l, -.012, .350 * H)], .009 * f, PR(), g, lados=10)
    k = vazio("lc", (0, .185, .80 * H - .004), g); k.scale = (1.60, 1.02, 1.30); m["comida"] = no(r, k); comida(r, m["comida"], 16, "sem"); m["passa"] = fio_onda(r, r, 170, .015); m["zp"] = -.2995 + .037 + .105 * H
    A = vazio("alto", (0, 0, .037), r); [setattr(q, "parent", A) for q in _objetos if q.parent is r and q is not A]  # em cima do vidro, sem o cubo do meio: a metade cortada deixaria ele à mostra
    plano("sombra_v", 2.3, 1.9, (0, yc - .10, -.297), mat("#000000", 1, alfa=1, tex="sombra"), r); cil("vidro_g", .72, .018, (0, yc, -.272), mat("#b4e6ee", .10, verniz=1, emite=.05), pai=r, seg=80); tubo("vidro_a", [(.712 * math.cos(k * W2 / 56), yc + .712 * S(k * W2 / 56), -.256) for k in range(56)], .008, mat("#eafcff", .08, verniz=1, emite=.35), r, True, lados=10, passos=1)
    [plano("sombra_v", l_, p_, (0, yc + .02, -.2612 + .0020 * k), mat("#000000", 1, alfa=1, tex="sombra"), r) for k, (l_, p_) in enumerate(((1.35, .42), (.98, .24)))]; parede_forno(r, yc + .80)


def lasanha(r, c, humor=None, est=0):
    """est: 1 em cima do prato de óculos, 2 gelo no meio, 4 borda fervendo, 8 falta um pedaço, 32 na espátula (mov 'sobe': é erguida para fora e o prato fica sozinho)"""
    r.mexe2, r.mente = [], {}
    if humor == "corte": return prato_corte(r)
    a = no(r, r, (0, 0, -.3)); r.mente["tudo"] = a; r.mente["z"] = .100 if est & 1 else .008
    lup = humor == "lupa"
    if est & 1: pv = no(r, a); r.mente["prato"] = pv; prato_vivo(r, pv, ang=-14 if lup else 0)
    g = no(r, a, (0, 0, r.mente["z"])); r.mente["comida"] = g; r.mente["bate"] = no(r, r, (-.265, -.17, -.115)); comida(r, g, est, "sem" if lup or humor == "passa" else humor)
    r.mente["passa"] = fio_onda(r, r, 110, .0125) if lup or humor == "passa" else []
    if lup:  # a lente mostra a louça por dentro: tudo preso no lugar, uma gotinha só, dormindo
        c_ = r.mente["lente"] = no(r, r, (.330, -.40, -.170)); R_ = .165; r.mente["bate"].location = V((.330, -.42, -.455)); r.mente["punho"] = 1
        cil("vidro_l", R_, .012, (0, .012, 0), mat("#cfe6fb", .3, emite=.42), (math.pi / 2, 0, 0), c_, 44); tubo("aro_l", [(R_ * math.cos(k * W2 / 32), 0, R_ * S(k * W2 / 32)) for k in range(32)], .020, Vz("#ffc23d"), c_, True, lados=14, passos=1)
        tubo("cabo_l", [(0, 0, -R_), (0, 0, -.22), (0, -.005, -.36)], .026, Vz("#ff6f0f"), c_, lados=14, passos=2)
        Gr, Li, q_ = mat("#ffffff", .5, verniz=.3), mat("#9fb6d0", .5), .062
        for i in range(-3, 4):
            for j in range(-3, 4):
                x, z = (i + .5 * (j % 2)) * q_, j * q_ * .87
                if x * x + z * z > (R_ * .86) ** 2 or (i, j) == (0, 0): continue
                esfera("grao", .021, (x, -.010, z), Gr, pai=c_, seg=16)
                for dx, dz in ((q_, 0), (q_ / 2, q_ * .87), (-q_ / 2, q_ * .87)):
                    if (x + dx) ** 2 + (z + dz) ** 2 < (R_ * .86) ** 2 and abs(x + dx) + abs(z + dz) > .02 : tubo("liga_g", [(x, -.004, z), (x + dx, -.004, z + dz)], .0055, Li, c_, lados=8, passos=1)
        n = no(r, c_, (0, -.022, 0)); n.scale = (.20,) * 3; molecula(n, AZ, "sono")
    r.mente["frio"] = []
    if est & 16:  # prato gelado: flocos grandes pousados nele e outros subindo
        for k, (x, y, z, q) in enumerate(((.10, -.02, .085, 1.5), (-.06, .10, .085, 1.2), (.20, .10, .10, 1.1), (.0, -.16, .10, 1.0), (.24, -.10, .13, 1.2), (.08, .06, .13, 1.4))): n = no(r, a, (x, y, z)); floco(n, .055 * q); r.mente["frio"].append((n, k / 6, (x, y, z), k))
    if est & 32: caixa("espatula", (.44, .26, .012), (.04, 0, -.004), mat("#d4dbe8", .2, 1), .004, g); tubo("cabo_e", [(.25, 0, .0), (.33, 0, .05), (.42, 0, .20)], .016, mat("#d4dbe8", .2, 1), g, lados=10); tubo("cabo_e2", [(.42, 0, .20), (.56, 0, .46)], .030, Vz("#ff6f0f"), g, lados=14, passos=1)


def voa_floco(m, tl):
    for n, f, b, k in m.get("frio", []): u = (tl * .8 + f) % 1; n.location = (b[0] + .02 * S(tl * 3 + k), b[1], b[2] + (.13 * u if k % 2 else .012 * S(tl * 5 + k))); n.rotation_euler = (0, tl * 1.2 + k, 0); some(n, S(math.pi * u) ** .5 if k % 2 else .9 + .1 * S(tl * 6 + k))


def anima_comida(m, tl, forca=1):
    for n, f in m.get("bolhas", []): u = (tl * 1.9 + f) % 1; some(n, 1.25 * S(math.pi * min(1, u / .85)) * forca if u < .85 else 0)
    for n, f, b in m.get("vapor", []): u = (tl * .75 + f) % 1; n.location = (b[0] + .02 * S(tl * 4 + f * 9), b[1], b[2] + .20 * u); some(n, (.5 + 1.0 * u) * S(math.pi * u) ** .5 * forca)


def derrete(m, k):
    """0 = bloco inteiro e rosto tremendo; 1 = virou água e o rosto alivia"""
    if m.get("gelo") is not None: m["gelo"].scale = (max(.001, (1 + .15 * k) * (1 if k < .97 else 0)), max(.001, (1 + .15 * k) * (1 if k < .97 else 0)), max(.001, 1 - .85 * k if k < .97 else 0))
    if m.get("poca") is not None:
        some(m["poca"], .3 + .95 * suave(k * 1.6) if k > .03 else 0)
        for i, n in enumerate(m["fios"]): q = suave((k - .25 - .12 * i) / .45); n.scale = (min(1, q * 3 + .001), min(1, q * 3 + .001), max(.001, q))
    if m.get("cara_a") is not None: some(m["cara_a"], k < .55); some(m["cara_b"], k >= .55)


# ------------------------------------------------------------ magnetron
def magnetron_corpo(g):
    """cilindro de cobre com aletas, dois ímãs e antena; base em z=0, 0,46 de altura; devolve (antena acesa, braços)"""
    Co, Al, Im = mat("#d9763a", .3, .6, verniz=.6), mat("#d4dbe8", .25, 1), mat("#2a2f45", .5, verniz=.4)
    cil("base_m", .15, .04, (0, 0, .02), Im, pai=g, seg=40); cil("ima", .165, .045, (0, 0, .065), Vz("#e8413c"), pai=g, seg=40); cil("ima2", .165, .045, (0, 0, .325), Vz("#e8413c"), pai=g, seg=40)
    cil("cobre", .125, .25, (0, 0, .195), Co, pai=g, seg=40)
    for k in range(3): caixa("aleta", (.36, .20, .012), (0, .03, .105 + k * .090), Al, .004, g)
    cil("colo", .06, .06, (0, 0, .37), Al, pai=g, seg=28, r2=.045); an = torno("antena", [(.034, 0), (.036, .06), (.030, .085), (0, .095)], mat("#fff2b0", .2, emite=.9), (0, 0, .395), pai=g, seg=28)
    olhos(g, 0, -.128, .245, .062, .050, -.22); tubo("boca", [(-.045, -.126, .160), (0, -.134, .142), (.050, -.126, .165)], .012, PR(), g, lados=10); caixa("dentes", (.050, .006, .014), (.002, -.134, .152), BR(), .003, g)
    bs = []
    for sx in (-1, 1): b = vazio("braco_m", (sx * .16, -.02, .20), g); tubo("br_m", [(0, 0, 0), (sx * .07, -.03, .02), (sx * .10, -.05, .11)], .020, Al, b, lados=12); esfera("luva_m", .036, (sx * .10, -.055, .13), mat("#ffffff", .5), pai=b, seg=20); bs.append(b)
    return an, bs


def magnetron(r, c, humor=None, est=0):
    """anéis lisos de onda; est 1 = a onda sai da antena para a direita, descendo até quem está do lado"""
    r.mexe2, r.mente = [], {}; g = no(r, r, (0, 0, -.3)); r.mente["corpo"] = g; g.scale = (1.15,) * 3; an, bs = magnetron_corpo(g); r.mexe2 += bs; r.mente["bracos"] = bs; r.mente["aneis"] = []; r.mente["raio"] = fio_onda(r, r, 60, .022) if est & 1 else []; r.mente["ponta"] = no(r, r)
    if est & 1: esfera("bola_o", .046, (0, 0, 0), mat("#fff0a0", .3, emite=1.4), pai=r.mente["ponta"], seg=24)
    if est & 2:  # a viagem: magnetron à esquerda, parede furada no meio, lasanha à direita
        g.scale = (.95,) * 3; g.location = (-.62, 0, -.3); m = r.mente; En, Fu = mat("#ffd9c4", .35, verniz=.6), mat("#d4dbe8", .22, 1); xw = .02; m["v"] = fio_onda(r, r, 110, .021); zf = .10
        for y0, y1, z0, z1 in ((-.34, .34, zf + .13, .44), (-.34, .34, -.30, zf - .13), (-.34, -.15, zf - .13, zf + .13), (.15, .34, zf - .13, zf + .13)):  # a parede em volta da janela da onda, furada de verdade por barrinhas
            ny, nz = max(1, round((y1 - y0) / .085)), max(1, round((z1 - z0) / .085)); ey, ez = (y1 - y0) / ny, (z1 - z0) / nz
            [caixa("grade_v", (.026, .032, z1 - z0), (xw, y0 + ey * k, (z0 + z1) / 2), En, .004, r) for k in range(ny + 1)]; [caixa("grade_h", (.026, y1 - y0, .032), (xw, (y0 + y1) / 2, z0 + ez * k), En, .004, r) for k in range(nz + 1)]
        for y, z, ly, lz in ((0, zf + .14, .34, .04), (0, zf - .14, .34, .04), (-.16, zf, .04, .32), (.16, zf, .04, .32)): caixa("janela", (.05, ly, lz), (xw, y, z), Fu, .008, r)
        for y, z, ly, lz in ((0, .455, .76, .05), (0, -.285, .76, .03), (-.355, .08, .05, .78), (.355, .08, .05, .78)): caixa("aro_p", (.055, ly, lz), (xw, y, z), Vz("#ff6f0f"), .010, r)
        k2 = vazio("tr", (.80, 0, -.292), r); k2.scale = (1.55,) * 3; q_ = no(r, k2); m["comida"] = q_; prato_vivo(r, q_, H=.10, R=.31); c3 = vazio("cc", (0, 0, .045), q_); comida(r, c3, 2, "sem"); m["choque"] = no(r, r, (.455, -.03, zf - .14))
        for f_, c_, al in ((.15, "#ff5a10", .28), (.10, "#ff9a1f", .45), (.055, "#ffe07a", .8)): esfera("choque", f_, (0, 0, 0), mat(c_, .4, emite=1.3, alfa=al), (.45, 1, 1), m["choque"], 24)
    for k in range(0 if est & 3 else 5):
        n = no(r, r, (0, -.02, .24)); tubo("anel", [(math.cos(i * W2 / 48), 0, S(i * W2 / 48)) for i in range(48)], .030, mat(AM, .3, emite=1.3), n, True, lados=10, passos=1); r.mente["aneis"].append((n, k / 5))


# ------------------------------------------------------------ onda
def fio_onda(r, pai, n, q=.022, cor=AM):
    """onda feita de contas que se encostam; anima com por_onda"""
    M_ = mat(cor, .4, emite=.95); v = []
    for k in range(n): b = no(r, pai); esfera("conta", q, (0, 0, 0), M_, pai=b, seg=12); v.append(b)
    return v


def por_onda(v, x0, x1, z, amp, lam, fase, y=0, env=lambda u: 1, parada=False, cai=0, afina=False):
    """cai: quanto a linha desce de uma ponta à outra; afina: a conta encolhe junto com a força da onda"""
    n = len(v)
    for k, b in enumerate(v):
        u = k / (n - 1); x = x0 + (x1 - x0) * u; e = env(u); h = S((x - x0) * W2 / lam) * S(fase) if parada else S((x - x0) * W2 / lam - fase * (1 if x1 > x0 else -1)); b.location = (x, y, z - cai * u + amp * e * h); some(b, (.30 + .70 * e if afina else 1) if e > .02 else 0)


def onda(r, c, humor=None, est=0):
    """onda que atravessa o quadro (2,4 de ponta a ponta); 'corre' anda, 'fica' também vibra"""
    r.mexe2, r.mente = [], {}; r.mente["v"] = fio_onda(r, r, 96, .030, c or AM)


# ------------------------------------------------------------ água
def molecula(g, cor=AZ, h="esforco", q=.13):
    """água com rosto: bola grande e duas orelhas brancas (os dois hidrogênios, 104 graus entre eles)"""
    esfera("oxi", q, (0, 0, 0), mat(cor, .16, verniz=1, emite=0), pai=g, seg=36)
    for sx in (-1, 1): a = math.radians(52) * sx; esfera("hid", q * .60, (q * 1.22 * S(a), 0, q * 1.22 * math.cos(a)), mat("#ffffff", .2, verniz=1), pai=g, seg=28)
    quente = cor != AZ; olhos(g, 0, -q * .86, q * .12, q * .40, q * .30, {"esforco": -.30, "susto": .42, "sono": .02, "bravo": -.45, "acorda": .06}.get(h, -.2), fechado=h == "sono"); boca(g, 0, -q * .93, -q * .42, q * .30, {"esforco": "reta", "susto": "o", "sono": "riso", "bravo": "triste", "acorda": "riso"}.get(h, "o"), q * .075)
    if quente: [esfera("suor", q * .11, (sx * q * .78, -q * .62, q * .25), mat("#bfeaff", .1, verniz=1), (.8, .6, 1.5), g, 12) for sx in (-1, 1)]


def agua(r, c, humor=None, est=0):
    """turma de moléculas. est: 1 só duas, que se esbarram com faísca; 2 já quentes, com vapor; 4 presas num bloco de gelo; 8 uma só, grande; 16 só três, grandes"""
    r.mexe2, r.mente = [], {}; m = r.mente; cor = LJ if est & 2 else AZ; hs = ("bravo", "susto") if est & 1 else ("sono",) if est & 4 else ("susto", "esforco", "bravo")
    ps = [(0, 0, -.05, 1.6)] if est & 8 else [(-.20, 0, -.08, 1.25), (.20, 0, -.08, 1.25)] if est & 1 else [(x, 0, -.06, .94) for x in (-.33, 0, .33)] if est & 16 and not est & 2 else [(-.25, 0, -.12, 1.30), (.25, 0, -.10, 1.30), (.0, .16, .17, 1.15)] if est & 16 else [(-.26, .02, -.13, .85), (.0, -.06, -.14, .95), (.26, .03, -.13, .85), (-.14, .10, .13, .85), (.14, .10, .13, .85)] if not est & 4 else [(x, 0, z, .62) for z in (-.17, .06) for x in (-.21, 0, .21)]
    m["mol"] = []; m["passa"] = fio_onda(r, r, 84, .024) if est & 16 and not est & 2 else []
    for k, (x, y, z, s) in enumerate(ps): n = no(r, r, (x, y, z)); some(n, s); (None if est & 1 else molecula(n, cor, hs[k % len(hs)])); m["mol"].append((n, (x, y, z), s, k))
    if est & 1:
        m["cores"] = []
        for n, _, _, k in m["mol"]: a_, b_ = no(r, n), no(r, n); molecula(a_, AZ, ("bravo", "esforco")[k]); molecula(b_, LJ, "susto"); m["cores"].append((a_, b_))
        f = no(r, r, (0, -.13, -.06)); m["faisca"] = f
        for k in range(14): a = k * W2 / 14; q_ = .34 if k % 2 else .52; cil("raio", .036, q_, ((.10 + q_ / 2) * S(a), 0, (.10 + q_ / 2) * math.cos(a)), mat("#ffe23c" if k % 2 else "#ff7a1f", .3, emite=1.5), (0, a, 0), f, 12, .002)
        for q_, y_, c_, al in ((.26, .05, "#ff8a1f", .55), (.19, .02, "#ffe23c", .8), (.12, -.03, "#ffffff", 1)): esfera("raio_c", q_, (0, y_, 0), mat(c_, .3, emite=1.7, alfa=al), (1, .3, 1), f, 28)
    m["vapor"] = []
    if est & 2:
        for k in range(7): n = no(r, r, (-.36 + .12 * k, -.10 - .06 * (k % 2), .02 + .10 * (k * 2 % 3))); [esfera("vapor", q, p_, mat("#fff3e0", .9, alfa=.45, emite=.35), pai=n, seg=16) for q, p_ in ((.050, (0, 0, 0)), (.038, (.034, 0, .050)), (.027, (-.012, 0, .092)))]; m["vapor"].append((n, k / 7, tuple(n.location)))
    if est & 4:
        Ge = mat("#a8e4ff", .06, alfa=.42, verniz=1); caixa("bloco", (.74, .30, .58), (0, .02, -.01), Ge, .05, r)
        for z in (-.17, .06):
            for x in (-.105, .105): cil("liga", .022, .10, (x, .03, z), mat("#e8f8ff", .3), (0, math.pi / 2, 0), r, 14)
        for x in (-.21, 0, .21): cil("liga", .022, .10, (x, .03, -.055), mat("#e8f8ff", .3), pai=r, seg=14)
        for k in range(7): cil("pingente", .020, .10 + .05 * (k % 3), (-.30 + k * .10, -.13, -.30 + .30 - .02), Ge, (math.pi, 0, 0), r, 14, .001) if False else esfera("neve_t", .060, (-.32 + k * .107, .0, .285), mat("#ffffff", .85, tex="pano"), (1.25, 1.9, .5), r, 16)


# ------------------------------------------------------------ corte com régua
CM = .075  # 1 cm do corte: a fatia tem 12 cm de largura e 8 de altura


def corte(r, c, humor=None, est=0):
    """a mesma lasanha cortada ao meio, gigante: folhas onduladas, molho que transborda, creme, carne, queijo que escorre e um gelo irregular preso no miolo com moléculas dormindo.
    A onda entra 3 cm de cada lado, afina e PARA antes do gelo. est: 8 uma molécula só, grande, e a onda só pela esquerda; 1 régua de 0 a 3 na lateral esquerda e uma onda só; 2 a mão bate no gelo ('placa'); 4 sem onda (só olhar)"""
    r.mexe2, r.mente = [], {}; m = r.mente; L, H = 12 * CM, 8 * CM; Ma, Mo, Q, Cr, Ca, To, T2 = mat("#ffd98a", .55, tex="pele", verniz=.3), mat("#d8301c", .35, verniz=.8), mat("#ffc03a", .4, verniz=.6), mat("#fff0cf", .5, verniz=.4), mat("#7a3a1c", .8, tex="reboco"), mat("#b8621c", .6, verniz=.3), mat("#e08a24", .5, verniz=.5); y0 = .04
    for k in range(5):
        z = -.272 + k * .116; lamina("molho", L - .01, .32, .100, Mo, r, (0, y0, z + .058), .016, k * 2.3 + 1, 9, .030, 60); lamina("creme", L - .02, .325, .026, Cr, r, (0, y0, z + .034), .017, k * 1.7 + .5, 8, .020, 60); lamina("massa", L + .012, .33, .044, Ma, r, (0, y0, z), .017, k * 1.7, 8, .014, 60)
        for j in range(6): x = -L * .44 + (j + .5 + .3 * S(j * 3 + k)) * L * .88 / 6; esfera("carne", .020 + .013 * abs(S(j * 2.1 + k * 1.3)), (x, -.128, z + .066 + .014 * S(j + k * 2)), Ca, (1.4, .8, .9), r, 14)
    lamina("massa", L + .012, .33, .044, Ma, r, (0, y0, .300), .014, 5, 8, .014, 60); lamina("queijo", L + .05, .37, .078, Q, r, (0, y0, .336), .014, .8, 7, .022, 60)
    for i, (x, c_) in enumerate(((-.43, .13), (-.355, .25), (-.27, .09), (-.17, .17), (-.05, .07), (.06, .12), (.16, .06), (.25, .20), (.335, .10), (.42, .28))): pinga(r, x, -.150, .322, c_, .020 + .007 * (i % 3), Q)
    for i in range(16): esfera("tostado", .030 + .020 * abs(S(i * 1.9)), (L * .46 * S(i * 2.4 + .7), y0 + .15 * S(i * 3.9 + 1.3), .374), (To, T2, T2)[i % 3], (1.5, 1.1, .20), r, 14)
    m["brasa"] = no(r, r)
    for sx in (-1, 1): [esfera("calor", q, (sx * (L / 2 - x), -.120, z), mat("#ff7a10", .4, emite=.75, alfa=.30), (1, .30, 1.35), m["brasa"], 20) for x, z, q in ((.07, -.16, .105), (.09, .02, .120), (.07, .19, .105))]
    m["frente"] = []; forno_ = humor in ("calor", "chega")
    if forno_: brasa_viva(r, L)
    g = no(r, r, (0, -.13, -.03)); m["nucleo"] = g; bw, bh = 6 * CM - .03, .40; Ge, G2, Ne = mat("#a6defc", .10, emite=.25, verniz=1), mat("#d8f3ff", .05, alfa=.45, verniz=1), mat("#ffffff", .85, tex="pano")
    def pedra(n_, rx, rz, y, e, m_, sem, x=0, z=0):  # lasca de contorno torto, com quina
        a = np.arange(n_) * W2 / n_; q = 1 + .13 * np.sin(a * 3 + sem) + .09 * np.sin(a * 5 + sem * 2.3); A = lambda f, yy: np.stack([x + rx * f * q * np.cos(a), np.full(n_, yy), z + rz * f * q * np.sin(a)], 1)
        vs = np.concatenate([A(1, y + e), A(1, y), A(.84, y - e * .55), [[x + .02, y - e * .72, z + .01]]]); fs = _grade(3, n_); c0 = 2 * n_; tr_ = [(c0 + i, c0 + (i + 1) % n_, 3 * n_) for i in range(n_)]; malha("gelo_m", vs, fs, [m_], g); malha("gelo_t", vs, tr_, [m_], g)
    pedra(13, bw / 2, bh / 2, -.01, .06, Ge, .6)
    for x, z, rx, rz, sem in ((-.165, .120, .075, .085, 1), (.170, -.115, .080, .075, 2), (.150, .140, .070, .060, 3), (-.170, -.130, .065, .070, 4), (.0, .175, .080, .045, 5), (-.02, -.185, .090, .040, 6)): pedra(7, rx, rz, -.055, .05, G2, sem, x, z)
    for k in range(17): a_ = k * W2 / 17 + .3 * S(k * 2.7); esfera("geada", .012 + .016 * abs(S(k * 1.7)), (bw * .50 * math.cos(a_), -.035, bh * .50 * S(a_)), Ne, (1.5, .8, .8), g, 12)
    [caixa("brilho_n", (.014, .006, q_), (x_, -.098, z_), mat("#ffffff", .3, emite=1.1), .003, g, (0, .6, 0)) for x_, z_, q_ in ((-.13, .110, .09), (-.10, .100, .05), (.13, -.10, .06))]
    pedra(9, .150, .120, .035, .07, Ge, 1.7, 0, .27); m["topo"] = gelo_meio(r, r, (0, y0 - .03, .372), 1.75)
    m["mol"] = []
    for k, x in enumerate((.0,) if est & 8 else (-.092, .092)): n = no(r, r if forno_ else g, (x, -.120, -.025)); some(n, .84 if est & 8 else .60); molecula(n if humor != "chega" else no(r, n), "#1f7fe8", "sono"); m["mol"].append((n, x, k))
    if humor == "chega": degelo(r, bw, bh, pedra)
    m["lascas"] = []
    for k in range(5 if est & 2 else 0): n = no(r, r); caixa("lasca", (.034 + .012 * (k % 3), .022, .030 + .010 * (k % 2)), (0, 0, 0), mat("#c8f0ff", .08, alfa=.9, verniz=1, emite=.2), .005, n); m["lascas"].append((n, k))
    m["bolhas"] = []
    for k in range(20): sx = -1 if k % 2 else 1; n = no(r, r, (sx * (L / 2 - .02 - .034 * (k * 7 % 5)), -.165, -.24 + .05 * (k // 2) + .012 * S(k * 3))); esfera("bolha", .011 + .006 * (k % 3), (0, 0, 0), mat("#ffb31f", .3, emite=.7), pai=n, seg=12); m["bolhas"].append((n, k * .37))
    m["ondas"] = [] if est & 4 else [(fio_onda(r, r, 64, .021), -1, .13)] if est & 1 else [(fio_onda(r, r, 70, .024), -1, .02)] if est & 8 else [(fio_onda(r, r, 52, .019), sx, z) for sx in (-1, 1) for z in (-.15, .13)]
    m["bate"] = no(r, r, (-.05, -.24, .12))
    if est & 1:
        q = no(r, r, (-L / 2, -.24, -.17)); m["regua"] = q; caixa("regua", (3 * CM + .040, .05, .150), (1.5 * CM, 0, 0), mat("#fff6dc", .35, emite=.30, verniz=.6), .010, q); caixa("regua_b", (3 * CM + .040, .056, .022), (1.5 * CM, 0, -.066), Vz("#ff8c42"), .006, q)
        for k in range(13): g_ = k % 4 == 0; caixa("tique", (.007 if g_ else .004, .010, .050 if g_ else .026), (k * 3 * CM / 12, -.026, .072 - (.025 if g_ else .013)), PR(), 0, q)
        for k in range(4): texto("num_r", str(k), .058, (k * CM + (.006 if k == 0 else -.006 if k == 3 else 0), -.029, -.014), PR(), prof=.004, pai=q)
        caixa("marca", (.008, .012, .46), (3 * CM, .02, .30), mat("#ffffff", .4, emite=1.0), .002, q)
    if forno_: louca(r, .56, y0); no_forno(r, y0, .66, .50, sobe=.062)


def parede_forno(r, yf):
    """a parede do fundo do micro-ondas: esmalte, chapa furada e lâmpada acesa"""
    Pa, Fu, Ac = mat("#f0a98c", .42, verniz=.6), mat("#5a2430", .8), mat("#d4dbe8", .22, 1)
    caixa("parede_g", (3.0, .04, 2.6), (0, yf + .02, 1.0), Pa, .01, r); tubo("canto_g", [(-1.5, yf - .02, -.30), (1.5, yf - .02, -.30)], .060, Pa, r, lados=16, passos=1)
    caixa("grade_g", (.86, .014, .82), (-.20, yf - .006, .70), Ac, .035, r)
    for k in range(90): cil("furo", .022, .010, (-.20 - .36 + (k % 10) * .080, yf - .016, .40 + (k // 10) * .080), Fu, (math.pi / 2, 0, 0), r, 16)
    esfera("lampada_g", .085, (.50, yf - .03, .74), mat("#fff4c8", .3, emite=2.2), (1, .6, 1), r, 28); tubo("aro_g", [(.50 + .115 * math.cos(k * W2 / 24), yf - .02, .74 + .115 * S(k * W2 / 24)) for k in range(24)], .018, Ac, r, True, lados=12)
    for q_, a_ in ((.34, .10), (.24, .16), (.17, .22)): cil("luz_l", q_, .004, (.50, yf - .008 - .01 * a_, .74), mat("#fff0b8", .5, emite=1.0, alfa=a_), (math.pi / 2, 0, 0), r, 40)


def no_forno(r, y, R, rp, fundo=.66, sobe=.037):
    """põe o que já foi feito dentro do micro-ondas: sobe tudo para cima do vidro que gira e faz em volta a parede furada, a lâmpada e a sombra de contato"""
    A = vazio("alto", (0, 0, sobe), r)
    for q in _objetos:
        if q.parent is r and q is not A: q.parent = A
    So = lambda x_, y_, z_, l_, p_: plano("sombra_v", l_, p_, (x_, y_, z_), mat("#000000", 1, alfa=1, tex="sombra"), r)
    [So(0, y - .05 - .03 * k, -.296 + .002 * k, (3.0 - .3 * k) * R, (3.0 - .3 * k) * R) for k in range(2)]; cil("cubo_v", .16, .020, (0, y, -.290), mat("#8a93a8", .3, .8), pai=r, seg=36)
    cil("vidro_g", R, .018, (0, y, -.272), mat("#a9dfea", .08, alfa=.80, verniz=1, emite=.05), pai=r, seg=80)
    tubo("vidro_a", [((R - .008) * math.cos(k * W2 / 56), y + (R - .008) * S(k * W2 / 56), -.256) for k in range(56)], .008, mat("#eafcff", .08, verniz=1, emite=.35), r, True, lados=10, passos=1)
    [So(0, y - .04, -.2612 + .0020 * k, (3.0 - .4 * k) * rp, (2.9 - .4 * k) * rp) for k in range(2)]
    parede_forno(r, y + fundo)


def louca(r, R, y):
    """o prato raso de filete laranja, embaixo do corte"""
    torno("prato_r", [(0, 0), (.70 * R, 0), (.75 * R, .008), (R, .046), (R * .985, .056), (.75 * R, .024), (0, .022)], mat("#e4f2ff", .14, verniz=1, emite=.08), (0, y, -.324), pai=r, seg=80)
    plano("sombra_v", 1.30, .72, (0, y - .02, -.2975), mat("#000000", 1, alfa=1, tex="sombra"), r)
    tubo("filete", [(R * .992 * math.cos(k * W2 / 56), y + R * .992 * S(k * W2 / 56), -.324 + .053) for k in range(56)], .009, Vz("#ff8c42"), r, True, lados=10, passos=1)


NC, LC = 18, .025  # colunas de brasa de cada lado e a largura de cada uma


def brasa_viva(r, L):
    """as próprias camadas em brasa, em colunas finas que saem de dentro da fatia uma depois da outra: é a frente de calor andando da beirada para o miolo"""
    m = r.mente; ms = [mat(c, .5, emite=e, verniz=.15) for c, e in (("#ff2a00", .28), ("#ff9a00", .40))]; m["cordao"] = []
    onda_ = lambda x, amp, f, sem: amp * np.sin(f * x - .8 + sem) + .45 * amp * np.sin(2.3 * f * x + 1.12 + 2 * sem)
    for sx in (-1, 1):
        for k in range(NC):
            x = sx * (L / 2 - np.linspace(k, k + 1.04, 4) * LC); x = np.sort(x)
            for c in range(6):
                n = no(r, r); z = -.272 + c * .116; m["frente"].append((n, sx, k, c))
                for ms_, zc, e, amp, f, sem, y in ((ms[0], z + .058, .080, .016, 9, c * 2.3 + 1, -.142), (ms[1], z, .046, .017, 8, c * 1.7 if c < 5 else 5, -.147)):
                    if c == 5 and ms_ is ms[0]: continue
                    a = np.linspace(-1, 1, 7); X = np.repeat(x[:, None], 7, 1); Z = (zc + onda_(x, amp, f, sem))[:, None] + a[None] * e / 2; Y = y - .016 * np.sqrt(np.maximum(0, 1 - a * a))[None].repeat(4, 0)
                    malha("brasa_c", np.stack([X, Y, Z], 2).reshape(-1, 3), _grade(4, 7, False), [ms_], n, liso=True)
        for c in range(6): n = no(r, r); esfera("frente_c", .034, (0, 0, 0), mat("#ffe06a", .3, emite=1.1), (.38, .30, 2.0), n, 18); esfera("frente_h", .060, (0, .006, 0), mat("#ffc83c", .4, emite=1.1, alfa=.40), (.60, .22, 1.5), n, 18); m["cordao"].append((n, sx, c))


def anda_brasa(m, L, tl, av):
    """av(c, sx): até onde (metros, a partir da beirada) o calor já foi na camada c"""
    for n, sx, k, c in m["frente"]: q = suave((av(c, sx) - k * LC) / .030); n.location = (0, .050 * (1 - q), 0); some(n, 1 if q > .02 else 0)
    for n, sx, c in m["cordao"]: a = av(c, sx); n.location = (sx * (L / 2 - a), -.160, -.262 + c * .116); some(n, (1 + .12 * S(tl * 13 + c * 2)) * suave((L / 2 - a) / .03))


def degelo(r, bw, bh, pedra):
    """o fim do gelo: trincas, cinco cacos que se soltam e encolhem, fios que escorrem, poça no prato, vapor do miolo e as moléculas que acordam"""
    m = r.mente; Ge, G2, Ag, Tr = mat("#a6defc", .10, emite=.25, verniz=1), mat("#d8f3ff", .05, alfa=.6, verniz=1), mat("#4db4ff", .05, verniz=1, emite=.25), mat("#0f4f9a", .5, emite=.1); P = []; c0 = (.02, .03)
    a = np.linspace(0, W2, 41)[:-1]; q = 1 + .13 * np.sin(a * 3 + .6) + .09 * np.sin(a * 5 + 1.38); bd = np.stack([bw / 2 * q * np.cos(a), bh / 2 * q * np.sin(a)], 1); cor = [2, 10, 19, 26, 34, 42]
    m["cacos_g"] = []; m["trinca"] = no(r, r, (0, -.13, -.03))
    for i in range(5):
        b = [bd[j % 40] for j in range(cor[i], cor[i + 1] + 1)]; po = np.array([c0] + b); ce = po.mean(0); n = no(r, r); m["cacos_g"].append((n, (ce[0], ce[1]), i)); w = len(po); F = lambda f, y: [((x - ce[0]) * f, y, (z - ce[1]) * f) for x, z in po]
        vs = F(1, .05) + F(1, -.045) + F(.86, -.085); malha("caco", vs, [(l * w + j, l * w + (j + 1) % w, (l + 1) * w + (j + 1) % w, (l + 1) * w + j) for l in range(2) for j in range(w)], [Ge], n); malha("caco_f", vs, [(2 * w, 2 * w + j, 2 * w + j + 1) for j in range(1, w - 1)], [Ge], n)
        e = bd[cor[i] % 40]; pt = [(c0[0] + (e[0] - c0[0]) * u + .022 * S(u * 9 + i * 2) * (0 < u < 1), -.104, c0[1] + (e[1] - c0[1]) * u + .018 * math.cos(u * 11 + i) * (0 < u < 1)) for u in (0, .3, .55, .8, .97)]; t_ = no(r, m["trinca"]); tubo("trinca", pt, .0065, Tr, t_, lados=8, passos=1); m.setdefault("riscos", []).append(t_)
    for n, x, k in m["mol"]:
        a_ = next(q_ for q_ in _objetos if q_.parent is n); b_, c_ = no(r, n), no(r, n); molecula(b_, AZ, "acorda"); molecula(c_, LJ, "acorda"); m.setdefault("acorda", []).append((a_, b_, c_))
    m["pingos"] = []
    for k in range(7): n = no(r, r); esfera("pingo", .024, (0, 0, 0), Ag, (1, .8, 1.35), n, 16); m["pingos"].append((n, k))
    m["fios_g"] = []
    for k, (x, l_) in enumerate(((-.19, .16), (-.015, .13), (.045, .10), (.20, .17))): n = no(r, r, (x, -.178, -.29 + l_)); tubo("fio_a", [(0, .02, 0), (.006, 0, -l_ * .4), (-.004, -.004, -l_ * .75), (0, -.010, -l_)], .016, Ag, n, lados=12, passos=3, fim=1.4); m["fios_g"].append((n, k))
    m["poca_g"] = no(r, r, (0, -.268, -.290))
    for x, y, q_ in ((0, 0, .16), (-.17, .02, .10), (.18, .015, .11), (.07, -.035, .10)): esfera("poca_g", q_, (x, y, 0), Ag, (1.25, .62, .13), m["poca_g"], 28)
    caixa("brilho_p", (.09, .012, .004), (-.06, -.03, .022), mat("#ffffff", .3, emite=1.1), .001, m["poca_g"], (0, 0, .2)); m["nevoa_g"] = []
    for k in range(7): n = no(r, r); nuvem(n, 1.25); m["nevoa_g"].append((n, k / 7, ((-.12, .10, 0, -.05, .15, -.16, .06)[k], -.26, .02)))


# ------------------------------------------------------------ pontos quentes e frios
def pontos(r, c, humor=None, est=0):
    """a lasanha COMPRIDA atravessada no forno, de parede a parede, com a onda PARADA em cima: ela sobe e desce sem sair do lugar. Embaixo das três barrigas a lasanha borbulha; embaixo dos dois nós, onde a onda nunca mexe, o gelo continua inteiro.
    est 1 = a mão encosta no ponto que ferve; 2 = o dedo aponta o gelo da direita"""
    r.mexe2, r.mente = [], {}; m = r.mente; L = 1.24; En, E2, Fu = mat("#ffd9c4", .35, verniz=.6), mat("#f2b79c", .4, verniz=.5), mat("#7a3a3a", .8)
    for sx in (-1, 1):
        caixa("parede_o", (.05, .62, .95), (sx * .70, .04, .175), En, .016, r); caixa("frente_o", (.075, .05, .98), (sx * .70, -.28, .175), Vz("#ffbe2e"), .016, r)
        for k in range(12): cil("furo", .017, .012, (sx * .672, -.17 + .11 * (k % 4), .33 + .11 * (k // 4)), Fu, (0, math.pi / 2, 0), r, 12)
    caixa("travessa", (L + .06, .40, .040), (0, 0, -.278), mat("#fffdf8", .16, verniz=1, emite=.06), .016, r); caixa("travessa_f", (L + .075, .42, .014), (0, 0, -.256), Vz("#17a07a"), .006, r)
    g = no(r, r, (0, 0, -.262)); m["comida"] = g; comida(r, g, 0, "sem", L); m["onda"] = (fio_onda(r, r, 120, .017), -.665, .665, .20, .13, 1.33 * 2 / 3, -.665); m["bolhas"], m["vapor"], m["pontas"] = [], [], []
    Fo, Br, Ma = mat("#ff4a08", .35, emite=.55, verniz=.4), mat("#ffb020", .35, emite=.55, verniz=.4), mat("#ff6a12", .4, emite=.8, alfa=.55)
    for j, x in enumerate((-.443, 0, .443)):
        esfera("brasa", .150, (x, 0, .212), Fo, (1, 1.05, .16), g, 30); esfera("brasa_f", .125, (x, -.150, .120), Ma, (1, .30, .95), g, 24)
        for k in range(13): a_ = k * 2.4; q_ = .035 + .100 * (k / 12) ** .6; n = no(r, g, (x + q_ * math.cos(a_), q_ * S(a_) * 1.05 - .01, .226)); esfera("bolha", .026 + .012 * (k * 5 % 3), (0, 0, .006), Fo if k % 3 else Br, pai=n, seg=16); m["bolhas"].append((n, k * .37 + j * .21))
        for k in range(3): n = no(r, g); nuvem(n, .95); m["vapor"].append((n, (k + j * .37) / 3 % 1, (x + .055 * (k - 1), .05, .27)))
    Ge, Ne = mat("#8fdcff", .08, alfa=.88, verniz=1, emite=.10), mat("#ffffff", .85, tex="pano"); m["frio"] = []
    for j, x in enumerate((-.2217, .2217)):
        esfera("geada_c", .105, (x, 0, .214), Ne, (1, 1.45, .16), g, 28); esfera("geada_d", .075, (x, -.165, .165), Ne, (1.1, .30, .85), g, 24); gelo_meio(r, g, (x, -.01, .228), .84)
        for k, (dx, l_) in enumerate(((-.045, .10), (.0, .15), (.045, .08))): cil("pingente", .017, l_, (x + dx, -.190, .150 - l_ / 2), Ge, (math.pi, 0, 0), g, 14, .003)
        f_ = no(r, r, (x + .05, -.08, .16)); floco(f_, .034); m["frio"].append((f_, .3 * j, (x + .05, -.08, .16), j))
    m["dedo"] = no(r, r, (-.443, .02, .055) if est & 1 else (.185, -.035, .110)); m["fumaca"] = []
    if est & 3:  # reação de perto: atrás dela aparece o forno (chapa furada, lâmpada) e embaixo da travessa, a sombra
        parede_forno(r, 1.0); [plano("sombra_v", 2.3 - .25 * k, .95 - .12 * k, (0, -.04, -.297 + .001 * k), mat("#000000", 1, alfa=1, tex="sombra"), r) for k in range(2)]
    if est & 1:  # o dedo queimado solta fumacinha
        for k in range(5): n = no(r, r); nuvem(n, .80); m["fumaca"].append((n, k / 5))


def caixa_forno(r, W=.80, D=.66, H=.50):
    """o mesmo micro-ondas laranja, sem o teto, visto de cima como casa de boneca: esmalte por dentro, moldura amarela na boca, painel com relógio e a saída da onda na parede da direita"""
    En, Ch, Or, Am, Fu = mat("#ffd9c4", .35, verniz=.6), mat("#f7c3a8", .4, verniz=.5), Vz("#ff6f0f"), Vz("#ffbe2e"), mat("#7a3a3a", .8); z0 = -.3; zc = z0 + H / 2
    caixa("f_chao", (2 * W, 2 * D, .03), (0, 0, z0 + .015), Ch, .004, r); caixa("f_fundo", (2 * W, .02, H), (0, D, zc), En, .004, r); caixa("f_fundo2", (2 * W + .10, .05, H + .03), (0, D + .035, zc), Or, .014, r)
    for k in range(32): cil("furo", .020, .012, (-.36 + (k % 8) * .10, D - .014, z0 + .20 + (k // 8) * .075), Fu, (math.pi / 2, 0, 0), r, 12)
    for sx in (-1, 1): caixa("f_lado", (.02, 2 * D, H), (sx * W, 0, zc), En, .004, r); caixa("f_lado2", (.05, 2 * D + .10, H + .03), (sx * (W + .035), 0, zc), Or, .014, r)
    caixa("moldura", (2 * W + .12, .05, .055), (0, -D - .02, z0 + .012), Am, .012, r); [caixa("moldura", (.075, .05, H + .04), (sx * (W + .02), -D - .02, zc), Am, .012, r) for sx in (-1, 1)]
    caixa("painel", (.34, 2 * D + .09, H + .03), (W + .22, 0, zc), Or, .02, r); caixa("visor", (.24, .014, .11), (W + .22, -D - .05, z0 + H - .10), mat("#0c2a1c", .2), .008, r); texto("hora", "2:00", .085, (W + .22, -D - .062, z0 + H - .10), mat("#7dffa8", .4, emite=1.1), prof=.004, pai=r)
    for k in range(9): caixa("tecla", (.058, .018, .042), (W + .145 + (k % 3) * .075, -D - .05, z0 + H - .21 - (k // 3) * .068), mat("#fff6e4", .5), .008, r)
    caixa("saida", (.02, .26, .22), (W - .016, -.10, z0 + .30), mat("#d4dbe8", .22, 1), .008, r); [caixa("fresta", (.012, .20, .022), (W - .026, -.10, z0 + .235 + k * .045), mat("#ffb02a", .5, emite=1.2), .004, r) for k in range(4)]


def carrossel(r, c, humor=None, est=0):
    """o vidro que gira, dentro do micro-ondas sem teto: vidro transparente, borda simples e UMA marca. A onda chega sempre no mesmo lugar (na frente, à direita) e a borda da lasanha passa por ali: cada ponto gelado derrete e ferve na sua vez; o gelo do miolo fica.
    'gira' = primeira meia volta; 'encaixa' = o resto da volta, até a borda inteira ferver"""
    r.mexe2, r.mente = [], {}; m = r.mente; caixa_forno(r); Z, Rv = .070, .62; p = no(r, r, (0, 0, -.27)); m["prato"] = p; cil("eixo_p", .12, Z, (0, 0, -.27 + Z / 2), mat("#8a93a8", .3, .7), pai=r, seg=36)
    cil("vidro_g", Rv, .018, (0, 0, Z), mat("#c8f2f8", .04, alfa=.34, verniz=1, emite=.06), pai=p, seg=72); tubo("aro_v", [(Rv * math.cos(k * W2 / 56), Rv * S(k * W2 / 56), Z + .008) for k in range(56)], .016, mat("#dffaff", .05, alfa=.75, verniz=1, emite=.10), p, True, lados=12, passos=1)
    esfera("marca_v", .042, ((Rv - .045) * math.cos(-1.9), (Rv - .045) * S(-1.9), Z + .012), Vz("#ff2f3a"), (1, 1, .45), p, 24)
    e = vazio("pe", (0, 0, Z + .010), p); e.scale = (1.42,) * 3; prato_vivo(r, e); q_ = 1.42; g = vazio("ce", (0, 0, .055 * q_ + Z + .010), p); g.scale = (q_,) * 3; comida(r, g, 2, "sem"); m["vapor"] = []; m["quente_em"] = math.atan2(-.24, .27)
    Fo, Br, Ge, Ne = mat("#ff4a08", .35, emite=.55, verniz=.4), mat("#ffb020", .35, emite=.55, verniz=.4), mat("#8fdcff", .08, alfa=.88, verniz=1, emite=.12), mat("#ffffff", .85, tex="pano"); a_, b_ = .205, .135; m["beira"] = []
    for k in range(14):  # pontos da borda: gelado -> derrete -> ferve
        th = (k + .5) * W2 / 14; c_, s_ = math.cos(th), S(th); u = 1 / max(abs(c_) / a_, abs(s_) / b_); x, y = u * c_, u * s_; fr, qn = no(r, g, (x, y, .222)), no(r, g, (x, y, .218)); ang = math.atan2(y, x)
        for dx, dy, w, r_ in ((0, 0, .046, .3), (.026, .012, .032, 1.1), (-.024, .008, .030, .7)): caixa("gelo_b", (w, w, w), (dx, dy, w * .30), Ge, .008, fr, (.2, .15, r_ + k))
        esfera("geada_b", .046, (0, 0, 0), Ne, (1.3, 1.1, .30), fr, 16); esfera("brasa", .052, (0, 0, -.002), Fo, (1.25, 1.05, .30), qn, 20); bs = []
        for j in range(4): n = no(r, qn, (.030 * math.cos(j * 1.7 + k), .026 * S(j * 1.7 + k), .008)); esfera("bolha", .017 + .006 * (j % 3), (0, 0, .004), Fo if j % 2 else Br, pai=n, seg=14); bs.append((n, j * .31 + k * .17))
        m["beira"].append((fr, qn, bs, ang))
    hx, hy = .285, -.255; m["alvo"] = (hx, hy); zt = -.27 + Z + .010 + (.055 + .235) * q_; m["onda"] = (fio_onda(r, r, 62, .016), .775, hx, zt + .075); q = no(r, r, (hx, hy, zt + .012)); m["clarao"] = q
    for f_, c_, al in ((.155, "#ff5a10", .22), (.115, "#ff8a1f", .32), (.070, "#ffd24a", .55)): esfera("clarao", f_, (0, 0, 0), mat(c_, .4, emite=1.3, alfa=al), (1, .85, .42), q, 28)
    m["nevoa"] = []
    for k in range(4): n = no(r, r); nuvem(n, .85); m["nevoa"].append((n, k / 4, (hx + .05 * (k - 1.5), hy + .04, zt + .07)))
    m["borda"] = no(r, r, (0, 0, -.27 + Z))


# ------------------------------------------------------------ forno
def forno(r, c, humor=None, est=0):
    """micro-ondas de olhos em cima e a janela por boca. est: 1 lasanha dentro, 2 gelo, 4 borda fervendo, 8 parede fora (mostra o magnetron), 16 prato de óculos.
    'abre' e 'aberta' = porta; 'escorrega' = a parede da direita sai; 'acende' = ligado (onda, prato girando)"""
    r.mexe2, r.mente = [], {}; m = r.mente; C, Cl, Es, Ou = Vz(c or "#ff6f0f"), Vz("#ffbe2e"), mat("#1c2430", .5), mat("#d4dbe8", .22, 1); In = mat("#f0b9a4", .5, emite=.26); I2 = mat("#d99a86", .5, emite=.20)
    x0, x1, xd, z0, z1, y0, y1 = -.33, .33, .135, -.275, .145, -.21, .20; H = z1 - z0; zc = (z0 + z1) / 2
    for z in (z0, z1): caixa("casco", (x1 - x0, y1 - y0, .026), (0, 0, z), C, .012, r)
    caixa("casco", (.026, y1 - y0, H), (x0, 0, zc), C, .012, r); caixa("fundo", (x1 - x0, .02, H), (0, y1, zc), C, .008, r); caixa("divisa", (.016, y1 - y0 - .01, H), (xd, 0, zc), Ou, .003, r)
    caixa("f_fundo", (xd - x0 - .03, .008, H - .03), ((x0 + xd) / 2, y1 - .014, zc), In, 0, r); caixa("f_teto", (xd - x0 - .03, y1 - y0 - .03, .006), ((x0 + xd) / 2, 0, z1 - .016), I2, 0, r); caixa("f_chao", (xd - x0 - .03, y1 - y0 - .03, .006), ((x0 + xd) / 2, 0, z0 + .016), I2, 0, r); caixa("f_lado", (.006, y1 - y0 - .03, H - .03), (x0 + .016, 0, zc), I2, 0, r); caixa("f_lado", (.006, y1 - y0 - .03, H - .03), (xd - .011, 0, zc), I2, 0, r)
    for k in range(20): cil("furo", .006, .006, (x0 + .10 + (k % 5) * .06, y1 - .020, zc + .06 + (k // 5) * .025), mat("#35122a", .6), (math.pi / 2, 0, 0), r, 10)
    for x in (-.25, .25): caixa("pe", (.09, .22, .030), (x, 0, -.287), Es, .008, r)
    caixa("guia", (.012, .11, .12), (xd - .014, .02, z1 - .13), Ou, .003, r)
    # porta: dobradiça na esquerda, puxador na direita
    P = no(r, r, (x0, y0 - .018, zc)); m["porta"] = P; Lp = xd - x0 + .008; b = .040
    for z in (-1, 1): caixa("moldura", (Lp, .034, b), (Lp / 2, 0, z * (H / 2 - b / 2 + .013)), Cl, .010, P)
    for x in (b / 2, Lp - b / 2 - .012): caixa("moldura", (b + (.018 if x > .1 else 0), .034, H + .026), (x, 0, 0), Cl, .010, P)
    caixa("vidro", (Lp - 2 * b, .010, H - 2 * b + .02), (Lp / 2, .004, 0), mat("#5a3a1c", .06, alfa=.20, verniz=1), 0, P)
    tubo("puxador", [(Lp - .026, -.020, .10), (Lp - .026, -.055, .08), (Lp - .026, -.055, -.08), (Lp - .026, -.020, -.10)], .013, Ou, P, lados=12)
    # parede da direita: painel e lateral saem juntos
    Q = no(r, r); m["parede"] = Q; xp = (xd + x1) / 2; caixa("painel", (x1 - xd - .004, .030, H + .026), (xp + .004, y0 - .012, zc), C, .010, Q); caixa("lateral", (.026, y1 - y0, H + .02), (x1, 0, zc), C, .012, Q)
    caixa("visor", (.135, .012, .062), (xp, y0 - .030, z1 - .070), mat("#0c2a1c", .2), .006, Q); texto("hora", "2:00", .050, (xp, y0 - .040, z1 - .070), mat("#7dffa8", .4, emite=1.1), prof=.003, pai=Q)
    for k in range(9): caixa("tecla", (.034, .014, .026), (xp - .044 + (k % 3) * .044, y0 - .030, z1 - .150 - (k // 3) * .042), mat("#fff6e4", .5), .006, Q)
    cil("botao", .034, .03, (xp, y0 - .036, z0 + .075), Cl, (math.pi / 2, 0, 0), Q, 32); caixa("risco_b", (.008, .010, .034), (xp, y0 - .053, z0 + .084), Es, .002, Q)
    # magnetron no compartimento, prato e comida na boca
    n = no(r, r, (xp, .02, z0 + .018)); some(n, .56); m["mag"] = n; magnetron_corpo(n); caixa("placa_v", (x1 - xd - .03, .006, H - .04), (xp, y1 - .016, zc), mat("#17503e", .6), 0, r)
    g = no(r, r, ((x0 + xd) / 2, -.005, z0 + .022)); m["giro"] = g; cx = m["cx"] = (x0 + xd) / 2
    raso = humor in ("frio", "corte")
    if est & 16: k = vazio("pv", (0, 0, -.004), g); k.scale = (.82, .70, .95) if humor == "frio" else (.69, .62, .74); prato_vivo(r, k); k2 = vazio("pc", (0, 0, .054 if humor == "frio" else .044), g); k2.scale = (.80,) * 3 if humor == "frio" else (.76,) * 3
    else: torno("vidro_p", [(0, 0), (.185, 0), (.195, .012), (.188, .014), (.18, .008), (0, .008)], mat("#bfe6ee", .1, verniz=1), pai=g, seg=48); k2 = vazio("pc", (0, 0, .012), g); k2.scale = (.76,) * 3
    if est & 1 and humor != "corte": comida(r, k2, est & 6 | (16 if humor == "fim" else 0), "sem")
    m["pes"] = []
    if est & 16 and humor == "fim":  # pernas claras e tênis do prato: só no fim, quando ele sai dando carona
        for sx in (-1, 1):
            n = no(r, r, (cx + sx * .085, -.15, z0 + .02)); esfera("tenis", .046, (0, -.018, .026), Vz("#ffd23c"), (1, 1.5, .8), n, 24); esfera("sola_t", .046, (0, -.018, .008), BR(), (1.08, 1.56, .28), n, 24); m["pes"].append(n)
        Pl = mat("#e9f3ff", .35, verniz=.7); m["pernas"] = [Membro("perna_p", .021, .019, .065, .065, Pl, Pl, r) for _ in m["pes"]]; r.mexe2 += [q for M_ in m["pernas"] for q in (M_.a, M_.b)]
    if humor == "fim": caixa("tampo_x", (1.02, .72, .027), (.18, -.52, -.3135), mat("#c98a4e", .45, tex="tabuas", verniz=.4), .008, r); caixa("corpo_x", (.98, .66, .215), (.18, -.50, -.4345), mat("#f7a066", .5, tex="lambri", verniz=.35), .006, r)  # a bancada continua para a frente: é por ela que o prato anda
    m["dedo"] = no(r, r); m["frio"] = []
    if est & 32:  # o prato está gelado: flocos saltam de onde o dedo encosta
        for k in range(5):
            n = no(r, r, (cx + (.02, .07, -.05, .10, -.09)[k], -.24, z0 + (.33, .36, .34, .31, .38)[k])); floco(n, (.036, .034, .030, .026, .030)[k]); m["frio"].append((n, k / 5, tuple(n.location), k))
    m["ondas"] = [(fio_onda(r, r, 46, .0095), z) for z in (-.02, .05, .115)]
    m["gotas"], m["preso"], m["passa"] = [], [], []
    if humor == "corte":  # a lasanha cortada na boca do forno: três moléculas grandes dentro do molho e a onda batendo nelas
        b_ = no(r, g, (0, 0, .056)); m["fatia"] = b_; Ma_, Mo_, Q_ = mat("#ffd98a", .55, tex="pele", verniz=.3), mat("#b8200f", .4, verniz=.7), mat("#ffc03a", .4, verniz=.6); Lc, Hc = .400, .272; caixa("miolo_c", (Lc - .01, .22, Hc), (0, .02, Hc / 2), Mo_, .01, b_)
        for z in (.012, Hc / 2 + .002, Hc - .010): caixa("massa", (Lc, .28, .024), (0, 0, z), Ma_, .008, b_)
        for sx in (-1, 1): caixa("massa_l", (.018, .28, Hc), (sx * (Lc / 2 - .004), 0, Hc / 2), Ma_, .008, b_)
        caixa("queijo", (Lc + .016, .30, .024), (0, 0, Hc + .006), Q_, .010, b_); [tubo("pinga", [(-.17 + i * .068, -.152, Hc + .004), (-.17 + i * .068, -.156, Hc - .020 - .016 * (i * 7 % 3))], .010, Q_, b_, lados=10, passos=2) for i in range(6)]
        for k, (x, z, h_) in enumerate(((-.105, .062, "susto"), (.105, .062, "esforco"), (.0, .172, "susto"))): n = no(r, b_, (x, -.165, z)); q_ = vazio("gt", (0, 0, 0), n); q_.scale = (.43,) * 3; molecula(q_, AZ, h_); m["preso"].append((n, (x, -.165, z), k))
        m["passa"] = [(fio_onda(r, r, 60, .0085), z) for z in (-.155, -.045)]
    for k in range(6 if humor != "corte" else 0): q = no(r, r, (cx, -.10, zc)); q2 = vazio("gt", (0, 0, 0), q); q2.scale = (.30,) * 3; molecula(q2, AZ, "susto"); m["gotas"].append((q, k))


# ------------------------------------------------------------ movimento
DESVIO = (.062, .38)  # o prato do fim: quanto vai para a direita (deixa o rosto dela livre) e quanto vem para a câmera
QUEIMA, PONTA = ((-.443, -.02, .035), (-.155, -.12, .72)), (.004, -.06, -.02)  # dedo na comprida: onde encosta e para onde a mão foge; e a ponta do dedo a partir do punho
FEITOS = dict(forno=forno, lasanha=lasanha, magnetron=magnetron, onda=onda, agua=agua, corte_lasanha=corte, pontos=pontos, carrossel=carrossel)
PEGAS = {("forno", "segura"): ((.455, -.060, .05), (.455, -.060, -.03)), ("forno", "agarra"): ((.345, -.235, .10), (.345, -.235, -.10)), ("forno", "placa"): ((0, 0, 0),), ("forno", "lado"): ((-.345, -.10, .06), (-.345, -.02, -.04)),
         ("forno", "abraca"): ((-.24, -.14, .165), (.20, -.14, .165)), ("lasanha", "segura"): ((-.325, -.04, -.215), (.325, -.04, -.215)), ("lasanha", "lado"): ((-.235, -.17, -.02),), ("lasanha", "placa"): ((0, 0, 0),),
         ("carrossel", "empurra"): ((-.735, .10, .02), (-.735, -.13, .02)), ("corte_lasanha", "placa"): ((0, 0, 0),), ("corte_lasanha", "lado"): ((-.47, -.12, .06), (-.47, -.04, -.06)), ("pontos", "lado"): ((0, 0, 0),), ("pontos", "placa"): ((0, 0, 0),), ("magnetron", "segura"): ((-.035, -.01, -.085), (.045, -.01, .085)), ("agua", "lado"): ((-.38, -.12, .06), (-.38, -.02, -.06))}


def peca_da_mao(r, onde): return r.mente["ponta"] if r.nome_obj == "magnetron" else r.mente.get("dedo") if r.nome_obj == "pontos" else r.mente["porta"] if (r.nome_obj, onde) == ("forno", "segura") else r.mente["parede"] if (r.nome_obj, onde) == ("forno", "agarra") else r.mente["dedo"] if (r.nome_obj, onde) == ("forno", "placa") else r.mente["borda"] if r.nome_obj == "carrossel" else r.mente["bate"] if (r.nome_obj, onde) in (("corte_lasanha", "placa"), ("lasanha", "placa")) else None


def anima(o, r, tl, d):
    """põe as peças no lugar no instante tl; devolve um tranco (dx, giro) para o objeto inteiro"""
    m, mov, nome = r.mente, o.get("mov", "fica"), o["obj"]; q = o.get("q", 0) * d; dt = max(0, tl - q); F = 15.0
    if nome == "forno":
        est = o.get("estrago") or 0; lig = mov in ("acende", "treme"); fora = bool(est & 8)
        ab = -2.80 + (.55 * math.exp(-3.5 * tl) * S(tl * 17) if est & 32 else 0) if mov in ("aberta", "balanca") else -.95 - 1.0 * suave(dt / .45) + .10 * math.exp(-5 * dt) * S(dt * 22) if mov == "abre" else 0; m["porta"].rotation_euler = (0, 0, ab)
        if est & 32:  # o dedo gruda no prato gelado, ela puxa, o prato vem junto e solta de uma vez
            c = tl - .42; pu = suave((tl - .06) / .36) if c < 0 else math.exp(-7 * c) * math.cos(c * 24); so = 1 - math.exp(-11 * max(0, c)); m["puxa"] = pu if c < 0 else 1
            m["giro"].location = (m["cx"] - .016 * pu, -.135, -.253 + .012 * max(0, pu)); m["dedo"].location = (m["cx"] - .030 - (.016 * pu if c < 0 else .016) - .15 * so - .022 * so * S(tl * 46), -.215 - .16 * so, .062 + (.012 * max(0, pu) + .006 * S(tl * 60) if c < 0 else .012) + .05 * so)
        k = suave(dt / .30) if mov == "escorrega" else 0; tr = (.010 + .010 * S(tl * 48)) if mov == "escorrega" and dt <= 0 else 0; m["parede"].location = (SAI * k + tr, -.10 * k, .02 * k); m["parede"].rotation_euler = (0, .16 * k + tr, 0); some(m["parede"], 0 if fora else 1); some(m["mag"], (fora or k > .01) * .56 * (1 + (.05 * abs(S(tl * F)) if fora or lig else 0)))
        m["giro"].rotation_euler = (0, 0, (.9 * tl if lig and not est & 24 else 0) + (.10 * S(tl * 31) if lig else 0)); anima_comida(m, tl)
        for i, (v, z) in enumerate(m["passa"]): por_onda(v, .118, -.312, z, .030, .15, tl * 11 + i, -.186)
        for n, (x, y, z), k in m["preso"]: a = tl * 11 + k * 2.1; n.location = (x + .010 * S(tl * 43 + k), y, z + .013 * S(a) + .004 * S(tl * 57 + k)); n.rotation_euler = (0, .45 * S(a) + .10 * S(tl * 49), 0)
        for i, (v, z) in enumerate(m["ondas"]):
            if fora and lig:  # um fio grosso: nasce na antena do magnetron, passa pela guia e chega na lasanha
                if i: [some(b) for b in v]; continue
                por_onda(v, .2375, -.20, .012, .046, .150, tl * 12, -.235, lambda u, k=dt / .55: 0 if u > k else min(1, .25 + 5 * u), cai=.08)
                for b in v: b.scale = tuple(1.9 * q for q in b.scale)
            else: [some(b) for b in v]
        for n, k in m["gotas"]:
            if lig and not fora: a = tl * 9 + k * 2.4; n.location = (m["cx"] - .145 + .058 * k + .012 * S(a * 1.7), -.165, -.015 + .095 * abs(S(tl * 6.5 + k * 1.1))); n.rotation_euler = (0, .7 * S(a), 0); some(n)if tl < .02 * k else some(n, 1)
            else: some(n)
        for n, f, b, k in m["frio"]: u = (tl * .8 + f) % 1; n.location = (b[0] - .02 * u, b[1] - .02 * u, b[2] + (.12 * u if k % 2 else .006 * S(tl * 5 + k))); n.rotation_euler = (0, tl * 1.2 + k, 0); some(n, 0 if tl < .42 else min(1, (tl - .42) / .08) * (S(math.pi * min(1, u + .12)) if k % 2 else 1))
        if m["pes"]:  # o prato anda para lá e para cá com a lasanha nas costas
            u = min(1, tl / d / .92); w = tl * 13; an = 1 - suave((tl / d - .90) / .1); fr_ = -.02 - DESVIO[1] * u; x0 = m["cx"] + .012 * S(w) * an + DESVIO[0] * suave(u * 1.15); p = m["giro"]; desce = .036 * suave((-fr_ - .06) / .10); hz = -.253 + .100 - desce + .012 * abs(S(w)) * an; p.location = (x0, fr_, hz); p.rotation_euler = (0, .07 * S(w) * an, .10 * S(tl * 4))
            for n, M_, sx in zip(m["pes"], m["pernas"], (-1, 1)):  # um pé de cada vez passa da beirada do forno
                c_ = max(0, S(w) * sx) * an; pe = V((x0 - .012 * S(w) * an + sx * .090, fr_ - .135 - .050 * S(w + math.pi / 2) * sx * an, -.258 - desce + .045 * c_)); n.location = pe; n.rotation_euler = (-.5 * c_, 0, 0); M_.poe(V((x0 + sx * .085, fr_ - .09, hz + .012)), pe + V((0, .012, .045)), V((sx * .35, -1, 0)))
        return (.006 * S(tl * 57), .012 * S(tl * 43)) if lig else (.030 * S(tl * 26) * math.exp(-3.5 * tl), .05 * S(tl * 22) * math.exp(-3.5 * tl)) if mov == "abre" or (mov == "aberta" and est & 32) else (0, 0)  # a porta bate no fim do curso e o forno inteiro sacode
    if nome == "lasanha" and m.get("zp") is not None:  # entra de um lado, aparece dentro da louça e sai do outro com a mesma altura
        anima_comida(m, tl); por_onda(m["passa"], -1.05, 1.05, m["zp"], .017, .20, tl * 15, .092, lambda u, k=.30 + tl / (.42 * d): 1 if u < k else 0); return 0, 0
    if nome == "lasanha":
        anima_comida(m, tl); voa_floco(m, tl); g = m["comida"]; z = m["z"]
        if m["passa"]:  # entra de um lado, sai do outro, com a mesma força: o prato não sente
            lente = m.get("lente") is not None; zc_ = -.170 if lente else -.232; por_onda(m["passa"], -.95, .95, zc_, .045 if lente else .036, .30, tl * 14, 0, lambda u, k=.25 + tl / .55: 1 if u < k else 0)
            for b in m["passa"]: x = b.location.x; b.location.y = (-.435 if abs(x - .330) < .20 else 0 if abs(x) < .33 else -.10) if lente else -math.sqrt(max(.0, .338 ** 2 - x * x)) - .002 if abs(x) < .33 else -.10
        if mov == "treme": g.location = (.010 * S(tl * 47), 0, z + .014 * abs(S(tl * 23))); g.rotation_euler = (0, .045 * S(tl * 39), .05 * S(tl * 31))
        elif mov == "sobe":  # a lasanha já começa saindo; o prato, livre do peso, dá um pulinho e balança
            u = tl / .70; g.location = (.12 * u * u, 0, z + .12 * u + 1.0 * u * u); m["bate"].location = (-.130, -.235, -.110 + .06 * abs(S(max(0, tl - .45) * 9)) * math.exp(-3 * max(0, tl - .45))); g.rotation_euler = (0, -.10 * min(1, u), 0); some(g, u < 1.6); k = max(0, tl - .18); e_ = math.exp(-3.2 * k); m["prato"].location = (0, 0, .05 * abs(S(k * 11)) * e_); m["prato"].rotation_euler = (0, .10 * S(k * 11) * e_ + .035 * S(tl * 5.5), .14 * S(tl * 3.2))
        elif mov == "volta": g.rotation_euler = (0, 0, tl * 2.2)
        elif mov == "balanca": m["tudo"].rotation_euler = (0, .05 * S(tl * 5), .22 * S(tl * 2.6)); g.location = (0, 0, z + .010 * abs(S(tl * 5)))
        else: g.location = (0, 0, z + .004 * S(tl * 6)); g.rotation_euler = (0, .012 * S(tl * 27) if (o.get("estrago") or 0) & 2 else 0, 0)
    if nome == "magnetron":
        est2 = (o.get("estrago") or 0) & 2
        m["corpo"].location = ((-.62 if est2 else 0) + .006 * S(tl * 51), 0, -.3 + .012 * abs(S(tl * F)))
        for b, sx in zip(m["bracos"], (-1, 1)): b.rotation_euler = (0, .55 * S(tl * F) * sx, 0)
        if m["raio"]: por_onda(m["raio"], .05, .80, .27, .085, .26, tl * F, -.05, lambda u, k=tl / .28: 1 if u < k else 0, cai=.30); [setattr(b_, "location", V((b_.location.x, -.05 - .52 * min(1, k_ / 38), b_.location.z))) for k_, b_ in enumerate(m["raio"])]; m["ponta"].location = tuple(m["raio"][-1].location); some(m["ponta"], (1 + .18 * S(tl * 40)) * (tl > .25))
        if est2:
            k = min(1, (tl / d) / .72 + .10); por_onda(m["v"], -.60, .52, .20, .060, .20, tl * F, -.02, lambda u: min(1, .3 + 6 * u) if u < k else 0, cai=.20); h_ = suave((tl / d - .62) / .10); some(m["choque"], h_ * (1 + .12 * S(tl * 31))); m["comida"].location = (.006 * S(tl * 61) * h_, 0, .006 * abs(S(tl * 37)) * h_); m["comida"].rotation_euler = (0, .020 * S(tl * 47) * h_, 0)
        for n, f in m["aneis"]: u = (tl * 1.5 + f) % 1; some(n, .06 + .62 * u if mov == "acende" and u < .94 else 0)
    if nome == "onda": por_onda(m["v"], -1.25, 1.25, 0, .17, .62, tl * F)
    if nome == "agua":
        est = o.get("estrago") or 0; f = 11 * tl
        if m["passa"]: por_onda(m["passa"], -.92, .92, -.03, .13, .92, tl * 9.5)
        for n, (x, y, z), s, k in m["mol"]:
            if m["passa"]: q_ = (x + .92) * W2 / .92 - tl * 9.5 + .5; n.location = (x + .02 * S(q_), y, z + .085 * S(q_)); n.rotation_euler = (0, -.78 * math.cos(q_), 0)  # sobe, desce e se inclina com a onda, um passo atrás dela
            elif est & 4: n.rotation_euler = (0, .05 * S(f * 1.3 + k), 0); n.location = (x + .004 * S(tl * 40 + k), y, z)
            elif est & 1:  # vem, bate, amassa, muda de cor na hora e volta tremendo
                sx = -1 if x < 0 else 1; th = .34 * d; c = tl - th; u = max(0, -c / th); am = math.exp(-11 * max(0, c)) if c > -.03 else 0; v_ = max(0, c); dx = -.040 + .17 * u ** 1.6 + (.085 * (1 - math.exp(-7 * v_)) + .018 * S(tl * 52 + k) if c > 0 else 0) + .035 * am * (c <= .03)
                n.location = (x + sx * dx, y, z + (.05 * S(math.pi * min(1, v_ / .3)) + .014 * S(tl * 61 + k * 2) if c > 0 else .02 * S(tl * 20 + k))); n.rotation_euler = (0, sx * (.35 * u + (-.55 * (1 - math.exp(-6 * v_)) + .16 * S(tl * 47) if c > 0 else 0)), 0); n.scale = (s * (1 - .46 * am), s, s * (1 + .28 * am))
                some(m["cores"][k][0], c <= 0); some(m["cores"][k][1], c > 0)
            else: v = 1.7 if est & 2 else 1; a = .80 * S(f * v - k * .25 * (0 if not est & 2 else 3)); n.rotation_euler = (0, a, 0); n.location = (x + .025 * S(f * v * 1.3 + k * 2), y, z + (.035 * abs(S(f * v + k)) if est & 2 else .012 * S(f + k)))
        anima_comida(m, tl)
        if m.get("faisca"): c = tl - .34 * d; some(m["faisca"], 0 if c < -.02 else min(1.25, .7 + 9 * max(0, c)) * max(0, 1 - max(0, c - .10) / .22)); m["faisca"].rotation_euler = (0, .4 + tl * 2, 0)
    if nome == "corte_lasanha":
        L = 6 * CM; est = o.get("estrago") or 0; ent = suave(dt / (.55 * d)) if mov == "entra" else 1; fr = 1 if not est & 2 else .75
        for i, (v, sx, z) in enumerate(m["ondas"]): x0 = L + .24; ub = .24 / (.24 + 3 * CM); por_onda(v, sx * x0, sx * (L - 3 * CM + .012), z, .062 if est & 1 else .055 if est & 8 else .045, .15, tl * F + i, -.200, lambda u, e=ent: (fr if u < ub else fr * max(.03, (1 - (u - ub) / (1 - ub)) ** (.75 if est & 8 else 1.15))) if u <= e else 0, afina=True)
        for n, f in m["bolhas"]: u = (tl * 1.8 + f) % 1; some(n, 0 if est & 4 else 1.3 * S(math.pi * u) * suave((ent - .6) / .4))
        hs_ = (.12, .31); bt = sum(math.exp(-9 * (tl - h)) for h in hs_ if tl >= h) if est & 2 else 0; lg = min(1, min(abs(tl - h) for h in hs_) / .13); m["bate"].location = (-.150, -.300 - .15 * suave(lg), .075 + .03 * lg)
        if est & 2 and tl > .36:  # doeu: a mão recua para a frente do peito, aberta, e sacode no ar
            c = tl - .36; so = 1 - math.exp(-13 * c); m["mao_s"] = (.95 - .80 * so, 0); m["bate"].location = (-.150 - .075 * so + .050 * so * S(c * 42), -.330 - .10 * so, .075 + .115 * so + .022 * so * S(c * 42 + 1))
        elif est & 2: m["mao_s"] = None
        if est & 2:  # o gelo responde: treme e solta lascas; quem dorme, dorme
            m["nucleo"].location = (.014 * bt * S(tl * 75), -.13, -.03 + .008 * bt * S(tl * 91)); m["nucleo"].rotation_euler = (0, .05 * bt * S(tl * 67), 0)
            for n, k in m["lascas"]: c = tl - hs_[0 if k < 2 else 1]; n.location = (-.13 + .045 * k + (.10 * (k % 3 - 1) - .05) * max(0, c), -.31 - .10 * max(0, c), .10 + .35 * max(0, c) - 2.6 * max(0, c) ** 2); n.rotation_euler = (c * 6, c * 9, k); some(n, 1.3 if c > 0 else 0)
        if m["frente"]:  # o calor anda da beirada para dentro, camada por camada; no 'chega' ele encosta no gelo: trinca, racha, vira água, e o calor fecha no meio
            ch = m.get("cacos_g"); on = lambda c, sx: .020 * S(c * 2.1 + sx + tl * 5) + .010 * S(c * 4.3 + tl * 9)
            base_ = .185 + .050 * suave(tl / 1.0) + .24 * suave((tl - 1.10) / .50) if ch else .035 + .150 * suave(tl / (1.05 * d)); anda_brasa(m, 2 * L, tl, lambda c, sx: base_ + on(c, sx) * (1 - suave((base_ - .36) / .08)))
            for n, f in m["bolhas"]: u = (tl * 1.8 + f) % 1; some(n, 1.5 * S(math.pi * u))
            if ch:
                rac, der = 1.07, lambda i=0: suave((tl - 1.10 - .035 * i) / .42)
                for i, t_ in enumerate(m["riscos"]): some(t_, 1 if tl > .84 + .045 * i else 0)
                some(m["trinca"], 1 if tl < rac else 0); some(m["nucleo"], 1 if tl < rac else 0); tr_ = .005 * suave((tl - .80) / .1); m["nucleo"].location = m["trinca"].location = (tr_ * S(tl * 71), -.13, -.03 + tr_ * S(tl * 57))
                for n, (x, z), i in ch: k = der(i); e_ = .10 * suave((tl - rac) / .10); n.location = (x * (1 + e_ + .15 * k), -.13 - .01 * k, -.03 + z * (1 + e_) - .16 * k * k); n.rotation_euler = (0, (.10 * e_ * 10 + .5 * k) * (1 if x > 0 else -1), 0); some(n, 0 if tl < rac else 1 - k if k < .96 else 0)
                k = suave((tl - .95) / .50); m["topo"].scale = (1 - .3 * k if k < .97 else .001, 1 - .3 * k if k < .97 else .001, 1 - .92 * k if k < .97 else .001)
                for (a_, b_, c_), (n, x, i) in zip(m["acorda"], m["mol"]): t1, t2 = 1.10 + .05 * i, 1.30 + .06 * i; some(a_, tl < t1); some(b_, t1 <= tl < t2); some(c_, tl >= t2)
                for n, i in m["pingos"]: c = tl - .55 - .10 * i; n.location = ((-.13, .12, -.03, .16, -.08, .06, .0)[i], -.235, -.17 - 1.8 * max(0, c - .10) ** 2); some(n, 0 if c < 0 or n.location.z < -.28 else min(1.25, c / .12))
                for n, i in m["fios_g"]: k = suave((tl - 1.02 - .05 * i) / .25); f_ = 1 - suave((tl - 1.42 - .03 * i) / .14); f_ *= f_ > .15; n.scale = (min(1, 3 * k) * f_ + .001, min(1, 3 * k) * f_ + .001, max(.001, k))
                k = back_(max(0, (tl - 1.08) / .50)); m["poca_g"].scale = (max(.001, k * .98), max(.001, k), max(.001, min(1, k * 1.5)))
                for n, f, b in m["nevoa_g"]: c = tl - 1.16 - .50 * ((f * 7 * 3 % 7) / 7); u = min(1, max(0, c) * 1.25); n.location = (b[0] + .03 * S(tl * 4 + f * 9), b[1], b[2] + .05 + .80 * u); some(n, 0 if c < 0 else (.55 + .9 * u) * S(math.pi * min(1, u + .06)) ** .5)
        some(m["brasa"], 0 if est & 4 else 1 if ent > .6 else 0)
        for n, x, k in m["mol"]: n.rotation_euler = (0, .05 * S(tl * 2.2 + k), 0); n.location = (x, -.120, -.025 + .004 * S(tl * 3 + k))
        if m["frente"]:  # aqui elas não moram no bloco: ficam quando ele some; acordadas, pulam de calor
            for n, x, k in m["mol"]: q_ = suave((tl - 1.12) / .2) if m.get("acorda") else 0; n.location = (x * (1 + .25 * q_), -.250, -.055 + .004 * S(tl * 3 + k) + q_ * (.02 + .030 * abs(S(tl * 14 + k)))); n.rotation_euler = (0, (.05 + .22 * q_) * S(tl * (2.2 + 14 * q_) + k), 0); some(n, .60 + .10 * q_)
        if m.get("regua"): k = suave(dt / .28); m["regua"].scale = (max(.001, k), 1, 1)
    if nome == "pontos":
        v, x0, x1, z, amp, lam, nó = m["onda"]; f_ = math.cos(tl * 17); k_ = suave(tl / .22 + .35) if mov == "surge" else 1; anima_comida(m, tl); voa_floco(m, tl)
        if (o.get("estrago") or 0) & 1:  # dedo no molho fervendo; aos 0,2 s a mão é arrancada num tranco para o lado do rosto, e o dedo fumega
            c = tl - .20; so = 1 - math.exp(-20 * max(0, c)); tre = .010 * math.exp(-3 * max(0, c)) * S(tl * 62) * (c > 0); m["dedo"].location = (QUEIMA[0][0] + (QUEIMA[1][0] - QUEIMA[0][0]) * so + tre, QUEIMA[0][1] + (QUEIMA[1][1] - QUEIMA[0][1]) * so, QUEIMA[0][2] + (QUEIMA[1][2] - QUEIMA[0][2]) * so + .05 * S(math.pi * min(1, max(0, c) / .16)) + (.006 * abs(S(tl * 40)) if c < 0 else 0)); m["tranco"] = so * math.exp(-4 * max(0, c)) if c > 0 else 0; m["ai"] = c > 0; m["mao_s"] = (max(.12, .95 - 9 * c), 1) if c > 0 else None
            for n, f in m["fumaca"]: u = (max(0, c) * 2.4 + f) % 1; n.location = V(m["dedo"].location) + V((.012 * S(tl * 9 + f * 7) + PONTA[0], PONTA[1], PONTA[2] + .17 * u)); some(n, 0 if c < .04 else (.45 + .8 * u) * S(math.pi * u) ** .5)
        for k, b in enumerate(v): x = x0 + (x1 - x0) * k / (len(v) - 1); b.location = (x, -.06, z + amp * k_ * f_ * S((x - nó) * W2 / lam))
    if nome == "carrossel":
        u = min(1, tl / d); gr = math.pi * (.10 + .80 * u) if mov != "encaixa" else math.pi * (.90 + 1.18 * u); m["prato"].rotation_euler = (0, 0, gr)
        for fr, qn, bs, ang in m["beira"]:  # quanto cada ponto da borda já passou debaixo da onda
            pas = gr - ((m["quente_em"] - ang) % W2); k = suave((pas + .16) / .42); some(fr, 1 - k if k < .97 else 0); some(qn, k)
            for n, f in bs: v_ = (tl * 1.9 + f) % 1; some(n, 1.35 * S(math.pi * min(1, v_ / .85)) if v_ < .85 else 0)
        v, x0, x1, z = m["onda"]; por_onda(v, x0, x1, z, .050, .155, tl * 15)
        for k, b in enumerate(v): b.location.y = -.10 + (m["alvo"][1] + .10) * k / (len(v) - 1)
        w = 1 + .10 * S(tl * 13); m["clarao"].scale = (w, w, w); anima_comida(dict(vapor=m["nevoa"]), tl)
    return 0, 0


def garfo(r, c):
    """garfo na mão, dentes para cima"""
    A = mat("#d4dbe8", .2, 1); tubo("cabo_g", [(0, 0, -.45), (0, 0, .15)], .040, Vz("#ff6f0f"), r, lados=12, passos=1); caixa("palma", (.20, .04, .10), (0, 0, .24), A, .02, r); tubo("colo_g", [(0, 0, .14), (0, 0, .22)], .026, A, r, lados=10, passos=1)
    for k in range(4): tubo("dente_g", [(-.081 + k * .054, 0, .27), (-.081 + k * .054, 0, .50)], .015, A, r, lados=10, passos=1, fim=.6)


def leque(r, c):
    """leque aberto, de pregas claras e escuras: o punho fica na origem"""
    a, b = Vz("#ffd23c"), Vz("#ff8c42"); n = 11
    for k in range(n): t = -1.05 + 2.1 * k / (n - 1); q = vazio("prega", (0, .004 * (k % 2), 0), r); q.rotation_euler = (0, t, 0); malha("folha_l", [(-.012, 0, .10), (.012, 0, .10), (.052, 0, .46), (-.052, 0, .46), (-.012, .008, .10), (.012, .008, .10), (.052, .008, .46), (-.052, .008, .46)], [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (0, 3, 7, 4), (1, 5, 6, 2)], [a if k % 2 else b], q)
    tubo("cabo_l", [(0, 0, -.10), (0, 0, .13)], .022, mat("#5a3218", .5), r, lados=10, passos=1)

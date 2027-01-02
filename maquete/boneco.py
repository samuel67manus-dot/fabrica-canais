"""Boneco de vinil da maquete, montado a partir da `Figura` do canal. A atuação é a mesma do motor 2.5D
(render/src/orbita/movimento.tsx e poses.ts, portados): poses por nome, molas, pulo, andar e gestos em ciclo."""
import re
from kit import *
import mentes as MT
import cara as CR

RAIZ = pathlib.Path(__file__).parent.parent
K = .0014  # metros por px do boneco 2D
S, W = math.sin, math.pi * 2


def _tabela(nome):
    ts = (RAIZ / "render/src/orbita/poses.ts").read_text(encoding="utf-8")
    bloco = ts[ts.index(f"export const {nome}"):]; bloco = bloco[:bloco.index("\n};")]
    return {n: {k: (v.strip('"') if v.startswith('"') else float(v)) for k, v in re.findall(r'(\w+): ("[^"]*"|-?[\d.]+)', c)}
            for n, c in re.findall(r"^\s*(\w+): \{([^}]*)\}", bloco, re.M)}


CORPOS, ROSTOS = _tabela("CORPOS"), _tabela("ROSTOS")
ROSTOS["esforco"] = {**ROSTOS["esforco"], "boca": "bico", "raiva": -.12, "pal": .42, "pal2": .42, "sob": 2}  # no 3D a sobrancelha em V lia como raiva: esforço é olho apertado e boca soprando
BASE = dict(x=0, y=0, rot=0, ex=1, ey=1, v=.4, inc=0, cab=0, ag=0, ex1=-40, ey1=215, b1=30, ex2=40, ey2=215, b2=-30, p1x=-62, p1y=0, p2x=62, p2y=0,
            mx=.4, my=0, pal=.12, pal2=.12, raiva=0, sob=0, h1="aberta", h2="aberta", boca="seria")
NUM = [k for k, v in BASE.items() if not isinstance(v, str)]
NO_AR = {"salto": 1, "voa": .6, "assusta": .4}
JEITOS = {n: dict(zip("w z a resp f inc ag passada quica ginga".split(), v)) for n, v in {
    "malandro": (23, .56, .1, .012, .8, 0, 0, .5, 14, 3), "pesado": (14, .72, .16, .022, .45, 4, 18, .62, 26, 5), "nervoso": (31, .46, .06, .016, 2.1, 2, 8, .38, 10, 1.2),
    "sereno": (14, .9, .12, .014, .5, 0, 0, .46, 5, 1.6), "fantasma": (11, .8, .08, .02, .4, 0, 0, .4, 0, 5), "bicho": (25, .6, .12, .02, 1.3, 13, 55, .6, 34, 2)}.items()}
PORTE = {"crianca": (220, .8), "adulto": (325, 1), "gigante": (400, 1.5)}  # perna em px do 2D, escala do boneco 3D
ATRASO = {"mx": -.05, "my": -.05, "pal": -.02, "pal2": -.02, "sob": -.02, "v": 0, "cab": .04}


MOV = json.loads((RAIZ / "maquete/movimentos.json").read_text(encoding="utf-8"))  # captura de atuação CC0 (ver importa_movimentos.py)
MOV.update({k: v for k, v in json.loads((RAIZ / "maquete/gestos.json").read_text(encoding="utf-8")).items() if k[0] != "_"})  # gestos com motivo (relógio, apontar, escutar, soltar), MIT: ver importa_gestos.py


def espelha(m):
    """o mesmo movimento virado para o outro lado da tela"""
    v, q = (lambda a: [-a[0], a[1], a[2]]), (lambda a: [a[0], -a[1], -a[2], a[3]]); lado = lambda g: [*v(g[:3]), *v(g[3:6]), *v(g[6:9]), *v(g[9:12]), *q(g[12:16])]
    return [[*v(f[:3]), *q(f[3:7]), *q(f[7:11]), *lado(f[27:43]), *lado(f[11:27])] for f in m]


MOV["aponta_esq"], MOV["escuta_dir"] = espelha(MOV["aponta_dir"]), espelha(MOV["escuta_esq"])
LACO = {"sentado", "empurra_forte", "agachado", "agachado_anda", "corre", "trota", "debate", "danca_solta", "anda_calmo", "conversa"}  # estes repetem; os outros param no último quadro


def movimento(nome, t):
    """alvos do movimento `nome` no instante t, entre dois quadros"""
    M = MOV[nome]; n = len(M) - 1; x = max(0, t * 30); x = x % n if nome in LACO else min(x, n); i = min(int(x), n - 1); u = x - i
    a, b = M[i], M[i + 1]; r = [p + (q - p) * u for p, q in zip(a, b)]
    for k in (3, 7, 23, 39):
        if sum(a[k + j] * b[k + j] for j in range(4)) < 0: r[k:k + 4] = [a[k + j] + (-b[k + j] - a[k + j]) * u for j in range(4)]
    return r


def _q(l): m = math.sqrt(sum(v * v for v in l)) or 1; return Quaternion((l[3] / m, l[0] / m, l[1] / m, l[2] / m))


def _meio(a, b, w):
    """de um giro ao outro, pelo caminho curto"""
    s = -1 if a.w * b.w + a.x * b.x + a.y * b.y + a.z * b.z < 0 else 1; v = [p + (s * q - p) * w for p, q in zip(a, b)]; m = math.sqrt(sum(x * x for x in v)) or 1; return Quaternion([x / m for x in v])


def _b(t, f): return S(W * f * t)
CICLOS = {
    "danca": lambda t: (lambda b: dict(inc=9 * b, cab=-8 * b, ey1=120 * (.5 - .5 * b), ey2=-190 * (.5 - .5 * b), y=-10 * abs(b), p1y=-34 * max(0, b), p2y=-34 * max(0, -b)))(_b(t, 1.7)),
    "bate_palma": lambda t: (lambda b: dict(ex1=-110 * b, ex2=110 * b, y=-6 * b))(abs(_b(t, 1.9))),
    "chama": lambda t: (lambda b: dict(ex2=-70 * b, ey2=-90 * b, cab=4 * b))(.5 - .5 * math.cos(W * 2 * t)),
    "rema": lambda t: (lambda b: dict(inc=13 * b, ex1=60 * b, ex2=60 * b, ey1=-30 * b, ey2=-30 * b))(_b(t, 1.1)),
    "equilibra": lambda t: (lambda b: dict(inc=7 * b, ey1=-50 * b, ey2=50 * b, p2x=20 * b))(_b(t, 1.3)),
    "empurra": lambda t: dict(inc=3 * _b(t, 2.4), ex1=10 * _b(t, 2.4), ex2=10 * _b(t, 2.4)),
    "puxa": lambda t: dict(inc=-4 * _b(t, 1.8), ex1=-16 * _b(t, 1.8), ex2=-16 * _b(t, 1.8)),
    "encolhe": lambda t: dict(ex1=4 * _b(t, 9), ex2=4 * _b(t, 9)),
    "curva": lambda t: dict(inc=2.5 * _b(t, .9)),
    "gargalha": lambda t: (lambda b: dict(ey=.028 * b, y=-7 * b, cab=4 * b))(abs(_b(t, 2.6))),
    "riso": lambda t: (lambda b: dict(ey=.014 * b, cab=2 * b))(abs(_b(t, 2.1))),
    "medo": lambda t: dict(cab=1.6 * _b(t, 8), inc=.7 * _b(t, 7)),
    "grito": lambda t: dict(cab=1.8 * _b(t, 9)),
    "dorme": lambda t: dict(ey=.022 * _b(t, .5), cab=4 * _b(t, .5)),
    "esforco": lambda t: dict(cab=1.6 * _b(t, 9)),
}


# corrida de verdade: (fase do ciclo, coxa para a frente, joelho dobrado, bico do pé para baixo), em graus; o pé fica no chão até .28 e os dois voam de .28 a .5
CORRE = ((0, 28, 14, -14), (.12, 4, 36, 0), (.28, -34, 12, 48), (.42, -24, 88, 74), (.58, 26, 118, 60), (.75, 76, 98, 14), (.90, 52, 34, -8), (1, 28, 14, -14))
PASSADA = 1.37  # quanto o corpo anda num ciclo (dois passos), em unidades do boneco


def _perna(f):
    f %= 1; a, b = next((p, q) for p, q in zip(CORRE, CORRE[1:]) if f <= q[0]); u = (f - a[0]) / (b[0] - a[0]); u = u * .4 + .6 * u * u * (3 - 2 * u); return [p + (q - p) * u for p, q in zip(a[1:], b[1:])]


def _baixo(p):
    """altura da sola em relação ao quadril, para (coxa, joelho, pé)"""
    c, j, r = (math.radians(v) for v in p); return -.2 * math.cos(c) - .2 * math.cos(c - j) - .09 * math.cos(r) + min(-.155 * S(r), .06 * S(r))


def corrida(fase, freia=0):
    """ângulos das duas pernas e dos braços, altura do quadril e inclinação; freia 0 a 1 = derrapando, corpo para trás e pés à frente"""
    ps = [_perna(fase + k) for k in (0, .5)]; f = fase % .5
    if f < .28: h = -_baixo(ps[0 if fase % 1 < .5 else 1])
    else: u = (f - .28) / .22; h0, h1 = -_baixo(_perna(.28)), -_baixo(_perna(0)); h = h0 + (h1 - h0) * u + .10 * 4 * u * (1 - u)
    if freia: ps = [[a + (b - a) * freia for a, b in zip(p, q)] for p, q in zip(ps, ((58, 12, -26), (40, 16, -20)))]; h = h * (1 - freia) - min(map(_baixo, ps)) * freia
    br = [2 + 54 * math.cos(W * (fase + k - .25)) for k in (0, .5)]; return dict(pernas=ps, bracos=[a + (b - a) * freia for a, b in zip(br, (46, -64))], cotovelo=66 - 26 * freia,  # a mão sobe até o peito, nunca até o rosto
                                                                                                     h=h, inc=24 - 46 * freia, torce=13 * math.cos(W * (fase - .25)) * (1 - freia), alvo=None)


def degrau(x, J):
    if x <= -J["a"]: return 0
    if x < 0: return -.09 * S(math.pi / 2 * ((x + J["a"]) / J["a"])) ** 2
    wd = J["w"] * math.sqrt(1 - J["z"] ** 2)
    return 1 - 1.09 * math.exp(-J["z"] * J["w"] * x) * (math.cos(wd * x) + (J["z"] * J["w"] / wd) * S(wd * x))


def _polar(x, y, lado):
    g = math.atan2(lado * x, y)
    return (g + W if g < -1.75 else g), math.hypot(x, y)


def atua(perna, chaves, d, t, J, ab, sem_pulo=0, anda=None):
    """Pose 2D no instante t (porta de movimento.tsx:pose). Devolve (parâmetros, altura no ar em px)."""
    ks = []
    for k in chaves:
        c, r = CORPOS.get(k["corpo"], {}), ROSTOS.get(k["rosto"], {})
        ks.append((k.get("q", 0) * d, k, {**BASE, **c, **r, "cab": c.get("cab", 0) + r.get("cab", 0), "v": k.get("vira", .35), "mx": k.get("olha_x", .3), "my": k.get("olha_y", 0)}))
    g = lambda i, at: 1 if i == 0 else 0 if i >= len(ks) else degrau(t - ks[i][0] - at, J)
    def soma(val, at):
        a = val(ks[0][2])
        for i in range(1, len(ks)): a += (val(ks[i][2]) - val(ks[i - 1][2])) * g(i, at)
        return a
    atual = 0
    for i, (T, _, _) in enumerate(ks):
        if t >= T + .05 or not i: atual = i
    n = dict(ks[atual][2])
    for c in NUM: n[c] = soma(lambda p, c=c: p[c], ATRASO.get(c, 0))
    for l, x, y, b, at in ((-1, "ex1", "ey1", "b1", .05), (1, "ex2", "ey2", "b2", .07)):
        a = soma(lambda p: _polar(p[x], p[y], l)[0], at); r = soma(lambda p: _polar(p[x], p[y], l)[1], at)
        n[x] = l * S(a) * r; n[y] = math.cos(a) * r; n[b] = soma(lambda p: p[b], at + .03)
    pulso = lambda x, dur: 0 if x <= 0 or x >= dur else S(math.pi * x / dur)
    batida = lambda x: 0 if x < 0 else math.exp(-9 * x) * math.cos(x * 20)
    ar = 0
    for i, (T, k, _) in enumerate(ks):
        alt = NO_AR.get(k["corpo"])
        if not alt or i < sem_pulo: continue
        T0 = T if i else T + .1; livre = (ks[i + 1][0] if i + 1 < len(ks) else d) - T0; dur = max(.36, min(.62, livre)) * math.sqrt(alt); u = (t - T0) / dur
        if u < 0: n["ag"] += 70 * pulso(t - T0 + .16, .24) * alt
        elif u < 1:
            y = 4 * u * (1 - u); ar = max(ar, 780 * dur * dur * y); n["ey"] += .09 * S(math.pi * u) * alt; n["p1y"] -= 46 * y; n["p2y"] -= 78 * y
        else: n["ey"] -= .13 * batida(t - T0 - dur) * alt; n["ag"] += 46 * math.exp(-8 * (t - T0 - dur)) * alt
    n["y"] -= ar
    n["passo"] = None
    if anda and anda["v"] > .01:
        dist, v, corre = anda["dist"], anda["v"], anda["corre"]; Sx = perna * J["passada"] * (1.9 if corre else 1); dr = (dist > 0) - (dist < 0) or 1; fase = abs(dist) / (2 * Sx)
        if anda.get("livre"):
            h = abs(S(math.pi * fase * 1.6)); ar = max(ar, 110 * h * v); n["y"] -= 110 * h * v; n["ey"] += (.07 * h - .06 * (1 - h)) * v
        else:
            passo = []
            for i, (x, y, f0) in enumerate((("p1x", "p1y", 0), ("p2x", "p2y", .5))):
                u = (fase + f0) % 1; ap = u < .5; w = (u - .5) * 2; e = w * w * (3 - 2 * w)
                passo.append(((Sx / 2 - Sx * 2 * u) if ap else (-Sx / 2 + Sx * e), 0 if ap else S(math.pi * w) * perna * (.34 if corre else .2)))
            n["passo"] = (passo, v)
            n["y"] -= abs(S(W * fase)) * J["quica"] * v; n["inc_frente"] = ((13 if corre else 4) + 0) * v; n["inc"] += S(W * fase) * J["ginga"] * v
            n["balanco"] = S(W * fase) * (60 if corre else 38) * v
    for i, (T, k, _) in enumerate(ks):
        peso = max(0, min(1, g(i, 0) - g(i + 1, 0)))
        if peso < .02: continue
        for c in (CICLOS.get(k["corpo"]), CICLOS.get(k["rosto"])):
            if c:
                for ch, val in c(t - T).items(): n[ch] += val * peso
    f = W * J["f"] * t; vive = 1 - min(1, ar / 60)
    n["ey"] += S(f) * J["resp"] - .03 * batida(t) * (0 if anda else 1); n["ex"] -= S(f) * J["resp"] * .5
    n["inc"] += J["inc"] * (-1 if n["v"] < 0 else 1) * .6 + S(f * .5 + 1) * J["ginga"] * .4 * vive; n["ag"] += J["ag"]
    fala = n["boca"] == "fala"
    n["cab"] += S(f * .5) * 1.6 + (ab * 4 - 1.5 if fala else 0); n["ey1"] += S(f - .7) * 7; n["ey2"] += S(f - 1.1) * 7; n["y"] -= ab * 5 if fala else 0
    for i in range(1, len(ks)):
        if abs(ks[i][2]["v"] - ks[i - 1][2]["v"]) > .35 and ks[i][0] - .02 < t < ks[i][0] + .08: n["pal"] = max(n["pal"], .95); n["pal2"] = max(n["pal2"], .95)
    for c, a, b in (("v", -1, 1), ("mx", -1, 1), ("my", -1, 1), ("pal", 0, 1), ("pal2", 0, 1)): n[c] = max(a, min(b, n[c]))
    return n, ar


TOMBA = math.radians(28)  # a boca deita na curva do queixo; de frente a forma é a mesma
BOCAS = {"seria": (.12, 0), "fala": (.5, None), "riso": (1.9, 0), "maroto": (1.1, 0), "triste": (-1.3, 0), "grito": (.3, 1.25), "bico": (.3, .42), "tremida": (-.6, 0)}


def vira_tronco(alvo, ja, quadril):
    """quanto o tronco ainda tem de virar (graus) e se deitar para as mãos chegarem ao objeto sem cruzar o peito.
    alvo: os pontos das duas mãos no espaço do corpo; ja: giro que a pose já tem. Objeto na frente do peito = (0, 0): nada muda"""
    vivos = [(x, q) for x, q in zip((-1, 1), alvo) if q is not None]
    if not vivos: return 0, 0
    c, si = math.cos(math.radians(-ja)), S(math.radians(-ja)); cruza = max(-x * (q.x * c - q.y * si) for x, q in vivos)  # quanto a mão passa para o outro lado do peito
    w = max(0, min(1, (cruza - .10) / .12)); w = w * w * (3 - 2 * w)
    m = sum((q for _, q in vivos), V((0, 0, 0))) * (1 / len(vivos)); quer = math.degrees(math.atan2(m.x, max(-abs(m.x) * .15, -m.y))); quer = max(-92, min(92, quer * .96)); vira = quer - ja
    if abs(quer) < abs(ja) and quer * ja > 0: vira = 0
    falta = math.hypot(m.x, m.y) - math.sqrt(max(.01, .365 ** 2 - (m.z - quadril - .31) ** 2)); deita = math.degrees(math.asin(max(0, min(.42, falta / .33))))
    if quer * ja > 0: w *= max(0, min(1, (52 - abs(ja)) / 14))  # a pose já vira para o objeto e joga o peso para trás (agarra): ela manda
    return vira * w, deita * w


class Boneco:
    def __init__(s, fig):
        f = fig; s.fig = f; s.perna, s.E = PORTE[f["porte"]]; s.J = JEITOS.get(f.get("jeito") or "malandro", JEITOS["malandro"])
        P, C, D = mat(f["pele"], .5, tex="pele", verniz=.22), mat(f["cor_roupa"], .85, tex="pano"), mat(f["cor_detalhe"], .8, tex="pano")
        Cb, Ch = mat(f["cor_cabelo"], .7, tex="vinil", verniz=.25), mat(f["cor_cabeca"], .38, tex="vinil", verniz=.8)
        Sp, O, I, CL = mat("#ff5a3c" if f["roupa"] == "colete" else "#1d1512", .35, verniz=.8), mat("#fbf8f2", .12, verniz=1), mat("#17100e", .08, verniz=1), mat("#f7ead0", .9, tex="pano")
        Tr = mat(MT.LARANJA if f.get("estampa") else "#f7ead0" if f["roupa"] == "colete" else f["cor_detalhe"], .95, tex="trico"); Aco = mat("#d4dbe8", .22, 1)
        nome = "b_" + f["id"]; arco = lambda R, r, n=9, a0=0, a1=math.pi / 2: [(R * math.sin(a0 + (a1 - a0) * k / n), r * math.cos(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]
        s.raiz = vazio(nome); s.raiz.rotation_mode = "XYZ"
        ca = CR.DADOS.get("boneco") or {}; host = f["id"] == "host"; tg = ca.get("gola") if host else "fina" if ca else None; ol = ca.get("olho") or {}  # cara do canal: proporções, gola e rosto; vazia = o boneco de sempre
        s.quad = vazio(nome + "_quad", (0, 0, .46), s.raiz); s.cab = vazio(nome + "_cab", (0, 0, .50), s.quad)
        t, h, roupa = s.quad, s.cab, f["roupa"]
        if f.get("pele") and f["roupa"] != "pelo" and not f.get("mascara"): cil(nome + "_pescoco", .060, .26, (0, .005, .455), mat(f["pele"], .5), pai=t, seg=24)  # sem pescoço a cabeça parecia solta do corpo (juiz, 01/01/2027)
        longo = roupa in ("manto", "vestido", "tunica", "quimono") and not f.get("estampa")
        barra = -.30 if roupa in ("manto", "vestido") else -.16 if longo else -.06
        pf = [(.12 if not longo else .25, barra), (.245 if longo else .165, barra + .04), (.178, .05), (.165, .18), (.14, .29), (.1, .37), (.05, .41)]
        fino = [pf[0]]  # perfil suavizado (Catmull-Rom): sem quina no tronco
        for k in range(len(pf) - 1):
            a, b, c, d = pf[max(0, k - 1)], pf[k], pf[k + 1], pf[min(len(pf) - 1, k + 2)]
            fino += [tuple(.5 * (2 * b[e] + (c[e] - a[e]) * u + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * u * u + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * u ** 3) for e in (0, 1)) for u in (.25, .5, .75, 1)]
        torno(nome + "_tronco", [(0, barra)] + fino + [(0, .42)], C, pai=t, seg=40)
        raio_em = lambda z: next((a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(fino, fino[1:]) if a[1] <= z <= b[1] and b[1] > a[1]), .1)
        anel = lambda R, z, n=12: [(R * math.cos(a), R * math.sin(a), z) for a in [k * W / n for k in range(n)]]
        if tg and not f.get("estampa") and not (f.get("jaleco") or f["roupa"] == "pelo"): CR.gola(nome, tg, f, t, C, D, raio_em)
        else: tubo(nome + "_gola", [(x_ * 1.10 + .008, y_ * 1.04, z_ + .26 * x_) for x_, y_, z_ in anel(.088, .385)] if f.get("estampa") else anel(.088, .385), .036 if not ca else .024, Tr, t, True, lados=16)  # a gola da camiseta feia é torta
        tubo(nome + "_barra", anel(raio_em(barra + .05) + .001, barra + .045), .016, D if roupa != "colete" else mat("#ffb400", .8, tex="pano"), t, True)
        if f.get("estampa"): pass  # a camiseta vai por cima, no fim
        elif roupa in ("colete", "armadura"):
            R = lambda z: raio_em(z) + .002
            tubo(nome + "_ziper", [(0, -R(z), z) for z in (-.02, .06, .14, .22, .30, .35)], .009, Aco, t, lados=8); caixa(nome + "_puxa", (.016, .012, .035), (0, -R(.27) - .01, .255), mat("#ffb400", .3, 1), .003, t)
            tubo(nome + "_faixa", anel(R(.115) - .004, .115, 20), .016, mat("#ffd23c", .5, tex="pano", verniz=.3), t, True)
            for x in (-1, 1):
                a = x * .55; b = vazio(nome + "_bolso", (R(.045) * math.sin(a), -R(.045) * math.cos(a), .04), t); b.rotation_euler = (0, 0, a); caixa(nome + "_bolso_c", (.085, .022, .075), (0, 0, 0), C, .008, b); caixa(nome + "_aba_b", (.092, .028, .026), (0, -.002, .034), mat("#ffb400", .8, tex="pano"), .008, b); esfera(nome + "_botao", .008, (0, -.018, .03), Aco, pai=b, seg=10)
            a = .62; b = vazio(nome + "_cracha", (R(.21) * math.sin(a), -R(.21) * math.cos(a) - .004, .215), t); b.rotation_euler = (-.18, 0, a); caixa(nome + "_cracha_c", (.06, .008, .042), (0, 0, 0), mat("#ffffff", .4), .006, b); caixa(nome + "_cracha_f", (.05, .01, .012), (0, 0, .008), mat("#0a1f44", .5), .002, b)
        else: tubo(nome + "_cinto", anel(.174, .06), .02, D, t, True)
        if f.get("jaleco"):  # aberto na frente: por dentro aparece a camisa; barra larga, lapela, bolso com canetas e crachá com foto
            Ja, Fo = mat("#ffffff", .8, tex="pano"), mat("#dbe4f2", .8, tex="pano"); zs = [.375, .33, .26, .18, .08, -.02, -.12, -.22, -.30]; Rj = lambda z: (raio_em(max(z, -.02)) if z > -.02 else .180 + (-.02 - z) * .16) + .020; gp = lambda z: .30 + .62 * min(1, max(0, (.36 - z) / .66)); m_ = 26
            for dr, M_, inv in ((0, Ja, 0), (-.012, Fo, 1)):
                vs = [((Rj(z) + dr) * S(a), -(Rj(z) + dr) * math.cos(a), z) for z in zs for a in [gp(z) + (W - 2 * gp(z)) * i / m_ for i in range(m_ + 1)]]; fs = [(j * (m_ + 1) + i, (j + 1) * (m_ + 1) + i, (j + 1) * (m_ + 1) + i + 1, j * (m_ + 1) + i + 1) for j in range(len(zs) - 1) for i in range(m_)]; malha(nome + "_jaleco", vs, [q[::-1] if inv else q for q in fs], [M_], t, True)
            pj = lambda a, z, k=0: ((Rj(z) + k) * S(a), -(Rj(z) + k) * math.cos(a), z)
            for x in (-1, 1): tubo(nome + "_beira", [pj(x * gp(z), z) for z in zs], .013, Fo, t, lados=8); tubo(nome + "_lapela", [pj(x * .34, .365, .010), pj(x * .70, .285, .014), pj(x * .46, .185, .012)], .024, Ja, t, lados=8, fim=.5)
            def chapa(a, z, k=.012): q = vazio(nome + "_ch", pj(a, z, k), t); q.rotation_euler = (0, 0, a); return q
            b = chapa(-.80, .185, .016); caixa(nome + "_cr", (.088, .010, .118), (0, 0, 0), mat("#ffffff", .3, verniz=.6), .008, b); caixa(nome + "_cr1", (.088, .013, .028), (0, 0, .045), mat("#2f7fe8", .4), .004, b); esfera(nome + "_cr2", .019, (0, -.006, .004), P, (1, .3, 1.15), b, 14); [caixa(nome + "_cr3", (.056 - .016 * k, .013, .008), (0, 0, -.030 - .015 * k), mat("#6a7390", .6), .002, b) for k in (0, 1)]; caixa(nome + "_cr4", (.020, .016, .030), (0, 0, .070), mat("#d4dbe8", .2, 1), .004, b)
            b = chapa(.86, .160); caixa(nome + "_bj", (.095, .012, .085), (0, 0, 0), Fo, .006, b); [cil(nome + "_cn", .008, .07, (dx_, -.008, .048), mat(c_, .4, verniz=.7), pai=b, seg=10) for dx_, c_ in ((-.02, "#ff3b4e"), (.004, "#2f7fe8"), (.026, "#ffb400"))]
        if f.get("capa"): torno(nome + "_capa", [(.2, .36), (.26, .1), (.3, -.3)], mat(f["capa"], .85, tex="pano"), (0, .06, 0), pai=t, seg=32)
        esfera(nome + "_cabeca", .2, (0, 0, .13), P, (1, .96, 1.02), h, 48)
        nz = ca.get("nariz") or (1, 1, 1); esfera(nome + "_nariz", .034, (0, -.2, .10), P, (1 * nz[0], 1 * nz[1], .9 * nz[2]), h, 24)
        if ca: h.scale = ca.get("cabeca") or (1, 1, 1); CR.rosto(nome, h)
        Bo = mat("#ff5a5a", .6, alfa=.26)
        for x in (-1, 1):
            esfera(nome + "_orelha", .045, (x * .195, .01, .11), P, (.45, .8, 1), h, 24); esfera(nome + "_orelha_d", .026, (x * .21, -.012, .11), mat("#c9805a", .6, tex="pele"), (.35, .7, 1), h, 16)
            if ca.get("bochecha", "rosada") == "rosada": b = esfera(nome + "_bochecha", .034, (x * .118, -.148, .068), Bo, (1.15, .3, .8), h, 20); b.rotation_euler = (0, 0, x * .62)
            if f.get("orelhas_pontudas"): cil(nome + "_ponta", .03, .1, (x * .22, .01, .2), P, (0, x * .5, 0), h, 16, 0)
        # cabelo e o que vai na cabeça
        s.chapeu = vazio(nome + "_chapeu", (0, 0, 0), h); ch, cb = s.chapeu, f["cabelo"]
        if cb == "capacete": ch.location = (0, .016, .046); ch.rotation_euler = (-.17, 0, 0)  # aba para cima: a sobrancelha aparece
        if cb != "careca": torno(nome + "_cabelo", arco(.212, .212, 10, 0, 1.64), Cb, (0, .03, .135), (math.radians(-20), 0, 0), h, 40)
        if cb == "cartola":
            cil(nome + "_aba", .27, .024, (0, 0, .29), Ch, pai=ch, seg=40); cil(nome + "_copa", .17, .26, (0, 0, .42), Ch, pai=ch, r2=.185, seg=40); cil(nome + "_fita", .176, .05, (0, 0, .325), D, pai=ch, seg=40)
        elif cb == "capacete":
            torno(nome + "_casco", arco(.23, .2, 12) + [(.236, -.008), (.262, -.016), (.268, -.024), (.262, -.032), (.236, -.03), (.222, -.02)], Ch, (0, 0, .2), pai=ch, seg=48)
            for x in (-.075, 0, .075): tubo(nome + "_nervura", [(x, .222 * math.sin(a), .2 + .196 * math.cos(a) * math.sqrt(1 - (x / .23) ** 2)) for a in [-1.25 + k * 2.5 / 8 for k in range(9)]], .0105 if x else .015, Ch, ch, lados=12, passos=3)
            pala = [(.262 * math.sin(a), -.262 * math.cos(a) * (1 + .2 * math.cos(a) ** 2), .176 - .012 * math.cos(a)) for a in [-1.0 + k * .25 for k in range(9)]]
            n = len(pala); vs = [(x * k, y * k, z + dz) for dz in (.007, -.007) for k in (.84, 1) for x, y, z in pala]; malha(nome + "_pala", vs, [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)] + [(2 * n + i + 1, 3 * n + i + 1, 3 * n + i, 2 * n + i) for i in range(n - 1)] + [(n + i, 3 * n + i, 3 * n + i + 1, n + i + 1) for i in range(n - 1)], [Ch], ch, True)
            q = vazio(nome + "_lanterna", (0, -.222, .292), ch); q.rotation_euler = (math.pi / 2 - .35, 0, 0); cil(nome + "_lant_b", .046, .04, (0, 0, 0), mat("#2a2f45", .4), pai=q, seg=28); torno(nome + "_lant_a", [(.034, .02), (.048, .02), (.05, .03), (.046, .04), (.036, .038)], Aco, pai=q, seg=28); esfera(nome + "_farol", .037, (0, 0, .024), mat("#fff0b8", .2, emite=1.5), (1, 1, .45), q, 20)
            for x in (-1, 1): tubo(nome + "_correia", [(x * .218, -.03, .19), (x * .212, -.05, .08), (x * .16, -.075, -.02), (x * .05, -.1, -.062)], .009, mat("#2a2f45", .7, tex="pano"), ch, lados=8)
        elif cb in ("chapeu", "palha"):
            cil(nome + "_aba", .33, .02, (0, 0, .255), Ch, (math.radians(4), 0, 0), ch, 48); torno(nome + "_copa", [(0, .15), (.06, .148), (.11, .135), (.155, .1), (.18, .05), (.19, 0)], Ch, (0, 0, .255), pai=ch, seg=40); cil(nome + "_fita", .195, .035, (0, 0, .275), D, pai=ch, seg=40)
        elif cb == "coque": esfera(nome + "_coque", .085, (0, .05, .36), Cb, pai=h, seg=28)
        elif cb == "longo": torno(nome + "_longo", [(.19, .2), (.21, .12), (.215, .05), (.21, -.08), (.2, -.2), (.17, -.27), (.12, -.3)], Cb, (0, .07, .05), pai=h, seg=32)
        elif cb == "gorro": torno(nome + "_gorro", [(0, .3), (.03, .28), (.06, .24), (.11, .18), (.16, .12), (.2, .05), (.215, 0)], mat(f["cor_cabeca"], .9, tex="trico"), (0, .01, .2), pai=ch, seg=36); esfera(nome + "_pompom", .05, (0, .01, .5), Tr, pai=ch, seg=20)
        elif cb == "coroa": cil(nome + "_coroa", .15, .1, (0, 0, .34), mat(f["cor_cabeca"], .25, 1), pai=ch, seg=32, r2=.19)
        elif cb in ("turbante", "lenco"): esfera(nome + "_turb", .2, (0, .01, .25), mat(f["cor_cabeca"], .85, tex="pano"), (1.08, 1.05, .62), ch, 32)
        elif cb == "chifres":
            for x in (-1, 1): cil(nome + "_chifre", .04, .2, (x * .13, 0, .36), Ch, (0, x * .5, 0), ch, 16, 0)
        elif cb == "fogo": cil(nome + "_fogo", .15, .34, (0, 0, .42), mat(f["cor_cabeca"], .4, emite=2), pai=ch, seg=16, r2=0)
        if f.get("barba") == "bigode":
            for x in (-1, 1): esfera(nome + "_bigode", .036, (x * .042, -.198, .07), Cb, (1.3, .5, .42), h, 20)
        elif f.get("mechas"):  # barba branca em mechas, com a boca à vista
            rb = __import__("random").Random(6); curta = f.get("barba") == "cheia"  # curta: só a ponta aparece por baixo da máscara
            for k in range(17):
                a = -1.25 + k * 2.5 / 16; c0 = math.cos(a); lg = 1.75 if f.get("jaleco") else 1; l = (.06 + .19 * c0 ** 2) * rb.uniform(.88, 1.1) * lg; x0, y0, z0 = .198 * S(a) * (1.0 if lg == 1 else 1.12), -.19 * c0 + .008 - .085 * (lg > 1), .055 - .085 * c0 ** 1.5
                if curta: l = (.05 + .10 * c0 ** 2) * rb.uniform(.9, 1.1); x0, y0, z0 = .165 * S(a), -.185 * c0 - .02, -.075 - .03 * c0
                tubo(nome + "_mecha", [(x0, y0, z0 + .02), (x0 * 1.04, y0 - .02, z0 - l * .3), (x0 * .9, y0 - .018, z0 - l * .7), (x0 * .72, y0 - .005, z0 - l)], .024 if lg == 1 else .034, Cb, h, lados=10)
            for x in (-1, 1): tubo(nome + "_bigode", [(x * .008, -.203, .062), (x * .045, -.208, .056), (x * .085, -.192, .03), (x * .105, -.18, .004)], .0145, Cb, h, lados=10)
        elif f.get("barba") in ("cheia", "longa"):
            esfera(nome + "_barba", .16, (0, -.07, .02), Cb, (1.1, 1, .8 if f["barba"] == "cheia" else 1.5), h, 32)
        if f.get("chupeta"): cil(nome + "_chup", .05, .014, (0, -.2, .02), mat("#ff5a8a", .35, verniz=.7), (math.pi / 2, 0, 0), h, 28); tubo(nome + "_chup_a", [(.026 * math.cos(a), -.222, .02 + .026 * math.sin(a)) for a in [k * W / 10 for k in range(10)]], .007, mat("#ffd23c", .35, verniz=.7), h, True, lados=10)
        if f.get("listras"):
            for z in (barra + .115, barra + .195, barra + .275, .20, .285): tubo(nome + "_listra", anel(raio_em(z) - .004, z, 20), .019, mat(f["listras"], .85, tex="pano"), t, True, lados=10)
        if f.get("mascara"):  # faixa preta em volta dos olhos, com nó atrás
            Mk = mat("#15101f", .7, tex="pano"); n_ = 40; vs = []
            for z, k in ((.055, 1.0), (.085, 1.035), (.137, 1.045), (.190, 1.035), (.218, 1.0)): vs += [((q := math.sqrt(max(0, .204 ** 2 - (z - .13) ** 2)) * k) * S(W * i / n_), -q * .97 * math.cos(W * i / n_), z + .008 * math.cos(2 * W * i / n_)) for i in range(n_)]
            malha(nome + "_mascara", vs, [(j * n_ + i, j * n_ + (i + 1) % n_, (j + 1) * n_ + (i + 1) % n_, (j + 1) * n_ + i) for j in range(4) for i in range(n_)], [Mk], h, True)
            for x in (-1, 1): tubo(nome + "_ponta_m", [(0, .20, .14), (x * .05, .25, .12), (x * .09, .27, .04)], .018, Mk, h, lados=10, fim=.6)
        s.olho, s.palp, s.sob, s.cilio, s.globo, s.raio = [], [], [], [], [], raio_em
        olhos = (0,) if f.get("ciclope") else (-1, 1)
        for x in olhos:
            c = vazio(nome + "_olhoc", (x * .073 * ol.get("abre", 1), -.158 - .016 * bool(f.get("mascara")), .137), h); gl = vazio(nome + "_globo", (0, 0, 0), c) if f.get("estampa") else c; esfera(nome + "_olho", .05, (0, 0, 0), O, (1, .8, 1.12), gl, 32)
            if ol: c.scale = (ol.get("larg", 1), 1, ol.get("alt", 1))
            ki = ol.get("iris", 1); g = vazio(nome + "_olhar", (0, 0, 0), c); esfera(nome + "_iris", .029, (0, -.0305, 0), mat(ol.get("cor_iris") or ("#7a4a22" if roupa == "colete" else "#4a3020"), .25, verniz=1), (1 * ki, .42, 1.08 * ki), g, 24); esfera(nome + "_pupila", .019, (0, -.0375, 0), I, (1, .4, 1.1), g, 20)
            esfera(nome + "_brilho", .0075, (-.011, -.0465, .014), mat("#ffffff", .2, emite=1.6), (1, .5, 1), g, 12); esfera(nome + "_brilho", .0035, (.01, -.0455, -.01), mat("#ffffff", .2, emite=1.0), (1, .5, 1), g, 8); s.olho.append(g)
            p = torno(nome + "_palp", [(.056 * S(a), .056 * math.cos(a)) for a in [k * math.pi / 24 for k in range(13)]], mat("#4a3a66", .7, tex="pano") if f.get("mascara") else P, pai=c, seg=32); p.scale = (1, .86, 1.12); s.palp.append(p)
            if f.get("estampa"): ac = vazio(nome + "_achata", (0, 0, 0), c); ac.scale = (1, .82, 1.12); p.parent = ac; p.scale = (1, 1, 1); ci = vazio(nome + "_cilio", (0, 0, 0), p); tubo(nome + "_cil", [(.0565 * math.cos(a), -.0565 * S(a), 0) for a in [k * math.pi / 14 for k in range(15)]], .0045, Cb, ci, lados=8); s.cilio.append(ci); s.globo.append(gl)
            cola = lambda u: .184 - .96 * math.sqrt(.0354 - (x * .075 + u) ** 2)  # acompanha a curva da testa: de perfil a sobrancelha não salta para fora
            b = tubo(nome + "_sobr", [(u, cola(u), z) for u, z in ((-.047, -.004), (-.02, .010), (.02, .010), (.047, -.004))], .013, Cb, h, lados=14); b.location = (x * .075, -.192, .198); b.scale = (.7, .7, .55) if f.get("chupeta") else tuple(ca["sobrancelha"]) if ca.get("sobrancelha") else (1, 1, 1); s.sob.append(b)
        if f.get("oculos"):
            Ar = mat("#1b1464", .3, verniz=.8)
            for x in (-1, 1): tubo(nome + "_aro", [(x * .078 + .066 * S(a), -.216 + .10 * abs(x * .078 + .066 * S(a)) ** 1.5 * 2, .135 + .068 * math.cos(a)) for a in [k * W / 18 for k in range(18)]], .0105, Ar, h, True, lados=10); tubo(nome + "_haste", [(x * .142, -.190, .145), (x * .196, -.09, .145), (x * .208, .01, .135)], .0085, Ar, h, lados=8)
            tubo(nome + "_ponte", [(-.016, -.216, .145), (0, -.226, .152), (.016, -.216, .145)], .0095, Ar, h, lados=8)
        s.boca = tubo(nome + "_boca", [(-.05, .012, .016), (-.026, -.002, -.007), (0, -.006, -.014), (.026, -.002, -.007), (.05, .012, .016)], .0085, I, h, lados=12); s.boca.location = (0, -.170, .022); s.boca.rotation_euler = (TOMBA, 0, 0)
        s.oh = esfera(nome + "_oh", .032, (0, -.168, .014), mat("#5a1016", .5), (1, .4, 1), h, 28)
        esfera(nome + "_lingua", .022, (0, -.018, -.016), mat("#ff6a78", .45, verniz=.5), (1, .7, .55), s.oh, 18); caixa(nome + "_dentes", (.036, .012, .011), (0, -.024, .0205), mat("#ffffff", .25), .004, s.oh)
        s.dentes = vazio(nome + "_cerra", (0, -.170, .018), h); caixa(nome + "_cerra_f", (.108, .016, .048), (0, 0, 0), I, .007, s.dentes); [caixa(nome + "_dente", (.021, .014, .017), (-.036 + k * .024, -.004, z), mat("#ffffff", .25), .004, s.dentes) for k in range(4) for z in (-.010, .010)]; s.dentes.scale = (0, 0, 0)  # dentes cerrados: quem puxa com tudo
        manga = mat("#ffffff", .8, tex="pano") if f.get("jaleco") else P if f.get("estampa") else CL if roupa == "colete" else C
        s.br = [Membro(nome + "_bra" + l, .055, .042, .19, .19, manga, P if f.get("estampa") else manga, s.raiz) for l in "ed"]; Pn = C if longo else D  # roupa longa: a perna da cor do pano; o joelho que encosta na barra parece dobra, não mancha
        s.pe = [Membro(nome + "_per" + l, .056 if longo else .068, .050 if longo else .058, .2, .2, Pn, Pn, s.raiz) for l in "ed"]
        pu = ca.get("punho", "grosso"); lv = ca.get("luva") if host else None; Mo = mat(lv, .6, tex="vinil", verniz=.2) if lv else P
        for m in s.br if not f.get("estampa") else ():
            if pu == "grosso": tubo(nome + "_punho", anel(.041, .185, 10), .014, Tr, m.b, True, lados=12)
            elif pu == "camisa" and host: cil(nome + "_punho", .047, .034, (0, 0, .178), mat("#f4efe2", .85, tex="pano"), pai=m.b, seg=20); esfera(nome + "_abot", .007, (0, -.047, .178), mat("#d8a93a", .3, 1), pai=m.b, seg=8)
            elif pu == "luva" and lv: torno(nome + "_punho", [(.040, .150), (.058, .150), (.054, .178), (.044, .192)], Mo, pai=m.b, seg=20)
            else: tubo(nome + "_punho", anel(.043, .185, 10), .006, Tr, m.b, True, lados=8)
        for m in s.pe: tubo(nome + "_bainha", anel(.056, .165, 10), .012, Pn, m.b, True, lados=10)
        s.mao, s.sap, s.dedos = [], [], []
        for k in (-1, 1):
            m = vazio(nome + "_mao", pai=s.raiz); m.rotation_mode = "QUATERNION"
            esfera(nome + "_palma", .046, (0, 0, .03), Mo, (1, .74, 1.05), m, 24)
            ds = []
            for i, x in enumerate((-.027, 0, .027)): j = vazio(nome + "_junta", (x, -.006, .052), m); esfera(nome + "_dedo", .0185, (0, 0, .024 + (.006 if i == 1 else 0)), Mo, (.95, .95, 1.75), j, 16); ds.append(j)
            j = vazio(nome + "_junta", (-k * .034, -.012, .026), m); b = esfera(nome + "_polegar", .019, (-k * .012, 0, .016), Mo, (1, 1, 1.6), j, 16); b.rotation_euler = (0, -k * .55, 0); ds.append(j); s.dedos.append(ds); s.mao.append(m)
            q = vazio(nome + "_pe", pai=s.raiz); q.rotation_mode = "XYZ"; esfera(nome + "_sapato", .075, (0, -.045, .05), Sp, (.82, 1.42, .74), q, 32); esfera(nome + "_sola", .076, (0, -.045, .016), mat("#ffffff", .6), (.9, 1.47, .24), q, 28)
            for z, y in ((.094, -.075), (.083, -.105)): tubo(nome + "_cadarco", [(-.026, y, z - .006), (0, y - .004, z + .006), (.026, y, z - .006)], .005, mat("#ffffff", .7), q, lados=8, passos=3)
            s.sap.append(q)
        s.camisa, s.mangas = MT.camiseta(nome, fino, raio_em, t, s.br) if f.get("estampa") else (None, [])
        s.topo_l = .415 if f["cabelo"] == "coque" else .362; s.lamp, s.nivel, s.halo = MT.lampada(nome, h, s.topo_l) if f.get("estampa") else (None, [], None)
        s.suor = vazio(nome + "_suor", (0, 0, 0), h) if f.get("roupa") == "tunica" else None  # gotas na testa e no rosto: só quando ela se abana
        if s.suor: [esfera(nome + "_gota", q, p_, mat("#bfeaff", .08, verniz=1, emite=.15), (.8, .6, 1.5), s.suor, 14) for q, p_ in ((.017, (-.150, -.150, .165)), (.015, (.158, -.140, .100)), (.013, (-.100, -.185, .035)), (.014, (.105, -.165, .205)))]
        s.sob_z = .198 + ca.get("sobe_sobrancelha", 0)
        s.chapeu0 = V(s.chapeu.location); s.chapeu_r0 = tuple(s.chapeu.rotation_euler)
        s.moveis = [s.raiz, s.quad, s.cab, s.chapeu, s.dentes, s.boca, s.oh, *s.olho, *s.palp, *s.cilio, *s.globo, *(p.parent for p in s.palp if s.cilio), *s.sob, *s.mao, *s.sap, *(j for l in s.dedos for j in l)] + [o for m in s.br + s.pe for o in (m.a, m.b)] + ([s.suor] if s.suor else []) + ([s.camisa, *s.mangas, s.lamp, *s.nivel, s.halo] if s.camisa else [])

    def fecha_mao(s, i, fecho, indice=0):
        """fecho 0 = mão aberta, 1 = punho; indice 1 = só o indicador esticado (apontar)"""
        for k, j in enumerate(s.dedos[i][:3]): f = fecho * (1 - indice * (k == (0 if i else 2))); j.rotation_euler = (math.radians(100 * f), 0, 0); j.scale = (1 - .0 * f, 1, 1 - .12 * f)
        x = -1 if i == 0 else 1; s.dedos[i][3].rotation_euler = (math.radians(35 * fecho), 0, math.radians(x * 50 * fecho))

    def veste(s, k, brilho, nasce=1):
        """k: 0 = a camiseta ainda está no alto, 1 = vestida; brilho: None = sem lâmpada na cabeça, 0 a 1 = apagada a acesa"""
        if not s.camisa: return
        s.camisa.scale = (1, 1, 1) if k > 0 else (0, 0, 0); s.camisa.location = (0, 0, .62 * (1 - k) ** 1.0)
        for q in s.mangas: q.scale = (1, 1, 1) if k > .97 else (0, 0, 0)
        n_ = max(0, min(1, nasce)); a_ = math.radians(90 * (1 - n_)); alto = s.topo_l + .075 - .13; r_ = .22 + (alto - .22) * n_  # nasce < 1: brota da tomada da nuca e sobe por trás até o alto da cabeça
        s.lamp.location = (0, r_ * math.sin(a_), .13 + r_ * math.cos(a_)); s.lamp.rotation_euler = (-a_, 0, 0)
        s.brilho = brilho; s.lamp.scale = (1.12 * min(1, .25 + n_),) * 3 if brilho is not None and n_ > .01 else (0, 0, 0); n = 0 if brilho is None else round(brilho * (len(s.nivel) - 1))
        for i, q in enumerate(s.nivel): q.scale = (1, 1, 1) if i == n else (0, 0, 0)
        s.halo.scale = ((.25 + .6 * brilho),) * 3 if brilho and brilho > .5 else (0, 0, 0)

    def esconde(s): s.raiz.scale = (0, 0, 0)

    def poe(s, n, ar, pos, rumo, tam, ab, t, caido=0, sem_chapeu=False, toca=None, acoes=(), chapeu=None, garra=None, cabeca=0):
        """n = parâmetros 2D de `atua`. pos no mundo (pé no chão), rumo em graus (0 = de frente para a câmera)."""
        e = s.E * tam
        s.raiz.location = (pos[0], pos[1], pos[2] + (-n["y"]) * K * e); s.raiz.scale = (e, e, e)
        s.raiz.rotation_euler = (0, math.radians(84 * caido), math.radians(rumo))
        s.chapeu.scale = (0, 0, 0) if sem_chapeu else (1, 1, 1)
        ag = min(.3, max(0, n["ag"]) * K * .9); R0 = Matrix.Rotation(-math.radians(rumo), 4, "Z").to_3x3()
        # os pontos das mãos chegam no mundo: passam para o espaço do corpo, que já está virado por 'rumo' (sem isto as mãos iam para o lado errado e os dois braços saíam do meio do peito)
        alvo = [R0 @ (V([(q[k] - s.raiz.location[k]) / e for k in range(3)])) if q is not None else None for q in toca[:2]] if toca else [None, None]
        vira_, deita_ = vira_tronco(alvo, n["v"] * 24 + n.get("torce", 0), .46 - ag) if toca and len(toca) == 3 and not acoes and not n.get("corrida") else (0, 0)
        to = n.get("torce", 0) + vira_; gira = math.radians(n["v"] * 24 + to)  # torce: o tronco vira para o objeto que as duas mãos seguram; o rosto fica na câmera
        inc_f = abs(n["inc"]) * .3 + n.get("inc_frente", 0) + deita_; Gv = Matrix.Rotation(math.radians(vira_), 4, "Z").to_3x3(); Gi = Matrix.Rotation(-math.radians(vira_), 4, "Z").to_3x3()
        s.quad.location = (0, 0, .46 - ag); s.quad.rotation_euler = (math.radians(inc_f), math.radians(n["inc"] * .6), gira); s.quad.scale = (n["ex"], n["ex"], n["ey"])
        if s.fig.get("chupeta"): s.cab.scale = (1.32, 1.32, 1.32)
        s.cab.rotation_euler = (math.radians(n["my"] * 7), math.radians(n["cab"]), math.radians(n["v"] * 30 - to * .8 + cabeca))
        for g in s.olho: g.rotation_euler = (math.radians(n["my"] * 18), 0, math.radians(n["mx"] * 22))
        for i, (p, pal) in enumerate(zip(s.palp, (n["pal"], n["pal2"]))):
            fe = max(0, min(1, (pal - .6) / .3)) if s.cilio else 0; p.rotation_euler = (math.radians(-62 + 110 * (.02 + pal * .88) + 6 * fe), 0, 0)
            if s.cilio: p.parent.scale = (1 - .04 * fe, .82 - .42 * fe, 1.12 - .26 * fe); s.globo[i].scale = (0, 0, 0) if fe > .85 else (1, 1, 1); s.cilio[i].scale = (1, 1, 1) if fe > .3 else (0, 0, 0); s.olho[i].scale = (0, 0, 0) if fe > .85 else (1, 1, 1)  # fechada: rente ao olho, fina, com a linha dos cílios
        for x, b in zip((-1, 1) if len(s.sob) > 1 else (0,), s.sob): b.location.z = s.sob_z + n["sob"] / 9 * .008; b.rotation_euler = (0, math.radians(-x * n["raiva"] * 28), 0)
        boca, oh = BOCAS.get(n["boca"], BOCAS["seria"])
        larg_oh = 1.0
        if oh is None: oh = ab ** .8 * 1.05 if ab > .06 else 0; larg_oh = 1.25 - .45 * ab  # fala: abre de cima para baixo, nunca vira um fio
        if n["boca"] == "tremida": boca += .25 * S(t * 40)
        boca = (boca - .6 * S(TOMBA)) / math.cos(TOMBA)
        s.boca.scale = (1, 1, boca if abs(boca) > .05 else .05) if oh < .1 else (0, 0, 0); s.boca.scale = (0, 0, 0) if s.fig.get("chupeta") else s.boca.scale; s.oh.scale = (0, 0, 0) if s.fig.get("chupeta") else (((.55 + .45 * oh) * larg_oh if oh >= .1 else 0), .4 if oh >= .1 else 0, (oh * 1.25 if oh >= .1 else 0))
        cerra = n["boca"] == "dentes"; s.dentes.scale = (1, 1, 1) if cerra else (0, 0, 0)
        if cerra: s.boca.scale = s.oh.scale = (0, 0, 0)
        Z = Matrix.Rotation(gira, 4, "Z")
        Qn = Matrix.Translation(s.quad.location) @ Euler((math.radians(inc_f), math.radians(n["inc"] * .6), 0)).to_matrix().to_4x4() @ Matrix.Diagonal((n["ex"], n["ex"], n["ey"], 1))
        # pose desenhada: quadril, giros, mãos e pés; os movimentos capturados entram por cima, cada um com o seu peso
        qq, qc = Euler(s.quad.rotation_euler).to_quaternion(), Euler(s.cab.rotation_euler).to_quaternion(); ql, L = s.quad.location, []
        for i, x in enumerate((-1, 1)):
            om = Qn @ V((x * .15, 0, .31)); ex, ey = n[f"ex{i + 1}"], n[f"ey{i + 1}"]
            if n.get("balanco") and ey > 40: ey_f = n["balanco"] * (1 if i == 0 else -1) * K
            else: ey_f = 0
            a = om + V((ex * K, 0, -ey * K)); frente = max(0, min(1, (.21 - abs(a.x)) / .09)) if .3 < a.z < 1.32 else 0
            a.y = -(.05 + .2 * frente) - ey_f
            dob = V((x * .8, .3, -.5)) if a.z > om.z else V((x * .6, .5, -1))
            if a.x * x < -.02: dob = V((x * .25, -1, -.45))  # braço que cruza o corpo: cotovelo para a frente, não por dentro do tronco
            om, a = Z @ om, Z @ a
            if n.get("passo"): (av, alto), v = n["passo"][0][i], n["passo"][1]; pe = V((x * .087, -av * K * v, alto * K * v))
            else: pe = V((n[f"p{i + 1}x"] * K, 0, -n[f"p{i + 1}y"] * K))
            pe.z = max(0, pe.z)
            L.append([om, a, Z.to_3x3() @ dob, Z @ Qn @ V((x * .085, 0, -.02)), pe, V((x * .2, -1, 0)), Euler((0, 0, math.radians(x * 12))).to_quaternion()])
        ergue = 0
        if n.get("corrida"):  # de lado, inclinado, joelho alto, os dois pés no ar
            R = n["corrida"]; li = math.radians(R["inc"]); s.quad.location = ql = V((0, 0, R["h"] + .02)); s.quad.rotation_euler = (li, 0, math.radians(R["torce"])); s.cab.rotation_euler = (-.75 * li + math.radians(n["my"] * 7), math.radians(n["cab"] * .5), math.radians(cabeca)); M2 = Matrix.Translation(ql) @ Euler(s.quad.rotation_euler).to_matrix().to_4x4(); L = []
            for i, x in enumerate((-1, 1)):
                c, j, r = (math.radians(v) for v in R["pernas"][i]); hj = M2 @ V((x * .085, 0, -.02)); d1, d2 = V((0, -S(c), -math.cos(c))) * .2, V((0, -S(c - j), -math.cos(c - j))) * .2; qp = Euler((r, 0, math.radians(x * 5))).to_quaternion()
                b1 = math.radians(R["bracos"][i]); b2 = b1 + math.radians(R["cotovelo"]); om = M2 @ V((x * .15, 0, .31)); u1, u2 = V((x * .07, -S(b1) * .175, -math.cos(b1) * .175)), V((-x * .05, -S(b2) * .18, -math.cos(b2) * .18)); a = om + u1 + u2; dob = u1 - (u1 + u2) * .5
                if R["alvo"] and i == R["alvo"][0]: a = a + (R["alvo"][1] - a) * R["alvo"][2]; dob = dob + (V((x * .4, .5, .4)) - dob) * R["alvo"][2]
                L.append([om, a, dob, hj, hj + d1 + d2 - qp.to_matrix() @ V((0, 0, .09)), d1 - (d1 + d2) * .5 + V((0, -.02, 0)), qp])
        for nome, tm, w, queixo in acoes:
            f = movimento(nome, tm); q2, h2 = _q(f[3:7]), V((f[0] * .46, f[1] * .46, f[2] * .46)); M2 = Matrix.Translation(h2) @ q2.to_matrix(); N2 = []
            for i, x in enumerate((-1, 1)):
                g = f[11 + 16 * i:27 + 16 * i]; om, hj = M2 @ V((x * .15, 0, .31)), M2 @ V((x * .085, 0, -.02)); qp = _q(g[12:16]); a = om + V(g[0:3]) * .38 + V((x * .035, 0, 0))
                pe = hj + V(g[6:9]) * .4 - qp.to_matrix() @ V((0, 0, .09)); pe.x += x * .012; N2.append([om, a, V(g[3:6]) - V(g[0:3]) * .5, hj, pe, V(g[9:12]) - V(g[6:9]) * .5, qp])
            # nada entra no chão: cabeça, tronco e pés empurram o corpo para cima
            cb = M2 @ V((0, 0, .5)); topo = cb + _q(f[7:11]).to_matrix() @ V((0, .02, .15)); chao = max(.225 - topo.z, *(r - (M2 @ V((0, 0, z))).z for z, r in ((0, .15), (.2, .17), (.36, .13))), *(.012 - c[4].z for c in N2), 0)
            if nome in ("empurra_forte", "agachado", "agachado_anda", "ajoelha", "debate") and chao < .001: chao = .012 - min(c[4].z for c in N2)  # pé plantado: o corpo desce até a sola encostar
            h2.z += chao
            for c in N2:
                for k in (0, 1, 3, 4): c[k].z += chao
                c[1].z = max(c[1].z, .05)
            mix = lambda a, b: a + (b - a) * w
            ql = mix(ql, h2); qq = _meio(qq, q2, w); qc = _meio(qc, Quaternion((q2.w, -q2.x, -q2.y, -q2.z)) @ _q(f[7:11]) @ Euler((math.radians(n["my"] * 5 - queixo), 0, math.radians(n["v"] * 14))).to_quaternion(), w)
            L = [[*(mix(V(p), V(q)) for p, q in zip(a[:6], b[:6])), _meio(a[6], b[6], w)] for a, b in zip(L, N2)]
        if acoes:
            s.quad.rotation_mode = s.cab.rotation_mode = "QUATERNION"; s.quad.location = ql; s.quad.rotation_quaternion = qq; s.cab.rotation_quaternion = qc
        else: s.quad.rotation_mode = s.cab.rotation_mode = "XYZ"
        s.chapeu.location = s.chapeu0
        if chapeu:  # o chapéu voou: lugar e giro dados no mundo, convertidos para o espaço da cabeça
            p, r = chapeu; C = s.raiz.matrix_basis @ s.quad.matrix_basis @ s.cab.matrix_basis; A = np.array([l[:3] for l in C.l[:3]]); I = np.linalg.inv(A); v = I @ (np.array(tuple(p)) - np.array([l[3] for l in C.l[:3]])); s.chapeu.location = V(v.tolist())
            R = I * e @ np.array([l[:3] for l in Euler(r).to_matrix().l[:3]]); s.chapeu.rotation_mode = "QUATERNION"; tr = R[0, 0] + R[1, 1] + R[2, 2]
            w4 = math.sqrt(max(0, 1 + tr)) / 2; q4 = [w4] + [math.copysign(math.sqrt(max(0, 1 + 2 * R[i, i] - tr)) / 2, R[(i + 2) % 3, (i + 1) % 3] - R[(i + 1) % 3, (i + 2) % 3]) for i in range(3)]; m = math.sqrt(sum(x * x for x in q4)) or 1; s.chapeu.rotation_quaternion = Quaternion([x / m for x in q4])
        else: s.chapeu.rotation_mode = "XYZ"
        gc_ = getattr(s, "gira_chapeu", None) or ((-.34, 0, 0) if s.fig.get("cabelo") == "chapeu" else None)  # aba erguida: reta, ela tapava os olhos em todo pulo e em toda câmera alta
        if gc_ and not chapeu: g_ = Euler(gc_); s.chapeu.rotation_euler = g_; p_ = V((0, 0, .29)); s.chapeu.location = V(s.chapeu0) + p_ - g_.to_matrix() @ p_  # a cartola balança em cima da cabeça
        else: s.chapeu.rotation_euler = s.chapeu_r0  # a do capacete é inclinada
        maos = []; pt_ = getattr(s, "na_ponta", 0); longo = s.fig["roupa"] in ("manto", "vestido", "tunica", "quimono")
        if pt_: s.raiz.location.z += .15 * S(pt_) * e  # na ponta dos pés: o corpo sobe e só o bico do sapato fica no chão
        for i, x in enumerate((-1, 1)):
            om, a, dob, hj, pe, joe, qp = L[i]
            if pt_: qp = qp @ Euler((pt_, 0, 0)).to_quaternion()
            if longo and not n.get("passo") and not acoes and not n.get("corrida"): joe = V((x * .22, -1, 0))  # roupa comprida: o joelho dobra para a frente, dentro da barra (dobrar por dentro cruzava as pernas em X)
            q = alvo[i]
            if q and len(toca) > 3: a = q; dob = V((x * .8, -.1, -.9)); q = None  # vara nas duas mãos: junto da barriga
            if q and (q.x * -x < .13 or len(toca) > 2): q = Gi @ q; a = V((q.x, min(q.y, -.13) if len(toca) < 3 else min(q.y, -.27) if q.x * x < .1 and not vira_ else q.y, q.z)); dob = V((x * .35, -.75, -.6)) if len(toca) < 3 else V((x * .3, -1, -.2)) + (V((x * .55, -.2, -1)) - V((x * .3, -1, -.2))) * min(1, abs(vira_) / 30 + (abs(to) > 70)); a, dob = Gv @ a, (Matrix.Rotation(math.radians(to), 4, "Z").to_3x3() if abs(to) > 70 else Gv) @ dob  # a mão encosta no objeto; com o tronco virado para ele, cotovelo para baixo e para fora
            fim = s.br[i].poe(om, a, dob)
            d = fim - s.br[i].b.location; s.mao[i].location = fim; s.mao[i].rotation_quaternion = d.to_track_quat("Z", "Y") if d.length > 1e-4 else Quaternion()
            if garra: s.fecha_mao(i, *garra[i])
            s.sap[i].rotation_mode = "QUATERNION"; s.sap[i].location = pe; s.sap[i].rotation_quaternion = qp
            s.pe[i].poe(hj, pe + qp.to_matrix() @ V((0, 0, .09)), joe)
            maos.append(s.raiz.matrix_basis @ fim)
        return maos

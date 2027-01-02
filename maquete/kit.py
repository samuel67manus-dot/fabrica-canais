"""Kit da maquete, em Python puro (numpy + fonttools): formas, materiais, membros de 2 ossos e o arquivo GLB.
Não usa o Blender. Refeito na nuvem em 29/12/2026 pelo relatório da sessão do PC (o commit original c9c8574 não subiu).
Convenção de sempre: Z para cima, a frente é -Y; o GLB sai com Y para cima."""
import json, math, pathlib, struct
import numpy as np
import texturas as TX

FONTE = str(pathlib.Path(__file__).parent / "fontes" / "Poppins-Black.ttf")
BRILHO, ASPERO = 1, 1  # acabamento da cara do canal (cara.py): quanto de verniz e de aspereza; 1 = o de sempre


# ------------------------------------------------------------ matemática (o pouco que as cenas usam)
class V:
    __slots__ = ("x", "y", "z")
    def __init__(s, t=(0, 0, 0)): s.x, s.y, s.z = t
    def __iter__(s): yield s.x; yield s.y; yield s.z
    def __getitem__(s, i): return (s.x, s.y, s.z)[i]
    def __len__(s): return 3
    def __add__(a, b): x, y, z = b; return V((a.x + x, a.y + y, a.z + z))
    def __sub__(a, b): x, y, z = b; return V((a.x - x, a.y - y, a.z - z))
    def __mul__(a, k): return V((a.x * k, a.y * k, a.z * k))
    __rmul__ = __mul__
    def __neg__(a): return V((-a.x, -a.y, -a.z))
    def __repr__(s): return f"V({s.x:.4f}, {s.y:.4f}, {s.z:.4f})"
    def dot(a, b): return a.x * b.x + a.y * b.y + a.z * b.z
    def cross(a, b): return V((a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x))
    @property
    def length(s): return math.sqrt(s.x * s.x + s.y * s.y + s.z * s.z)
    def normalized(s): l = s.length; return V((s.x / l, s.y / l, s.z / l)) if l > 1e-12 else V()
    def to_track_quat(s, eixo="Z", cima="Y"):
        """gira o eixo Z até o vetor, com Y para o lado de cima do mundo (só o par usado pelos membros)"""
        assert (eixo, cima) == ("Z", "Y")
        t = s.normalized(); x, y, z = t
        # como o Blender: leva Z até o vetor pelo caminho curto e depois acerta o giro em torno dele
        if abs(x) + abs(y) < 1e-4: n = V((1, 0, 0)); co = z
        else: n = V((-y, x, 0)); co = z
        n = n.normalized(); a = .5 * math.acos(max(-1, min(1, co))); q = Quaternion((math.cos(a), n.x * math.sin(a), n.y * math.sin(a), 0))
        m = q.to_matrix(); fp = m.l[2][1]  # coluna Y, componente z
        ang = -.5 * math.atan2(m.l[2][0], fp)
        return Quaternion((math.cos(ang), t.x * math.sin(ang), t.y * math.sin(ang), t.z * math.sin(ang))) @ q


class Quaternion:
    __slots__ = ("w", "x", "y", "z")
    def __init__(s, t=(1, 0, 0, 0)): s.w, s.x, s.y, s.z = t
    def __iter__(s): yield s.w; yield s.x; yield s.y; yield s.z
    def __matmul__(a, b):
        return Quaternion((a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z, a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y,
                           a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w))
    def to_matrix(s):
        w, x, y, z = s
        return Matrix(((1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 0), (2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), 0),
                       (2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y), 0), (0, 0, 0, 1)))


class Euler(V):
    """rotação XYZ em radianos"""
    __slots__ = ()
    def to_quaternion(s):
        (cx, sx), (cy, sy), (cz, sz) = ((math.cos(a / 2), math.sin(a / 2)) for a in s)
        return Quaternion((cx * cy * cz + sx * sy * sz, sx * cy * cz - cx * sy * sz, cx * sy * cz + sx * cy * sz, cx * cy * sz - sx * sy * cz))
    def to_matrix(s): return s.to_quaternion().to_matrix()


class Matrix:
    __slots__ = ("l",)
    def __init__(s, l): s.l = l
    def __matmul__(a, b):
        A = a.l
        if isinstance(b, V):
            x, y, z = b; return V((A[0][0] * x + A[0][1] * y + A[0][2] * z + A[0][3], A[1][0] * x + A[1][1] * y + A[1][2] * z + A[1][3], A[2][0] * x + A[2][1] * y + A[2][2] * z + A[2][3]))
        B = b.l; return Matrix(tuple(tuple(sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)) for i in range(4)))
    def to_4x4(s): return s
    def to_3x3(s): l = s.l; return Matrix(((*l[0][:3], 0), (*l[1][:3], 0), (*l[2][:3], 0), (0, 0, 0, 1)))
    @staticmethod
    def Translation(v): x, y, z = v; return Matrix(((1, 0, 0, x), (0, 1, 0, y), (0, 0, 1, z), (0, 0, 0, 1)))
    @staticmethod
    def Diagonal(v): return Matrix(tuple(tuple(v[i] if i == j else 0 for j in range(4)) for i in range(4)))
    @staticmethod
    def Rotation(a, n, eixo):
        q = Euler(tuple(a if e == eixo else 0 for e in "XYZ")); return q.to_matrix()


# ------------------------------------------------------------ objetos
_nomes, _objetos, _mats = {}, [], {}


def _unico(nome):
    """nome repetido ganha .001, .002, como no Blender: o renderizador acha o nó pelo nome"""
    k = _nomes.get(nome, -1) + 1; _nomes[nome] = k; return nome if not k else f"{nome}.{k:03d}"


class Obj:
    __slots__ = ("name", "parent", "rotation_mode", "_l", "_r", "_q", "_s", "malha", "mats", "dimensions", "folha", "ponteiro", "nome_obj", "mexe", "arcos", "placa", "area", "vida", "risco", "presas", "conta", "pecas", "sinal", "tapa", "nomes", "olhos", "trava", "cadeado", "chave", "eixo_c", "medalhao", "facho", "lm", "mexe2", "tex0", "neve_v", "sombras", "linhas", "altos", "agasalho", "sobra", "numero", "amassos", "cai", "mente", "trocas", "cacos", "moldes", "nums", "livre", "pulo", "partes", "vapor", "solta", "dobra", "av", "x2")
    def __init__(s, nome, malha=None, mats=(), pai=None, pos=(0, 0, 0), rot=(0, 0, 0)):
        s.name, s.malha, s.mats, s.parent = _unico(nome), malha, list(mats), pai; s.rotation_mode = "XYZ"
        s._l, s._r, s._q, s._s = V(pos), Euler(rot), Quaternion(), V((1, 1, 1))
        if malha:
            P = np.concatenate([g[0].reshape(-1, 3) for g in malha]); s.dimensions = V((P.max(0) - P.min(0)).tolist())
        _objetos.append(s)
    location = property(lambda s: s._l, lambda s, v: setattr(s, "_l", V(v)))
    rotation_euler = property(lambda s: s._r, lambda s, v: setattr(s, "_r", Euler(v)))
    rotation_quaternion = property(lambda s: s._q, lambda s, v: setattr(s, "_q", v))
    scale = property(lambda s: s._s, lambda s, v: setattr(s, "_s", V(v)))
    @property
    def giro(s): return s._q if s.rotation_mode == "QUATERNION" else s._r.to_quaternion()
    @property
    def matrix_basis(s): return Matrix.Translation(s._l) @ s.giro.to_matrix() @ Matrix.Diagonal((*s._s, 1))


def lin(c):
    c = c.lstrip("#"); v = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v)


MADEIRAS = {"#6b4526", "#7a5030", "#8a5a2e", "#8f6238", "#3f2a18", "#5a3a22", "#7a5633", "#5d3f24", "#3b2a1e"}
_ceus = {}


def mat(cor, rug=.6, metal=0, emite=0, alfa=1, tex=None, cor2=None, verniz=None, reflexo=0, ceu=None):
    """material. tex: nome em texturas.py ("liso" = nenhuma; vazio = escolhe pela cor e aspereza). cor2: segunda cor (rejunte, crista do sal).
    verniz: camada brilhante por cima, 0 a 1. reflexo: chão que espelha a cena. ceu: argumentos de texturas.ceu (painel que só emite)"""
    if tex is None:
        tex = "liso" if emite or alfa < 1 else "metal" if metal >= .5 else "madeira" if cor.lower() in MADEIRAS and rug >= .45 else "reboco" if rug >= .85 else "vinil"
    if verniz is None: verniz = .55 if tex == "vinil" and rug <= .62 else 0
    if BRILHO != 1: verniz *= BRILHO
    if ASPERO != 1 and not emite and not metal: rug = min(1, rug * ASPERO)
    return _mats.setdefault((cor.lower(), rug, metal, emite, alfa, tex, cor2, verniz, reflexo, str(ceu)), dict(cor=cor, rug=rug, metal=metal, emite=emite, alfa=alfa, tex=tex, cor2=cor2, verniz=verniz, reflexo=reflexo, ceu=ceu))


def _m(m): return mat(m) if isinstance(m, str) else m


# ------------------------------------------------------------ malhas: lista de grupos (cantos [faces, lados, 3], normais, material)
def _faces(vs, fs, liso, qual=0, uv=None):
    """faces com o mesmo número de lados. liso: normal do vértice = média das faces lisas, pesada pelo ângulo"""
    fs = np.asarray(fs, int); C = np.asarray(vs, float)[fs]; k = C.shape[1]
    N = np.cross(C, np.roll(C, -1, 1)).sum(1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    NN = np.repeat(N[:, None], k, 1)
    if liso:
        a, b = np.roll(C, 1, 1) - C, np.roll(C, -1, 1) - C; la, lb = np.linalg.norm(a, axis=2), np.linalg.norm(b, axis=2)
        w = np.where((la > 1e-9) & (lb > 1e-9), np.arccos(np.clip((a * b).sum(2) / np.maximum(la * lb, 1e-12), -1, 1)), 0)
        S = np.zeros((len(vs), 3)); np.add.at(S, fs, NN * w[..., None]); l = np.linalg.norm(S, axis=1, keepdims=True)
        NN = np.where(l[fs] > 1e-9, S[fs] / np.maximum(l[fs], 1e-12), NN)
    return C, NN, qual, uv


def _uv_volta(raios, comp, nc, inverte=False):
    """uv em metros para anéis: u em volta (pelo maior raio), v ao longo; um valor por canto, na ordem de _grade"""
    nl = len(comp); R = max(raios) * 2 * math.pi; j, k = np.meshgrid(np.arange(nl - 1), np.arange(nc), indexing="ij"); j, k = j.ravel(), k.ravel(); L = np.asarray(comp, float); u = lambda q: q / nc * R
    r = np.stack([np.stack([u(k), L[j]], 1), np.stack([u(k + 1), L[j]], 1), np.stack([u(k + 1), L[j + 1]], 1), np.stack([u(k), L[j + 1]], 1)], 1); return r[:, ::-1] if inverte else r


def _uv_caixa(C, fio=False):
    """uv em metros pela face que cada polígono olha; v para baixo. fio: o veio segue o lado mais comprido da peça"""
    e = np.abs(np.cross(C[:, 1] - C[:, 0], C[:, 2] - C[:, 0])); e = e.argmax(1); P = C.reshape(-1, 3); T = P.max(0) - P.min(0); uv = np.empty(C.shape[:2] + (2,))
    for k in range(3):
        a, b = [(1, 2), (0, 2), (0, 1)][k]
        if fio and T[a] > T[b]: a, b = b, a
        q = e == k; uv[q, :, 0] = C[q][..., a]; uv[q, :, 1] = -C[q][..., b]
    return uv


def _grade(nl, nc, volta=True):
    """quadrados entre nl anéis de nc pontos"""
    j, k = np.meshgrid(np.arange(nl - 1), np.arange(nc if volta else nc - 1), indexing="ij"); j, k = j.ravel(), k.ravel(); q = (k + 1) % nc
    return np.stack([j * nc + k, j * nc + q, (j + 1) * nc + q, (j + 1) * nc + k], 1)


def malha(nome, vs, fs, mats, pai=None, liso=False, qual=None):
    """malha solta: fs com o mesmo número de lados; qual = índice do material de cada face"""
    fs = np.asarray(fs); q = np.asarray(qual if qual is not None else [0] * len(fs))
    return Obj(nome, [_faces(vs, fs[q == i], liso, i) for i in range(len(mats)) if (q == i).any()], [_m(m) for m in mats], pai)


def caixa(nome, dim, pos=(0, 0, 0), m=None, bev=.015, pai=None, rot=(0, 0, 0)):
    h = np.array(dim, float) / 2; b = min(bev, min(dim) * .45) if bev else 0; g = []
    if not b:
        q = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]])
        for e in range(3):
            for s in (-1, 1):
                c = np.empty((4, 3)); c[:, e] = s * h[e]; c[:, (e + 1) % 3] = q[:, 0] * h[(e + 1) % 3]; c[:, (e + 2) % 3] = q[:, 1] * h[(e + 2) % 3]; g.append(c if s > 0 else c[::-1])
        return Obj(nome, [_faces(np.concatenate(g), np.arange(24).reshape(6, 4), False)], [_m(m)] if m is not None else [], pai, pos, rot)
    # quina arredondada em 2 passos: cada canto é um pedaço de esfera de 3 x 3 pontos por eixo
    i, r2, r3 = h - b, math.sqrt(.5), math.sqrt(1 / 3); F = []
    def pt(s, n): return s * i + np.array(n, float) * s * b
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                s = np.array([sx, sy, sz]); P = {k: pt(s, k) for k in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (r2, r2, 0), (0, r2, r2), (r2, 0, r2), (r3, r3, r3))}; c = P[(r3, r3, r3)]
                x, y, z, xy, yz, xz = P[(1, 0, 0)], P[(0, 1, 0)], P[(0, 0, 1)], P[(r2, r2, 0)], P[(0, r2, r2)], P[(r2, 0, r2)]
                for f in ((x, xy, c, xz), (xy, y, yz, c), (c, yz, z, xz)): F.append(f if sx * sy * sz > 0 else f[::-1])
    for e in range(3):
        u, v = (e + 1) % 3, (e + 2) % 3
        for su in (-1, 1):
            for sv in (-1, 1):  # aresta ao longo do eixo e
                L = []
                for a, bb in ((1, 0), (r2, r2), (0, 1)):
                    par = []
                    for se in (-1, 1): p = np.empty(3); p[e] = se * i[e]; p[u] = su * (i[u] + a * b); p[v] = sv * (i[v] + bb * b); par.append(p)
                    L.append(par)
                for p, q in zip(L, L[1:]): f = (p[0], q[0], q[1], p[1]); F.append(f[::-1] if su * sv > 0 else f)
        for s in (-1, 1):
            c = np.empty((4, 3)); q = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]); c[:, e] = s * h[e]; c[:, u] = q[:, 0] * i[u]; c[:, v] = q[:, 1] * i[v]; F.append(tuple(c if s > 0 else c[::-1]))
    F = np.array(F); return Obj(nome, [_faces(F.reshape(-1, 3), np.arange(len(F) * 4).reshape(-1, 4), False)], [_m(m)] if m is not None else [], pai, pos, rot)


def _lados(seg, r):
    """peça pequena com poucos lados fica facetada de perto: o raio manda no mínimo (montanha e coisa enorme ficam como pedidas)"""
    return max(seg, 40 if r > .16 else 28 if r > .07 else 18 if r > .03 else 12) if r <= 1.2 else seg


def esfera(nome, r, pos=(0, 0, 0), m=None, esc=(1, 1, 1), pai=None, seg=24):
    seg = _lados(seg, r * .8); na = seg // 2; vs = [(0, 0, r)]
    for j in range(1, na): z, q = r * math.cos(math.pi * j / na), r * math.sin(math.pi * j / na); vs += [(q * math.sin(2 * math.pi * k / seg), -q * math.cos(2 * math.pi * k / seg), z) for k in range(seg)]
    vs.append((0, 0, -r)); n = len(vs) - 1; vs = np.array(vs); k = np.arange(seg); p = (k + 1) % seg
    tri = np.concatenate([np.stack([np.zeros(seg, int), 1 + k, 1 + p], 1), np.stack([np.full(seg, n), n - seg + p, n - seg + k], 1)])
    quad = _grade(na - 1, seg)[:, ::-1] + 1
    # normal da esfera é o próprio raio (média das faces dá o mesmo)
    R = 2 * math.pi * r; lat = np.arange(1, na) * math.pi * r / na; uq = _uv_volta([r], lat, seg, True) if na > 2 else None; m1 = math.pi * r / na
    ut = np.concatenate([np.stack([np.stack([(k + .5) / seg * R, k * 0.], 1), np.stack([k / seg * R, k * 0. + m1], 1), np.stack([(k + 1) / seg * R, k * 0. + m1], 1)], 1), np.stack([np.stack([(k + .5) / seg * R, k * 0. + na * m1], 1), np.stack([(k + 1) / seg * R, k * 0. + (na - 1) * m1], 1), np.stack([k / seg * R, k * 0. + (na - 1) * m1], 1)], 1)])
    g = [(vs[f], vs[f] / r, 0, u) for f, u in ((tri, ut), (quad, uq)) if len(f)]
    o = Obj(nome, g, [_m(m)] if m is not None else [], pai, pos); o.scale = esc; return o


def cil(nome, r, h, pos=(0, 0, 0), m=None, rot=(0, 0, 0), pai=None, seg=28, r2=None):
    r2 = r if r2 is None else r2; seg = _lados(seg, max(r, r2)); a = 2 * np.pi * np.arange(seg) / seg; an = lambda q, z: np.stack([q * np.sin(a), q * np.cos(a), np.full(seg, z)], 1); g = []
    b, t = an(r, -h / 2), an(r2, h / 2); vs = np.concatenate([b, t])
    if r and r2: g.append(_faces(vs, _grade(2, seg)[:, ::-1], True, 0, _uv_volta([r, r2], [h, 0], seg, True)))
    else: k = np.arange(seg); p = (k + 1) % seg; g.append(_faces(np.concatenate([b if r else t, [[0, 0, h / 2 if r else -h / 2]]]), np.stack([p, k, np.full(seg, seg)], 1) if r else np.stack([k, p, np.full(seg, seg)], 1), False))
    for c, sobe in ((b, False), (t, True)):
        if abs(c[:, :2]).max() > 0: g.append(_faces(c, np.arange(seg)[None, ::-1] if sobe else np.arange(seg)[None], False))
    return Obj(nome, g, [_m(m)] if m is not None else [], pai, pos, rot)


def torno(nome, perfil, m, pos=(0, 0, 0), rot=(0, 0, 0), pai=None, seg=28):
    """gira um perfil [(raio, z), ...] em torno de Z"""
    seg = _lados(seg, max(q for q, _ in perfil)); a = 2 * np.pi * np.arange(seg) / seg; vs = np.concatenate([np.stack([r * np.cos(a), r * np.sin(a), np.full(seg, z)], 1) for r, z in perfil])
    c = np.concatenate([[0], np.cumsum([math.dist(p, q) for p, q in zip(perfil, perfil[1:])])]); return Obj(nome, [_faces(vs, _grade(len(perfil), seg), True, 0, _uv_volta([q for q, _ in perfil], -c, seg))], [_m(m)] if m is not None else [], pai, pos, rot)


def tubo(nome, pontos, r, m, pai=None, ciclo=False, lados=10, passos=6, fim=1.0):
    """fim: grossura na ponta em relação à base (presa, chifre)"""
    P = np.array(pontos, float); n = len(P); H = []
    for i in range(n):  # alças automáticas da curva de Bézier
        c = P[i]; a = P[i - 1] if i or ciclo else None; b = P[(i + 1) % n] if i < n - 1 or ciclo else None
        a = 2 * c - b if a is None else a; b = 2 * c - a if b is None else b
        la, lb = np.linalg.norm(c - a) or 1, np.linalg.norm(b - c) or 1; t = (b - c) / lb + (c - a) / la; l = np.linalg.norm(t) * 2.5614
        H.append((c - t * la / l, c + t * lb / l) if l > 1e-9 else (c, c))
    u = np.linspace(0, 1, passos + 1)[:, None]; C = []
    for i in range(n if ciclo else n - 1):
        p0, p1, p2, p3 = P[i], H[i][1], H[(i + 1) % n][0], P[(i + 1) % n]; q = (1 - u) ** 3 * p0 + 3 * u * (1 - u) ** 2 * p1 + 3 * u * u * (1 - u) * p2 + u ** 3 * p3
        C.append(q[:-1])
    C = np.concatenate(C + ([] if ciclo else [P[-1:]])); k = len(C)
    T = (np.roll(C, -1, 0) - np.roll(C, 1, 0)) if ciclo else np.gradient(C, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12)
    x = np.cross([0, 0, 1.], T[0]); x = np.array([1., 0, 0]) if np.linalg.norm(x) < 1e-4 else x / np.linalg.norm(x); X = [x]
    for i in range(1, k): x = X[-1] - T[i] * (X[-1] @ T[i]); X.append(x / max(np.linalg.norm(x), 1e-12))  # giro mínimo
    X = np.array(X)
    if ciclo:  # distribui a torção que sobrou na volta
        x = X[-1] - T[0] * (X[-1] @ T[0]); sobra = math.atan2(np.cross(x, X[0]) @ T[0], x @ X[0]); a = (sobra * np.arange(k) / k)[:, None]; X = X * np.cos(a) + np.cross(T, X) * np.sin(a)
    Y = np.cross(T, X); a = 2 * np.pi * np.arange(lados) / lados; R = r * np.linspace(1, fim, k)[:, None, None]; vs = (C[:, None] + R * (np.cos(a)[None, :, None] * X[:, None] + np.sin(a)[None, :, None] * Y[:, None])).reshape(-1, 3)
    f = _grade(k + 1 if ciclo else k, lados) % len(vs); D = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([C, C[:1]]) if ciclo else C, axis=0), axis=1))]); g = [_faces(vs, f, True, 0, _uv_volta([r], D, lados))]
    if not ciclo: g += [_faces(vs[:lados], np.arange(lados)[None, ::-1], False), _faces(vs[-lados:], np.arange(lados)[None], False)]
    return Obj(nome, g, [_m(m)], pai)


_fonte = None
_letra = None  # letra 3D do canal (cara.py): (glifos, mapa, escala, None); a que faltar nela sai na Poppins


def troca_letra(arquivo):
    """a letra dos objetos e das placas passa a ser a do canal, na mesma altura de maiúscula da Poppins (todas são mais estreitas: nada estoura a placa)"""
    global _letra
    from fontTools.ttLib import TTFont
    f = TTFont(str(pathlib.Path(FONTE).parent / arquivo)); _letra = (f.getGlyphSet(), f.getBestCmap(), .40465 / f["OS/2"].sCapHeight)


def _contornos(ch, passos=3, casa=False):
    """contornos da letra em unidades da fonte, curvas em `passos` pedaços; devolve (lista de contornos, avanço)"""
    global _fonte
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    if _fonte is None: f = TTFont(FONTE); _fonte = (f.getGlyphSet(), f.getBestCmap(), 1 / (f["head"].yMax - f["head"].yMin), {})
    gs, cm, esc, guarda = _fonte
    nossa = bool(_letra and not casa and ord(ch) in _letra[1]); chave = (ch, 1) if nossa else ch
    if chave in guarda: return guarda[chave]
    if nossa: gs, cm, esc = _letra
    g = gs[cm.get(ord(ch), ".notdef")]; pen = DecomposingRecordingPen(gs); g.draw(pen); cs, c = [], []
    for op, a in pen.value:
        if op == "moveTo": c = [a[0]]
        elif op == "lineTo": c.append(a[0])
        elif op == "qCurveTo":
            pts = list(a)
            if pts[-1] is None: pts = pts[:-1]; ini = ((pts[-1][0] + pts[0][0]) / 2, (pts[-1][1] + pts[0][1]) / 2); c = [ini]; pts.append(ini)
            for i, q in enumerate(pts[:-1]):
                fim = pts[-1] if i == len(pts) - 2 else ((q[0] + pts[i + 1][0]) / 2, (q[1] + pts[i + 1][1]) / 2); p = c[-1]
                c += [tuple((1 - u) ** 2 * p[k] + 2 * u * (1 - u) * q[k] + u * u * fim[k] for k in (0, 1)) for u in (j / passos for j in range(1, passos + 1))]
        elif op == "curveTo":
            p = c[-1]; c += [tuple((1 - u) ** 3 * p[k] + 3 * u * (1 - u) ** 2 * a[0][k] + 3 * u * u * (1 - u) * a[1][k] + u ** 3 * a[2][k] for k in (0, 1)) for u in (j / passos for j in range(1, passos + 1))]
        elif op in ("closePath", "endPath"):
            if len(c) > 1 and math.dist(c[0], c[-1]) < 1e-6: c.pop()
            if len(c) > 2: cs.append(np.array(c) * esc)
    if nossa and cs and _area(max(cs, key=lambda c: abs(_area(c)))) < 0: cs = [c[::-1] for c in cs]  # de fora = anti-horário
    guarda[chave] = (cs, g.width * esc); return guarda[chave]


def _furo(cs, i, giro):
    """o contorno i é um furo? Na Poppins vale estar dentro de outro; nas letras dos canais há traços que se cruzam, e aí quem diz é o sentido"""
    return _area(cs[i]) < 0 if giro else sum(_dentro(cs[i][0], o) for j, o in enumerate(cs) if j != i) % 2 == 1


def _area(p): x, y = p[:, 0], p[:, 1]; return .5 * float((x * np.roll(y, -1) - np.roll(x, -1) * y).sum())


def _dentro(p, c):
    d = False
    for (x1, y1), (x2, y2) in zip(c, np.roll(c, -1, 0)):
        if (y1 > p[1]) != (y2 > p[1]) and p[0] < (x2 - x1) * (p[1] - y1) / (y2 - y1) + x1: d = not d
    return d


def _orelhas(p):
    """triângulos de um polígono simples (anti-horário), cortando orelhas"""
    pts = [tuple(q) for q in p]; idx = list(range(len(pts))); out = []; cruz = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    while len(idx) > 3:
        melhor = None
        for i in range(len(idx)):
            a, b, c = (pts[idx[(i + d) % len(idx)]] for d in (-1, 0, 1)); s = cruz(a, b, c)
            if s <= 1e-14: continue
            if any(q not in (a, b, c) and cruz(a, b, q) >= 0 and cruz(b, c, q) >= 0 and cruz(c, a, q) >= 0 for q in (pts[j] for j in idx)): continue
            m = min(cruz(a, b, c) / max(1e-12, math.dist(a, c) ** 2), 1)  # prefere orelha gorda
            if melhor is None or m > melhor[0]: melhor = (m, i)
        i = melhor[1] if melhor else min(range(len(idx)), key=lambda i: abs(cruz(*(pts[idx[(i + d) % len(idx)]] for d in (-1, 0, 1)))))
        if melhor: out.append((idx[i - 1], idx[i], idx[(i + 1) % len(idx)]))
        idx.pop(i)
    if len(idx) == 3: out.append(tuple(idx))
    return out


def _tampa(cs, giro=False):
    """triângulos 2D da letra, com os furos ligados ao contorno de fora"""
    fora = [c if _area(c) > 0 else c[::-1] for i, c in enumerate(cs) if not _furo(cs, i, giro)]
    furos = [c if _area(c) < 0 else c[::-1] for i, c in enumerate(cs) if _furo(cs, i, giro)]; T = []
    for f in fora:
        meus = sorted((h for h in furos if _dentro(h[0], f)), key=lambda h: -h[:, 0].max()); p = f
        for h in meus:
            i = int(h[:, 0].argmax()); hx, hy = h[i]; alvo = None
            segs = lambda q, r: any((lambda d1, d2, d3, d4: d1 * d2 < -1e-18 and d3 * d4 < -1e-18)(*((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) for a, b, c in ((q, r, u), (q, r, v), (u, v, q), (u, v, r)))) for poly in (p, *meus) for u, v in zip(poly, np.roll(poly, -1, 0)))
            for j in sorted(range(len(p)), key=lambda j: (p[j][0] - hx) ** 2 + (p[j][1] - hy) ** 2):
                a_, b_, c_ = p[j - 1] - p[j], p[(j + 1) % len(p)] - p[j], h[i] - p[j]; v_ = lambda u, w: u[0] * w[1] - u[1] * w[0]  # vértice repetido pela ponte do 1º furo: só serve a cópia que olha para este furo (o 8 e o B tinham os furos tapados)
                if not segs(h[i], p[j]) and ((v_(b_, c_) >= 0 and v_(c_, a_) >= 0) if v_(b_, a_) >= 0 else not (v_(a_, c_) > 0 and v_(c_, b_) > 0)): alvo = j; break
            j = alvo or 0; p = np.concatenate([p[:j + 1], np.roll(h, -i, 0), h[i:i + 1], p[j:]])
        T += [p[list(t)] for t in _orelhas(p)]
    return np.array(T)


_tampas = {}


def texto(nome, s, tam, pos, m, rot=(math.pi / 2, 0, 0), prof=.012, pai=None, esp=1.0, casa=False):
    """casa: usa sempre a Poppins, mesmo no canal que tem letra própria (letra posta uma a uma em cima de um objeto)"""
    linhas = s.split("\n"); frente, lados, nl = [], [], []
    base = _contornos("A")[0][0][:, 1]; y0 = -.19864  # linha de base de uma linha só, centrada na altura (medida no Blender)
    for i, l in enumerate(linhas):
        x = -sum(_contornos(c, 3, casa)[1] for c in l) / 2; y = y0 + (len(linhas) - 1) / 2 * esp - i * esp
        for c in l:
            cs, av = _contornos(c, 3, casa); giro = bool(_letra and not casa and ord(c) in _letra[1]); kt = (c, 1) if giro else c
            if cs:
                if kt not in _tampas: _tampas[kt] = _tampa(cs, giro)
                d = np.array([x, y]); frente.append(_tampas[kt] + d)
                for ik, k in enumerate(cs):
                    dentro = _furo(cs, ik, giro); q = (k if (_area(k) > 0) != bool(dentro) else k[::-1]) + d
                    e = np.roll(q, -1, 0) - q; n = np.stack([e[:, 1], -e[:, 0]], 1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); a = np.roll(n, 1, 0)
                    junta = ((a * n).sum(1) > .8)[:, None]; mm = a + n; mm /= np.maximum(np.linalg.norm(mm, axis=1, keepdims=True), 1e-12)
                    ni, nf = np.where(junta, mm, n), np.where(np.roll(junta, -1, 0), np.roll(mm, -1, 0), n)  # quina viva separa a normal; curva suaviza
                    lados.append(np.stack([q, np.roll(q, -1, 0)], 1)); nl.append(np.stack([ni, nf], 1))
            x += av
    if not frente: return vazio(nome, pos, pai)
    F = np.concatenate(frente) * tam; z = lambda A, v: np.concatenate([A, np.full(A.shape[:-1] + (1,), v)], -1); L, N = np.concatenate(lados) * tam, np.concatenate(nl)
    up, n0 = np.array([0, 0, 1.]), z(N, 0)
    g = [(z(F, prof), np.broadcast_to(up, F.shape[:2] + (3,)), 0), (z(F, -prof)[:, ::-1], np.broadcast_to(-up, F.shape[:2] + (3,)), 0),
         (np.stack([z(L[:, 0], -prof), z(L[:, 1], -prof), z(L[:, 1], prof), z(L[:, 0], prof)], 1), np.stack([n0[:, 0], n0[:, 1], n0[:, 1], n0[:, 0]], 1), 0)]
    return Obj(nome, g, [_m(m)], pai, pos, rot)


def vazio(nome, pos=(0, 0, 0), pai=None): return Obj(nome, None, (), pai, pos)


def plano(nome, lx, ly, pos, m, pai=None, rot=(0, 0, 0)):
    uv = np.array([[(0, 1), (1, 1), (1, 0), (0, 0)]], float) if m["ceu"] or m["tex"] == "sombra" else None  # pintura inteira no plano
    return Obj(nome, [_faces(np.array([(-lx, -ly, 0), (lx, -ly, 0), (lx, ly, 0), (-lx, ly, 0)]) / 2, [[0, 1, 2, 3]], False, 0, uv)], [_m(m)], pai, pos, rot)


giros = []


def gira_sempre(o, eixo, veloc):
    """peça que gira sozinha (ponteiro, ventilador): eixo 0, 1 ou 2, em radianos por segundo"""
    giros.append((o, eixo, veloc, tuple(o.rotation_euler))); return o


class Membro:
    """dois segmentos e junta; resolve a dobra por trigonometria"""
    def __init__(s, nome, r1, r2, l1, l2, m1, m2, pai):
        def seg(n, ra, rb, l, m):
            p = [(0, -ra * .9)] + [(ra * math.sin(a), -ra * math.cos(a)) for a in (.5, 1, 1.4)] + [(ra, 0), (rb, l)] + [(rb * math.cos(a), l + rb * math.sin(a)) for a in (.4, .9, 1.3)] + [(0, l + rb)]
            o = torno(n, p, m, seg=28, pai=pai); o.rotation_mode = "QUATERNION"; return o
        s.l1, s.l2 = l1, l2; s.a = seg(nome + "_a", r1, (r1 + r2) / 2, l1, m1); s.b = seg(nome + "_b", (r1 + r2) / 2, r2, l2, m2)

    def poe(s, ini, fim, dobra):
        ini, fim = V(ini), V(fim); d = fim - ini; L = min(max(d.length, .02), s.l1 + s.l2 - .001); u = d.normalized() if d.length > 1e-6 else V((0, 0, -1))
        c = (s.l1 ** 2 + L * L - s.l2 ** 2) / (2 * s.l1 * L); h = s.l1 * math.sqrt(max(0, 1 - c * c))
        n = V(dobra); n = n - u * n.dot(u); n = n.normalized() if n.length > 1e-6 else V((0, 1, 0)); j = ini + u * s.l1 * c + n * h; fim = ini + u * L
        for o, p, q in ((s.a, ini, j), (s.b, j, fim)):
            o.location = p; o.rotation_quaternion = (q - p).to_track_quat("Z", "Y")
        return fim


# ------------------------------------------------------------ GLB
_trs = {}


def trs(o):
    """posição, giro e escala com Y para cima"""
    l, s = o._l, o._s; quat = o.rotation_mode == "QUATERNION"; r = o._q if quat else o._r
    chave = (l.x, l.y, l.z, r.w if quat else None, r.x, r.y, r.z, s.x, s.y, s.z); antes = _trs.get(id(o))
    if antes and antes[0] == chave: return antes[1]  # quase tudo fica parado de um quadro para o outro: não refaz a conta
    q = r if quat else r.to_quaternion()
    v = [round(v, 5) for v in (l.x, l.z, -l.y, q.x, q.z, -q.y, q.w, s.x, s.z, s.y)]
    _trs[id(o)] = (chave, v); return v


def modelo(arq, pai=None, pecas=None, fora=(), pos=(0, 0, 0), cores=None):
    """objeto parado feito fora (maquete/modelos/<arq>.glb, em metros), com os materiais daqui. O nome do material no arquivo diz qual é:
    cor_aspereza_metal_verniz, em centésimos. pecas/fora: só estas, ou todas menos estas; cores: {peça: "#cor"}. Devolve {peça: Obj}"""
    d = (pathlib.Path(__file__).parent / "modelos" / (arq + ".glb")).read_bytes(); n = struct.unpack("<I", d[12:16])[0]; j, b, r = json.loads(d[20:20 + n]), d[28 + n:], {}
    def le(i, tipo, k): a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; return np.frombuffer(b, tipo, a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    for no in j["nodes"]:
        nome = no["name"]
        if nome in fora or (pecas and nome not in pecas): continue
        p = j["meshes"][no["mesh"]]["primitives"][0]; q = np.array(no.get("rotation", (0, 0, 0, 1)), float); I = le(p["indices"], "<u2", 1).reshape(-1, 3)
        def gira(v): t = 2 * np.cross(q[:3], v); v = v + q[3] * t + np.cross(q[:3], t); return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)  # y para cima -> z para cima
        C = gira(le(p["attributes"]["POSITION"], "<f4", 3).astype(float) + 0) + np.array(no.get("translation", (0, 0, 0)), float)[[0, 2, 1]] * (1, -1, 1); N = gira(le(p["attributes"]["NORMAL"], "<f4", 3).astype(float))
        cor, rug, met, ver = j["materials"][p["material"]]["name"].split("_"); r[nome] = Obj(nome, [(C[I], N[I], 0, None)], [mat((cores or {}).get(nome, "#" + cor), int(rug) / 100, int(met) / 100, verniz=int(ver) / 100)], pai, pos)
    return r


def exporta_glb(caminho):
    """escreve a cena parada; devolve (objetos, triângulos)"""
    buf, vistas, acess, tri = bytearray(), [], [], 0
    def guarda(b, alvo=None):
        while len(buf) % 4: buf.append(0)
        vistas.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b)) | (dict(target=alvo) if alvo else {})); buf.extend(b); return len(vistas) - 1
    def acesso(a, tipo, comp, alvo, **k): acess.append(dict(bufferView=guarda(a.tobytes(), alvo), componentType=comp, count=len(a), type=tipo, **k)); return len(acess) - 1
    mats = list(_mats.values()); im = {id(m): i for i, m in enumerate(mats)}; malhas, nos, idx = [], [], {id(o): i for i, o in enumerate(_objetos)}; filhos = {}
    eixo = lambda A: np.stack([A[..., 0], A[..., 2], -A[..., 1]], -1).astype("<f4")
    for i, o in enumerate(_objetos):
        n = dict(name=o.name); t = trs(o)
        if any(t[:3]): n["translation"] = t[:3]
        if t[3:7] != [0, 0, 0, 1]: n["rotation"] = t[3:7]
        if t[7:] != [1, 1, 1]: n["scale"] = t[7:]
        if o.parent: filhos.setdefault(idx[id(o.parent)], []).append(i)
        if o.malha:
            prims, por = [], {}
            for C, N, q, *u in o.malha: por.setdefault(q, []).append((C, N, u[0] if u else None))
            for q, gs in sorted(por.items()):
                P, NN, UV, I, b = [], [], [], [], 0; tx = o.mats[q]["tex"] if o.mats else "liso"; fio = tx in ("madeira", "metal"); com_uv = tx != "liso" or bool(o.mats and o.mats[q]["ceu"]); lado = TX.LADOS.get(tx, 1)
                for C, N, uu in gs:
                    f, k = C.shape[:2]; UV.append(((_uv_caixa(C, fio) if uu is None else uu) / lado).reshape(-1, 2)); P.append(C.reshape(-1, 3)); NN.append(np.asarray(N).reshape(-1, 3)); a = b + np.arange(f)[:, None] * k
                    I += [np.stack([a[:, 0], a[:, 0] + j, a[:, 0] + j + 1], 1) for j in range(1, k - 1)]; b += f * k
                junto = np.concatenate([eixo(np.concatenate(P)), eixo(np.concatenate(NN)), np.concatenate(UV).astype("<f4") * com_uv], 1); u, inv = np.unique(np.round(junto, 5), axis=0, return_inverse=True); I = inv.reshape(-1)[np.concatenate(I)]
                I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; tri += len(I); u = u.astype("<f4"); p = u[:, :3]
                prims.append(dict(attributes=dict(POSITION=acesso(p, "VEC3", 5126, 34962, min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=acesso(u[:, 3:6], "VEC3", 5126, 34962)) | (dict(TEXCOORD_0=acesso(u[:, 6:], "VEC2", 5126, 34962)) if com_uv else {}),
                                  indices=acesso(I.astype("<u4").ravel(), "SCALAR", 5125, 34963)) | (dict(material=im[id(o.mats[q])]) if o.mats else {}))
            n["mesh"] = len(malhas); malhas.append(dict(name=o.name, primitives=prims))
        nos.append(n)
    for i, f in filhos.items(): nos[i]["children"] = f
    imgs, ji = [], {}
    def textura(chave, png):
        if chave not in ji: ji[chave] = len(imgs); imgs.append(dict(bufferView=guarda(png), mimeType="image/png"))
        return dict(index=ji[chave])
    def gm(m):
        g = dict(name="m" + m["cor"].lstrip("#"), doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[*lin(m["cor"]), m["alfa"]], metallicFactor=m["metal"], roughnessFactor=m["rug"])); p, t = g["pbrMetallicRoughness"], m["tex"]
        if t == "sombra": p["baseColorTexture"] = textura("sombra", TX.sombra()); p["baseColorFactor"] = [0, 0, 0, m["alfa"]]; g["alphaMode"] = "BLEND"; return g
        if t in ("facho", "poca"): p["baseColorTexture"] = textura(t, getattr(TX, t)()); g["emissiveFactor"] = list(lin(m["cor"])); g["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": m["emite"] or 1}}; g["alphaMode"] = "BLEND"; return g
        if m["ceu"]:
            c = {**m["ceu"], "cores": [tuple(round(x, 5) for x in lin(k)) for k in m["ceu"]["cores"]]}
            if "cor_nuvem" in c: c["cor_nuvem"] = tuple(round(x, 5) for x in lin(c["cor_nuvem"]))
            g["emissiveTexture"] = textura("ceu" + str(m["ceu"]), TX.ceu(**c)); g["emissiveFactor"] = [1, 1, 1]; p["baseColorFactor"] = [0, 0, 0, 1]; p["roughnessFactor"] = 1; g["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": m["emite"] or 1}}; return g
        if t != "liso":
            if m["cor2"]: a = [tuple(round(x, 4) for x in lin(k)) for k in (m["cor"], m["cor2"])]; p["baseColorTexture"] = textura(f"cor {t} {a}", TX.cor(t, *a)); p["baseColorFactor"] = [1, 1, 1, m["alfa"]]
            else: p["baseColorTexture"] = textura("cor " + t, TX.cor(t))
            g["normalTexture"] = textura("relevo " + t, TX.relevo(t)); p["metallicRoughnessTexture"] = textura("aspereza " + t, TX.aspereza(t)); p["roughnessFactor"] = round(m["rug"] * 1.5, 4)
        if m["emite"]: g["emissiveFactor"] = list(lin(m["cor"])); g["extensions"] = {"KHR_materials_emissive_strength": {"emissiveStrength": m["emite"]}}
        if m["alfa"] < 1: g["alphaMode"] = "BLEND"
        return g
    gms = [gm(m) for m in mats]
    while len(buf) % 4: buf.append(0)
    j = dict(asset=dict(version="2.0", generator="maquete/kit.py"), extensionsUsed=["KHR_materials_emissive_strength"], scene=0, scenes=[dict(nodes=[i for i, o in enumerate(_objetos) if not o.parent])],
             nodes=nos, meshes=malhas, materials=gms, images=imgs, textures=[dict(source=i) for i in range(len(imgs))], accessors=acess, bufferViews=vistas, buffers=[dict(byteLength=len(buf))])
    t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
    pathlib.Path(caminho).write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(buf)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(buf), b"BIN\0") + buf)
    return len(_objetos), tri


def acabamentos():
    """o que o GLB não carrega, por nó: verniz, espelho no chão e o que não faz sombra (céu, mancha de contato, brilho)"""
    r = {}
    for o in _objetos:
        for m in o.mats[:1]:
            d = {}
            if m["verniz"]: d["verniz"] = m["verniz"]
            if m["reflexo"]: d["reflexo"] = m["reflexo"]
            if m["ceu"] or m["tex"] in ("sombra", "facho", "poca"): d["sem_sombra"] = True
            if d: r[o.name] = d
    return r

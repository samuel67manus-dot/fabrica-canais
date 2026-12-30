"""Texturas da maquete feitas em código (numpy), sem arquivo de fora: cor, relevo e aspereza que se repetem sem emenda.
Cada função devolve: s (claro/escuro, até 1), m (1 = cor do material, 0 = segunda cor), h (relevo), r (aspereza, multiplica) e
`lado` (metros que uma repetição cobre). Só entra no GLB a textura que a cena usa; o PNG fica guardado em .cache-maquete/tex."""
import hashlib, io, pathlib
import numpy as np

N = 512
CACHE = pathlib.Path(__file__).parent.parent / ".cache-maquete" / "tex"
U, VV = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N)  # u para a direita, v para baixo
VERSAO = "3"


def ruido(sem, exp=1.6, lo=1, hi=200, ax=1.0, ay=1.0):
    """ruído contínuo 0..1 que emenda nas bordas; ax/ay esticam"""
    g = np.random.default_rng(sem); f = np.fft.fft2(g.standard_normal((N, N))); k = np.fft.fftfreq(N, 1 / N); kx, ky = np.meshgrid(k * ax, k * ay); K = np.hypot(kx, ky)
    f *= np.where((K >= lo) & (K <= hi), np.maximum(K, .5) ** -exp, 0); x = np.fft.ifft2(f).real; x = (x - x.mean()) / (x.std() + 1e-9); return np.clip(.5 + x * .2, 0, 1)


def _celulas(sem, n):
    """distância até a borda da célula (voronoi que emenda) e um número por célula"""
    g = np.random.default_rng(sem); a = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) + g.uniform(.12, .88, (n * n, 2))) / n; P = np.concatenate([a + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)])
    P = np.concatenate([P, np.tile(np.arange(n * n), 9)[:, None]], 1); P = P[(P[:, 0] > -.35) & (P[:, 0] < 1.35) & (P[:, 1] > -.35) & (P[:, 1] < 1.35)]
    w = ruido(sem + 1, 1.8, 2, 40) - .5; w2 = ruido(sem + 2, 1.8, 2, 40) - .5; x, y = U + w * .03, VV + w2 * .03
    d1 = np.full((N, N), 9.); d2 = d1.copy(); q = np.zeros((N, N))
    for px, py, i in P:
        d = np.hypot(x - px, y - py); novo = d < d1; d2 = np.where(novo, d1, np.minimum(d2, d)); d1 = np.where(novo, d, d1); q = np.where(novo, i, q)
    return (d2 - d1) * n, g.uniform(0, 1, n * n)[q.astype(int)]


suave = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def vinil():
    f, g = ruido(1, 1.1, 24, 120), ruido(2, 1.6, 1, 12); return dict(s=.97 + .03 * g, h=f * .5, r=.86 + .28 * g, lado=.5, fn=.10)


def pele():
    f, g = ruido(3, .9, 40, 180), ruido(4, 1.6, 1, 10); return dict(s=.965 + .035 * g, h=f * .5, r=.9 + .2 * g, lado=.35, fn=.10)


def pano():
    """trama grossa, como feltro de brinquedo"""
    n = 26; x, y = U * n, VV * n; par = (np.floor(x) + np.floor(y)) % 2; a, b = np.abs(np.sin(np.pi * x)), np.abs(np.sin(np.pi * y)); t = np.where(par > 0, a ** .6 * (.55 + .45 * b), b ** .6 * (.55 + .45 * a)); f = ruido(5, .8, 30, 220)
    return dict(s=.70 + .24 * t + .06 * ruido(6, 1.5, 1, 14) + .04 * (f - .5), h=t + .35 * f, r=np.full((N, N), 1.08), lado=.22, fn=.85)


def trico():
    """malha de tricô: pontos em V"""
    nx, ny = 9, 12; x = U * nx; fx = x - np.floor(x); y = (VV * ny + np.abs(fx - .5) * 1.1) % 1; perna = np.exp(-((np.abs(fx - .5) - .24) / .15) ** 2); t = perna * (np.sin(np.pi * y) ** .5) + .12 * ruido(7, .8, 30, 200)
    return dict(s=.62 + .38 * np.clip(t, 0, 1), h=t, r=np.full((N, N), 1.1), lado=.16, fn=1.1)


def madeira():
    w = ruido(8, 1.8, 1, 10, 1, 3); v = ruido(9, 1.1, 3, 220, 1, 14); an = .5 + .5 * np.sin(2 * np.pi * (5 * U + 1.6 * w)); s = .66 + .16 * an + .18 * v; poro = ruido(10, .7, 30, 250, 1, 24) > .74
    return dict(s=np.clip(s - .12 * poro, 0, 1), h=.5 * an + .5 * v - .35 * poro, r=.9 + .25 * v, lado=.6, fn=.35)


def tabuas(n=5):
    x = U * n; i = np.floor(x).astype(int) % n; fx = x - np.floor(x); g = np.random.default_rng(12); corte, tom = g.uniform(0, 1, n), g.uniform(.76, 1, (n, 2)); y = (VV + corte[i]) % 1; j = (y * 2).astype(int) % 2; fy = (y * 2) % 1
    v = ruido(13, 1.1, 3, 240, 1, 16); w = ruido(14, 1.8, 1, 9, 1, 4); an = .5 + .5 * np.sin(2 * np.pi * (3 * fx + 2.2 * w + i * .37)); b = np.minimum(np.minimum(fx, 1 - fx) / n, np.minimum(fy, 1 - fy) / 2); gr = suave(.0012, .006, b)
    return dict(s=(.74 + .11 * an + .15 * v) * tom[i, j] * (.35 + .65 * gr), h=gr * 2.2 + .14 * an + .3 * v, r=.8 + .35 * v + .3 * (1 - gr), lado=1.3, fn=.5)


def lambri(n=9):
    """parede de tábuas inteiras em pé: junta discreta, desgaste fino no mesmo tom e pregos pequenos"""
    e = (ruido(46, 1.6, 1, 14, 1, 3) - .5) * .05; x = U * n + e; i = np.floor(x).astype(int) % n; fx = x - np.floor(x); g = np.random.default_rng(41); tom = g.uniform(.86, 1, n)[i]; b = np.minimum(fx, 1 - fx) / n
    v = ruido(42, 1.0, 3, 250, 1, 14); f = ruido(47, .7, 20, 256); gr = suave(.0006, .0040, b); lugar = suave(.50, .72, ruido(48, 1.7, 1, 9)); lasca = suave(.60, .68, ruido(44, .95, 5, 256, 1, 3.2)) * lugar; prego = np.zeros((N, N))
    for k in range(n):
        y0 = g.uniform(.02, .10)
        for px in (.25, .75):
            for py in (y0, y0 + .5): prego = np.maximum(prego, 1 - suave(.0022, .0040, np.hypot((U - (k + px) / n + .5) % 1 - .5, (VV - py + .5) % 1 - .5)))
    s = (.86 + .09 * v + .05 * f) * tom * (.55 + .45 * gr) * (1 - .035 * lasca) * (1 - .35 * prego) * (.93 + .07 * ruido(45, 1.8, 1, 6))
    return dict(s=s, h=gr * 1.7 + .22 * v + .08 * f - .22 * lasca - .4 * prego, r=.82 + .25 * v + .30 * lasca, lado=2.4, fn=.6)


def azulejo_gasto(n=7):
    """azulejo antigo: lado irregular, manchas leves e rejunte sujo"""
    a, c = (ruido(50, 1.5, 2, 30) - .5) * .055, (ruido(51, 1.5, 2, 30) - .5) * .055; x, y = U * n + a, VV * n + c; b = np.minimum(np.minimum(x % 1, 1 - x % 1), np.minimum(y % 1, 1 - y % 1)) + (ruido(52, .9, 20, 220) - .5) * .02; m = suave(.030, .060, b)
    i, j = np.floor(x).astype(int) % n, np.floor(y).astype(int) % n; g = np.random.default_rng(53); t = g.uniform(.86, 1, (n, n))[j, i]; f = ruido(54, 1.3, 2, 120); sujo = suave(.56, .80, ruido(55, 1.25, 2, 160)) * (.45 + .55 * (1 - suave(.05, .30, b)))
    inc = g.uniform(-1, 1, (2, n, n)); pl = (inc[0][j, i] * (x % 1 - .5) + inc[1][j, i] * (y % 1 - .5)) * .16
    return dict(s=(t * (.93 + .07 * f) * (1 - .10 * sujo)) * m + (1 - m) * (.74 + .26 * ruido(56, .8, 10, 200)), m=m, h=suave(.02, .11, b) * 1.0 + pl + .12 * f, r=(.52 + .18 * f + .35 * sujo) * m + (1 - m) * 1.5, lado=1.4, fn=.7)


def hexagono(nx=7, ny=8):
    """piso de lajota sextavada com borda alta e quina macia"""
    P = np.array([((k + .5 * (l % 2) + .25) / nx, (l + .5) / ny, l * nx + k) for l in range(ny) for k in range(nx)]); d1 = np.full((N, N), 9.); d2 = d1.copy(); q = np.zeros((N, N), int)
    for px, py, i in P:
        d = np.hypot((U - px + .5) % 1 - .5, (VV - py + .5) % 1 - .5); novo = d < d1; d2 = np.where(novo, d1, np.minimum(d2, d)); d1 = np.where(novo, d, d1); q = np.where(novo, int(i), q)
    b = (d2 - d1) * nx; m = suave(.05, .11, b + (ruido(57, .9, 20, 220) - .5) * .03); g = np.random.default_rng(58); t = g.uniform(.80, 1, nx * ny)[q]; f = ruido(59, 1.0, 4, 220); anel = np.exp(-((b - .34) / .05) ** 2)
    return dict(s=(t * (.92 + .08 * f) * (1 - .10 * anel)) * m + (1 - m) * .8, m=m, h=suave(.03, .24, b) * 1.6 - .28 * anel + .14 * f, r=(.70 + .28 * f) * m + (1 - m) * 1.4, lado=1.7, fn=.6)


def azulejo(n=4):
    x, y = U * n, VV * n; b = np.minimum(np.minimum(x % 1, 1 - x % 1), np.minimum(y % 1, 1 - y % 1)); m = suave(.022, .042, b); g = np.random.default_rng(15).uniform(.86, 1, (n, n))[y.astype(int) % n, x.astype(int) % n]; f = ruido(16, 1.4, 1, 24)
    return dict(s=(g * (.96 + .04 * f)) * m + (1 - m) * (.86 + .14 * ruido(17, .6, 30, 200)), m=m, h=suave(.02, .10, b) * 1.6 + .10 * f, r=(.55 + .15 * f) * m + (1 - m) * 1.5, lado=.8, fn=.7)


def tijolo():
    ny, nx = 8, 4; y = VV * ny; j = y.astype(int) % ny; x = (U * nx + .5 * (j % 2)) % nx; i = x.astype(int) % nx; b = np.minimum(np.minimum(x % 1, 1 - x % 1) * 2, np.minimum(y % 1, 1 - y % 1)); b = b + (ruido(18, 1.2, 6, 60) - .5) * .06
    m = suave(.05, .11, b); t = np.random.default_rng(19).uniform(.74, 1, (ny, nx))[j, i]; f = ruido(20, 1.0, 6, 200); return dict(s=t * (.8 + .2 * f) * m + (1 - m) * (.8 + .2 * f), m=m, h=m * 1.5 + .5 * f, r=np.full((N, N), 1.05), lado=1.0, fn=.8)


def reboco():
    f, g = ruido(21, 1.25, 4, 160), ruido(22, 1.7, 1, 6); return dict(s=.93 + .05 * g + .02 * f, h=f, r=np.full((N, N), 1.0), lado=1.6, fn=.30)


def papel():
    f, g = ruido(23, .7, 30, 220), ruido(24, .9, 8, 90, 1, 5); return dict(s=.94 + .03 * f + .03 * g, h=.5 * f + .5 * g, r=np.full((N, N), 1.05), lado=.5, fn=.22)


def metal():
    f, g = ruido(25, .55, 6, 256, .06, 1), ruido(26, 1.5, 1, 16); return dict(s=.88 + .12 * f, h=.5 * f, r=.72 + .5 * f * .6 + .35 * g, lado=.45, fn=.10)


def asfalto():
    f, g = ruido(27, .5, 40, 256), ruido(28, 1.4, 2, 20); p = f > .68; return dict(s=.66 + .22 * g + .16 * f + .10 * p, h=f + .5 * p, r=np.full((N, N), 1.0), lado=1.1, fn=.55)


def grama():
    f, g, k = ruido(29, .45, 30, 256, 1, .35), ruido(30, 1.4, 2, 24), ruido(31, .6, 20, 200, 1, .3); return dict(s=np.clip(.50 + .55 * f + .22 * (g - .5), 0, 1), h=1.4 * f + .5 * k, r=np.full((N, N), 1.1), lado=1.0, fn=1.0)


def sal():
    """salar: polígonos com crista branca"""
    b, q = _celulas(32, 5); f = ruido(34, 1.1, 5, 200); crista = 1 - suave(.02, .16, b); return dict(s=np.clip(.80 + .08 * q + .12 * f + .2 * crista, 0, 1), m=1 - .85 * crista, h=1.3 * crista + .35 * f * (.4 + crista), r=.55 + .9 * crista + .25 * f, lado=3.2, fn=.55)


def regolito():
    f = ruido(35, 1.15, 3, 240); h = f.copy(); g = np.random.default_rng(36)
    for _ in range(34):
        cx, cy, R = g.uniform(), g.uniform(), g.uniform(.01, .055); d = np.hypot((U - cx + .5) % 1 - .5, (VV - cy + .5) % 1 - .5) / R; h += R * 9 * (-.9 * np.exp(-(d / .75) ** 4) + .7 * np.exp(-((d - 1.05) / .22) ** 2))
    return dict(s=np.clip(.72 + .22 * f + .12 * np.clip(h - f, -.6, .5), 0, 1), h=h * 1.3, r=np.full((N, N), 1.0), lado=3.0, fn=1.0)


def neve():
    f, g = ruido(37, 1.5, 2, 60), ruido(38, .4, 60, 256); return dict(s=.93 + .05 * f + .02 * g, h=1.2 * f + .15 * g, r=.85 + .3 * g, lado=1.8, fn=.45)


TODAS = {k: v for k, v in list(globals().items()) if callable(v) and k in ("vinil", "pele", "pano", "trico", "madeira", "tabuas", "lambri", "azulejo_gasto", "hexagono", "azulejo", "tijolo", "reboco", "papel", "metal", "asfalto", "grama", "sal", "regolito", "neve")}
LADO = {}
_prontas = {}


def _dados(nome):
    if nome not in _prontas: d = TODAS[nome](); d.setdefault("m", None); _prontas[nome] = d; LADO[nome] = d["lado"]
    return _prontas[nome]


LADOS = dict(vinil=.5, pele=.35, pano=.22, trico=.16, madeira=.6, tabuas=1.3, lambri=2.4, azulejo_gasto=1.4, hexagono=1.7, azulejo=.8, tijolo=1.0, reboco=1.6, papel=.5, metal=.45, asfalto=1.1, grama=1.0, sal=3.2, regolito=3.0, neve=1.8)


def _png(a):
    from PIL import Image
    b = io.BytesIO(); Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype("uint8")).save(b, "PNG", compress_level=4); return b.getvalue()


def _guarda(chave, faz):
    p = CACHE / (hashlib.md5((VERSAO + chave).encode()).hexdigest()[:16] + ".png")
    if not p.exists():
        CACHE.mkdir(parents=True, exist_ok=True); t = p.with_suffix(f".{id(p)}.tmp"); t.write_bytes(faz()); t.replace(p)
    return p.read_bytes()


_srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 0) ** (1 / 2.4) - .055)


def cor(nome, c1=None, c2=None):
    """PNG de cor. Sem c1: só o claro/escuro, que multiplica a cor do material. Com c1 e c2 (lineares): já pintada, com a 2ª cor onde m = 0"""
    def faz():
        d = _dados(nome); s = d["s"][..., None]
        if c1 is None: return _png(_srgb(np.repeat(s, 3, 2) ** 1.4))
        m = d["m"][..., None] if d["m"] is not None else 1; return _png(_srgb((np.array(c1) * m + np.array(c2) * (1 - m)) * s ** 1.4))
    return _guarda(f"cor {nome} {c1} {c2}", faz)


def relevo(nome):
    def faz():
        d = _dados(nome); h = d["h"] * d["fn"] * 6; dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2; n = np.stack([-dx, dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return _png(n * .5 + .5)
    return _guarda("relevo " + nome, faz)


def aspereza(nome):
    def faz(): r = np.clip(_dados(nome)["r"] / 1.5, 0, 1); return _png(np.stack([np.ones_like(r), r, np.ones_like(r)], -1))
    return _guarda("aspereza " + nome, faz)


def sombra():
    """mancha redonda que some na borda, para o contato com o chão"""
    def faz(): d = np.hypot(U - .5, VV - .5) * 2; a = np.clip(1 - d, 0, 1) ** 1.7; return _png(np.stack([a * 0, a * 0, a * 0, a], -1))
    return _guarda("sombra", faz)


def facho():
    """facho de luz visto de lado: cheio no eixo, some nas bordas e antes do chão (v = 1 na lente)"""
    def faz(): b = np.clip(1 - np.abs(U - .5) * 2, 0, 1); b = b * b * (3 - 2 * b); c = np.clip(VV / .30, 0, 1); a = b * c * c * (3 - 2 * c) * (.62 + .38 * VV); return _png(np.stack([a * 0 + 1, a * 0 + 1, a * 0 + 1, a], -1))
    return _guarda("facho", faz)


def poca():
    """poça de luz no chão: miolo cheio, borda macia"""
    def faz(): d = np.hypot(U - .5, VV - .5) * 2; a = np.clip((1 - d) / .45, 0, 1); a = a * a * (3 - 2 * a); return _png(np.stack([a * 0 + 1, a * 0 + 1, a * 0 + 1, a], -1))
    return _guarda("poca", faz)


def ceu(cores, estrelas=0, semente=1, nuvem=0, cor_nuvem=(1, 1, 1)):
    """céu pintado: lista de cores lineares de baixo para cima; estrelas e nuvens finas"""
    def faz():
        H, L = 1024, 1024; y = np.linspace(1, 0, H)[:, None]; k = np.linspace(0, 1, len(cores)); c = np.stack([np.interp(y[:, 0], k, [q[i] ** (1 / 2.2) for q in cores]) for i in range(3)], -1)[:, None].repeat(L, 1)
        if nuvem:
            a = np.random.default_rng(semente); f = np.fft.fft2(a.standard_normal((H, L))); ky, kx = np.meshgrid(np.fft.fftfreq(H, 1 / H), np.fft.fftfreq(L, 1 / L), indexing="ij"); K = np.hypot(kx * 2.2, ky * .55); f *= np.where(K > 0, np.maximum(K, 1) ** -1.7, 0); n = np.fft.ifft2(f).real; n = n / n.std()
            m = suave(.2, 1.7, n) * np.exp(-((y - .42) / .30) ** 2) * nuvem; c = c * (1 - m[..., None]) + np.array(cor_nuvem) ** (1 / 2.2) * m[..., None]
        if estrelas:
            a = np.random.default_rng(semente + 5); Y, X = np.mgrid[0:H, 0:L]
            for _ in range(estrelas):
                x0, y0, R, b = a.uniform(0, L), a.uniform(0, H * .72), a.uniform(.8, 2.2), a.uniform(.35, 1); xa, xb, ya, yb = int(max(0, x0 - 7)), int(x0 + 8), int(max(0, y0 - 7)), int(y0 + 8)
                g = np.exp(-((X[ya:yb, xa:xb] - x0) ** 2 + (Y[ya:yb, xa:xb] - y0) ** 2) / (R * R)) * b; c[ya:yb, xa:xb] += g[..., None]
        g = np.random.default_rng(3).uniform(-.5, .5, (H, L, 1)) / 255; return _png(np.clip(c, 0, 1) + g)
    return _guarda(f"ceu {cores} {estrelas} {semente} {nuvem} {cor_nuvem}", faz)

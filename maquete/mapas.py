"""Mapas de verdade como peças de brinquedo: Texas em forma de mala, 56 países que cabem nele, Bélgica de mala na mão, Alasca.
Contornos do Natural Earth (domínio público), em área real; quem encaixou foi o código guardado em ferramentas/encaixe-mapa.py."""
import json, pathlib, random
from kit import *

M = json.loads((pathlib.Path(__file__).parent / "mapas.json").read_text(encoding="utf-8")); W2 = math.pi * 2; S_ = math.sin
CORES = ("#ff6b35", "#ffc23d", "#3fc1a0", "#ff5a7a", "#5aa9ff", "#a77bff", "#8fd14f", "#ff9f6e", "#2f9fb8", "#f58ad0")
NOMES = {"East Timor": "TIMOR", "El Salvador": "EL SALVADOR", "North Macedonia": "N. MACEDONIA", "Equatorial Guinea": "EQ. GUINEA", "Trinidad and Tobago": "TRINIDAD", "Solomon Islands": "SOLOMON"}


def placa_mapa(nome, malhas, y0, y1, m, pai, m2=None, esc=1.0, c=(0, 0)):
    """contorno recortado em chapa: frente em y0 (perto da câmera), costas em y1"""
    vs, ts, lv, lf = [], [], [], []
    for z in malhas:
        p = [((x - c[0]) * esc, (y - c[1]) * esc) for x, y in z["p"]]; n = len(p); b = len(vs); vs += [(x, y0, h) for x, h in p]; ts += [tuple(b + k for k in t) for t in z["t"]]
        a = len(lv); lv += [(x, y0, h) for x, h in p] + [(x, y1, h) for x, h in p]; lf += [(a + k, a + n + k, a + n + (k + 1) % n, a + (k + 1) % n) for k in range(n)]
    malha(nome, vs, ts, [m], pai); malha(nome + "_l", lv, lf, [m2 or m], pai)


def meio(malhas):
    q = max(malhas, key=lambda z: len(z["p"]) and max(x for x, _ in z["p"]) - min(x for x, _ in z["p"])); xs, ys = [x for x, _ in q["p"]], [y for _, y in q["p"]]; return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys)


def _cantos(b, passo=.02):
    """o mesmo contorno em passos curtos: a borda em tubo não corta canto nem dobra em ponta"""
    s = []
    for k, (x, y) in enumerate(b):
        u, v = b[(k + 1) % len(b)]; n = max(1, round(math.hypot(u - x, v - y) / passo))
        if s and math.hypot(x - s[-1][0], y - s[-1][1]) < .006: continue
        s += [(x + (u - x) * j / n, y + (v - y) * j / n) for j in range(n)]
    return s


def vao_aceso(r, lento=False):
    """contorno do maior vão preto do Texas, aceso; no mesmo espaço da mala"""
    tubo("vao_b", [(x, -.0305, z) for x, z in _cantos(M["vao_maior"], .006)], .0062 if lento else .0042, mat("#fff27a", .4, emite=1.2) if lento else mat("#35e6ff", .4, emite=1.1), r, True, lados=8, passos=1)


FIXAS = {"Qatar": "#3fc1a0", "Cyprus": "#4aa3ff"}  # quem aparece sozinho antes tem a mesma cor dentro da mala
MESA_MT = .42  # do meio da mala deitada até o chão, em partes do Texas


def texas(r, c, estrago=0):
    """mala em forma de Texas: fundo de papel, borda de couro, alça; r.pecas são os países, na ordem em que entram"""
    Co, Pa, Me = mat("#8a4a26", .55, tex="pano", verniz=.3), mat(c or "#fff0d2", .8, tex="papel"), mat("#ffc23d", .3, .4, verniz=.6); T = M["texas"]
    placa_mapa("fundo", T, -.005, .05, Pa, r, Co); b = T[0]["p"]; tubo("borda", [(x, -.012, z) for x, z in _cantos(b)], .0115, Co, r, True, lados=8, passos=1)
    if estrago != 1: tubo("alca", [(-.075, .01, .30), (-.07, .01, .352), (-.02, .01, .366), (.03, .01, .352), (.035, .01, .30)], .012, Co, r, lados=10)
    for x in (-.075, .035) if estrago != 1 else (): cil("argola", .017, .03, (x, .0, .302), Me, (math.pi / 2, 0, 0), r, 16)
    caixa("tag_m", (.25, .02, .085), (.185, -.005, .245), mat("#ffc23d", .4, verniz=.6), .01, r); caixa("tag_f", (.236, .024, .071), (.185, -.007, .245), mat("#0f3f3c", .5), .008, r); texto("tag_t", "TEXAS", .052, (.185, -.021, .245), mat("#ffffff", .5, emite=.3), prof=.003, pai=r)
    if estrago == 1:  # aberta em cima da mesa da cartógrafa, vista de cima
        Md = mat("#a8683a", .6, tex="madeira", verniz=.25); caixa("tampo", (.86, .05, .74), (0, .078, 0), Md, .012, r)
        for sx in (-1, 1):
            for sz in (-1, 1): caixa("pe", (.05, MESA_MT - .10, .05), (sx * .37, .10 + (MESA_MT - .10) / 2, sz * .31), Md, .008, r)
    r.pecas = []; r.nomes = [p["n"].lower() for p in M["pecas"]]
    for k, p in enumerate(M["pecas"]):
        o = vazio("peca", (0, -.010, 0), r); r.pecas.append(o); cor = FIXAS[p["n"]] if p["n"] in FIXAS else CORES[(k * 7 + k // 10 * 3) % len(CORES)]; placa_mapa("pais", p["m"], -.026, 0, mat(cor, .45, tex="vinil", verniz=.6), o)
        if p["a"] > 9900:
            x, y, lx, ly = meio(p["m"]); s = NOMES.get(p["n"], p["n"].upper()); deita = ly > lx * 1.35; t = min(.030, .84 * max(lx, ly) / (.68 * len(s)), .5 * min(lx, ly))
            if t > .0125: texto("nome", s, t, (x, -.0275, y), mat("#ffffff", .5, emite=.3), (math.pi / 2, -math.pi / 2, 0) if deita else (math.pi / 2, 0, 0), .002, o)


def pais(r, c, nome):
    sem = (nome or "").endswith("."); nome = (nome or "").rstrip(".")  # ponto no fim = sem a placa do nome
    """um país só, em pé, com olhos e o nome embaixo; a placa nunca passa da largura do país"""
    p = next((q for q in M["pecas"] if q["n"].lower() == (nome or "").lower()), M["pecas"][-1]); x, y, lx, ly = meio(p["m"]); e = .56 / max(lx, ly); g = vazio("giro", (0, 0, 0), r); g.rotation_euler = (0, math.radians(p["g"]), 0)
    perto = [z for z in p["m"] if math.hypot(z["p"][0][0] - x, z["p"][0][1] - y) < 1.1 * max(lx, ly)] or p["m"]  # um exclave guardado do outro lado da mala viraria um farelo solto no ar
    placa_mapa("pais", perto, -.05, .05, mat(c or CORES[len(p["n"]) % len(CORES)], .45, tex="vinil", verniz=.6), g, None, e, (x, y))
    Br, Pr = mat("#ffffff", .25, verniz=1), mat("#1a1226", .2, verniz=1)
    for sx in (-1, 1):
        esfera("olho", .05, (sx * .056, -.052, .06), Br, (1, .5, 1.12), r, 28); esfera("pupila", .025, (sx * .056, -.077, .052), Pr, (1, .4, 1.1), r, 20); esfera("brilho", .008, (sx * .056 + .009, -.088, .064), mat("#ffffff", .3, emite=1), (1, .5, 1), r, 10)
    r.placa = r; r.area = (-.2, .2, -.22, .12)  # a legenda desvia dos olhos e do nome
    esfera("boca", .024, (0, -.052, -.02), mat("#7a1226", .5), (1.25, .4, .8), r, 20)
    if sem: return
    s = p["n"].upper(); lg = .07 * len(s) + .08; k = min(1, .46 / lg); q = vazio("etiqueta", (0, -.075, -.14), r); q.scale = (k,) * 3
    caixa("et_m", (lg, .03, .15), (0, 0, 0), mat("#ffc23d", .4, verniz=.6), .012, q); caixa("et_f", (lg - .025, .034, .125), (0, -.002, 0), mat("#0f3f3c", .5), .01, q); texto("et_t", s, .1, (0, -.021, 0), mat("#ffffff", .5, emite=.3), prof=.004, pai=q)


def belgica(r, c, frio=0):
    """a Bélgica em pessoa: contorno de verdade em três faixas, olhos, pernas e mala; frio = gorro e cachecol"""
    B = M["belgica"]; x, y, lx, ly = meio(B); e = .54 / lx
    if c == "#fff27a":  # só a linha: a Bélgica que se procura nos vãos
        tubo("borda", [((p[0] - x) * e, -.034, (p[1] - y) * e) for p in _cantos(max(B, key=lambda z: len(z["p"]))["p"], .02)], .017, mat("#fff27a", .4, emite=.8), r, True, lados=8, passos=1); r.olhos = []; return
    if c:  # vão do tamanho da Bélgica: só o contorno, vazio por dentro
        placa_mapa("vao", B, -.03, .03, mat(c, .7), r, None, e, (x, y)); tubo("borda", [((p[0] - x) * e, -.034, (p[1] - y) * e) for p in _cantos(max(B, key=lambda z: len(z["p"]))["p"], .02)], .013, mat("#ff8a3a", .4, emite=.5), r, True, lados=8, passos=1); r.olhos = []; r.placa = r; r.area = (-.27, .27, -.2, .2); return
    if frio == 5: return _belgica_pousa(r, B, x, y, e)
    if frio == 15: return _belgica_neve(r, B, x, y, e)
    if frio in (7, 8): return _belgica_viva(r, B, x, y, e, frio)
    for z, cor in zip(M["belgica_faixas"], ("#26222e", "#ffd23c", "#f0364a")): placa_mapa("faixa", z, -.05, .05, mat(cor, .45, tex="vinil", verniz=.6), r, None, e, (x, y - (0 if frio in (4, 6, 14) else .03)))
    Br, Pr = mat("#ffffff", .25, verniz=1), mat("#1a1226", .2, verniz=1); r.olhos = []
    for sx in (-1, 1):
        esfera("olho", .062, (sx * .068, -.052, .105), Br, (1, .5, 1.12), r, 28); p = esfera("pupila", .031, (sx * .068 + .008, -.083, .098), Pr, (1, .4, 1.1), r, 20); esfera("brilho", .009, (sx * .068 + .018, -.096, .112), mat("#ffffff", .3, emite=1), (1, .5, 1), r, 10)
        caixa("sobr", (.085, .02, .018), (sx * .07, -.075, .188), Pr, .008, r, (0, sx * (-.42 if frio in (2, 6) else .34), 0))
        if frio in (4, 6, 14): continue
        if frio == 3 and sx < 0: r.sobra = vazio("pernas", (0, 0, 0), r)  # somem dentro da parca: o alto delas aparecia na gola
        tubo("perna", [(sx * .07, 0, -.0), (sx * .08, 0, -.14), (sx * .1, -.005, -.262)], .021, mat("#26222e", .5), r.sobra if frio == 3 else r, lados=12); esfera("sapato", .05, (sx * .105, -.03, -.272), mat("#ff6b35", .4, verniz=.6), (1, 1.45, .6), r, 20)
    r.placa = r; r.area = (-.13, .13, -.04, .2)  # a legenda desvia do rosto
    if frio == 6: esfera("boca", .034, (0, -.052, -.01), mat("#7a1226", .5), (1.5, .4, .55), r, 20); return  # só o busto furioso, na janela da porta
    if frio in (4, 14):  # só a peça, sem membros nem mala: contorno claro e grosso contra os vãos pretos; r.sobra = o que fica para fora do vão, em ciano (vermelho sumia na faixa vermelha dela)
        tubo("borda", [((p[0] - x) * e, -.036, (p[1] - y) * e) for p in _cantos(max(B, key=lambda z: len(z["p"]))["p"], .008)], .017 if frio == 14 else .021, mat("#fff6df", .4, emite=.55), r, True, lados=10, passos=1)
        r.sobra = vazio("sobra", (0, 0, 0), r); placa_mapa("sobra_m", M["belgica_sobra"]["m"], -.062, -.05, mat("#35e6ff", .6, emite=.75, tex="liso"), r.sobra, None, e, (x, y))
        for z in M["belgica_sobra"]["m"]: tubo("sobra_b", [((p[0] - x) * e, -.05, (p[1] - y) * e) for p in _cantos(z["p"], .008)], .014 if frio == 14 else .016, mat("#f4feff", .6, emite=.9, tex="liso"), r.sobra, True, lados=8, passos=1)
        esfera("boca", .03, (0, -.052, .0), mat("#7a1226", .5), (1.25, .4, .8), r, 20); return
    esfera("boca", .03, (0, -.052, .0), mat("#7a1226", .5), (1.25, .4, .8), r, 20)
    if frio == 2:  # do lado de fora, os dois punhos no ar
        for sx, cor in ((-1, "#26222e"), (1, "#f0364a")): tubo("braco", [(sx * .1, -.02, .03), (sx * .27, -.06, .06), (sx * .29, -.12, .24)], .02, mat(cor, .5), r, lados=12); esfera("punho", .042, (sx * .29, -.125, .27), mat("#fff3df", .5), pai=r, seg=16)
    elif frio == 3:  # os braços saem de dentro da parca: nada escuro aparece na gola
        tubo("braco", [(.16, -.02, -.09), (.28, -.05, -.07), (.3, -.06, -.1)], .02, mat("#f0364a", .5), r, lados=12); tubo("braco2", [(-.16, -.02, -.09), (-.27, -.06, .02), (-.27, -.08, .13)], .02, mat("#26222e", .5), r, lados=12); esfera("mao", .032, (-.27, -.08, .15), mat("#fff3df", .5), pai=r, seg=16); esfera("mao", .032, (.3, -.06, -.115), mat("#fff3df", .5), pai=r, seg=16)
    else: tubo("braco", [(.1, -.02, .03), (.28, -.05, -.04), (.3, -.06, -.1)], .02, mat("#f0364a", .5), r, lados=12); tubo("braco2", [(-.1, -.02, .03), (-.27, -.06, .06), (-.27, -.08, .13)], .02, mat("#26222e", .5), r, lados=12); esfera("mao", .032, (-.27, -.08, .15), mat("#fff3df", .5), pai=r, seg=16); esfera("mao", .032, (.3, -.06, -.115), mat("#fff3df", .5), pai=r, seg=16)
    q = vazio("mala", (.31, -.06, -.2), r); Cm = mat("#b8622e", .55, tex="pano", verniz=.3); caixa("corpo", (.2, .09, .14), (0, 0, 0), Cm, .02, q); tubo("alca", [(-.035, 0, .07), (-.03, 0, .095), (.03, 0, .095), (.035, 0, .07)], .008, Cm, q, lados=8)
    for sx in (-1, 1): caixa("cinta", (.02, .096, .145), (sx * .055, 0, 0), mat("#ffc23d", .4, verniz=.5), .004, q)
    if frio == 3: r.agasalho = vazio("agasalho", (0, 0, 0), r)
    if frio in (1, 3):
        r = r.agasalho if frio == 3 else r
        if frio == 3:  # gorro fundo, na ponta mais alta do mapa: nada atravessa a lã
            La, Lb = mat("#3fc1a0", .9, tex="trico"), mat("#fff3df", .9, tex="trico"); esfera("gorro", .15, (.0, .0, .302), La, (1.12, .80, .80), r, 32); esfera("pescoco", 1, (.01, .0, -.035), mat("#ffd23c", .45, tex="vinil", verniz=.6), (.13, .046, .075), r, 24); tubo("barra", [(.0 + .158 * math.cos(k * W2 / 24), .108 * math.sin(k * W2 / 24), .245) for k in range(24)], .032, Lb, r, True, lados=12); esfera("pompom", .044, (.0, 0, .435), Lb, pai=r, seg=18)
            Pa = mat("#ff8a2a", .6, tex="vinil", verniz=.35)
            for rx, ry, z_ in ((.195, .088, -.105), (.218, .100, -.150), (.224, .104, -.195), (.212, .100, -.236)): tubo("gomo", [(rx * math.cos(t * W2 / 24), ry * math.sin(t * W2 / 24), z_) for t in range(24)], .032, Pa, r, True, lados=14); esfera("miolo", 1, (0, 0, z_), Pa, (rx, ry, .036), r, 24)
            tubo("pelo", [(.185 * math.cos(t * W2 / 24), .100 * math.sin(t * W2 / 24) - .004, -.074) for t in range(24)], .030, Lb, r, True, lados=12)
            caixa("ziper", (.016, .02, .16), (0, -.135, -.17), Lb, .006, r)
            tubo("manga", [(.17, -.03, -.10), (.27, -.05, -.075), (.30, -.06, -.098)], .042, Pa, r, lados=14); tubo("manga", [(-.17, -.03, -.10), (-.265, -.06, .0), (-.27, -.08, .115)], .042, Pa, r, lados=14)
            return
        La, Lb = mat("#3fc1a0", .9, tex="trico"), mat("#fff3df", .9, tex="trico"); esfera("gorro", .115, (-.02, .0, .235), La, (1.15, .75, .72), r, 28); tubo("barra", [(-.02 + .127 * math.cos(k * W2 / 20), .085 * math.sin(k * W2 / 20), .225) for k in range(20)], .028, Lb, r, True, lados=12); esfera("pompom", .038, (-.02, 0, .33), Lb, pai=r, seg=18)
        tubo("cachecol", [(-.17, -.03, -.02), (-.09, -.075, -.045), (0, -.085, -.05), (.09, -.075, -.045), (.17, -.03, -.02)], .026, La, r, lados=14); caixa("ponta", (.065, .03, .11), (.1, -.1, -.1), La, .012, r, (0, .12, 0))


def _boca(nome, jeito, pai, z=.012, l=.05):
    """boca de tubo: 1 = sorriso, -1 = triste, 0 = tremida de frio"""
    Pr = mat("#7a1226", .5); n = 9; g = vazio(nome, (0, 0, 0), pai)
    tubo("bc", [(l * (2 * k / (n - 1) - 1), -.060, z + (jeito * .030 * ((2 * k / (n - 1) - 1) ** 2 - .5) if jeito else .010 * (-1) ** k)) for k in range(n)], .011, Pr, g, lados=10); return g


def _belgica_viva(r, B, x, y, e, jeito):
    """a Bélgica de corpo inteiro que muda de cara e de braços em cena. r.trocas = {nome: nó}; os pés ficam em z = -.30"""
    y0 = y - .03; Pr, Br, Cl = mat("#1a1226", .2, verniz=1), mat("#ffffff", .25, verniz=1), mat("#fffaf0", .45, emite=.5); r.olhos = []; q = r.trocas = {}
    for z, cor in zip(M["belgica_faixas"], ("#26222e", "#ffd23c", "#f0364a")): placa_mapa("faixa", z, -.05, .05, mat(cor, .45, tex="vinil", verniz=.6), r, None, e, (x, y0))
    tubo("borda", [((p[0] - x) * e, -.036, (p[1] - y0) * e) for p in _cantos(max(B, key=lambda z: len(z["p"]))["p"], .008)], .018, Cl, r, True, lados=10, passos=1)
    for sx in (-1, 1):
        esfera("olho", .066, (sx * .070, -.052, .108), Br, (1, .5, 1.12), r, 28); esfera("pupila", .033, (sx * .070, -.085, .104), Pr, (1, .4, 1.1), r, 20); esfera("brilho", .010, (sx * .070 + .010, -.099, .120), mat("#ffffff", .3, emite=1), (1, .5, 1), r, 10)
        tubo("perna", [(sx * .072, 0, .02), (sx * .08, 0, -.14), (sx * .085, -.005, -.262)], .026, mat("#26222e", .5), r, lados=12); esfera("sapato", .056, (sx * .088, -.03, -.268), mat("#ff6b35", .4, verniz=.6), (1, 1.4, .62), r, 24)
    for n, g in (("feliz", .14), ("triste", .50), ("brava", -.40)):
        q["sobr_" + n] = v = vazio("sobr_g", (0, 0, 0), r)
        for sx in (-1, 1): caixa("sobr", (.085, .02, .018), (sx * .072, -.077, .196), Pr, .008, v, (0, sx * g, 0))
    q["boca_feliz"], q["boca_triste"] = vazio("boca_g", (0, 0, 0), r), _boca("boca_g", -1, r, .0); esfera("boca", .040, (0, -.052, .002), mat("#7a1226", .5), (1.35, .4, .85), q["boca_feliz"], 20)
    for n, pts in (("alto", ((.17, -.03, -.03), (.29, -.06, .05), (.30, -.08, .22))), ("baixo", ((.17, -.03, -.05), (.235, -.05, -.12), (.225, -.07, -.215)))):
        q["braco_" + n] = v = vazio("braco_g", (0, 0, 0), r)
        for sx in (-1, 1): tubo("braco", [(sx * a, b, h) for a, b, h in pts], .022, mat("#26222e" if sx < 0 else "#f0364a", .5), v, lados=12); esfera("mao", .040, (sx * pts[2][0], pts[2][1], pts[2][2] + (.02 if n == "alto" else -.02)), mat("#fff3df", .5), pai=v, seg=16)
    for n, sx in (("soco_e", -1), ("soco_d", 1)):  # um punho de cada vez, para a frente, no vidro
        q[n] = v = vazio("soco_g", (0, 0, 0), r); tubo("braco", [(sx * .17, -.03, -.03), (sx * .27, -.08, .02), (sx * .235, -.15, .15)], .022, mat("#26222e" if sx < 0 else "#f0364a", .5), v, lados=12); esfera("mao", .046, (sx * .235, -.165, .17), mat("#fff3df", .5), pai=v, seg=16)
    r.mexe2 = list(q.values()); r.placa = r; r.area = (-.2, .2, -.05, .22)


def mostra_viva(r, *nomes):
    for n, v in r.trocas.items(): v.scale = (1, 1, 1) if n in nomes else (0, 0, 0)


def vaos5(r):
    """os vãos do Texas em cacos tortos (área real: somam cinco Bélgicas) e os cinco moldes que eles preenchem, cada um com o seu número. r.cacos = [(nó, molde, lugar de origem)], r.moldes, r.nums; tudo deitado, no espaço da mala"""
    B = M["belgica"]; x, y, lx, ly = meio(B); Pt, Bo = mat("#120c1c", .7), mat("#ff8a3a", .4, emite=.5); r.cacos, r.moldes, r.nums = [], [], []
    for k, g in enumerate(M["cacos"]):
        for z in g:
            o = vazio("caco", (0, 0, 0), r); gr_ = [q for q in z["m"] if max(math.hypot(a[0] - q["c"][0][0], a[1] - q["c"][0][1]) for a in q["c"]) > .016] or z["m"]; placa_mapa("caco_m", gr_, -.020, 0, Pt, o, None, 1, z["c"])
            for q in z["m"]:
                if len(q["c"]) > 4 and max(math.hypot(a[0] - q["c"][0][0], a[1] - q["c"][0][1]) for a in q["c"]) > .02: tubo("caco_b", [(a[0] - z["c"][0], -.021, a[1] - z["c"][1]) for a in _cantos(q["c"], .01)], .0022, Bo, o, True, lados=6, passos=1)
            r.cacos.append((o, k, z["c"]))
        m = vazio("molde", (0, 0, 0), r); placa_mapa("molde_m", B, -.020, 0, Pt, m, None, 1, (x, y)); tubo("molde_b", [(p[0] - x, -.022, p[1] - y) for p in _cantos(max(B, key=lambda z: len(z["p"]))["p"], .006)], .0034, Bo, m, True, lados=8, passos=1); r.moldes.append(m)
        n = vazio("num_m", (0, 0, 0), r); texto("num", str(k + 1), .088, (0, -.030, -.004), mat("#ffc23d", .5, emite=.35), prof=.004, pai=n); r.nums.append(n)
    r.mexe2 = [o for o, *_ in r.cacos] + r.moldes + r.nums


def _belgica_pousa(r, B, x, y, e):
    """a Bélgica que pousa no Alasca: contorno claro e grosso, botas grandes à vista, casaco e gorro azul-claros com pelo branco (cores que não estão na bandeira, no colete nem no mapa). Os pés ficam em z = -.30"""
    y0 = y - .03; Pr, Br, Cl = mat("#1a1226", .2, verniz=1), mat("#ffffff", .25, verniz=1), mat("#fffaf0", .45, emite=.5); r.olhos = []
    for z, cor in zip(M["belgica_faixas"], ("#26222e", "#ffd23c", "#f0364a")): placa_mapa("faixa", z, -.05, .05, mat(cor, .45, tex="vinil", verniz=.6), r, None, e, (x, y0))
    tubo("borda", [((p[0] - x) * e, -.036, (p[1] - y0) * e) for p in _cantos(max(B, key=lambda z: len(z["p"]))["p"], .008)], .024, Cl, r, True, lados=10, passos=1)
    for sx in (-1, 1):
        esfera("olho", .066, (sx * .070, -.052, .108), Br, (1, .5, 1.12), r, 28); esfera("pupila", .033, (sx * .070, -.085, .108), Pr, (1, .4, 1.1), r, 20); esfera("brilho", .010, (sx * .070 + .010, -.099, .122), mat("#ffffff", .3, emite=1), (1, .5, 1), r, 10)
        caixa("sobr", (.085, .02, .018), (sx * .072, -.077, .192), Pr, .008, r, (0, sx * .26, 0))
        tubo("perna", [(sx * .072, 0, .02), (sx * .08, 0, -.14), (sx * .085, -.005, -.262)], .028, mat("#26222e", .5), r, lados=12); esfera("bota", .062, (sx * .088, -.03, -.268), mat("#ff6b35", .4, verniz=.6), (1, 1.4, .62), r, 24)
    q = r.trocas = {}; q["boca_frio"], q["boca_ri"] = _boca("boca_g", 0, r, .006, .042), _boca("boca_g", 1, r, .012, .055)
    Cz, Pe, Cd = mat("#8fdcff", .55, tex="vinil", verniz=.35), mat("#ffffff", .9, tex="trico"), mat("#6cc4f2", .55, tex="vinil", verniz=.35); br = {}
    ab = lambda n, f=.62: [f + (W2 - 2 * f) * k / (n - 1) for k in range(n)]  # casaco aberto na frente: a bandeira e o rosto ficam à vista
    a = r.agasalho = vazio("agasalho", (0, 0, 0), r)
    for rx, ry, z_, m_ in ((.276, .098, .052, Cz), (.300, .110, -.004, Cd), (.306, .114, -.060, Cz), (.300, .114, -.116, Cd), (.284, .110, -.170, Cz)): tubo("gomo", [(rx * S_(t), -ry * math.cos(t), z_) for t in ab(22)], .036, m_, a, lados=14)
    for sx in (-1, 1): tubo("pelo", [(sx * .158, -.096, .088), (sx * .176, -.112, -.01), (sx * .180, -.116, -.10), (sx * .168, -.112, -.196)], .030, Pe, a, lados=12)  # a beirada de pelo de cada lado
    tubo("barra_c", [(.282 * S_(t), -.114 * math.cos(t), -.208) for t in ab(22)], .026, Pe, a, lados=12)
    for n, pts in (("bracos_ar", ((.24, -.03, .02), (.345, -.05, .02), (.372, -.07, .13))), ("bracos_puxa", ((.26, -.04, .02), (.345, -.13, -.035), (.215, -.185, -.055)))):
        v = q[n] = vazio("bracos_g", (0, 0, 0), r)
        for sx in (-1, 1): tubo("braco", [(sx * u, w, h) for u, w, h in pts], .024, mat("#26222e" if sx < 0 else "#f0364a", .5), v, lados=12); esfera("mao", .038, (sx * pts[2][0], pts[2][1], pts[2][2] + (.02 if n == "bracos_ar" else 0)), mat("#fff3df", .5), pai=v, seg=16)
        v = q[n + "_c"] = vazio("bracos_g", (0, 0, 0), r); P2 = [tuple(p + (k_ - p) * .82 for p, k_ in zip(pts[1], pts[2]))]
        for sx in (-1, 1): tubo("manga", [(sx * u, w, h) for u, w, h in (*pts[:2], *P2)], .045, Cz, v, lados=14); esfera("punho", .044, (sx * P2[0][0], P2[0][1], P2[0][2]), Pe, (1, 1, .8), v, 16)
    g = vazio("gorro_g", (0, 0, 0), r); r.mexe2 = [g] + list(q.values())
    esfera("gorro", .15, (.0, .0, .338), Cz, (1.12, .80, .70), g, 32); tubo("barra", [(.160 * math.cos(k * W2 / 24), .108 * math.sin(k * W2 / 24), .268) for k in range(24)], .032, Pe, g, True, lados=12); esfera("pompom", .050, (.0, 0, .452), Pe, pai=g, seg=18)
    r.trocas["neve_pes"] = vazio("neve_g", (0, 0, 0), r); r.mexe2.append(r.trocas["neve_pes"])
    for sx, u, w, h in ((-1, .085, -.080, .034), (1, .078, -.090, .032), (0, .11, -.030, .036), (-1.9, .035, -.05, .022), (1.8, .040, -.06, .026)): esfera("neve_pe", 1, (sx * .10, w, -.330), mat("#ffffff", .8, tex="neve"), (u, .080, h), r.trocas["neve_pes"], 20)  # a neve que os pés empurraram: pisam nela, na beira da rampa
    r.placa = r; r.area = (-.2, .2, -.30, .32)


def _belgica_neve(r, B, x, y, e):
    """a Bélgica que pisa na parte livre do Alasca: treme, solta vapor pela boca e veste um casaco azul-claro de pelo branco que fecha logo abaixo da boca. Os pés ficam em z = -.30"""
    y0 = y - .03; Pr, Br, Cl = mat("#1a1226", .2, verniz=1), mat("#ffffff", .25, verniz=1), mat("#fffaf0", .45, emite=.5); r.olhos = []
    for z, cor in zip(M["belgica_faixas"], ("#26222e", "#ffd23c", "#f0364a")): placa_mapa("faixa", z, -.05, .05, mat(cor, .45, tex="vinil", verniz=.6), r, None, e, (x, y0))
    tubo("borda", [((p[0] - x) * e, -.036, (p[1] - y0) * e) for p in _cantos(max(B, key=lambda z: len(z["p"]))["p"], .008)], .020, Cl, r, True, lados=10, passos=1)
    for sx in (-1, 1):
        esfera("olho", .066, (sx * .070, -.052, .108), Br, (1, .5, 1.12), r, 28); esfera("pupila", .033, (sx * .070, -.085, .108), Pr, (1, .4, 1.1), r, 20); esfera("brilho", .010, (sx * .070 + .010, -.099, .122), mat("#ffffff", .3, emite=1), (1, .5, 1), r, 10)
        caixa("sobr", (.085, .02, .018), (sx * .072, -.077, .192), Pr, .008, r, (0, sx * .26, 0))
        tubo("perna", [(sx * .080, 0, -.14), (sx * .0825, -.002, -.20), (sx * .085, -.005, -.262)], .028, mat("#26222e", .5), r, lados=12); esfera("bota", .062, (sx * .088, -.03, -.268), mat("#ff6b35", .4, verniz=.6), (1, 1.4, .62), r, 24)
    q = r.trocas = {"coxas": vazio("coxas", (0, 0, 0), r)}  # somem dentro do casaco: apareciam no decote
    for sx in (-1, 1): tubo("coxa", [(sx * .072, 0, .02), (sx * .076, 0, -.06), (sx * .08, 0, -.145)], .028, mat("#26222e", .5), q["coxas"], lados=12)
    q["boca_frio"], q["boca_ri"] = _boca("boca_g", 0, r, .012, .042), _boca("boca_g", 1, r, .018, .055)
    Cz, Cs, Pe, Bt = mat("#8fdcff", .6, tex="pano"), mat("#4fb2ea", .6, tex="pano"), mat("#ffffff", .9, tex="trico"), mat("#2f6fb8", .4, verniz=.6)
    a = r.agasalho = vazio("agasalho", (0, 0, 0), r); n, m = 48, 15
    # corpo do casaco: uma peça só, ombro mais alto que o decote, saia aberta; costuras rasas em vez de gomos
    def anel(k, u):
        t = k * W2 / n; c, s = math.cos(t), math.sin(t); f = (abs(c) ** 3.2 + abs(s) ** 3.2) ** (-1 / 3.2); rx, ry = (.262 + .042 * u ** 1.5) * (.90 + .10 * min(1, u / .16)), .098 + .022 * u; X, Y = rx * c * f, ry * s * f
        topo = (-.040 if s < 0 else .02) + .085 * min(1, abs(X) / .27) ** 2 if s < 0 else .03 + .01 * abs(c); g = 1 + .030 * abs(math.sin(math.pi * u * 4)) ** .5; return X * g, Y * g, topo + (-.222 - topo) * u
    malha("casaco", [anel(k, j / (m - 1)) for j in range(m) for k in range(n)], [(j * n + k, (j + 1) * n + k, (j + 1) * n + (k + 1) % n, j * n + (k + 1) % n) for j in range(m - 1) for k in range(n)], [Cz], a, True)
    forro = [(x_ * .96, y_ * .96, z_ - .012) for x_, y_, z_ in (anel(k, 0) for k in range(n))] + [(0, 0, -.040)]; malha("forro", forro, [(k, (k + 1) % n, n) for k in range(n)], [Pe], a, True)
    tubo("gola", [anel(k, 0) for k in range(0, n, 2)], .034, Pe, a, True, lados=14); tubo("barra_c", [anel(k, 1) for k in range(0, n, 2)], .030, Pe, a, True, lados=12)
    fr = lambda u, w=.004: (0, anel(36, u)[1] - w, anel(36, u)[2]); tubo("fecho", [fr(j / 8) for j in range(1, 9)], .022, Pe, a, lados=12)
    for u in (.34, .58, .82): p_ = fr(u, .024); cil("botao", .017, .014, p_, Bt, (math.pi / 2, 0, 0), a, 18)
    for sx in (-1, 1): X, Y, Z = anel(36 + sx * 6, .66); caixa("bolso", (.105, .02, .066), (sx * .150, -.126, Z), Cs, .008, a); caixa("aba", (.115, .026, .020), (sx * .150, -.130, Z + .032), Pe, .008, a)
    for nome, pts in (("bracos_ar", ((.24, -.03, .02), (.345, -.05, .02), (.372, -.07, .13))), ("bracos_puxa", ((.27, -.03, -.03), (.345, -.09, -.075), (.29, -.165, -.115)))):
        v = q[nome] = vazio("bracos_g", (0, 0, 0), r)
        for sx in (-1, 1): tubo("braco", [(sx * u, w, h) for u, w, h in pts], .024, mat("#26222e" if sx < 0 else "#f0364a", .5), v, lados=12); esfera("mao", .038, (sx * pts[2][0], pts[2][1], pts[2][2] + (.02 if nome == "bracos_ar" else 0)), mat("#fff3df", .5), pai=v, seg=16)
        v = q[nome + "_c"] = vazio("bracos_g", (0, 0, 0), r); P2 = tuple(p + (k_ - p) * .78 for p, k_ in zip(pts[1], pts[2]))
        for sx in (-1, 1): tubo("manga", [(sx * u, w, h) for u, w, h in (*pts[:2], P2)], .050, Cz, v, lados=14); esfera("punho", .048, (sx * P2[0], P2[1], P2[2]), Pe, (1, 1, .8), v, 16)
    g = vazio("gorro_g", (0, 0, 0), r); esfera("gorro", .15, (.0, .0, .338), Cz, (1.12, .80, .70), g, 32); tubo("barra", [(.160 * math.cos(k * W2 / 24), .108 * math.sin(k * W2 / 24), .268) for k in range(24)], .032, Pe, g, True, lados=12); esfera("pompom", .050, (.0, 0, .452), Pe, pai=g, seg=18)
    q["neve_pes"] = vazio("neve_g", (0, 0, 0), r)
    for sx, u, w, h in ((-1, .085, -.062, .034), (1, .078, -.068, .032), (0, .10, -.030, .034), (-1.7, .035, -.04, .022), (1.7, .040, -.05, .026)): esfera("neve_pe", 1, (sx * .10, w, -.314), mat("#ffffff", .8, tex="neve"), (u * .85, .070, h * .72), q["neve_pes"], 20)
    r.vapor = []
    for k in range(15): v = vazio("vapor", (0, 0, 0), r); esfera("bafo", 1, (0, 0, 0), mat("#ffffff", 1, alfa=.30, emite=.5, tex="liso"), (1, .7, .85), v, 18); r.vapor.append(v)
    r.mexe2 = [g] + list(q.values()) + r.vapor; r.placa = r; r.area = (-.2, .2, -.05, .22)


LAJE, LAJE_H0, LAJE_X0 = math.radians(36), -.47, .335  # inclinação da laje, latitude que encosta na neve e longitude do meio


def laje_ponto(x, h, d=0.0):
    """ponto do mapa (x, h) na laje inclinada, no espaço do objeto; d = altura acima do amarelo, na perpendicular"""
    c, s = math.cos(LAJE), math.sin(LAJE); k = h - LAJE_H0; return x - LAJE_X0, c * k - s * d, s * k + c * d + .02


def laje_neve(X, Y):
    """altura do monte de neve em que o Alasca se apoia, no espaço do objeto: rampa um dedo abaixo da laje, crista atrás, ombros macios"""
    m = lambda u: (lambda v: v * v * (3 - 2 * v))(max(0, min(1, u))); z = max(0, math.tan(LAJE) * min(Y, .84) - .040) + .02 * m((Y - .84) / .2)
    return z * (1 - m((abs(X) - .74) / .62)) * (1 - m((Y - 1.12) / .75)) + .004


def alasca_chao(r, c):
    """o Alasca deitado numa rampa de neve, base enterrada: chão em que se anda, escorrega e pousa. r.mexe2 = [Texas, neve que voa..., sombra_a, sombra_b]"""
    Ge, La, Bo, Ne = mat("#7fd6f7", .6, tex="neve"), mat("#3f8fd0", .5, tex="neve"), mat("#1f5fb0", .5), mat("#f4faff", .7, tex="neve"); vs, ts, lv, lf = [], [], [], []
    for z in M["alasca"]:
        n = len(z["p"]); b = len(vs); vs += [laje_ponto(*q) for q in z["p"]]; ts += [tuple(b + k for k in t) for t in z["t"]]
        a = len(lv); lv += [laje_ponto(*q) for q in z["p"]] + [laje_ponto(*q, -.075) for q in z["p"]]; lf += [(a + k, a + n + k, a + n + (k + 1) % n, a + (k + 1) % n) for k in range(n)]
    malha("laje", vs, ts, [Ge], r); malha("laje_l", lv, lf, [La], r); r.livre = []
    if c:  # a parte livre (Alasca menos o Texas) em ladrilhos, do Texas para fora: acende em onda
        Am = mat(c, .6, tex="neve", emite=.35)
        for q in M["livre"]:
            o = vazio("livre", (0, 0, 0), r); vs, ts = [], []
            for z in q: b = len(vs); vs += [laje_ponto(*k, .003) for k in z["p"]]; ts += [tuple(b + k for k in t) for t in z["t"]]
            malha("livre_m", vs, ts, [Am], o); r.livre.append(o)
    b = max(M["alasca"], key=lambda z: len(z["p"]))["p"]; bs = []
    for q in b:  # costa muito recortada vira um novelo de tubo: a borda pula os pontos colados
        if not bs or math.hypot(q[0] - bs[-1][0], q[1] - bs[-1][1]) > .013: bs.append(q)
    tubo("borda", [laje_ponto(x, h, .004) for x, h in _cantos(bs, .02)], .0072, Bo, r, True, lados=8, passos=1)
    nx, ny = 72, 60; gx, gy = [-1.45 + 2.9 * i / nx for i in range(nx + 1)], [-.32 + 2.24 * j / ny for j in range(ny + 1)]  # o monte: a laje sai de dentro dele
    malha("monte_neve", [(X, Y, laje_neve(X, Y)) for Y in gy for X in gx], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], [mat("#eef6ff", .6, tex="neve")], r, True)
    rd = random.Random(5)
    for x, h in _cantos(b, .055):  # neve encostada na beira que olha para a câmera
        X, Y, Z = laje_ponto(x, h)
        if h < -.09 and rd.random() < .75: q = rd.uniform(.012, .026); esfera("montinho", q, (X + rd.uniform(-.01, .01), Y - .022, laje_neve(X, Y - .022) + .002), Ne, (1.7, .8, .6), r, 12)
    g = vazio("inclina", (0, 0, 0), r); g.rotation_euler = (LAJE - math.pi / 2, 0, 0); g.location = laje_ponto(LAJE_X0, 0)
    a, x, y = M["texas_no_alasca"]; o = vazio("texas", (x - LAJE_X0, 0, y), g); gi = vazio("giro", (0, 0, 0), o); gi.rotation_euler = (0, -math.radians(a), 0); Co = mat("#8a4a26", .55, tex="pano"); r.tex0 = (x - LAJE_X0, 0, y)
    placa_mapa("fundo", M["texas"], -.026, 0, mat("#120c1c", .8), gi, Co); z = M["texas"][0]; malha("costas", [(p[0], .001, p[1]) for p in z["p"]], [tuple(t[::-1]) for t in z["t"]], [Co], gi); r.pulo = []  # costas de couro: na queda ele é visto de baixo
    tubo("borda_t", [(p[0], -.030, p[1]) for p in _cantos(M["texas"][0]["p"])], .0042, Co, gi, True, lados=8, passos=1)
    raiz_ = gi
    for k, p in enumerate(M["pecas"]):
        gi = vazio("pulo", (0, 0, 0), raiz_); r.pulo.append(gi)
        placa_mapa("pais", p["m"], -.044, -.022, mat(FIXAS[p["n"]] if p["n"] in FIXAS else CORES[(k * 7 + k // 10 * 3) % len(CORES)], .45, tex="vinil", verniz=.6), gi)
        if p["a"] > 9900:
            X, Y, lx, ly = meio(p["m"]); s = NOMES.get(p["n"], p["n"].upper()); t = min(.046, .96 * max(lx, ly) / (.68 * len(s)), .55 * min(lx, ly)); de_pe = math.radians(a) + (-math.pi if math.cos(math.radians(a)) < -.5 else 0)
            alvo = 0 if ly <= lx * 1.35 else -math.pi / 2  # o nome segue o comprido da peça, sem ficar de cabeça para baixo
            if math.cos(alvo + math.radians(-a)) < -.2: alvo += math.pi
            if t > .0125: texto("nome", s, t, (X, -.0455, Y), mat("#ffffff", .5, emite=.3), (math.pi / 2, alvo, 0), .002, gi)
    po = []
    for k in range(34): q = vazio("neve_v", (0, 0, 0), r); esfera("floco_v", 1, (0, 0, 0), mat("#ffffff", .8, tex="neve", emite=.12), (1, 1, .85), q, 12); po.append(q)
    so = []
    for k in range(3): q = vazio("sombra_l", (0, 0, 0), g); plano("sombra_p", 1, 1, (0, 0, 0), mat("#000000", 1, alfa=.62, tex="sombra"), q, (math.pi / 2, 0, 0)); so.append(q)
    r.mexe2 = [o] + po + so + r.livre + r.pulo; r.neve_v, r.sombras = po, so
    # placa ALASKA fincada na neve, atrás da laje: nunca cortada, nunca por cima de quem está nela
    q = vazio("placa_ak", (.37, .42, laje_neve(.37, .42) - .30), r); Ou = mat("#ffc23d", .4, verniz=.6)
    for sx in (-1, 1): cil("poste", .012, .64, (sx * .15, .012, .32), mat("#8a4a26", .7, tex="madeira"), pai=q, seg=12)
    caixa("et_m", (.44, .024, .125), (0, 0, .59), Ou, .012, q); caixa("et_f", (.418, .028, .103), (0, -.003, .59), mat("#0f3f3c", .5), .010, q); texto("et_t", "ALASKA", .088, (0, -.020, .59), mat("#ffffff", .5, emite=.3), prof=.005, pai=q)
    for sx in (-1, 0, 1): esfera("neve_pl", .035, (sx * .14, 0, .652), Ne, (2.2, .8, .5), q, 14)


def alasca_neve(r, c):
    """o Alasca deitado numa rampa de neve: chão em que se pisa, na mesma escala do Texas que está nele. c = cor da parte livre; r.sombras = sombras coladas na laje"""
    Ge, La, Bo, Ne = mat(c or "#7fd6f7", .6, tex="neve", emite=.35 if c else 0), mat("#3f8fd0", .5, tex="neve"), mat("#1f5fb0", .5), mat("#f4faff", .7, tex="neve"); vs, ts, lv, lf = [], [], [], []
    for z in M["alasca"]:
        n = len(z["p"]); b = len(vs); vs += [laje_ponto(*q) for q in z["p"]]; ts += [tuple(b + k for k in t) for t in z["t"]]
        a = len(lv); lv += [laje_ponto(*q) for q in z["p"]] + [laje_ponto(*q, -.075) for q in z["p"]]; lf += [(a + k, a + n + k, a + n + (k + 1) % n, a + (k + 1) % n) for k in range(n)]
    malha("laje", vs, ts, [Ge], r); malha("laje_l", lv, lf, [La], r); b = max(M["alasca"], key=lambda z: len(z["p"]))["p"]; bs = []
    for q in b:  # costa muito recortada vira um novelo de tubo: a borda pula os pontos colados
        if not bs or math.hypot(q[0] - bs[-1][0], q[1] - bs[-1][1]) > .013: bs.append(q)
    tubo("borda", [laje_ponto(x, h, .004) for x, h in _cantos(bs, .02)], .0072, Bo, r, True, lados=8, passos=1)
    nx, ny = 72, 60; gx, gy = [-1.45 + 2.9 * i / nx for i in range(nx + 1)], [-.32 + 2.24 * j / ny for j in range(ny + 1)]  # o monte: a laje sai de dentro dele
    malha("monte_neve", [(X, Y, laje_neve(X, Y)) for Y in gy for X in gx], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], [mat("#eef6ff", .6, tex="neve")], r, True)
    g = vazio("inclina", (0, 0, 0), r); g.rotation_euler = (LAJE - math.pi / 2, 0, 0); g.location = laje_ponto(LAJE_X0, 0)
    a, x, y = M["texas_no_alasca"]; o = vazio("texas", (x - LAJE_X0, 0, y), g); gi = vazio("giro", (0, 0, 0), o); gi.rotation_euler = (0, -math.radians(a), 0); Co = mat("#8a4a26", .55, tex="pano")
    placa_mapa("fundo", M["texas"], -.026, 0, mat("#120c1c", .8), gi, Co); tubo("borda_t", [(p[0], -.030, p[1]) for p in _cantos(M["texas"][0]["p"])], .0042, Co, gi, True, lados=8, passos=1)
    for k, p in enumerate(M["pecas"]): placa_mapa("pais", p["m"], -.044, -.022, mat("#3fc1a0" if p["n"] == "Qatar" else CORES[(k * 7 + k // 10 * 3) % len(CORES)], .45, tex="vinil", verniz=.6), gi)
    r.sombras = []
    for k in range(2): q = vazio("sombra_l", (0, 0, 0), g); plano("sombra_p", 1, 1, (0, 0, 0), mat("#000000", 1, alfa=.62, tex="sombra"), q, (math.pi / 2, 0, 0)); r.sombras.append(q)
    r.mexe2 = r.sombras


def alasca(r, c, nome=None):
    """o Alasca na mesma escala do Texas que cai dentro dele (com os 56 países)"""
    e = .60 / .98; Ge, La, Bo = mat(c or "#7fd6f7", .6, tex="neve", emite=.35 if c else 0), mat("#3f8fd0", .5, tex="neve"), mat("#1f5fb0", .5); placa_mapa("alasca", M["alasca"], -.01, .07, Ge, r, La, e)
    b = max(M["alasca"], key=lambda z: len(z["p"]))["p"]; tubo("borda", [(x * e, -.014, z * e) for x, z in _cantos(b, .012)], .007, Bo, r, True, lados=8, passos=1)
    a, x, y = M["texas_no_alasca"]; o = vazio("texas", (x * e, -.012, y * e), r); g = vazio("giro", (0, 0, 0), o); g.rotation_euler = (0, -math.radians(a), 0); r.pecas = [o]; Co = mat("#8a4a26", .55, tex="pano")
    placa_mapa("fundo", M["texas"], -.012, 0, mat("#120c1c", .8), g, Co, e); tubo("borda_t", [(p[0] * e, -.014, p[1] * e) for p in _cantos(M["texas"][0]["p"])], .0032, Co, g, True, lados=8, passos=1)
    for k, p in enumerate(M["pecas"]): placa_mapa("pais", p["m"], -.024, -.01, mat(CORES[(k * 7 + k // 10 * 3) % len(CORES)], .45, tex="vinil", verniz=.6), g, None, e)
    r.placa = r; r.area = (x * e - .09, x * e + .09, y * e - .04, y * e + .04)
    caixa("et_m", (.15, .02, .046), (0, -.045, .0), mat("#ffc23d", .4, verniz=.6), .006, o); caixa("et_f", (.14, .024, .036), (0, -.047, .0), mat("#0f3f3c", .5), .005, o); texto("et_t", "TEXAS", .029, (0, -.061, .0), mat("#ffffff", .5, emite=.3), prof=.003, pai=o)


def cara_alasca(r):
    """o Alasca que bate à porta: olhos e nome no corpo do mapa"""
    Br, Pr = mat("#ffffff", .25, verniz=1), mat("#1a1226", .2, verniz=1)
    for sx in (-1, 1):
        esfera("olho", .05, (.14 + sx * .058, -.03, .15), Br, (1, .5, 1.12), r, 28); esfera("pupila", .025, (.14 + sx * .058 - .008, -.055, .142), Pr, (1, .4, 1.1), r, 20); esfera("brilho", .008, (.14 + sx * .058, -.066, .154), mat("#ffffff", .3, emite=1), (1, .5, 1), r, 10)
        caixa("sobr", (.07, .02, .015), (.14 + sx * .06, -.045, .216), Pr, .006, r, (0, sx * .25, 0))
    esfera("boca", .026, (.14, -.03, .065), mat("#7a1226", .5), (1.5, .4, .8), r, 20)
    caixa("et_m", (.30, .02, .075), (.13, -.03, -.01), mat("#ffc23d", .4, verniz=.6), .01, r); caixa("et_f", (.286, .024, .061), (.13, -.032, -.01), mat("#0f3f3c", .5), .008, r); texto("et_t", "ALASKA", .048, (.13, -.046, -.01), mat("#ffffff", .5, emite=.3), prof=.003, pai=r)
    r.placa = r; r.area = (-.02, .28, -.05, .2)


def mundo(r, larg, pos):
    """mapa-múndi em relevo na parede"""
    o = vazio("mundo", pos, r)
    for k, cor in enumerate(("#f3dfae", "#f7c98a", "#e9e3b6", "#ffd9a0", "#d9e6b8")): placa_mapa("terra", M["mundo"][k::5], -.05, .02, mat(cor, .75, tex="papel"), o, mat("#b88a4a", .7), larg)
    return o


def sombra_alasca(r):
    """a sombra de algo enorme do outro lado: o contorno, escuro e vazado"""
    e = .60 / .98; placa_mapa("sombra_g", [max(M["alasca"], key=lambda z: len(z["p"]))], 0, .004, mat("#04121c", 1, alfa=.62), r, None, e, (.18, 0))

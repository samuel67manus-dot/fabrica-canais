"""Peças vivas do Mind Bugs: o holofote que persegue, a plateia que vira a cabeça, o painel de 100 rostos, o cabo que se desenha
até a nuca e a camiseta feia. Plateia e cabo ficam em metros do mundo; o resto segue a caixa de 0,6 m dos outros objetos.
Cada objeto guarda o que mexe em r.mexe2 (nós animados) e r.mente (estado)."""
import random
import numpy as np
import kit as KIT_
from kit import *

W2, S = math.pi * 2, math.sin
VIVOS = {"holofote_vivo", "plateia_viva", "painel_cem", "cabo"}
suave = lambda u: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, u)))
salta = lambda t: 0 if t <= 0 else 1 - math.exp(-11 * t) * (math.cos(17 * t) + .6 * S(17 * t))
LARANJA = "#ff7a1f"; GRANDE = 1.20  # a estampa é grande demais para a camiseta


# ------------------------------------------------------------ camiseta feia
def _adesivo(nome, pts, centro, R, sobra, m, pai, aneis=5):
    """figura estrelada (x, z) colada na curva do tronco: x vira ângulo, z escolhe o raio"""
    vs, fs, n = [], [], len(pts); cola = lambda x, z: (lambda q: (q * S(x / q), -q * math.cos(x / q), z))(R(z) + sobra)
    for k in range(aneis + 1): vs += [cola(centro[0] + (x - centro[0]) * k / aneis, centro[1] + (z - centro[1]) * k / aneis) for x, z in pts]
    for k in range(aneis): fs += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    return malha(nome, vs, fs, [m], pai, True)


def camiseta(nome, fino, raio, quad, bracos):
    """camiseta com um cantor de desenho (cabelão amarelo, sorriso, gravata): rosto inventado, sem nome. Devolve o tronco e as mangas"""
    g = vazio(nome + "_camisa", (0, 0, 0), quad); T, L, L2 = mat("#8fc21c", .85, tex="pano"), mat(LARANJA, .85, tex="pano"), mat("#ff3f9e", .85, tex="pano"); R = lambda z: raio(z) + .010
    p = [(r + .010, z) for r, z in fino if z > -.05 and z < .385]; torno(nome + "_cam", [(p[0][0] - .02, p[0][1] - .012)] + p, T, pai=g, seg=44)
    anel = lambda q, z: [(q * math.cos(a), q * math.sin(a), z) for a in [k * W2 / 14 for k in range(14)]]
    tubo(nome + "_cam_g", [(x * 1.06 + .008, y, z + .26 * x) for x, y, z in anel(.102, .366)], .026, L, g, True, lados=14); tubo(nome + "_cam_b", anel(R(p[0][1]) - .002, p[0][1]), .015, L, g, True, lados=10)
    el = lambda cx, cz, a, b, n=28: [(cx + a * math.cos(k * W2 / n), cz + b * S(k * W2 / n)) for k in range(n)]; Z_ = lambda q: (q[0] * GRANDE, .168 + (q[1] - .165) * GRANDE)
    cola = lambda n_, pts, c, so, cor, **k: _adesivo(nome + n_, [Z_(q) for q in pts], Z_(c), R, so, mat(cor, .6, tex="liso", **k), g)
    for k in [q for q in range(46) if 1.0 < q * 2.399 % W2 < W2 - 1.0]:  # bolinhas cor-de-rosa brigando com o verde, dos lados e nas costas
        z_ = -.01 + (k * .755 % 1) * .32; _adesivo(nome + "_cam_bola", [(.021 * math.cos(i * W2 / 16), z_ + .021 * S(i * W2 / 16)) for i in range(16)], (0, z_), R, .005, L2, (lambda v: (setattr(v, "rotation_euler", (0, 0, k * 2.399)), v)[1])(vazio(nome + "_gira", (0, 0, 0), g)), 2)
    raios = [(q * math.cos(k * W2 / 28), .165 + q * S(k * W2 / 28)) for k in range(28) for q in [.150 if k % 2 else .118]]; cola("_cam_sol", raios, (0, .165), .003, "#7a2fd0")
    cab = [(.116 * (1 + .10 * abs(S(k * W2 / 40 * 4.5))) * math.cos(k * W2 / 40), .188 + .092 * (1 + .12 * abs(S(k * W2 / 40 * 4.5))) * S(k * W2 / 40)) for k in range(40)]; cola("_cam_cabf", [(x * 1.07, .188 + (z - .188) * 1.08) for x, z in cab], (0, .188), .005, "#3a1466"); cola("_cam_cab", cab, (0, .188), .007, "#ffc400")
    cola("_cam_pelef", el(0, .156, .0695, .0775), (0, .156), .009, "#b8622e"); cola("_cam_pele", el(0, .158, .066, .074), (0, .158), .011, "#f7ae7c")
    cola("_cam_palet", [(-.100, .012), (-.094, .050), (-.060, .082), (0, .070), (.060, .082), (.094, .050), (.100, .012), (.05, .002), (-.05, .002)], (0, .040), .009, "#e6dcf6")
    for x in (-1, 1): cola("_cam_lapela", [(x * .004, .010), (x * .058, .084), (x * .078, .062), (x * .056, .052), (x * .064, .040)][::-x], (x * .050, .054), .013, "#ff2f6e")
    franja = [(-.070, .200), (-.045, .178), (-.015, .196), (.015, .180), (.043, .197), (.068, .191), (.074, .225), (.03, .25), (-.03, .25), (-.074, .225)]; cola("_cam_fr", franja, (0, .218), .015, "#ffc400")
    for x in (-1, 1):
        cola("_cam_olhof", el(x * .028, .165, .0190, .0235, 18), (x * .028, .165), .013, "#5a2416"); cola("_cam_olho", el(x * .028, .165, .0165, .021, 18), (x * .028, .165), .015, "#ffffff"); cola("_cam_pup", el(x * .028 + .003, .163, .009, .012, 14), (x * .028 + .003, .163), .019, "#1a1226")
        cola("_cam_boch", el(x * .046, .135, .012, .008, 14), (x * .046, .135), .015, "#ff7f86"); cola("_cam_grav", [(0, .066), (x * .034, .082), (x * .037, .066), (x * .034, .050)][::x], (x * .020, .066), .018, "#7a2fd0")
    cola("_cam_sorr", [(-.040, .132), (-.02, .128), (0, .127), (.02, .128), (.040, .132), (.03, .108), (.012, .097), (-.012, .097), (-.03, .108)], (0, .116), .015, "#8a1430"); cola("_cam_dent", [(-.034, .129), (0, .125), (.034, .129), (.026, .117), (0, .113), (-.026, .117)], (0, .121), .019, "#ffffff"); cola("_cam_no", el(0, .066, .009, .010, 14), (0, .066), .021, "#4a1a90")
    # microfone na frente da boca, na mão fechada, e duas notas: lê "cantor de show" sem nome nenhum
    d = V((.64, -.77, 0)); pf = lambda a, l: (.050 + d.x * a - d.y * l, .100 + d.y * a + d.x * l); cola("_cam_micb", [pf(0, -.010), pf(.105, -.014), pf(.105, .014), pf(0, .010)], pf(.05, 0), .024, "#1a1226"); cola("_cam_micg", el(.044, .108, .026, .026, 22), (.044, .108), .028, "#c8d0dc", emite=.15)
    for q in (-.011, 0, .011): cola("_cam_micr", [(.044 - .021, .108 + q - .0022), (.044 + .021, .108 + q - .0022), (.044 + .021, .108 + q + .0022), (.044 - .021, .108 + q + .0022)], (.044, .108 + q), .032, "#5a6078")
    cola("_cam_punho", el(*pf(.062, 0), .022, .019, 18), pf(.062, 0), .030, "#ffc59a")
    for x, z in ((-.128, .262), (.120, .268)): cola("_cam_nota", el(x - .008, z - .020, .012, .009, 14), (x - .008, z - .020), .004, "#fff4dc"); cola("_cam_haste", [(x + .001, z - .020), (x + .007, z - .020), (x + .007, z + .016), (x + .022, z + .006), (x + .022, z + .016), (x + .001, z + .030)], (x + .005, z + .012), .004, "#fff4dc")
    ms = []
    for m, L in zip(bracos, (L, L2)):  # uma manga de cada cor
        q = vazio(nome + "_manga", (0, 0, 0), m.a); torno(nome + "_mg", [(.02, -.062), (.05, -.045), (.063, -.01), (.066, .06), (.068, .135), (.058, .137)], L, pai=q, seg=24); tubo(nome + "_mg_b", [(.066 * math.cos(a), .066 * S(a), .132) for a in [k * W2 / 12 for k in range(12)]], .010, mat("#7a2fd0", .8, tex="pano"), q, True, lados=10); ms.append(q)
    return g, ms


def lampada(nome, cab, topo=.415):
    """lâmpada de vidro claro numa haste, solta do cabelo: o vidro é sempre o mesmo cinza; quem acende é o filamento e a luz de dentro (9 níveis, um por vez)"""
    g = vazio(nome + "_lamp", (0, .0, topo + .075), cab); g.scale = (1.12,) * 3; cil(nome + "_haste", .011, .13, (0, 0, -.075), mat("#dfe6f2", .25, 1), pai=g, seg=14); cil(nome + "_rosca", .036, .050, (0, 0, .0), mat("#c8d0dc", .25, 1), pai=g, seg=24)
    for z in (-.014, .004, .022): tubo(nome + "_fio", [(.038 * math.cos(a), .038 * S(a), z) for a in [k * W2 / 10 for k in range(10)]], .005, mat("#8a94a8", .3, 1), g, True, lados=8)
    vidro = [(.030, .026), (.036, .045), (.066, .085), (.084, .128), (.078, .172), (.046, .206), (0, .214)]; torno(nome + "_vidro", vidro, mat("#c9d6e4", .08, alfa=.30, verniz=1), pai=g, seg=36)
    for sx in (-1, 1): tubo(nome + "_sup", [(sx * .010, 0, .025), (sx * .014, 0, .07), (sx * .030, 0, .115)], .0035, mat("#8a94a8", .3, 1), g, lados=8)
    tubo(nome + "_brv", [(-.056, -.050, .105), (-.062, -.052, .135), (-.052, -.046, .165)], .005, mat("#ffffff", .1, emite=.6), g, lados=8)  # reflexo no vidro: apagada ela continua lendo como vidro
    ns = []
    for k in range(9):
        u = k / 8; n = vazio(nome + "_nivel", (0, 0, 0), g); tubo(nome + "_fil", [(-.030, 0, .115), (-.018, 0, .136), (-.008, 0, .112), (.004, 0, .136), (.014, 0, .112), (.030, 0, .115)], .0055 if k else .004, mat("#ffd25a" if k else "#5a6274", .4, emite=.4 + 2.8 * u if k else 0), n, lados=8)
        if k: torno(nome + "_luzd", [(r_ * .93, z) for r_, z in vidro], mat("#ffcf3a", .5, emite=.5 + 1.0 * u, alfa=round(.10 + .72 * u, 3)), pai=n, seg=28)
        ns.append(n)
    h = vazio(nome + "_halo", (0, 0, .13), g); [esfera("luz_halo", q, (0, 0, 0), mat("#ffc800", .5, emite=.75, alfa=.075), pai=h, seg=28) for q in (.13, .17, .22)]
    return g, ns, h


# ------------------------------------------------------------ holofote
def holofote_vivo(r, c):
    """refletor de palco com olho, pálpebras, abas de sobrancelha, boca e pescoço de duas juntas; -Y da cabeça é para onde ele aponta"""
    Am, Pr, Aco, Es = mat(c or "#ffb81f", .38, tex="vinil", verniz=.8), mat("#2a1c4a", .45, verniz=.6), mat("#c8d0dc", .25, 1), mat("#1a1130", .5)
    for k in range(3): a = k * W2 / 3 + .52; x, y = .19 * math.cos(a), .19 * S(a); tubo("perna_h", [(0, 0, -.12), (x * .6, y * .6, -.19), (x, y, -.262)], .020, Pr, r, lados=12); cil("roda_h", .034, .026, (x, y, -.266), mat("#ff4f8b", .4, verniz=.7), (math.pi / 2, 0, a), r, 22)
    cil("poste_h", .026, .26, (0, 0, -.04), Aco, pai=r, seg=20); esfera("junta_h", .042, (0, 0, .09), mat("#ff4f8b", .4, verniz=.7), pai=r, seg=20)
    pe = Membro("pesc", .030, .027, .20, .20, Pr, Pr, r); h = vazio("cabeca_h", (0, 0, .45), r); h.rotation_mode = "QUATERNION"; esfera("junta2_h", .044, (0, .07, -.10), mat("#ff4f8b", .4, verniz=.7), pai=h, seg=20)
    torno("lata_h", [(0, .20), (.06, .195), (.10, .165), (.118, .10), (.122, .0), (.140, -.07), (.150, -.10), (.150, -.125), (.136, -.125), (.130, -.09), (0, -.085)], Am, (0, 0, 0), (-math.pi / 2, 0, 0), h, 48)
    for y in (.05, .085, .12): tubo("aleta_h", [(.121 * math.cos(a), y, .121 * S(a)) for a in [k * W2 / 16 for k in range(16)]], .008, Pr, h, True, lados=8)
    tubo("guidao_h", [(-.10, .15, -.02), (-.11, .27, -.05), (.11, .27, -.05), (.10, .15, -.02)], .013, Aco, h, lados=10)
    cil("tampa_h", .085, .02, (0, .205, 0), Pr, (math.pi / 2, 0, 0), h, 32); cil("bocal_h", .034, .07, (0, .235, -.02), mat("#ff4f8b", .4, verniz=.7), (math.pi / 2, 0, 0), h, 24)
    for sx in (-1, 1): cil("punho_g", .021, .075, (sx * .105, .225, -.037), mat("#ff4f8b", .5, verniz=.5), (math.pi / 2 - .24, 0, 0), h, 18)
    cil("face_h", .128, .012, (0, -.092, 0), Es, (math.pi / 2, 0, 0), h, 40)
    esfera("olho_h", .088, (0, -.085, .026), mat("#fffdf2", .12, emite=.35, verniz=1), (1, .75, 1), h, 36); g = vazio("olhar_h", (0, -.085, .026), h); esfera("iris_h", .048, (0, -.052, 0), mat("#ff4f8b", .2, emite=.25, verniz=1), (1, .42, 1), g, 28); esfera("pup_h", .027, (0, -.066, 0), mat("#140a20", .1, verniz=1), (1, .4, 1), g, 22); esfera("br_h", .011, (-.018, -.075, .02), mat("#ffffff", .2, emite=1.5), (1, .5, 1), g, 12)
    ps = []; achata = vazio("olho_c", (0, -.085, .026), h); achata.scale = (1, .80, 1); Pl, Ci = mat("#ffa51e", .4, tex="vinil", verniz=.7), mat("#2a1c4a", .5)
    for sx in (1,):  # só a de cima: a de baixo com os cílios lia como um sorriso
        p = vazio("palp_h", (0, 0, 0), achata); q = torno("palp_c", [(.099 * S(a), .099 * math.cos(a)) for a in [k * math.pi / 24 for k in range(13)]], Pl, pai=p, seg=36); q.scale = (1, 1, sx)
        tubo("cilio_l", [(.100 * math.cos(a), -.100 * S(a), 0) for a in [k * math.pi / 14 for k in range(15)]], .0065, Ci, p, lados=10)
        if sx:  # vinco e cílios: de perto é pálpebra, não bola
            vinco = vazio("vinco_h", (0, 0, 0), achata); tubo("vinco", [(.099 * S(1.02) * math.cos(a), -.099 * S(1.02) * S(a), .099 * math.cos(1.02)) for a in [.5 + k * (math.pi - 1) / 10 for k in range(11)]], .0035, mat("#c9660a", .5), vinco, lados=10)
            for k in range(5): a = .62 + k * (math.pi - 1.24) / 4; tubo("cilio", [(.100 * math.cos(a), -.100 * S(a), 0), (.118 * math.cos(a), -.122 * S(a), -.010), (.128 * math.cos(a), -.136 * S(a), .004)], .0055, Ci, p, lados=8)
        ps.append(p)
    abas = []
    for sz in (1, -1): a = vazio("aba_h", (0, -.115, sz * .138), h); caixa("aba_c", (.22, .085, .014), (0, -.04, 0), Pr, .005, a); abas.append(a)
    b = vazio("boca_h", (0, -.100, -.088), h); esfera("boca_d", .040, (0, 0, 0), mat("#4a0a22", .7), (1.15, .30, 1), b, 28); tubo("labio_h", [(.046 * math.cos(a), -.002, .040 * S(a)) for a in [k * W2 / 20 for k in range(20)]], .0055, mat("#d8386f", .4, verniz=.5), b, True, lados=10)  # boca aberta é um buraco com lábio, não uma bola
    esfera("lingua_h", .024, (0, -.008, -.018), mat("#ff7a90", .5), (1.05, .30, .62), b, 18); caixa("dente_h", (.044, .006, .009), (0, -.012, .030), mat("#ffffff", .3), .003, b)
    f = vazio("facho", (0, 0, 0), r); f.rotation_mode = "QUATERNION"; vs = [((q / 8 - .5) * 2 * (.40 + .60 * k / 12), 0, k / 12) for k in range(13) for q in range(9)]; fs = [(k * 9 + q, k * 9 + q + 1, k * 9 + q + 10, k * 9 + q + 9) for k in range(12) for q in range(8)]
    uv = np.array([[(v % 9 / 8, v // 9 / 12) for v in q] for q in fs]); [setattr(KIT_.Obj("luz_facho", [KIT_._faces(vs, fs, True, 0, uv)], [mat("#ffd865", 1, emite=1.0, alfa=al_, tex="facho")], f), "scale", (w_, 1, 1)) for w_, al_ in ((1, .50), (.62, .22))]
    fr = vazio("poca", (0, 0, 0), r); vs = [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)]; KIT_.Obj("luz_poca", [KIT_._faces(vs, [(0, 1, 2, 3)], True, 0, np.array([[(0, 0), (1, 0), (1, 1), (0, 1)]]))], [mat("#ffdf8a", 1, emite=.75, alfa=.80, tex="poca")], fr)
    vd = []  # o vidro atrás do olho: a lâmpada do holofote, de acesa a apagada
    for cv, ev in (("#3a3050", 0), ("#7a4a20", .25), ("#d08a20", .7), ("#ffd23c", 1.35)): n = vazio("vidro_h", (0, 0, 0), h); cil("vidro_c", .124, .012, (0, -.096, 0), mat(cv, .3, emite=ev, verniz=.6), (math.pi / 2, 0, 0), n, 40); vd.append(n)
    r.mexe2 = [pe.a, pe.b, h, g, vinco, *ps, *abas, b, f, fr, *vd]; r.mente = dict(vinco=vinco, fraco=fr, vidro=vd, pesc=pe, cab=h, olhar=g, palp=ps, abas=abas, boca=b, facho=f, alvo=None, luz=None)


def anima_holofote(o, r, X):
    M, tl, d, mov = r.mente, X["tl"], X["d"], o.get("mov", "fica"); s = o.get("tam", 1) * X["hq"] / 3.1; pr = o.get("prof") or 0; x, y = X["chao_x"](o["x"], pr, X["wq"]), pr * 5.0; u = tl / d; q0 = o.get("q", 0); forca = 1 if o.get("andou") is None else o["andou"]
    al = X["alvo"]; alvo = al if al else V((x, -6, 1.2)); novo = X["comeco"] or M["alvo"] is None
    if mov == "corre" and al and not X["ensaio"]:  # corre atrás: a luz chega um tempo depois do corpo
        M["alvo"] = al if novo else M["alvo"] + (al - M["alvo"]) * (1 - math.exp(-1 / X["fps"] / .045)); alvo = M["alvo"]; x += .75 * alvo.x; r.rotation_euler = (0, 0, 0)
    else: r.rotation_euler = (0, 0, 0); M["alvo"] = alvo
    tr = 0
    if mov == "tranco": b_ = (tl * 1.9 + .15) % 1; tr = math.exp(-((b_ - .42) / .13) ** 2)
    r.rotation_euler = (0, -.13 * tr, 0) if mov == "tranco" else r.rotation_euler; r.location = (x - .16 * tr, y, .3 * s); r.scale = (s,) * 3; loc = V(r.location); L = lambda w: (w - loc) * (1 / s)
    lado = V(((alvo.x - x), (alvo.y - y), 0)).normalized(); boc, cst = mov == "boceja", mov == "de_costas"
    bocejo = suave((u - .46) / .20) * (1 - .55 * suave((u - .86) / .14)) if boc else 0; vira = 0; sono = 1 if boc else 0  # meio olho até "got", o bocejo abre em "bored" e a pálpebra acaba de fechar no último quadro, de frente
    cab = V((.07 * lado.x - .10 * tr, .07 * lado.y, .47 + .010 * S(tl * 5.5) + .07 * bocejo - .05 * vira)) + V((.06 * vira, 0, 0)); M["pesc"].poe(V((0, 0, .09)), cab - V((0, 0, .09)), (-lado.x + .01, -lado.y * .4 + .3, 0))
    dirl = (L(alvo) - cab).normalized(); olha = (V((X["cam_x"], -5.5, 1.5)) - (loc + cab * s)).normalized(); dirl = (dirl * .62 + olha * .5).normalized() if mov in ("mira", "corre", "boceja") else dirl  # aponta para ele sem esconder o olho da câmera
    if mov == "fica" and not o.get("mira"): dirl = V((-.45 + .35 * S(tl * 2.6), -1, -.02)).normalized()
    if mov == "tranco": dirl = V((.74 + .22 * S(tl * 23) * (.25 + tr), -.66, .05 + .75 * tr)).normalized()  # a traseira, com o cabo, fica do lado dele; o tranco puxa a lata para trás
    if boc: a_ = math.radians(4 + 2 * S(tl * 5)); dirl = V((S(a_), -math.cos(a_), .02 + .14 * bocejo - .22 * vira)).normalized()
    if cst: a_ = .16 * S(tl * 5.2); q_ = (L(alvo) - cab).normalized(); dirl = V((q_.x * math.cos(a_) - q_.y * S(a_), q_.x * S(a_) + q_.y * math.cos(a_), q_.z + .04 * S(tl * 7))).normalized()  # por trás: mira nele o tempo todo
    h = M["cab"]; h.location = cab; h.rotation_quaternion = Euler((0, 0, math.atan2(dirl.x, -dirl.y))).to_quaternion() @ Euler((-math.asin(max(-1, min(1, dirl.z))), 0, 0)).to_quaternion()
    if cst: h.rotation_quaternion = h.rotation_quaternion @ Euler((0, .62 * S(tl * 6.5), 0)).to_quaternion()  # o guidão gira como um volante, sem mão nenhuma
    frente = lambda v: cab + h.rotation_quaternion.to_matrix() @ V(v); eye = V((X["cam_x"], -5.5, 1.3)) - (loc + cab * s); cx = h.rotation_quaternion
    # a pupila puxa um pouco para a câmera: o olho lê de frente mesmo mirando para o lado
    loc_eye = Quaternion((cx.w, -cx.x, -cx.y, -cx.z)).to_matrix() @ eye.normalized(); M["olhar"].rotation_euler = (0, 0, max(-.5, min(.5, .55 * math.atan2(loc_eye.x, -loc_eye.y))) + (.35 * S(tl * 3) if mov == "fica" else 0))
    fecha = 0; pisca = 1 if (tl + .9) % 2.7 < .10 else 0
    if mov == "mira": fecha += .30 * (1 - forca)
    fecha = max(fecha, pisca if not boc else 0); meia = max((.42 + .06 * S(tl * 3)) * (1 - bocejo) + .82 * bocejo, .98 * suave((u - .80) / .16)) if boc else fecha
    M["palp"][0].rotation_euler = (math.radians(-62 + 122 * meia), 0, 0); M["olhar"].scale = (1, 1, 1) if meia < .8 else (0, 0, 0); M["vinco"].scale = (1, 1, 1) if meia > .36 else (0, 0, 0)
    M["abas"][0].rotation_euler = (.02 - .15 * tr - .5 * sono, 0, 0); M["abas"][1].rotation_euler = (.75 + .4 * bocejo, 0, 0)
    M["boca"].location = (0, -.100 - .055 * bocejo, -.088 - .012 * bocejo); M["boca"].scale = (1 + .75 * bocejo, 1.5, .22 + 1.65 * bocejo) if boc else (.8, 1, .20)
    liga = 0 if mov in ("fica", "tranco", "boceja") or not al else forca * (1 - sono)
    if liga > .02:
        p0 = frente((0, -.13, 0)); pe = X["pe"]; ex = X["escala"]; px = alvo.x if mov == "corre" else pe.x; fim = L(V((px - .22 * max(-1, min(1, x - px)), pe.y + .30, .10))); v = fim - p0; lg = v.length; ra = .66 * ex / s; q0_ = v.to_track_quat("Z", "Y")  # passa por trás do corpo: a estampa fica em cor cheia, por cima da luz
        m_ = loc + (p0 + fim) * (.5 * s); w = Quaternion((q0_.w, -q0_.x, -q0_.y, -q0_.z)).to_matrix() @ (V((X["cam_x"], -5.0, 1.6)) - m_); M["facho"].location = p0; M["facho"].rotation_quaternion = q0_ @ Euler((0, 0, math.atan2(-w.x, w.y))).to_quaternion(); M["facho"].scale = (ra, 1, lg)
        M["fraco"].location = L(V((px, pe.y + .02, .014))); M["fraco"].scale = (.62 * ex / s, .50 * ex / s, 1); ra = .215 * ex / s
        M["luz"] = (loc + p0 * s, alvo, liga, ra * s)
    else: M["facho"].scale = M["fraco"].scale = (0, 0, 0); M["luz"] = None
    ac = forca if mov in ("mira", "corre") else .30 if boc else 1; [setattr(q, "scale", (1, 1, 1) if i == round(3 * ac) else (0, 0, 0)) for i, q in enumerate(M["vidro"])]
    M["tras"] = loc + (Euler(r.rotation_euler).to_matrix() @ frente((0, .20, 0))) * s; M["tras2"] = loc + (Euler(r.rotation_euler).to_matrix() @ frente((0, .36, -.05))) * s
    M["base"] = loc + V((.10, .04, -.27)) * s


# ------------------------------------------------------------ plateia
def cabeleira(m, pai, fase):
    """cabelo com linha de verdade: alto na testa, passa atrás da orelha e desce até a nuca; de lado o rosto fica à vista"""
    na, nz = 36, 9; vs = [(0, .012, .130 + .180)]; fs = []
    for j in range(1, nz + 1):
        for i in range(na):
            a = i * W2 / na; tras = .5 + .5 * S(a); lim = .92 + .12 * abs(S(a * 3 + fase)) * (1 - tras) + .55 * tras + .62 * max(0, S(a)); t = lim * j / nz; q = .179 - (.010 if j == nz else 0); vs.append((q * S(t) * math.cos(a), .012 + q * S(t) * S(a), .130 + q * 1.03 * math.cos(t)))
    fs = [(0, 1 + i, 1 + (i + 1) % na, 1 + (i + 1) % na) for i in range(na)] + [(1 + (j - 1) * na + i, 1 + j * na + i, 1 + j * na + (i + 1) % na, 1 + (j - 1) * na + (i + 1) % na) for j in range(1, nz) for i in range(na)]
    return malha("cabelo_p", vs, fs, [m], pai, True)


def olhos_poucos(r, c):
    """plaquinha do palpite: três olhos, na mão dela"""
    caixa("pl_b", (.74, .05, .44), (0, 0, .30), mat("#ffb81f", .4, verniz=.6), .05, r); caixa("pl_f", (.66, .055, .36), (0, -.004, .30), mat("#2a1c4a", .7), .04, r); cil("pl_c", .028, .34, (0, .01, -.05), mat("#b8713e", .5, tex="madeira"), pai=r, seg=16)
    for x in (-.21, 0, .21): esfera("pl_o", .088, (x, -.03, .30), mat("#ffffff", .2, verniz=.8), (1, .35, 1.2), r, 24); esfera("pl_i", .050, (x + .012, -.056, .29), mat("#ff4f8b", .3), (1, .3, 1.1), r, 20); esfera("pl_p", .028, (x + .012, -.070, .29), mat("#140a20", .2), (1, .3, 1.1), r, 16)


def olhos_muitos(r, c):
    """a placa do palpite antigo: um monte de olhos, riscada"""
    caixa("pl_b", (.98, .05, .98), (0, .02, .52), mat("#5a34ac", .5, verniz=.5), .06, r); caixa("pl_f", (.90, .055, .90), (0, .016, .52), mat("#2a1c4a", .7), .05, r); cil("pl_c", .032, .4, (0, .03, -.10), mat("#b8713e", .5, tex="madeira"), pai=r, seg=16)
    for k in range(16): x, z = -.33 + (k % 4) * .22, .19 + (k // 4) * .22; esfera("pl_o", .078, (x, -.012, z), mat("#ffffff", .2, verniz=.8), (1, .35, 1.2), r, 20); esfera("pl_i", .040, (x, -.036, z), mat("#ff4f8b", .3), (1, .3, 1.1), r, 16); esfera("pl_p", .022, (x, -.048, z), mat("#140a20", .2), (1, .3, 1.1), r, 12)
    for sx in (-1, 1): caixa("pl_x", (.13, .05, 1.16), (0, -.075, .52), mat("#ff1f33", .4, emite=.25, verniz=.6), .03, r, (0, sx * .785, 0))


def esc(cor, e):
    """a mesma cor na penumbra"""
    if not e: return cor
    a, b = [int(cor[k:k + 2], 16) for k in (1, 3, 5)], (30, 18, 62); return "#" + "".join(f"{round(x * .15 + y * .70):02x}" for x, y in zip(a, b))


def plateia_viva(r, c, metade=0):
    """28 pessoas em 4 degraus, em metros do mundo (os degraus são do cenário). A cabeça de cada uma é um nó; a 1ª fila tem pernas e sapatos.
    metade=1: cada pessoa tem uma cópia escura, e quem para de olhar vira de costas e some na penumbra"""
    rd = random.Random(5); rs = ("#ff5a4a", "#ffb400", "#2f9fff", "#ff8fc0", "#3fc46a", "#ff7a1f", "#f4ecff", "#19c4d8"); ps = ("#f2bd94", "#c98b5e", "#8a5636", "#e8a878", "#6e4229"); cb = ("#2a1a12", "#5a3218", "#1a1226", "#c8742f", "#e8c25a")
    r.mexe2, G = [], []
    for j in range(4):
        for i in range(7 if j % 2 == 0 else 6):
            x, y, z = (i - (3 if j % 2 == 0 else 2.5)) * .60, 3.0 + j * .72, .44 + j * .42; g = vazio("pessoa", (x, y, z), r); cr, cp, ch = rd.choice(rs), rd.choice(ps), rd.choice(cb); ordem = rd.random()
            tipo, fc, pares = rd.randrange(4), rd.uniform(0, 6), []
            for e_ in (0, 1) if metade else (0,):
                g_ = vazio("copia_p", (0, 0, 0), g); R, P, H = mat(esc(cr, e_), .8, tex="pano"), mat(esc(cp, e_), .5, tex="pele", verniz=.2 * (1 - e_)), mat(esc(ch, e_), .6, verniz=.3 * (1 - e_))
                torno("corpo_p", [(0, 0), (.17, .0), (.19, .10), (.17, .24), (.10, .33), (.05, .36)], R, pai=g_, seg=26)
                for sx in (-1, 1): tubo("braco_p", [(sx * .15, 0, .24), (sx * .22, -.06, .10), (sx * .12, -.19, .06)], .042, R, g_, lados=10); esfera("mao_p", .042, (sx * .10, -.21, .06), P, pai=g_, seg=12)
                if j == 0:
                    for sx in (-1, 1): tubo("perna_p", [(sx * .08, -.05, .03), (sx * .09, -.30, .02), (sx * .09, -.31, -.18), (sx * .09, -.31, -.38)], .052, mat(esc("#3a2f6a", e_), .8, tex="pano"), g_, lados=12); esfera("sapato_p", .062, (sx * .09, -.36, -.395), mat(esc("#ffffff" if i % 2 else "#ff5a3c", e_), .4, verniz=.6), (.85, 1.5, .72), g_, 18)
                h = vazio("rosto_p", (0, 0, .37), g_); esfera("cab_p", .165, (0, 0, .13), P, (1, .96, 1.04), h, 30); esfera("nariz_p", .024, (0, -.165, .10), P, pai=h, seg=12)
                cabeleira(H, h, fc)
                if tipo == 1: esfera("coque_p", .07, (0, .05, .32), H, pai=h, seg=16)
                if tipo == 2: torno("longo_p", [(.168, .14), (.185, .04), (.18, -.08), (.13, -.14)], H, (0, .095, .05), pai=h, seg=24)
                for sx in (-1, 1): esfera("olho_p", .043, (sx * .060, -.130, .135), mat(esc("#ffffff", e_), .2, verniz=.8), (1, .8, 1.15), h, 18); esfera("pup_p", .021, (sx * .060, -.163, .133), mat("#140a20", .1, verniz=1), (1, .5, 1.1), h, 12); caixa("sob_p", (.055, .014, .014), (sx * .062, -.158, .205), H, .004, h, (0, sx * -.12, 0))
                b = vazio("boca_p", (0, -.150, .055), h); esfera("bo_p", .022, (0, 0, 0), mat("#6a1030", .5), (1, .5, 1), b, 12)
                pares.append((g_, h, b)); r.mexe2 += [g_, h, b]
            r.mexe2.append(g)
            G.append(dict(g=g, pares=pares, p=V((x, y, z)), ordem=ordem, solta=rd.choice((-1, 1)) * rd.uniform(62, 88), fase=rd.uniform(0, 6), fila=j))
    for k, q in enumerate(sorted(G, key=lambda q: q["p"].x + .001 * q["fila"] if metade else q["ordem"])): q["n"] = k  # quem vira primeiro
    r.mente = dict(gente=G, metade=metade)


def anima_plateia(o, r, X):
    G, tl, d = r.mente["gente"], X["tl"], X["d"]; r.location = (0, 0, 0); r.scale = (1, 1, 1); r.rotation_euler = (0, 0, 0); fim = 1 if o.get("andou") is None else o["andou"]; de = o["de"] if o.get("de", 1) < 1 else fim; n = len(G); a0, a1 = round(de * n), round(fim * n); q0 = o.get("q", 0)
    olho = X["ponta"] if o.get("rotulo") == "cabo" and X["ponta"] else X["pe"] or V((0, -4, 1.4))
    for q in G:
        k = q["n"]; mu = (tl - (q0 + min(.72, o.get("ate", 1)) * (k - a0) / max(1, a1 - a0)) * d + (.22 if X["ip"] == 0 else 0)) / .30 if a0 <= k < a1 else (tl - (q0 + min(.60, o.get("ate", 1)) * (a0 - 1 - k) / max(1, a0 - a1)) * d) / .30 if a1 <= k < a0 else 0
        w = salta(mu * .30) if a0 <= k < a1 else 1 - suave(mu) if a1 <= k < a0 else 1 if k < a0 else 0
        if o.get("rotulo") == "cabo": w = 1 if q["fila"] == 0 else .75
        v = olho - q["p"] - V((0, 0, .5)); ang = max(-65, min(65, math.degrees(math.atan2(v.x, -v.y)))); baixo = max(-.1, min(.55, math.atan2(-v.z, math.hypot(v.x, v.y)))) if o.get("rotulo") == "cabo" else .02
        mt = r.mente["metade"]; de_costas = (1 - w) * (118 + .6 * abs(q["solta"])) if mt else 0; q["g"].rotation_euler = (0, 0, math.radians(de_costas * (.62 if q["fila"] == 0 else 1)))
        for e_, (g_, h_, b_) in enumerate(q["pares"]): g_.scale = (1, 1, 1) if not mt or e_ == (w < .5) else (0, 0, 0); h_.rotation_euler = (baixo * w + .03 * S(tl * 2 + q["fase"]) - .16 * (1 - w), 0, math.radians(ang * w + (0 if mt else q["solta"]) * (1 - w) + 3 * S(tl * 1.7 + q["fase"]))); b_.scale = (1, 1, .35 + .9 * w)
        pulo = .05 * S(math.pi * max(0, min(1, mu))) if a0 <= k < a1 else 0
        q["g"].location = q["p"] + V((0, 0, pulo + .006 * S(tl * 3 + q["fase"])))


# ------------------------------------------------------------ painel de 100 rostos
def painel_cem(r, c):
    """a sala contada: 10 x 10 rostos, um por cento cada; aceso = olhou, apagado = nem viu"""
    caixa("moldura_c", (.665, .035, .665), (0, .03, 0), mat("#ffb81f", .4, verniz=.6), .02, r); caixa("fundo_c", (.635, .04, .635), (0, .026, 0), mat("#241645", .8, tex="pano"), .012, r); ords = list(range(100)); random.Random(12).shuffle(ords); r.mexe2, C = [], [None] * 100
    Y, Of, Br, Pr, Ri = mat("#ffd23c", .4, emite=.45, verniz=.5), mat("#54428a", .7), mat("#ffffff", .2, emite=.4), mat("#140a20", .2), mat("#8a78c0", .6)
    for k in range(100):
        x, z = -.279 + (k % 10) * .062, .279 - (k // 10) * .062; a, b = vazio("aceso", (x, -.012, z), r), vazio("apagado", (x, -.006, z), r); esfera("ca", .0275, (0, 0, 0), Y, (1, .55, 1.03), a, 20); esfera("cb", .0225, (0, 0, 0), Of, (1, .5, 1.03), b, 18)
        for sx in (-1, 1): esfera("oa", .0105, (sx * .0112, -.0135, .004), Br, (1, .5, 1.2), a, 12); esfera("pa", .0052, (sx * .0112, -.0185, .004), Pr, (1, .5, 1.1), a, 10); caixa("ob", (.011, .004, .0032), (sx * .009, -.0112, .002), Ri, .001, b)
        esfera("ba", .0055, (0, -.0148, -.014), Pr, (1, .5, 1), a, 10); r.mexe2 += [a, b]; C[ords[k]] = (a, b)
    r.mente = dict(cem=C, fila=[C[ords[q]] for q in sorted(range(100), key=lambda q: (-(q // 10), q % 10))]); r.placa = r; r.area = (-.33, .33, -.33, .33)


def anima_painel(o, r, X):
    tl, d = X["tl"], X["d"]; s = o.get("tam", 1) * X["hq"] / 3.1; pr = o.get("prof") or 0; r.location = (X["chao_x"](o["x"], pr, X["wq"]), pr * 5.0, .345 * s + max(0, (1400 - o["y"]) / 1920 * X["hq"])); r.scale = (s,) * 3; r.rotation_euler = (0, 0, math.radians(o.get("rumo") or 0))
    fim = o.get("andou") or 0; de = o["de"] if o.get("de", 1) < 1 else fim; a0, a1 = round(de * 100), round(fim * 100); q0, q1 = o.get("q", 0), min(.92, o.get("ate", 1)); 
    for k, (a, b) in enumerate(r.mente["fila"] if o.get("rotulo") == "fileiras" else r.mente["cem"]):
        if a0 <= k < a1: w = salta(tl - (q0 + (q1 - q0) * (k - a0) / (a1 - a0)) * d)
        elif a1 <= k < a0: w = 1 - suave((tl - (q0 + (q1 - q0) * (a0 - 1 - k) / (a0 - a1)) * d) / .14)
        else: w = 1 if k < a0 else 0
        a.scale = (max(0, w),) * 3 if w > .02 else (0, 0, 0); b.scale = (1, 1, 1) if w < .5 else (0, 0, 0)


# ------------------------------------------------------------ cabo
NE = 72


def cabo(r, c):
    """cabo desenhado em gomos ao longo de um caminho que muda a cada quadro, com o plugue na ponta"""
    C1, C2 = mat(c or "#22c8ff", .4, emite=.12, verniz=.7), mat("#f4fbff", .4, emite=.12, verniz=.7); r.mexe2 = []; E = []
    for k in range(NE): e = cil("gomo_c", .027, 1, (0, 0, 0), C2 if k % 6 == 0 else C1, pai=r, seg=12); e.rotation_mode = "QUATERNION"; j = esfera("no_c", .027, (0, 0, 0), C2 if k % 6 == 0 else C1, pai=r, seg=12); E.append((e, j)); r.mexe2 += [e, j]
    p = vazio("plugue", (0, 0, 0), r); p.rotation_mode = "QUATERNION"; Am, Pr, Aco = mat("#ffb81f", .4, verniz=.8), mat("#2a1c4a", .5), mat("#dfe6f2", .2, 1)
    torno("corpo_pl", [(.026, 0), (.034, .02), (.062, .05), (.066, .12), (.058, .135), (0, .135)], Am, pai=p, seg=30)
    for x in (-.026, .026): caixa("pino_pl", (.013, .02, .07), (x, 0, .165), Aco, .003, p)
    t = vazio("tomada", (0, 0, 0), r); t.rotation_mode = "QUATERNION"; cil("esp_t", .092, .022, (0, 0, 0), mat("#fff6e4", .4, verniz=.6), pai=t, seg=36); tubo("aro_t", [(.092 * math.cos(a), .092 * S(a), .0) for a in [k * W2 / 16 for k in range(16)]], .012, mat("#ff4f8b", .4, verniz=.7), t, True, lados=10)
    for x in (-.034, .034): caixa("fenda_t", (.018, .036, .006), (x, 0, -.012), mat("#1a1130", .6), .002, t)
    fs = [vazio("faisca", (0, 0, 0), r) for _ in range(7)]
    for q in fs: malha("raio_f", [(-.012, 0, 0), (.012, 0, 0), (0, 0, .12)], [(0, 1, 2)], [mat("#fff27a", .4, emite=2.4)], q); q.rotation_mode = "QUATERNION"
    cl = vazio("clarao", (0, 0, 0), r); [esfera("luz_clarao", q, (0, 0, 0), mat("#fff3a0", .5, emite=2.2, alfa=al_), pai=cl, seg=28) for q, al_ in ((.10, .55), (.19, .22), (.31, .12))]
    r.mexe2 += [p, t, cl] + fs; r.mente = dict(elos=E, plug=p, tomada=t, fais=fs, clarao=cl, flash=None, grosso=1, maos=None, ponta=None)


def _curva(ps, n=26):
    """Catmull-Rom pelos pontos"""
    r = []
    for i in range(len(ps) - 1):
        a, b, c, d = ps[max(0, i - 1)], ps[i], ps[i + 1], ps[min(len(ps) - 1, i + 2)]
        for k in range(n): u = k / n; r.append(V([.5 * (2 * b[e] + (c[e] - a[e]) * u + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * u * u + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * u ** 3) for e in range(3)]))
    return r + [V(ps[-1])]


def _traca(r, ps, u, reto=False, corre=None):
    """põe os gomos no caminho até a fração u; devolve a ponta e a direção dela"""
    c = _curva(ps) if not reto else [V(p) for p in ps]; cs = [0]
    for a, b in zip(c, c[1:]): cs.append(cs[-1] + (b - a).length)
    tot = cs[-1]; at = lambda q: (lambda i: c[i] + (c[i + 1] - c[i]) * ((q - cs[i]) / max(1e-9, cs[i + 1] - cs[i])))(min(len(c) - 2, max(0, next((k for k, v in enumerate(cs) if v > q), len(cs)) - 1)))
    fase = 0 if corre is None else corre % 6 - 6; ne = NE if corre is None else NE - 6; lim, ant = tot * max(0, min(1, u)), at(0)  # corre: as listras andam, o cabo inteiro já está lá; dr = V((0, 0, 1))
    for k, (e, j) in enumerate(r.mente["elos"]):
        q0, q1 = max(0, (k + fase) * tot / ne), (k + 1 + fase) * tot / ne
        if q0 >= lim - 1e-6 or q1 <= 1e-6: e.scale = j.scale = (0, 0, 0); continue
        p = at(min(q1, lim)); v = p - ant; l = v.length; g = r.mente["grosso"]
        if l > 1e-5: e.location = ant + v * .5; e.rotation_quaternion = v.to_track_quat("Z", "Y"); e.scale = (g, g, l); j.location = p; j.scale = (g, g, g); dr = v.normalized()
        ant = p
    r.mente["ponta"] = ant; return ant, dr


def anima_cabo(o, r, X):
    M, tl, d, via = r.mente, X["tl"], X["d"], o.get("rotulo") or "fila"; r.location = (0, 0, 0); r.scale = (1, 1, 1); u = tl / d; q0 = o.get("q", 0); k = suave((u - q0) / .72) if o.get("mov") == "enche" else 1; M["plug"].scale = M["tomada"].scale = (0, 0, 0); H, hx = X["host"], X["host_x"]; M["grosso"] = {"fila": 2.1, "porta": 1.4, "pendurado": 1.25, "tomada": 1.3}.get(via, 1.2); Z = .030 * M["grosso"]
    for f in M["fais"]: f.scale = (0, 0, 0)
    M["clarao"].scale = (0, 0, 0); M["flash"] = None
    puxa = max(0, S(tl * 8.5)) ** .7
    if via == "maos":  # esticado entre a base do holofote e as mãos; o que sobra cai no chão
        b = X["base"] or V((.9, .8, .1)); a1, a2 = V((hx + .36 - .07 * puxa, -.36, .74)), V((hx + .20 - .07 * puxa, -.38, .70)); M["maos"] = [a2, a1]; b, b2 = X["tras"] or b, X["tras2"] or b; m = (a1 + b2) * .5 - V((0, .05, .16 * (1 - puxa) + .01)); _traca(r, [b, b2, m, a1, a2, V((hx - .06, -.46, .34)), V((hx - .16, -.55, Z)), V((hx - .5, -.35, Z)), V((hx - .9, -.5, Z))], 1)
    elif via == "tomada":  # o plugue preso na parede de dentro da cabeça
        n = V((-.80, -.60, 0)); t = V((.98, .28, .84)) + n * .235; livre = not X.get("segura"); a1, a2 = V((hx + .37 - .05 * puxa, -.30, .80)), V((hx + .20 - .05 * puxa, -.33, .76)); M["maos"] = [a2, a1]; fim = t + n * .27; _traca(r, [fim, fim + n * .10 - V((0, 0, .06)), V((fim.x - .16, fim.y - .22, .30)), V((fim.x - .30, fim.y - .30, Z)), V((fim.x - .9, fim.y + .15, Z)), V((fim.x - 1.6, fim.y - .3, Z)), V((fim.x - 2.6, fim.y - .1, Z))], 1) if livre else _traca(r, [fim, (fim + a1) * .5 - V((0, 0, .05 * (1 - puxa))), a1, a2, V((hx - .08, -.46, .34)), V((hx - .2, -.5, Z)), V((hx - .8, -.3, Z))], 1); q = (n * -1).to_track_quat("Z", "Y"); M["plug"].location = fim + n * -.0; M["plug"].rotation_quaternion = q; M["plug"].scale = (1.8,) * 3; M["tomada"].location = t; M["tomada"].rotation_quaternion = q; M["tomada"].scale = (2.0,) * 3
        for i, f in enumerate(M["fais"]): a = i * W2 / 7 + int(tl * 14); f.location = t + n * .05 + V((.6 * .18 * math.cos(a), -.8 * .18 * math.cos(a), .18 * S(a))); f.rotation_quaternion = V((-.3, math.cos(a), S(a))).to_track_quat("Z", "Y"); f.scale = (0 if livre else puxa * 1.2,) * 3
    elif via == "fila": k = .3 + .7 * k; _traca(r, [V((-1.6, .55, Z)), V((-.75, .62, Z)), V((-.15, .95, Z)), V((.10, 1.5, Z)), V((-.25, 2.05, Z)), V((.35, 2.35, Z)), V((1.2, 2.15, Z)), V((2.8, 2.3, Z))], k)
    elif via == "pendurado": b = X["tras"] or V((.9, .8, 1.5)); b2 = X["tras2"] or b; _traca(r, [b, b2, V((b2.x - .10, b2.y - .12, b2.z - .30)), V((b2.x - .16 + .05 * S(tl * 4), b2.y - .18, .45)), V((b2.x - .22, b2.y - .30, Z)), V((b2.x - .75, b2.y - .62, Z)), V((b2.x - .55, b2.y - 1.25, Z)), V((b2.x - .9, b2.y - 2.2, Z)), V((b2.x - .3, b2.y - 6.5, Z))], 1)  # sai por baixo do quadro: nunca se vê a ponta
    elif via == "porta": _traca(r, [V((.05, 4.4, Z)), V((.05, 3.9, Z)), V((.02, 3.35, Z)), V((-.42, 2.5, Z)), V((.30, 1.6, Z)), V((-.22, .7, Z)), V((.16, -.4, Z)), V((-.10, -2.0, Z)), V((.05, -5.6, Z))], 1, corre=tl * 13)
    elif H and via in ("sobe", "espeta", "nuca", "solto", "atras"):
        # um cabo só, um plugue só, uma tomada só, do 1º plano em que ela aparece até o fim; via 'sobe' escala as costas, 'espeta' entra, o resto já está ligado
        T = H.raiz.matrix_basis @ H.quad.matrix_basis; C = T @ H.cab.matrix_basis; nu = C @ V((0, .205, .10)); e = H.E * X["tam_host"]; nd = ((C @ V((0, .5, .06))) - nu).normalized(); g = M["grosso"]; pe = H.raiz.location; tr = lambda q: H.raiz.matrix_basis @ V(q); ci = V((0, 0, 1))
        ch = 0 if via == "sobe" else suave((tl - q0 * d) / .13) if via == "espeta" else 1; vao = .19 + .015 * S(tl * 9) + (.05 * suave((tl - q0 * d + .22) / .2) if via == "espeta" else 0)  # recua um tico antes do bote
        fora = nu + nd * (.300 + (1 - ch) * vao) * e; lado = -1 if (o.get("x") or 540) < 540 else 1
        if via in ("sobe", "espeta"):  # da porta até o calcanhar, perna acima e costas acima, encostado; o plugue vai na ponta, sempre apontado para cima
            alto = .46 + .04; base0 = .05; zt = base0 + (alto - base0) * (suave(u / .92) if via == "sobe" else 1); fr = .030 * g / e; qz = H.quad.location.z
            def pele(z, x):  # ponto na pele das pernas ou no pano das costas, afastado só o raio do cabo (perto do plugue, o raio dele)
                af = fr + (.040 + .013 * suave((zt - .22) / .15)) * math.exp(-(max(0, zt - z) / .09) ** 2); m_ = suave((z - qz + .10) / .10); a_, b_ = tr((-.088, .020 + af, z)), T @ V((-.03, H.raio(max(-.04, z - qz)) + .012 + af, z - qz)); return a_ + (b_ - a_) * m_
            sobe_ = [pele(z, 0) for z in [zt * q / 7 for q in range(1, 8)]]; up = (T.to_3x3() @ ci).normalized(); chao_ = [V((.10, 3.7, Z)), V((-.75, 2.3, Z)), tr((.55, 1.15, 0)), tr((-.35, .62, 0)), tr((-.088, .30, 0))]; [setattr(q, "z", Z) for q in chao_]
            if via == "sobe": fora = sobe_[-1]; dir_ = up; ps = chao_ + sobe_
            else:  # levanta das costas feito cobra, mira a tomada e dá o bote
                er = suave(tl / max(.05, q0 * d - .10)); dir_ = (up * (1 - er) - nd * er).normalized(); fora = sobe_[-1] + (fora - sobe_[-1]) * er + nd * .16 * e * S(math.pi * er); ps = chao_ + sobe_[:-2] + [fora - dir_ * .20 * e - ci * .05 * e * er, fora - dir_ * .07 * e, fora]
        elif via == "nuca": sy = 1 if tr((0, 1, 0)).y > pe.y + .3 * e else -1; ps = [V((pe.x + lado * 5.0, pe.y + .9 * sy, Z)), V((pe.x + lado * 1.6, pe.y + .75 * sy, Z)), V((pe.x + lado * .5, pe.y + .95 * sy, Z)), tr((0, .66, .05 / e)), tr((0, .56, .42)), fora + nd * .20 * e - ci * .10 * e, fora + nd * .07 * e, fora]  # desce atrás do corpo e sai do quadro
        elif via == "atras": b = X["tras"] or V((1.2, 1, .1)); ps = [b, X["tras2"] or b, V((b.x + .10, b.y - .10, .5)), V((b.x + .02, b.y - .55, Z)), V((b.x - .25, pe.y - .15, Z)), V((pe.x + .42, pe.y - .62, Z)), V((pe.x + .06, pe.y - .60, .16)), V((pe.x - .02, pe.y - .50, .62 * e)), fora + nd * .20 * e - ci * .10 * e, fora + nd * .07 * e, fora]
        else: b = X["tras"] or V((1.2, 1, .1)); ps = [b, X["tras2"] or b, V((b.x + .05, b.y + .12, Z + .25)), V((b.x - .10, b.y + .10, Z)), V((pe.x + .55, pe.y + .95, Z)), tr((.02, .70, .05 / e)), tr((0, .58, .42)), fora + nd * .20 * e - ci * .10 * e, fora + nd * .07 * e, fora]  # sempre por trás do corpo
        pt_, dr = _traca(r, ps, 1); ei = dir_ if via in ("sobe", "espeta") else nd * -1; M["plug"].location = pt_; M["plug"].rotation_quaternion = ei.to_track_quat("Z", "Y"); M["plug"].scale = (e * 1.7,) * 3
        M["tomada"].location = nu + nd * .030 * e; M["tomada"].rotation_quaternion = (nd * -1).to_track_quat("Z", "Y"); M["tomada"].scale = (e * 1.3,) * 3
        if via == "espeta" or o.get("estrago"):
            if via == "espeta":
                q_ = tl - (q0 * d + .08); M["flash"] = (nu + nd * .10 * e, 0 if q_ < 0 else math.exp(-5.5 * q_), 0 if q_ < 0 else math.exp(-.9 * q_))
                if q_ >= 0: M["clarao"].location = nu + nd * .08 * e; M["clarao"].scale = (e * 1.5 * math.exp(-4.5 * q_) * (.9 + .1 * S(tl * 60)),) * 3
            la = nd.cross(ci).normalized(); dt = tl - (q0 * d + .09 if via == "espeta" else -.25)
            for i, f in enumerate(M["fais"]): a = i * W2 / 7 + int(tl * 14) * .7; v = la * math.cos(a) + ci * S(a) + nd * .35; g_ = max(0, 1 - dt / .55) if dt > 0 else 0; f.location = nu + nd * .06 * e + v * .13 * e; f.rotation_quaternion = v.to_track_quat("Z", "Y"); f.scale = (2.4 * g_ * (.65 + .35 * S(i * 2 + tl * 40)),) * 3


ANIMA = {"holofote_vivo": anima_holofote, "plateia_viva": anima_plateia, "painel_cem": anima_painel, "cabo": anima_cabo}

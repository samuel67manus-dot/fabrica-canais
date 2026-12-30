"""Price Time Machine: cofre orgulhoso, carrinho com compras em peças, etiqueta que vira, nota de $100 inventada (sem desenho de cédula real),
cão de guarda, livro de 1494, conta do 72, crachá e pistola de preço. Mesma caixa de 0,6 m dos outros objetos, base em z=-0,3."""
from kit import *
W2 = math.pi * 2
Vz = lambda c, v=.6: mat(c, .42, tex="vinil", verniz=v)
BR, PR = lambda: mat("#ffffff", .25, verniz=1), lambda: mat("#1a1226", .2, verniz=1)


def olhos(r, x0, y, z, abre=.06, q=.045, sobr=None, dx=0, fechado=False):
    """par de olhos de vinil; sobr: inclinação da sobrancelha (+ = bravo, - = mole); fechado: arcos de quem dorme em paz"""
    for sx in (-1, 1):
        x = x0 + sx * abre
        if fechado: tubo("palpebra", [(x - q * .9, y - .012, z + .012), (x, y - .018, z - q * .5), (x + q * .9, y - .012, z + .012)], q * .2, PR(), r, lados=10); continue
        esfera("olho", q, (x, y, z), BR(), (1, .5, 1.12), r, 28); esfera("pupila", q * .5, (x + dx, y - q * .5, z - q * .1), PR(), (1, .4, 1.1), r, 20); esfera("brilho", q * .16, (x + dx + q * .2, y - q * .72, z + q * .16), mat("#ffffff", .3, emite=1), (1, .5, 1), r, 10)
        if sobr is not None: caixa("sobr", (q * 1.7, .022, q * .38), (x, y - .02, z + q * 1.6), PR(), .007, r, (0, sx * sobr, 0))


def cofre(r, c, estrago=0):
    """cofre com cara, segredo dourado de nariz e visor na barriga, onde a nota de $100 aparece. estrago (soma): 1 = a nota no travesseiro (porta aberta), 2 = entediado, 4 = assustado, 8 = teia e poeira; sem 2 nem 4 ele é orgulhoso"""
    dentro, tedio, medo = estrago & 1, estrago & 2, estrago & 4
    Co, Cl, Ou, Ac, Es = Vz(c or "#2f7fd0"), Vz("#58a6f0"), mat("#ffc23d", .3, .35, verniz=.7), mat("#d4dbe8", .22, 1), mat("#1c1838", .8)
    for x in (-1, 1): caixa("lado", (.045, .40, .54), (x * .2375, .02, .02), Co, .018, r); caixa("pe", (.11, .16, .06), (x * .17, -.06, -.272), Ou, .02, r)
    for z in (-1, 1): caixa("tampa", (.52, .40, .045), (0, .02, .02 + z * .2475), Co, .018, r)
    caixa("costas", (.5, .04, .52), (0, .20, .02), Co, .01, r); caixa("forro", (.44, .01, .46), (0, .172, .02), mat("#ffdf8a", .7, emite=.55), 0, r)
    for x in (-1, 1): caixa("forro_l", (.008, .33, .46), (x * .212, .0, .02), mat("#c98a2e", .7, emite=.12), 0, r)
    caixa("forro_b", (.43, .33, .008), (0, .0, -.202), mat("#c98a2e", .7, emite=.12), 0, r)
    for x in (-1, 1):
        for z in (-1, 1): esfera("rebite", .018, (x * .225, -.182, .02 + z * .235), Ac, pai=r, seg=14)
    for x in (-1, 1):  # mãos na cintura
        tubo("braco", [(x * .255, -.03, .10), (x * .36, -.06, .02), (x * .275, -.15, -.09)], .024, Cl, r, lados=14); esfera("punho", .042, (x * .268, -.165, -.10), Ou, pai=r, seg=20)
    if dentro:
        n = vazio("nota_d", (0, -.02, -.02), r); n.scale = (.70,) * 3; nota100(n, None); caixa("almofada", (.40, .24, .07), (0, .02, -.165), mat("#e0445e", .85, tex="pano"), .03, r)
        for a in range(8): caixa("raio", (.012, .004, .10), (.17 * math.sin(a * W2 / 8), .165, .03 + .17 * math.cos(a * W2 / 8)), mat("#fff6cf", .5, emite=1.0), .003, r, (0, a * W2 / 8, 0))
    f = vazio("folha", (-.215, -.19, .02), r); f.rotation_mode = "XYZ"; r.folha = f; X = .215
    caixa("chapa", (.43, .05, .45), (X, 0, 0), Co, .018, f); caixa("chapa_c", (.37, .02, .39), (X, -.025, 0), Cl, .014, f); caixa("avesso", (.37, .012, .39), (X, .028, 0), Ac, .01, f)
    for z in (-.13, .13): cil("dobradica", .018, .09, (.0, -.02, z), Ac, pai=f, seg=16)
    zo = .112; olhos(f, X, -.036, zo, .078, .058 if medo else .052, .42 if medo else .02 if tedio else -.30, dx=0 if medo else -.014 if tedio else .006)
    for sx in (-1, 1):
        if not medo: p = torno("palp", [(.056 * math.sin(a), .056 * math.cos(a)) for a in [k * math.pi / 20 for k in range(9)]], Co, (X + sx * .078, -.036, zo + .002), pai=f, seg=24); p.rotation_euler = (.42 if tedio else -.25, 0, 0); p.scale = (1, .62, 1.12)
    if medo: [esfera("suor", .015, (X + x, -.045, z), mat("#bfeaff", .1, verniz=1), (.8, .5, 1.5), f, 14) for x, z in ((-.165, .165), (.168, .125), (-.170, .03))]
    vz = -.142; caixa("visor_m", (.27, .022, .125), (X, -.036, vz), Ou, .016, f); caixa("visor_f", (.24, .024, .098), (X, -.040, vz), mat("#fff0b0", .6, emite=.7), .008, f)
    caixa("visor_n", (.185, .010, .078), (X, -.054, vz), mat("#2b9152", .6, tex="papel"), .004, f); texto("visor_t", "$100", .062, (X, -.061, vz), mat("#f7fff2", .45, emite=.35), prof=.004, pai=f)
    g = vazio("segredo", (X, -.045, .022), f); g.scale = (.72,) * 3; r.mexe2 = [g]
    cil("disco", .062, .03, (0, 0, 0), Ou, (math.pi / 2, 0, 0), g, 40); cil("disco2", .040, .045, (0, 0, 0), Ac, (math.pi / 2, 0, 0), g, 32); caixa("risco", (.010, .012, .032), (0, -.026, .018), mat("#e8413c", .4), .003, g)
    for k in range(12): caixa("marca", (.006, .006, .014), (.052 * math.sin(k * W2 / 12), -.017, .052 * math.cos(k * W2 / 12)), Es, 0, g, (0, k * W2 / 12, 0))
    if medo: tubo("boca", [(X - .075, -.038, -.060), (X - .045, -.042, -.036), (X - .015, -.042, -.060), (X + .015, -.042, -.036), (X + .045, -.042, -.060), (X + .075, -.038, -.036)], .010, PR(), f, lados=12)
    elif tedio: tubo("boca", [(X - .055, -.038, -.050), (X, -.042, -.047), (X + .055, -.038, -.054)], .010, PR(), f, lados=12)
    else: tubo("boca", [(X - .085, -.036, -.032), (X - .04, -.042, -.056), (X + .03, -.042, -.054), (X + .095, -.036, -.010)], .0105, PR(), f, lados=12); tubo("covinha", [(X + .085, -.038, .004), (X + .105, -.038, -.006), (X + .112, -.036, -.024)], .007, PR(), f, lados=10)
    if estrago & 8: teia(r)
    caixa("trinco_b", (.034, .05, .10), (.392, -.04, -.035), Ac, .010, f); cil("trinco", .015, .17, (.392, -.085, .02), Ou, (0, .10, 0), f, 18); esfera("trinco_p", .024, (.400, -.087, .105), mat("#e8413c", .35, verniz=.8), pai=f, seg=18)
    r.placa = r; r.area = (-.2, .2, -.15, .22)


def teia(r):
    """anos parado: teia de aranha do canto de cima até a parede de ar ao lado, poeira grossa na tampa"""
    Br = mat("#ffffff", .7, emite=.35); c = (-.245, -.20, .285)
    for sx, l in ((1, .34), (-1, .22)):
        cx = sx * .255; ps = [(cx - sx * l * math.sin(a), -.205, .285 - l * 1.05 * math.cos(a)) for a in (.02, .42, .82, 1.22, 1.56)]
        for q in ps: tubo("teia", [(cx, -.205, .285), q], .0035, Br, r, lados=6, passos=1)
        for k in (.35, .62, .9):
            pt = [tuple(a + (b - a) * k for a, b in zip((cx, -.205, .285), q)) for q in ps]
            for a, b in zip(pt, pt[1:]): m = tuple((x + y) / 2 * .97 + z * .03 for x, y, z in zip(a, b, (cx, -.205, .285))); tubo("teia", [a, m, b], .003, Br, r, lados=6, passos=2)
    esfera("aranha", .022, (.135, -.222, .10), PR(), pai=r, seg=16); tubo("teia", [(.135, -.215, .285), (.135, -.222, .11)], .003, Br, r, lados=6, passos=1)
    for k in range(6): a = k * W2 / 6 + .3; tubo("pata_a", [(.135, -.222, .10), (.135 + .034 * math.cos(a), -.228, .115 + .026 * math.sin(a)), (.135 + .046 * math.cos(a), -.222, .092 + .04 * math.sin(a))], .0035, PR(), r, lados=6)
    Po = mat("#e8dcc8", 1, tex="pano")
    for k in range(9): esfera("po", .05 + .012 * (k % 3), (-.21 + k * .0525, -.06 + .06 * (k % 3), .292), Po, (1.2, 1.2, .32), r, 14)


def _fio(o, z):
    """linha com etiqueta amarela: é assim que o preço leva cada compra embora (aparece só enquanto a peça sobe)"""
    f = vazio("isca", (0, 0, 0), o); f.scale = (0, 0, 0); g = vazio("tq", (.0, -.05, z + .07), f); g.rotation_euler = (0, .18, 0)
    caixa("tq_c", (.19, .016, .10), (0, 0, 0), Vz("#ffd23c"), .014, g); texto("tq_t", "+$1", .078, (0, -.010, 0), mat("#d3122e", .5), prof=.004, pai=g); return f


def leite(o):
    caixa("leite", (.115, .10, .19), (0, 0, .095), mat("#ffffff", .35, verniz=.6), .008, o); vs = [(-.057, -.05, .19), (.057, -.05, .19), (.057, .05, .19), (-.057, .05, .19), (-.057, 0, .245), (.057, 0, .245)]; malha("bico", vs, [(0, 1, 5, 4), (2, 3, 4, 5)], [Vz("#3aa0e0")], o); malha("bico_l", vs, [(0, 4, 3), (1, 2, 5)], [mat("#ffffff", .4)], o); caixa("crista", (.115, .012, .028), (0, 0, .256), Vz("#3aa0e0"), .004, o); caixa("onda", (.119, .104, .06), (0, 0, .035), Vz("#3aa0e0"), .006, o); texto("t_l", "MILK", .046, (0, -.054, .115), mat("#1f5fb0", .5), prof=.003, pai=o)


def ovos(o):
    caixa("caixa_o", (.215, .11, .05), (0, 0, .025), mat("#7fb6d9", .9, tex="papel"), .012, o); [esfera("ovo", .029, (-.075 + k % 4 * .05, -.026 + k // 4 * .052, .062), mat("#fff3e0", .35, verniz=.5), (1, 1, 1.3), o, 20) for k in range(8)]; texto("t_o", "EGGS", .042, (0, -.057, .025), mat("#ffffff", .5, emite=.2), prof=.003, pai=o)


def compras(r, c, sinal=None):
    """sinal "100%>86%|YEAR 5": placa presa no carrinho, que vira quando a compra sai (r.sinal). carrinho de arame e 16 compras soltas em r.pecas: as 3 primeiras, no fundo, são o que sobra no fim; saem de trás para a frente (leite, ovos, banana, pães, salgadinho, melancia...)"""
    Ar = mat("#dfe6f2", .22, 1); V_ = c or "#e8413c"; modelo("carrinho", r, cores=dict(aro=V_, pega=V_))  # cesto, chassi, garfos e rodas: maquete/modelos/carrinho.sculta
    r.pecas, r.nomes, r.mexe2, r.linhas = [], [], [], []; Li = mat("#ffffff", .6, emite=.5)
    for k in range(13): n = vazio("fio_p", (0, 0, 0), r); n.rotation_mode = "QUATERNION"; n.scale = (0, 0, 0); cil("linha", .0045, 1, (0, 0, .5), Li, pai=n, seg=8); r.linhas.append(n)  # linha esticada da isca até a vara (ou a janela)
    if sinal:
        de_, ano = (sinal.split("|") + [""])[:2]; a, b = (de_.split(">") + [de_])[:2]; g = vazio("sinal", (.01, -.205, -.045), r); r.sinal = g; [tubo("arame_s", [(.01 + x, -.172, .06), (.01 + x, -.205, .045)], .006, Ar, r, lados=8, passos=1) for x in (-.14, .14)]
        for lado, t, fundo in ((0, a, "#1f7a4a"), (1, b, "#d3122e" if b != a else "#1f7a4a")):
            f = vazio("sinal_f", (0, 0, 0), g); f.rotation_euler = (0, 0, math.pi * lado); caixa("sinal_m", (.42, .014, .215), (0, -.008, 0), Vz("#ffc23d"), .016, f); caixa("sinal_c", (.392, .016, .187), (0, -.012, 0), Vz(fundo), .012, f)
            texto("et_t", t, min(.135, .36 / (.62 * len(t))), (0, -.023, .030), mat("#ffffff", .45, emite=.35), prof=.010, pai=f); ano and texto("et_u", ano, .052, (0, -.023, -.050), mat("#ffe08a", .5, emite=.3), prof=.005, pai=f)
    r.altos = []
    def nova(nome, x, y, z, h): o = vazio("peca", (x, y, z), r); r.altos.append(h + .10); r.pecas.append(o); r.nomes.append(nome); r.mexe2.append(_fio(o, h)); return o
    Pa = lambda c: mat(c, .7, tex="papel")
    # as que ficam primeiro; quem some primeiro vem por último
    o = nova("box", -.19, .07, -.11, .16); caixa("cx", (.10, .11, .16), (0, 0, .08), Pa("#8a5ad0"), .008, o)
    o = nova("apple", -.075, -.08, -.11, .12); [esfera("maca", .040, (x, y, z), Vz("#ff4a4a"), pai=o, seg=22) for x, y, z in ((-.03, 0, .04), (.045, -.01, .04), (.008, .0, .100))]
    o = nova("jar", .06, -.08, -.11, .14); cil("pote", .046, .11, (0, 0, .055), Vz("#ff9a2e"), pai=o, seg=28); cil("tpp", .047, .026, (0, 0, .122), Vz("#ffffff"), pai=o, seg=28)
    o = nova("lettuce", .165, -.06, -.11, .14); [esfera("folha_a", .062, (.012 * math.sin(k * 2.1), .012 * math.cos(k * 2.1), .06 + .008 * k), mat("#5fcf5a" if k % 2 else "#3fb24a", .7), (1, 1, .8 + .1 * (k % 2)), o, 14) for k in range(5)]
    o = nova("can", -.185, -.075, -.11, .13); cil("lata", .043, .125, (0, 0, .063), Vz("#e8413c"), pai=o, seg=28); cil("rot", .044, .05, (0, 0, .063), Pa("#fff6e4"), pai=o, seg=28); cil("tp", .040, .008, (0, 0, .128), Ar, pai=o, seg=28)
    o = nova("flour", .06, .07, -.11, .17); caixa("farinha", (.22, .10, .165), (0, 0, .083), Pa("#f6e2bb"), .02, o); caixa("faixa_f", (.224, .104, .05), (0, 0, .09), Pa("#3aa0e0"), .01, o)
    o = nova("cereal", -.115, .065, .045, .25); caixa("cer", (.15, .065, .245), (0, 0, .123), Pa("#ff8a3c"), .008, o); texto("t_c", "CEREAL", .036, (0, -.0365, .165), mat("#c0321a", .5), prof=.003, pai=o); caixa("cer_f", (.12, .070, .08), (0, 0, .165), Pa("#ffe08a"), .005, o); cil("tigela", .04, .07, (0, 0, .07), Vz("#ffffff"), (math.pi / 2, 0, 0), o, 28)
    o = nova("juice", .215, .05, .035, .27); torno("suco", [(0, 0), (.044, 0), (.047, .02), (.047, .15), (.020, .20), (.020, .235), (0, .235)], Vz("#ffb02e", .9), pai=o, seg=28); cil("tpj", .023, .03, (0, 0, .245), Vz("#2f9a50"), pai=o, seg=20)
    o = nova("cheese", .20, -.085, .035, .12); vs = [(-.075, y, z) for y in (-.045, .045) for z in (0, .10)] + [(.085, y, z) for y in (-.012, .012) for z in (0, .10)]; malha("queijo", vs, [(0, 4, 5, 1), (2, 3, 7, 6), (0, 1, 3, 2), (4, 6, 7, 5), (1, 5, 7, 3), (0, 2, 6, 4)], [Vz("#ffd23c")], o); [esfera("furo", q, (x, -.036 + .010 * (x > 0), z), mat("#e0a020", .7), (1, .3, 1), o, 14) for x, z, q in ((-.04, .06, .015), (.0, .03, .011), (.02, .07, .010))]
    o = nova("bread", .055, .055, .06, .18); caixa("pao", (.20, .10, .11), (0, 0, .055), mat("#c98540", .75), .03, o); [esfera("topo", .058, (x, 0, .115), mat("#d99a50", .7), (.75, .95, .85), o, 20) for x in (-.07, -.023, .023, .07)]
    o = nova("melon", -.02, .02, .19, .20); esfera("melancia", .095, (0, 0, .09), Vz("#2f9a50"), (1.35, 1, 1), o, 30); [tubo("lista_m", [(-.120, 0, .09), (-.07, -.082 * math.cos(a), .09 + .082 * math.sin(a)), (0, -.097 * math.cos(a), .09 + .097 * math.sin(a)), (.07, -.082 * math.cos(a), .09 + .082 * math.sin(a)), (.120, 0, .09)], .008, Vz("#8fe08a"), o, lados=8) for a in (-.7, 0, .7, 1.4, 2.1)]
    o = nova("chips", -.215, .01, .22, .24); caixa("saco", (.15, .075, .20), (0, 0, .10), Vz("#e8413c"), .03, o); esfera("bola_c", .045, (0, -.034, .10), Vz("#ffd23c"), (1, .3, 1), o, 20); [caixa("dente_s", (.15, .012, .022), (0, 0, z), Vz("#ffd23c"), .003, o) for z in (.012, .19)]
    o = nova("bags", .22, .06, .17, .36); [(lambda b: (setattr(b, "rotation_euler", (0, g, 0)), esfera("bg", .036, (0, 0, .16), mat("#d99a50", .7), (1, 1, 5.2), b, 20), [caixa("corte_b", (.05, .01, .010), (0, -.036, .06 + .07 * j), mat("#fff0d2", .8), .003, b, (0, .5, 0)) for j in range(4)]))(vazio("bague", (x, y, 0), o)) for x, y, g in ((-.02, .02, -.10), (.045, -.01, .16))]
    o = nova("banana", .12, -.06, .20, .14); [tubo("bn", [(-.095, y, .07 + .012 * k), (-.04, y - .012, .025 + .012 * k), (.04, y - .012, .025 + .012 * k), (.095, y, .075 + .012 * k)], .026, Vz("#ffe03c"), o, lados=14, fim=.6) for k, y in enumerate((-.03, .01, .05))]
    o = nova("eggs", .035, -.085, .045, .10); ovos(o)
    o = nova("milk", -.165, -.085, .035, .27); leite(o)

def nota100(r, c):
    """nota inventada: verde lisa, moldura clara, $100 grande e carinha de quem dorme em paz; não copia desenho nem rosto de cédula nenhuma"""
    V = c or "#37a862"; caixa("nota", (.60, .022, .36), (0, 0, 0), mat(V, .6, tex="papel"), .008, r); caixa("filete", (.55, .026, .31), (0, 0, 0), mat("#c9f2d2", .6, tex="papel"), .008, r); caixa("campo", (.52, .030, .28), (0, 0, 0), mat("#2b9152", .6, tex="papel"), .008, r)
    texto("cem", "$100", .205, (0, -.022, -.042), mat("#f7fff2", .45, emite=.30), prof=.010, pai=r); olhos(r, 0, -.018, .092, .05, .030, fechado=True); tubo("sorriso", [(-.03, -.022, .073), (0, -.026, .058), (.03, -.022, .073)], .0055, PR(), r, lados=8)
    for sx in (-1, 1): esfera("bochecha", .018, (sx * .105, -.016, .075), mat("#ff9a9a", .6), (1.2, .3, .9), r, 16); esfera("estrela", .022, (sx * .215, -.015, .092), mat("#ffd23c", .4, verniz=.6), (1, .4, 1), r, 18)


def preco(r, c, s=None, estrago=0):
    """etiqueta num pedestal que vira de um preço para outro: rótulo "$1>$2" (frente > verso); r.mexe2[0] é a parte que gira"""
    a, b = ((s or "$1>$2").split(">") + [""])[:2]; b = b or a; Ac = mat("#d4dbe8", .22, 1); base = b != a or a in ("$1", "$1.00")  # preço do começo é amarelo; vermelho só depois que subiu
    modelo("preco", r, ("base", "poste", "anel"))
    g = vazio("vira", (0, 0, .06), r); r.mexe2 = [g]
    modelo("preco", g, ("borda",), pos=(0, 0, -.06))  # placa com furo de verdade, borda dourada arredondada e ilhós: maquete/modelos/preco.sculta
    for lado, t, fundo, tinta in ((0, a, "#ffd23c" if base else "#f0364a", "#231a3a" if base else "#ffffff"), (1, b, "#f0364a", "#ffffff")):
        f = vazio("face", (0, 0, 0), g); f.rotation_euler = (0, 0, math.pi * lado); modelo("preco", f, ("frente", "filete", "ilhos"), pos=(0, 0, -.06), cores=dict(frente=fundo, filete=tinta))
        texto("et_t", t, min(.27, .46 / (.60 * len(t))), (0, -.030, -.035), mat(tinta, .4, emite=.12 if lado else 0), prof=.010, pai=f)
    if estrago:  # a outra ponta da linha: ela desce do alto até o ilhós, com o leite roubado escorregando nela
        A, B = (-1.7, .02, 1.75), (0, -.01, .33); tubo("linha_e", [A, B], .006, mat("#ffffff", .6, emite=.5), r, lados=8, passos=1); esfera("no_e", .022, B, mat("#ffffff", .6), pai=r, seg=14); m = vazio("roubo", (-.5, 0, .5), r); m.scale = (1.15,) * 3; q_ = vazio("roubo_p", (0, 0, -.30), m); (leite if estrago == 1 else ovos)(q_); r.mexe2.append(m)
    r.placa = r; r.area = (-.28, .28, -.13, .27)


def cao(r, c, dorme=0):
    """cão de guarda com coleira de pinos; dorme=1: deitado, olhos fechados. r.mexe2 = cabeça, rabo"""
    P, Cl, Es, Rx = mat(c or "#c9803a", .9, tex="trico"), mat("#ffe6c4", .9, tex="trico"), mat("#5a3218", .85, tex="trico"), Vz("#e8413c")
    if dorme:
        esfera("corpo", .16, (.07, .04, -.17), P, (1.35, .95, .80), r, 32); esfera("anca", .11, (.20, -.02, -.19), P, (1, .9, .95), r, 24); [esfera("pata", .045, (x, -.16, -.262), Cl, (1, 1.5, .8), r, 18) for x in (-.22, -.10, .19)]; H = vazio("cabeca_c", (-.15, -.10, -.14), r)
        R = vazio("rabo", (.27, .02, -.20), r); tubo("rabo_t", [(0, 0, 0), (.05, -.05, -.02), (.05, -.12, -.05)], .026, P, R, lados=12, fim=.6)
    else:
        esfera("corpo", .15, (0, .06, -.10), P, (.95, .95, 1.25), r, 32); esfera("peito", .11, (0, -.045, -.06), Cl, (.8, .6, 1.2), r, 26); [esfera("anca", .09, (x, .05, -.21), P, (1, 1.15, .95), r, 24) for x in (-.12, .12)]
        for x in (-.075, .075): tubo("pata_f", [(x, -.07, -.05), (x, -.10, -.16), (x, -.10, -.26)], .038, P, r, lados=14); esfera("pe_c", .046, (x, -.125, -.272), Cl, (1, 1.35, .62), r, 18)
        H = vazio("cabeca_c", (0, -.05, .15), r); R = vazio("rabo", (.03, .19, -.20), r); tubo("rabo_t", [(0, 0, 0), (.10, .04, .06), (.16, .03, .17)], .028, P, R, lados=12, fim=.55)
    esfera("cranio", .13, (0, 0, 0), P, (1.05, .95, .98), H, 32); esfera("focinho", .075, (0, -.115, -.035), Cl, (1.1, .95, .8), H, 26); esfera("nariz_c", .028, (0, -.185, -.008), PR(), (1.25, .8, .9), H, 20)
    for x in (-1, 1): tubo("orelha", [(x * .09, .0, .10), (x * .155, -.02, .09), (x * .175, -.035, -.02)], .036, Es, H, lados=14); 
    tubo("boca_c", [(-.045, -.172, -.055), (-.02, -.186, -.068), (0, -.187, -.055), (.02, -.186, -.068), (.045, -.172, -.055)], .0065, PR(), H, lados=8)
    olhos(H, 0, -.108, .042, .052, .030, .32, fechado=bool(dorme))
    if not dorme: [cil("presa_c", .010, .03, (x * .032, -.175, -.078), mat("#ffffff", .3), (math.pi, 0, 0), H, 12, .001) for x in (-1, 1)]
    q = [(.112 * math.cos(k * W2 / 16), .012 + .105 * math.sin(k * W2 / 16), -.108) for k in range(16)]; k0 = vazio("coleira", (0, 0, 0), H); tubo("col", q, .019, Rx, k0, True, lados=12)
    for k in range(8): x, y, z = q[k * 2]; e = cil("pino_c", .014, .04, (x * 1.22, .012 + (y - .012) * 1.22, z), mat("#e8ecf4", .2, 1), (0, math.pi / 2, k * W2 / 8), k0, 12, .001)
    esfera("medalha_c", .03, (0, -.125, -.142), mat("#ffc23d", .3, .4, verniz=.7), (1, .4, 1), H, 18); r.mexe2 = [H, R]


def livro_1494(r, c):
    """o livro dedo-duro: couro, cantos dourados, 1494 na capa, óculos e um braço que aponta (r.mexe2[0])"""
    Co, Ou = mat(c or "#8a3b2a", .6, tex="pano", verniz=.35), mat("#ffc23d", .3, .35, verniz=.7)
    for y in (-.075, .075): caixa("capa", (.50, .024, .60), (0, y, 0), Co, .012, r)
    torno("lombada", [(.086, -.30), (.09, -.29), (.09, .29), (.086, .30)], Co, (-.24, 0, 0), pai=r, seg=30); caixa("folhas", (.46, .13, .56), (.008, 0, 0), mat("#fff0d2", .9, tex="papel"), .004, r)
    for k in range(9): caixa("folha", (.464, .004, .562), (.009, -.052 + k * .013, 0), mat("#d8c090", .9), 0, r)
    for x in (-1, 1):
        for z in (-1, 1): caixa("canto", (.09, .18, .09), (x * .213, 0, z * .262), Ou, .012, r)
    olhos(r, 0, -.092, .115, .082, .055, .10, dx=.010)
    for sx in (-1, 1): tubo("oculos", [(sx * .082 + .070 * math.cos(k * W2 / 20), -.112, .115 + .070 * math.sin(k * W2 / 20)) for k in range(20)], .0095, Ou, r, True, lados=10)
    tubo("ponte", [(-.014, -.114, .125), (.014, -.114, .125)], .009, Ou, r, lados=8, passos=1)
    for sx in (-1, 1): tubo("bigode", [(0, -.100, .012), (sx * .05, -.108, -.004), (sx * .105, -.100, .026)], .020, mat("#fff6e4", .9, tex="trico"), r, lados=12, fim=.35)
    esfera("boca", .024, (0, -.090, -.035), mat("#5a1016", .5), (1.3, .4, .8), r, 20)
    texto("et_t", "1494", .165, (0, -.094, -.165), mat("#ffd668", .35, .2, emite=.35, tex="vinil", verniz=.5), prof=.012, pai=r)
    b = vazio("braco_l", (.25, -.03, .02), r); r.mexe2 = [b]; tubo("br", [(0, 0, 0), (.10, -.03, .01), (.20, -.05, .03)], .024, Co, b, lados=14); esfera("luva", .040, (.225, -.055, .034), mat("#ffffff", .5), pai=b, seg=22); tubo("dedo", [(.24, -.055, .044), (.315, -.06, .055)], .015, mat("#ffffff", .5), b, lados=12, passos=1)
    tubo("br2", [(-.27, -.03, .02), (-.36, -.06, -.05), (-.28, -.13, -.09)], .024, Co, r, lados=14); esfera("luva2", .038, (-.27, -.135, -.09), mat("#ffffff", .5), pai=r, seg=22)
    for x in (-.12, .12): esfera("sapato_l", .055, (x, -.07, -.285), mat("#231a3a", .4, verniz=.7), (1, 1.4, .6), r, 20)
    r.placa = r; r.area = (-.2, .2, -.24, .2)


def conta_72(r, c):
    """livro aberto com a conta; cada pedaço (r.pecas) entra na palavra: 72 · ÷ 3 · = 24 · years"""
    Co, Pg = mat(c or "#8a3b2a", .6, tex="pano", verniz=.35), mat("#fff0d2", .85, tex="papel", emite=.28); T, Vm = mat("#3a1f1a", .6), mat("#d8203a", .45, emite=.18, verniz=.4); r.pecas, r.nomes = [], ["seventy", "divided", "three", "twenty", "years", "?"]; pg = []
    for sx in (-1, 1):
        g = vazio("pagina", (0, .02, .02), r); g.rotation_euler = (0, 0, sx * .16); caixa("capa", (.51, .02, .62), (sx * .252, .045, 0), Co, .01, g); caixa("bloco", (.48, .06, .57), (sx * .242, .0, 0), Pg, .012, g); pg.append(g)
        for k in range(4): caixa("borda_f", (.484, .003, .572), (sx * .243, .022 - .012 * k, 0), mat("#d8c090", .9), 0, g)
        for z in (-.235, .235): caixa("vinheta", (.38, .004, .010), (sx * .243, -.031, z), mat("#b8863a", .7), .002, g)
    cil("miolo", .03, .55, (0, .03, .02), Pg, pai=r, seg=20)
    for g, x, z, s, t, m in ((pg[0], -.185, .040, "72", .27, T), (pg[0], -.33, -.155, "\u00f7", .22, T), (pg[0], -.175, -.155, "3", .24, mat("#5a2fb0", .5, emite=.15)), (pg[1], .243, -.020, "=24", .315, Vm), (pg[1], .243, -.190, "YEARS", .125, Vm), (pg[1], .243, -.080, "? years", .115, mat("#b08a4a", .7))):
        o = vazio("peca", (x, -.034, z), g); r.pecas.append(o); texto("et_t", s, t, (0, -.006, 0), m, prof=.008, pai=o)
    texto("ano_l", "1494", .100, (-.170, -.036, .165), mat("#8a5a20", .7), prof=.004, pai=pg[0])  # o ano do livro e, na outra página, para que serve a conta: de $1 a $2
    for x, t in ((.115, "$1"), (.375, "$2")): texto("de_ate", t, .115, (x, -.036, .165), mat("#8a5a20", .7), prof=.004, pai=pg[1])
    tubo("seta", [(.185, -.036, .165), (.245, -.040, .185), (.300, -.036, .165)], .0075, mat("#8a5a20", .7), pg[1], lados=8); [tubo("seta_p", [(.302, -.036, .163), (.302 + a, -.036, .163 + b)], .0075, mat("#8a5a20", .7), pg[1], lados=8, passos=1) for a, b in ((-.034, .002), (-.006, .034))]
    [caixa("linha_t", (w, .003, .011), (-.243 + dx, -.0315, z), mat("#e3cda0", .8), 0, pg[0]) for w, dx, z in ((.36, 0, .085), (.33, -.015, .045), (.36, 0, .005), (.30, -.03, -.035), (.36, 0, -.075), (.34, -.01, -.115), (.36, 0, -.155), (.24, -.06, -.195))]  # texto velho, clarinho: a página nunca está em branco
    caixa("apoio", (.5, .16, .03), (0, .05, -.29), mat("#a8683a", .55, tex="madeira", verniz=.3), .01, r); r.placa = r; r.area = (-.48, .48, -.24, .26)


def cracha(r, c):
    """crachá que o ladrão mostra: MY NAME IS / INFLATION (canto redondo, filete, papel encaixado e clipe: maquete/modelos/cracha.sculta)"""
    modelo("cracha", r); texto("et_u", "MY NAME IS", .070, (0, -.018, .096), mat("#ffffff", .5, emite=.3), prof=.004, pai=r); texto("et_t", "INFLATION", .122, (0, -.020, -.045), mat("#1a1226", .5), prof=.006, pai=r); r.placa = r; r.area = (-.32, .32, -.17, .17)


def cartao3(r, c):
    """cartão que o ladrão rendido segura no alto: o 3 da conta é o 3% dele"""
    caixa("c3", (.98, .04, .70), (0, 0, .22), Vz("#5a2fb0"), .05, r); caixa("c3_b", (.88, .046, .60), (0, 0, .22), mat("#ffffff", .5), .03, r); texto("et_t", "3%", .46, (0, -.028, .24), mat("#5a2fb0", .5), prof=.012, pai=r)


def bolso(r, c):
    """forro de bolso puxado para fora, vazio (origem na ponta, dentro da mão; a boca fica em +x)"""
    F = mat("#fff6e4", .95, tex="pano"); torno("forro_v", [(0, 0), (.075, .02), (.13, .12), (.15, .24), (.17, .36), (.155, .37), (.13, .30)], F, pai=r, seg=26).scale = (1, .45, 1); tubo("costura", [(0, -.050, .06), (.0, -.066, .20), (0, -.076, .33)], .006, mat("#c9b48a", .9), r, lados=8)


def pistola_preco(r, c):
    """pistola de etiquetar, com a etiqueta saindo"""
    A = Vz(c or "#ff8a3c"); caixa("corpo_p", (.16, .40, .18), (0, -.03, .12), A, .035, r); caixa("cabo_p", (.12, .13, .30), (0, .06, -.09), Vz("#231a3a"), .03, r, (.25, 0, 0)); cil("rolo_p", .10, .13, (0, .02, .25), mat("#ffffff", .6, tex="papel"), (0, math.pi / 2, 0), r, 30); tubo("gatilho", [(0, -.05, .03), (0, -.09, -.04), (0, -.04, -.09)], .014, mat("#d4dbe8", .2, 1), r, lados=8); caixa("etq", (.17, .02, .13), (0, -.26, .10), Vz("#ffd23c"), .01, r); texto("etq_t", "$", .12, (0, -.275, .10), mat("#d3122e", .5), prof=.004, pai=r)


def vara_pesca(r, c):
    """vara de pescar de comprimento 1 no eixo z (cena.py estica da mão até a ponta)"""
    tubo("vara_t", [(0, 0, 0), (0, 0, .5), (0, 0, 1)], .024, mat(c or "#ff8a3c", .35, verniz=.8), r, lados=14, fim=.35)
    g = vazio("punho_v", (0, 0, 0), r); r.mexe2 = [g]; Ou, Ac = mat("#ffc23d", .3, .4, verniz=.7), mat("#d4dbe8", .22, 1)  # cabo e molinete não esticam com a vara (cena.py desfaz a escala)
    cil("cabo_v", .034, .46, (0, 0, .10), mat("#231a3a", .8, tex="pano"), pai=g, seg=20); esfera("fim_v", .040, (0, 0, -.13), Ou, pai=g, seg=18); caixa("pe_v", (.022, .05, .07), (0, -.045, .135), Ac, .006, g)
    cil("carretel", .058, .05, (0, -.095, .135), Ou, (0, math.pi / 2, 0), g, 28); cil("carretel_e", .032, .08, (0, -.095, .135), Ac, (0, math.pi / 2, 0), g, 20)
    m = vazio("manivela", (.048, -.095, .135), g); r.mexe2.append(m); caixa("man_b", (.012, .016, .085), (0, 0, .03), Ac, .004, m); esfera("man_p", .018, (.016, 0, .07), mat("#e8413c", .35, verniz=.8), pai=m, seg=14)


def lanterna(r, c):
    """lanterna de vigia acesa, com o facho no eixo z; o meio do cabo é a origem: cena.py põe esse ponto dentro da mão fechada e gira o facho"""
    A = Vz(c or "#ffc23d"); q = vazio("lt", (0, 0, 0), r); q.rotation_euler = (0, 0, 0); cil("corpo_l", .085, .42, (0, 0, .02), A, pai=q, seg=28); cil("cabeca_l", .10, .16, (0, 0, .30), Vz("#231a3a"), pai=q, seg=32, r2=.16); cil("luz_l", .145, .02, (0, 0, .385), mat("#fff6cf", .3, emite=2.8), pai=q, seg=32); cil("facho_l", .15, 2.2, (0, 0, 1.5), mat("#ffe9a0", 1, emite=.7, alfa=.09), pai=q, seg=36, r2=.75)


def etiqueta_fio(r, c):
    """a pista: uma etiqueta de preço grande presa na linha que vem da janela (a linha é r.linhas[0], esticada por cena.py)"""
    r.pecas = None; g = vazio("tag_g", (0, 0, 0), r); caixa("tag_c", (.44, .03, .28), (0, 0, 0), Vz("#ffd23c"), .03, g); caixa("tag_f", (.40, .034, .24), (0, 0, 0), Vz("#fff0a0"), .02, g); caixa("tag_i", (.37, .038, .21), (0, 0, 0), Vz("#ffd23c"), .02, g); texto("et_t", "+$1", .20, (0, -.024, -.005), mat("#d3122e", .5, emite=.1), prof=.008, pai=g); esfera("no_t", .024, (.19, 0, .13), mat("#ffffff", .6), pai=g, seg=14)
    n = vazio("fio_p", (0, 0, .15), r); n.rotation_mode = "QUATERNION"; cil("linha", .006, 1, (0, 0, .5), mat("#ffffff", .6, emite=.5), pai=n, seg=8); r.linhas = [n]; r.mexe2 = []


def folha_cal(r, c):
    """folha de calendário arrancada"""
    caixa("folha_c", (.44, .010, .50), (0, 0, 0), mat("#fff6e4", .8, tex="papel"), .006, r); caixa("tarja", (.44, .014, .13), (0, 0, .185), Vz("#e8413c"), .006, r)
    for k in range(12): caixa("dia", (.06, .014, .05), (-.15 + (k % 4) * .10, 0, .06 - (k // 4) * .10), mat("#231a3a" if k != 6 else "#e8413c", .7), .004, r)

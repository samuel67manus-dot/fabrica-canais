"""maquina.py: a máquina que faz moeda e cospe a conta (canal price-time-machine)"""
import math, random
from kit import mat, caixa, esfera, cil, tubo, texto, vazio, torno
S = math.sin; C = math.cos
LATAO, FERRO = ("#d9a441", .28, 1), ("#56606e", .35, 1)


def moeda(pai, pos, s, niquel=False, cara=False, nome="moeda"):
    """disco com o valor; de frente para a câmera"""
    g = vazio(nome, pos, pai); g.scale = (s, s, s); a, b = ("#cfd6e2", "#9aa6b8") if niquel else ("#ee8a4c", "#c9652c")
    cil("disco", .16, .034, (0, 0, 0), mat(a, .30, .55, emite=.06), (math.pi / 2, 0, 0), g, 48); cil("aro", .165, .022, (0, 0, 0), mat(b, .3, .85), (math.pi / 2, 0, 0), g, 48)
    if not cara:
        for v in (0, 1): w = vazio("face", (0, 0, 0), g); w.rotation_euler = (0, 0, math.pi * v); texto("v", "5" if niquel else "1", .22, (0, -.022, 0), mat("#2a3550" if niquel else "#ffe2b8", .5, emite=.0 if niquel else .15), prof=.012, pai=w)
    return g


def maquina(r, c, nome=None, estrago=0):
    """corpo de ferro verde-garrafa com latão; alavanca do lado direito (mexe2[0]), calha e moeda que sai (mexe2[1]), conta de papel que desce (mexe2[2]),
    notas engolidas no funil (mexe2[3..5]), engrenagem (mexe2[6]), luz (mexe2[7]), vapor (mexe2[8..11]), placa. nome: PENNIES ou NICKELS. estrago 1 = desligada"""
    Vd, La, Fe, Es, Br = mat(c or "#1f6f5c", .35, tex="vinil", verniz=.7), mat(*LATAO), mat(*FERRO), mat("#1a1622", .7), mat("#fff8e6", .7, tex="papel"); niq = (nome or "").upper().startswith("N")
    caixa("corpo", (.40, .28, .34), (0, 0, -.05), Vd, .035, r); caixa("base", (.46, .33, .06), (0, 0, -.25), Fe, .015, r); caixa("topo", (.44, .31, .035), (0, 0, .135), La, .012, r)
    for x in (-.19, .19):
        cil("pe", .028, .05, (x, -.10, -.285), Fe, pai=r, seg=16)
        for z in (-.17, .08): esfera("rebite", .012, (x * .93, -.145, z), La, (1, .6, 1), r, 12)
    torno("funil", [(.045, .15), (.05, .20), (.13, .29), (.14, .30), (.125, .295), (.04, .20)], La, (-.08, 0, 0), pai=r, seg=32)
    # mostrador com o que ela faz
    caixa("letreiro_m", (.34, .03, .095), (0, -.145, .075), La, .012, r); caixa("letreiro_f", (.315, .034, .072), (0, -.147, .075), Es, .008, r); texto("letreiro", "NICKELS" if niq else "PENNIES", .058, (0, -.168, .075), mat("#6a5a3a", .7) if estrago & 1 else mat("#ffd76a", .4, emite=1.0), prof=.006, pai=r)
    # janela redonda com engrenagem
    cil("janela_m", .088, .03, (-.095, -.140, -.055), La, (math.pi / 2, 0, 0), r, 40); cil("janela_f", .072, .032, (-.095, -.142, -.055), Es, (math.pi / 2, 0, 0), r, 40)
    e = vazio("engrenagem", (-.095, -.162, -.055), r); cil("eixo_e", .046, .012, (0, 0, 0), La, (math.pi / 2, 0, 0), e, 28)
    for k in range(8): caixa("dente", (.022, .012, .022), (.053 * C(k * .7854), 0, .053 * S(k * .7854)), La, .003, e, (0, -k * .7854, 0))
    # boca da moeda e calha
    caixa("boca", (.13, .03, .07), (.095, -.142, -.045), Es, .01, r); caixa("calha", (.13, .13, .012), (.095, -.195, -.10), La, .004, r, (-.5, 0, 0))
    for sx in (-1, 1): caixa("calha_l", (.010, .13, .03), (.095 + sx * .065, -.195, -.09), La, .003, r, (-.5, 0, 0))
    # alavanca do lado direito: gira no eixo da máquina
    cil("cubo", .042, .06, (.225, -.02, .0), La, (0, math.pi / 2, 0), r, 28); al = vazio("alavanca", (.245, -.02, .0), r); tubo("haste", [(0, 0, 0), (.02, 0, .12), (.02, 0, .24)], .015, Fe, al, lados=14); esfera("bola", .040, (.02, 0, .26), mat("#e0322f", .3, verniz=1), pai=al, seg=28)
    m = moeda(r, (.095, -.20, -.045), .46, niq)
    # conta: sai da fenda do alto e sobe, como nota de caixa; lê em qualquer enquadramento
    caixa("fenda", (.22, .05, .022), (.095, -.06, .158), La, .006, r); caixa("fenda_f", (.19, .02, .026), (.095, -.06, .160), Es, .003, r); p = vazio("conta", (.095, -.06, .165), r); caixa("papel", (.175, .005, .26), (0, 0, .13), Br, 0, p)
    texto("conta_t", "BILL", .040, (0, -.005, .212), mat("#5a4632", .8), prof=.002, pai=p); texto("conta_n", "13.8¢" if niq else "3.7¢", .062 if niq else .076, (0, -.005, .115), mat("#d3122e", .7), prof=.003, pai=p)
    for k in range(3): caixa("linha", (.13, .002, .005), (0, -.004, .075 - .018 * k), mat("#b9a98c", .8), 0, p)
    ns = []
    for k in range(3):
        n = vazio("nota_e", (-.08, 0, .4), r); caixa("n", (.15, .006, .075), (0, 0, 0), mat("#6fae6a", .8, tex="papel"), .002, n); caixa("n_b", (.125, .008, .052), (0, 0, 0), mat("#dff0d0", .8), .002, n); texto("n_s", "$", .05, (0, -.006, 0), mat("#2f7a3a", .7), prof=.002, pai=n); ns.append(n)
    l = vazio("luz", (.195, .09, .17), r); esfera("luz_b", .030, (0, 0, 0), mat("#ff4a3a", .3, emite=.2 if estrago & 1 else 2.4), pai=l, seg=20); cil("luz_p", .024, .03, (0, 0, -.02), La, pai=l, seg=20)
    vs = []
    for k in range(4): v = vazio("vapor", (.1, .1, .2), r); [esfera("v", q_, (x_, 0, z_), mat("#8d93a8", 1, alfa=.50), pai=v, seg=18) for x_, z_, q_ in ((0, 0, .045), (.035, .012, .032), (-.034, .010, .034), (.006, .036, .030))]; vs.append(v)
    # fio que sai por trás até a tomada
    tubo("fio", [(.20, .10, -.20), (.30, .08, -.285), (.44, .0, -.288), (.55, -.02, -.288)] if not estrago & 1 else [(.20, .10, -.20), (.28, .02, -.287), (.36, -.12, -.288), (.43, -.08, -.288)], .011, Es, r, lados=10)
    r.mexe2 = [al, m, p, *ns, e, l, *vs]


def anima_maquina(r, mov, tl, d, q, ate, para=0):
    """enche = trabalha sem parar (moeda sai a cada 0,45 s); volta = um ciclo só: alavanca na hora q, moeda sai, a conta desce; fica/aberta = parada com a conta para fora; treme = acelerada"""
    al, m, p, n0, n1, n2, e, l, *vs = r.mexe2; t0 = q * d; dt = tl - t0; suave = lambda k: max(0, min(1, k)) ** 2 * (3 - 2 * max(0, min(1, k))); dx = gira = 0
    ciclo = {"treme": .22, "enche": .45}.get(mov); liga = mov in ("treme", "enche", "volta")
    e.rotation_euler = (0, (tl * (14 if mov == "treme" else 7) if ciclo else 6 * suave(dt / .7) if mov == "volta" else 0), 0)
    if ciclo:
        k = (tl / ciclo) % 1; al.rotation_euler = (0, 0, 0); al.rotation_euler = (-.9 * abs(S(tl * math.pi / ciclo)), 0, 0); dx = S(tl * 60) * (.010 if mov == "treme" else .004); gira = .03 * S(tl * 2 * math.pi / ciclo) * (1.6 if mov == "treme" else 1)
        m.location = (.095 + .05 * S(int(tl / ciclo) * 2.1), -.18 - .42 * k, -.05 + .30 * k - .62 * k * k); m.rotation_euler = (k * 9, 0, 0); m.scale = (.46,) * 3
        for i, n in enumerate((n0, n1, n2)): kk = (tl / (ciclo * 2) + i / 3) % 1; n.location = (-.08 + .05 * S(i * 2.3) * (1 - kk), 0, .62 - .42 * kk); n.rotation_euler = (.3 * S(tl * 9 + i), .5 * S(tl * 7 + i * 2), 1.2 * (1 - kk)); n.scale = (1, 1, 1) if kk < .9 else (.3,) * 3
        for i, v in enumerate(vs): kk = (tl * (2.2 if mov == "treme" else 1.3) + i / 4) % 1; v.location = (.14 + .05 * S(i * 2), .05, .17 + .30 * kk); v.scale = (.3 + 1.1 * kk,) * 3 if kk < .85 else (0, 0, 0)
        p.scale = (1, 1, 1) if mov == "treme" else (0, 0, 0)
        if mov == "treme": p.scale = (1, 1, 1 + .5 * abs(S(tl * 8)))
    else:
        for x in (n0, n1, n2, *vs): x.scale = (0, 0, 0)
        b = suave(dt / .16) - suave((dt - .28) / .3) if mov == "volta" else 0; al.rotation_euler = (-1.25 * b, 0, 0)
        if mov == "volta":
            k = 1 if para & 2 else suave((dt - .18) / .25); m.scale = (.56 * k,) * 3 if k > .01 else (0, 0, 0); m.location = (.095, -.15 - .10 * k, -.035 - .01 * k + .05 * S(math.pi * k)); m.rotation_euler = (0, 0, 0)
            n0.scale = (1, 1, 1) if 0 < dt < .25 else (0, 0, 0); n0.location = (-.08, 0, .5 - .9 * max(0, dt)); gira = .05 * S(dt * 22) * math.exp(-6 * dt) if dt > 0 else 0
            c_ = suave((tl - ate * d) / .30); p.scale = (1, 1, max(.001, c_)) if c_ > .01 else (0, 0, 0)
        else: m.scale = (.46,) * 3 if para & 2 else (0, 0, 0); m.location = (.095, -.25, -.045); m.rotation_euler = (0, 0, 0); p.scale = (1, 1, 1) if para & 4 else (0, 0, 0)
    return dx, gira


def tomada(r, c, estrago=0):
    """caixa de tomada no chão, com o plugue dentro (0) ou ao lado (1); mexe2[0] = plugue"""
    caixa("espelho", (.30, .16, .34), (0, .05, -.12), mat("#fff3dc", .5, verniz=.4), .03, r); caixa("furo_m", (.22, .03, .22), (0, -.03, -.10), mat("#ffffff", .5), .03, r)
    for x in (-.04, .04): caixa("furo", (.022, .012, .07), (x, -.046, -.09), mat("#1a1622", .7), .004, r)
    g = vazio("plugue", (0, -.10, -.09), r); caixa("plug", (.15, .10, .13), (0, 0, 0), mat("#e0322f", .4, tex="vinil", verniz=.6), .03, g); tubo("rabo", [(0, -.05, 0), (0, -.12, -.01), (-.06, -.17, -.09), (-.20, -.16, -.185), (-.45, -.08, -.185)], .016, mat("#1a1622", .7), g, lados=12)
    for x in (-.04, .04): caixa("pino", (.018, .07, .05), (x, .075, 0), mat("#d6dbe4", .25, 1), .003, g)
    r.mexe2 = [g]


def centavo(r, c, estrago=0):
    """a moeda de 1 centavo em pessoa: olhos, boca, braços e pernas de arame; triste, com o número 1 na barriga. estrago 1 = é a de 5, de olhar esnobe"""
    niq = bool(estrago & 1); g = moeda(r, (0, 0, .03), 1.45, niq, True, "corpo"); Br, Pr, Fi = mat("#ffffff", .25, verniz=1), mat("#1a1018", .4), mat("#3a2a24", .6)
    texto("v", "5¢" if niq else "1¢", .105, (0, -.024, -.075), mat("#ffffff" if niq else "#ffe7c4", .35, .2, emite=.2), prof=.012, pai=g)
    for sx in (-1, 1):
        esfera("olho", .034, (sx * .042, -.026, .045), Br, (1, .6, 1.2), g, 24); esfera("pupila", .016, (sx * .040, -.046, .036 if not niq else .045), Pr, (1, .5, 1.1), g, 16)
        tubo("sobr", [(sx * .018, -.040, .098 if not niq else .086), (sx * .070, -.036, .082 if not niq else .100)], .007, Pr, g, lados=8)
    tubo("boca", [(-.030, -.030, -.014), (0, -.032, -.004), (.030, -.030, -.014)] if not niq else [(-.028, -.030, -.006), (0, -.032, -.014), (.034, -.030, .0)], .006, Pr, g, lados=8)
    bs = []
    for sx in (-1, 1):
        b = vazio("braco", (sx * .21, 0, .03), r); tubo("b", [(0, 0, 0), (sx * .06, -.02, -.05), (sx * .07, -.04, -.12)], .013, Fi, b, lados=10); esfera("mao", .030, (sx * .07, -.042, -.135), mat("#ffffff", .5), pai=b, seg=16); bs.append(b)
        tubo("perna", [(sx * .07, 0, -.19), (sx * .075, 0, -.27)], .014, Fi, r, lados=10); esfera("sapato", .036, (sx * .08, -.025, -.278), mat("#7a2230", .4, verniz=.6), (1.1, 1.5, .7), r, 18)
    r.mexe2 = bs


def anima_centavo(r, mov, tl, d, q):
    be, bd = r.mexe2; dz = .010 * abs(S(tl * 6)); g = .04 * S(tl * 3)
    be.rotation_euler, bd.rotation_euler = (0, .1 * S(tl * 5), 0), (0, -.1 * S(tl * 5), 0)
    if mov == "aponta": be.rotation_euler, bd.rotation_euler = (-.5, -1.15 - .10 * S(tl * 9), 0), (-.5, 1.15 + .10 * S(tl * 9), 0)  # as duas mãos no número da barriga
    if mov == "acena": bd.rotation_euler = (0, -2.3 + .35 * S(tl * 12), 0)
    if mov == "grita": be.rotation_euler, bd.rotation_euler = (0, 2.3 + .2 * S(tl * 17), 0), (0, -2.3 - .2 * S(tl * 15), 0); dz = .03 * abs(S(tl * 11)); g = .08 * S(tl * 13)
    if mov == "treme": g = .05 * S(tl * 31)
    return dz, g


def casa_moeda(r, c):
    """a Casa da Moeda: prédio de colunas com frontão, escadaria e o nome U.S. MINT"""
    P_, Q_, E_ = mat("#fff3dc", .7, tex="reboco"), mat("#e8d2a8", .7), mat("#5a4632", .8)
    for k in range(4): caixa("degrau", (.96 - k * .05, .34 - k * .05, .022), (0, -.02 + k * .01, -.289 + k * .022), Q_, .004, r)
    caixa("fundo", (.80, .16, .34), (0, .09, -.03), P_, .006, r); caixa("porta", (.13, .02, .22), (0, .005, -.095), E_, .004, r)
    for x in (-.24, .24): caixa("janela", (.10, .02, .14), (x, .005, -.06), mat("#ffd76a", .4, emite=.5), .004, r)
    for k in range(6): x = -.36 + k * .144; cil("coluna", .026, .31, (x, -.06, -.045), P_, pai=r, seg=24); caixa("capitel", (.07, .07, .018), (x, -.06, .115), Q_, .004, r); caixa("basec", (.07, .07, .018), (x, -.06, -.197), Q_, .004, r)
    caixa("viga", (.90, .24, .085), (0, .02, .165), P_, .006, r); texto("nome", "U.S. MINT", .078, (0, -.108, .165), mat("#a3203a", .5), prof=.012, pai=r)
    for k in range(7): caixa("frontao", (.92 - k * .125, .24, .024), (0, .02, .218 + k * .022), P_ if k else Q_, .003, r)
    m = moeda(r, (0, -.115, .255), .30)


def pilha_moedas(r, c):
    """montanha de moedinhas de cobre; cresce do chão (mov surge)"""
    rd = random.Random(5); Ms = [mat("#f09050", .32, .45, emite=.06), mat("#d9733a", .34, .55), mat("#b9592a", .36, .6)]; esfera("miolo", .255, (0, .03, -.33), mat("#a04a22", .6), (1.25, .75, 1.0), r, 32)
    for k in range(330):  # camadas de baixo para cima, cada moeda deitada na encosta
        a, t = k * 2.39996, math.sqrt((k + .5) / 330); x, y, z = .385 * t * C(a), .03 + .235 * t * S(a), -.33 + .31 * math.sqrt(max(0, 1 - t * t)); fx, fy = S(a) * t * .9, C(a) * t * .9
        cil("m", .036, .010, (x, y, max(-.290, z + rd.uniform(-.004, .012))), Ms[k % 3], (-fx + rd.uniform(-.25, .25), fy + rd.uniform(-.25, .25), 0), r, 18)

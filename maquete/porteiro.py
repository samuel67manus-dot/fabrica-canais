"""porteiro.py: a porta entre dois cômodos, o cérebro porteiro e o pensamento que não passa por ela (canal mind-bugs)"""
import math, random
from kit import mat, caixa, esfera, cil, tubo, texto, vazio, plano
S = math.sin; C = math.cos
VAO = 1.50  # altura livre da passagem, em metros: o boneco passa, o pensamento em cima da cabeça dele não


def batente(r, x, y, larg=1.30):
    """porta inteira, vista de quem passa de um lado a outro (plano x): dois batentes, verga, folha vermelha aberta com maçaneta"""
    Ba, Fo, Ou = mat("#fff4e2", .5, tex="madeira", verniz=.5), mat("#e5344f", .45, tex="vinil", verniz=.6), mat("#ffcf4a", .3, .9); g = vazio("batente", (x, y, 0), r); m = larg / 2
    for sy in (-1, 1): caixa("b", (.15, .085, VAO + .12), (0, sy * (m + .03), (VAO + .12) / 2), Ba, .02, g)
    caixa("v", (.19, larg + .30, .17), (0, 0, VAO + .085), Ba, .025, g)
    f = vazio("folha", (.10, m + .0, 0), g); f.rotation_euler = (0, 0, -.35); caixa("f", (larg - .06, .07, VAO - .05), ((larg - .06) / 2, 0, (VAO - .05) / 2 + .02), Fo, .02, f)
    for z in (.42, 1.04): caixa("almofada", (larg - .40, .085, .46), ((larg - .06) / 2, 0, z), mat("#b81f3a", .5, verniz=.5), .03, f)
    for sy in (-1, 1): esfera("macaneta", .050, (larg - .20, sy * .085, .76), Ou, pai=f, seg=24)
    return g


def mb_porta(r):
    """dois cômodos lado a lado vistos em corte: quarto roxo à esquerda, cozinha clara à direita; a passagem fica no meio, com a parede de cima baixa"""
    Pe, Pd, Ba, Ne = mat("#6a45c8", .85, tex="reboco", verniz=0), mat("#ffb35c", .85, tex="reboco", verniz=0), mat("#fff4e2", .5, tex="madeira", verniz=.5), mat("#ff2f96", .4, emite=2.2)
    plano("piso_e", 30, 40, (-15, 10, 0), mat("#8a5fe0", .95, tex="pano"), r); plano("piso_d", 30, 40, (15, 10, 0), mat("#ffe6c4", .4, tex="hexagono", cor2="#ff9a6a", verniz=.5), r)
    caixa("parede_e", (12, .2, 8), (-6.08, 5.2, 4), Pe, 0, r); caixa("parede_d", (12, .2, 8), (6.08, 5.2, 4), Pd, 0, r)
    for sx, M in ((-1, mat("#4a2fa0", .6, tex="lambri")), (1, mat("#ff7f50", .6, tex="azulejo", cor2="#fff0d8", verniz=.5))): caixa("barra", (12, .12, 1.0), (sx * 6.08, 5.06, .5), M, 0, r); caixa("friso", (12, .16, .08), (sx * 6.08, 5.04, 1.04), Ba, .02, r)
    # a parede que separa é baixa, de casa de boneca: a porta inteira aparece, com os dois batentes, a folha aberta e a maçaneta
    ALT = VAO + .17
    for x0, M in ((-.055, mat("#7a52d8", .8, tex="reboco")), (.055, mat("#ffbf70", .8, tex="reboco"))): caixa("muro", (.11, 3.7, ALT), (x0, 3.20, ALT / 2), M, .01, r)
    caixa("muro_t", (.28, 3.74, .05), (0, 3.20, ALT + .02), Ba, .015, r); batente(r, 0, .62)
    caixa("soleira", (.34, 1.30, .024), (0, .62, .010), mat("#ffcf4a", .35, .6), .008, r)
    # quarto: cama com colcha, luminária, pôster, pilha de roupa
    caixa("cama", (1.9, 1.5, .34), (-3.0, 4.0, .26), mat("#fff4fb", .8), .10, r); caixa("colcha", (1.3, 1.54, .36), (-2.66, 3.99, .30), mat("#ff4f8b", .9, tex="trico"), .10, r); esfera("travesseiro", .30, (-3.7, 3.8, .58), mat("#ffffff", .9, tex="pano"), (1, 1.3, .5), r, 24)
    caixa("poster", (.9, .05, 1.2), (-1.35, 5.07, 2.35), mat("#ffd23c", .8, tex="papel"), .02, r); esfera("p_olho", .26, (-1.35, 5.02, 2.45), mat("#ffffff", .6), (1.3, .15, .8), r, 28); esfera("p_iris", .13, (-1.35, 4.98, 2.45), mat("#5b2fd0", .5), (1, .2, 1), r, 24); esfera("p_pup", .06, (-1.35, 4.95, 2.45), mat("#12061f", .5), (1, .2, 1), r, 16)
    caixa("jan", (1.3, .08, 1.3), (-3.3, 5.08, 2.5), mat("#fff4e2", .5), .03, r); caixa("jan_v", (1.12, .10, 1.12), (-3.3, 5.06, 2.5), mat("#1e2a66", .3, emite=.5), .01, r); esfera("lua", .2, (-3.05, 4.98, 2.72), mat("#fff3c0", .4, emite=2), (1, .2, 1), r, 20)
    cil("lum_p", .03, 1.3, (-1.7, 4.3, .65), mat("#d9a441", .3, 1), pai=r, seg=14); cil("lum_c", .30, .34, (-1.7, 4.3, 1.42), mat("#ffd9a0", .5, emite=1.6), pai=r, seg=28, r2=.18)
    # cozinha: armários, geladeira, fogão, panelas penduradas, gaveta do lado direito
    for k in range(4): x = .95 + k * .92; caixa("arm", (.88, .8, .92), (x, 4.55, .46), mat(("#2fb7a8", "#27a092")[k % 2], .5, verniz=.5), .03, r); caixa("pux", (.30, .05, .04), (x, 4.12, .74), mat("#ffcf4a", .3, 1), .01, r); caixa("sup", (.88, .5, .8), (x, 4.9, 2.75), mat(("#fff4e2", "#ffe2b8")[k % 2], .5, verniz=.4), .03, r); caixa("pux", (.04, .05, .24), (x + .3, 4.62, 2.5), mat("#ffcf4a", .3, 1), .01, r)
    caixa("bancada", (3.8, .9, .08), (2.3, 4.5, .96), mat("#fffaf0", .25, verniz=1), .02, r); cil("panela", .22, .24, (1.3, 4.4, 1.12), mat("#ff4a3d", .3, .3, verniz=1), pai=r, seg=32); cil("tampa", .23, .04, (1.3, 4.4, 1.26), mat("#ffcf4a", .3, .8), pai=r, seg=32)
    for k, c in enumerate(("#ffd21f", "#ff8a3c", "#8fd14f")): esfera("fruta", .11, (2.2 + k * .2, 4.35, 1.10), mat(c, .4, verniz=.6), pai=r, seg=20)
    caixa("gel", (1.0, .9, 2.3), (4.5, 4.4, 1.15), mat("#dff3ff", .3, verniz=.9), .08, r); caixa("gel_p", (.05, .06, .7), (4.14, 3.92, 1.5), mat("#8fa6b8", .3, 1), .01, r)
    return dict(ceu="#2a1650", luzes=[("ponto", (-1.9, 2.6, 2.6), "#ffb0e0", 9), ("ponto", (2.0, 2.4, 3.0), "#ffe2b0", 10)])


def porteiro(r, c):
    """o cérebro em pessoa, de gravata-borboleta, braços e pernas: barra quem entra. mexe2: braço esq, braço dir, pálpebras, sobrancelhas"""
    R_, E_ = mat(c or "#ff9db8", .5, tex="vinil", verniz=.5), mat("#e8688f", .6); Pr, Br = mat("#1a1024", .4, verniz=.8), mat("#ffffff", .35, verniz=1)
    for sx in (-1, 1): esfera("lobo", .155, (sx * .055, .01, .08), R_, (.98, 1.0, 1.0), r, 40)
    q = lambda a, b, k=1.02: (.208 * k * C(b) * S(a), .01 - .155 * k * C(b) * C(a), .08 + .155 * k * S(b))  # ponto na casca
    for sx in (-1, 1):  # dobras: cobrinhas grossas em cima e dos lados, longe do rosto
        for b0, a0, a1, fase in ((.62, .10, 1.5, 0), (.98, .15, 1.9, 1.3), (.28, .95, 1.9, .6), (-.10, 1.05, 2.0, 2.0), (-.45, 1.0, 1.9, .2)):
            tubo("dobra", [q(sx * (a0 + (a1 - a0) * k / 14), b0 + .11 * S(k * 1.25 + fase)) for k in range(15)], .019, E_ if (b0 * 100) % 2 else R_, r, lados=12)
    tubo("meio", [q(0, .55 + k * .13, 1.0) for k in range(9)], .012, E_, r, lados=10)
    for sx in (-1, 1):
        esfera("olho", .048, (sx * .062, -.142, .085), Br, (1, .6, 1.05), r, 32); esfera("pup", .022, (sx * .056, -.170, .078), Pr, (1, .5, 1.1), r, 20); esfera("bri", .006, (sx * .056 + .008, -.182, .088), mat("#ffffff", .3, emite=1), pai=r, seg=8)
    pal = vazio("palpebras", (0, 0, .085), r)
    for sx in (-1, 1): esfera("pal", .051, (sx * .062, -.141, .030), R_, (1.02, .64, .62), pal, 28)
    sob = vazio("sobr", (0, -.19, .150), r)
    ss = []
    for sx in (-1, 1): e_ = vazio("se", (sx * .062, 0, 0), sob); caixa("s", (.085, .022, .022), (0, 0, 0), Pr, .009, e_); ss.append(e_)
    fe = vazio("boca_f", (0, 0, 0), r); tubo("bf", [(-.050, -.163, .004), (-.025, -.172, -.014), (.02, -.172, -.014), (.050, -.163, .004)], .010, Pr, fe, lados=10)
    br_ = vazio("boca_b", (0, 0, 0), r); tubo("boca", [(-.045, -.165, -.008), (-.015, -.172, -.001), (.02, -.172, -.003), (.05, -.163, -.014)], .009, Pr, br_, lados=10)
    for sx in (-1, 1): caixa("gravata", (.075, .03, .058), (sx * .042, -.140, -.075), mat("#7a2cff", .4, verniz=.7), .012, r, (0, sx * .25, 0))
    esfera("no", .020, (0, -.156, -.075), mat("#ffcf4a", .3, .8), pai=r, seg=16)
    for sx in (-1, 1): tubo("perna", [(sx * .07, .0, -.06), (sx * .075, .0, -.27)], .020, Pr, r, lados=14); esfera("pe", .045, (sx * .082, -.02, -.278), Pr, (1.1, 1.5, .55), r, 20)
    bs = []
    for sx in (-1, 1):
        b = vazio("braco", (sx * .185, -.01, .03), r); tubo("b", [(0, 0, 0), (sx * .05, -.02, -.07), (sx * .065, -.05, -.155)], .019, Pr, b, lados=14); esfera("luva", .042, (sx * .067, -.055, -.175), Br, (1, .8, 1.1), b, 22)
        for k in (-1, 0, 1): esfera("dedo", .016, (sx * .067 + k * .024, -.058, -.218), Br, (.85, .8, 1.5), b, 12)
        bs.append(b)
    r.mexe2 = [bs[0], bs[1], pal, sob, br_, fe, *ss]


def anima_porteiro(r, mov, tl, d, q):
    """fica = braços cruzados no tédio; barra = espalma a mão na hora q; acena = manda passar; treme = negando com a cabeça. devolve (dz, gira)"""
    be, bd, pal, sob, br_, fe, s0, s1 = r.mexe2; bom = mov == "acena"; br_.scale, fe.scale = ((0, 0, 0), (1, 1, 1)) if bom else ((1, 1, 1), (0, 0, 0)); s0.rotation_euler, s1.rotation_euler = ((0, -.22, 0), (0, .22, 0)) if bom else ((0, .30, 0), (0, -.30, 0)); t = max(0, tl - q * d); k = 1 - math.exp(-t / .05) if tl >= q * d else 0; dz = .006 * S(tl * 3.2); g = .02 * S(tl * 1.7); pal.location = (0, 0, .085 + .046); sob.location = (0, -.19, .150)
    be.rotation_euler, bd.rotation_euler = (0, -.15, 0), (0, .15, 0)
    if mov == "ergue": bd.rotation_euler = (-1.9 * k, -.5 * k, 0); be.rotation_euler = (0, .7 * k, 0); sob.location = (0, -.19, .150 - .016 * k); g += .05 * S(t * 30) * math.exp(-6 * t) if k else 0
    if mov == "acena": be.rotation_euler = (-.5, 1.5 + .45 * S(tl * 8), 0); sob.location = (0, -.19, .172)
    if mov == "treme": g = .10 * S(tl * 9); be.rotation_euler, bd.rotation_euler = (0, .9, 0), (-1.2, -.9 - .25 * S(tl * 9), 0)
    if (tl + .9) % 2.6 < .14: pal.location = (0, 0, .085)
    return dz, g


def pensamento(r, c, nome=None):
    """balão de pensamento branco com o que a pessoa quer lembrar: desenho e palavra. mexe2: o balão, o rabicho"""
    import objetos as O
    s = (nome or "SCISSORS").upper(); N, B = mat("#ffffff", .5, emite=.45, verniz=.3), mat("#ff4f9e", .5, emite=.7); g = vazio("balao", (0, 0, 0), r)
    for x, z, q in ((0, .02, .155), (-.16, .0, .115), (.16, .0, .115), (-.09, .09, .105), (.09, .09, .105), (-.08, -.075, .10), (.09, -.075, .10)):
        esfera("n", q, (x, .02, z), N, (1, .55, 1), g, 30); esfera("b", q + .016, (x, .055, z), B, (1, .45, 1), g, 30)
    it = {"PHONE": "celular", "CAKE": "bolo"}.get(s)
    if it: h = vazio("item", (0, -.10, .075), g); h.scale = (.44,) * 3; O.FEITOS[it](h, "#ff2f70" if it == "tesoura" else None)
    if s == "SCISSORS":
        h = vazio("item", (0, -.13, .035), g); La, Cb = mat("#56607a", .5), mat("#ff1f6a", .4, verniz=.6)
        for sx in (-1, 1):
            caixa("lamina", (.030, .014, .17), (sx * .030, sx * .008, .062), La, .004, h, (0, sx * .36, 0)); tubo("anel", [(-sx * .046 + .034 * C(6.2832 * k / 20), sx * .008, -.060 + .040 * S(6.2832 * k / 20)) for k in range(20)], .0115, Cb, h, True, lados=12)
        esfera("eixo", .012, (0, -.018, .0), mat("#ffcf4a", .3, .8), pai=h, seg=12)
    if s == "KEYS":
        O_ = mat("#ffb81f", .3, .8); h = vazio("item", (-.02, -.13, .05), g); tubo("aro", [(-.07 + .045 * C(6.2832 * k / 20), 0, .045 * S(6.2832 * k / 20)) for k in range(20)], .014, O_, h, True, lados=12); caixa("haste", (.15, .02, .024), (.05, 0, 0), O_, .005, h)
        for x in (.07, .11): caixa("dente", (.02, .02, .045), (x, 0, -.03), O_, .004, h)
    if s == "SCISSORS!": r.solta = 1; g.scale = (0, 0, 0); h = vazio("solta", (0, 0, 0), r); O.FEITOS["tesoura"](h, "#ff2f70"); r.mexe2 = [h, vazio("nada", (0, 0, 0), r)]; return
    if len(s) <= 4 and s in ("?", "WHY?"): texto("w", s, .30 if s == "?" else .15, (0, -.118, .01), mat("#3a1470", .5), prof=.016, pai=g); h = vazio("rabicho", (0, 0, 0), r); [esfera("r", q, (0, 0, z), N, (1, .6, 1), h, 18) for z, q in ((-.215, .030), (-.270, .019))]; r.mexe2 = [g, h]; return
    texto("w", s, .084 if len(s) > 6 else .10, (0, -.118, -.105), mat("#3a1470", .5), prof=.012, pai=g)
    h = vazio("rabicho", (0, 0, 0), r)
    for z, q in ((-.215, .030), (-.270, .019)): esfera("r", q, (0, 0, z), N, (1, .6, 1), h, 18)
    r.mexe2 = [g, h]

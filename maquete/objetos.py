"""Objetos da maquete por nome (mesmos nomes da prancheta). Cada um cabe numa caixa de 0,6 m, centro na origem, base em z=-0,3."""
import random
import mapas
import lua_mapa as LM
import estreito as ES
import maquina as MQ
import dobra as DB
import veados as VE
import maquina_cola as MC
import tunel as TU
import porteiro as PT
import cidade as CI
import precos as PV
import forno as FN
import mentes as MT
import corvos as CV
from kit import *
W2 = math.pi * 2
MT.VIVOS |= CV.VIVOS; MT.ANIMA.update(CV.ANIMA)  # corvo, bando e rede se mexem a cada quadro, como as peças do Mind Bugs
OURO, ACO, PRETO, CREME = ("#f2c14e", .25, 1), ("#c8d0d4", .25, 1), ("#1d1512", .4, 0), ("#f4ead2", .6, 0)
M = lambda t: mat(*t) if isinstance(t, tuple) else mat(t)


def clareia(c, k):
    """a mesma cor, k vezes mais clara"""
    c = c.lstrip("#"); return "#" + "".join(f"{min(255, int(int(c[i:i + 2], 16) * k + 12)):02x}" for i in (0, 2, 4))


def rastro_volta(r, fim=1):
    """12 fatias que acendem atrás do ponteiro, do 12 até 'fim' da volta: o tempo que passou se vê mesmo parado (r.arcos, ligadas pela cena)"""
    r.arcos = []; V = mat("#ff8a5c" if fim == 1 else "#ff3b4a", .5, emite=.2)
    for k in range(12):
        o = vazio("arco", (0, -.0525, 0), r); a = [W2 * fim * (k + j / 4) / 12 for j in range(5)]; vs = [(q * math.sin(x), 0, q * math.cos(x)) for q in (.03, .155) for x in a]; malha("arco_p", vs, [(j, j + 1, j + 6, j + 5) for j in range(4)], [V], o); malha("arco_v", vs, [(j + 5, j + 6, j + 1, j) for j in range(4)], [V], o); r.arcos.append(o)


def volta_completa(r):
    """a volta acabou: anel aceso em toda a borda do mostrador"""
    tubo("anel_v", [(.236 * math.sin(k * W2 / 40), -.056, .236 * math.cos(k * W2 / 40)) for k in range(40)], .017, mat("#2fe36b", .4, emite=.7), r, True, lados=12)


def fatia_tempo(r, andou):
    """o tempo que já passou, em vermelho, do 12 até o ponteiro: a mesma regra da volta inteira"""
    n = 48; a = [W2 * andou * k / n for k in range(n + 1)]; vs = [(0, -.0525, 0)] + [(.152 * math.sin(x), -.0525, .152 * math.cos(x)) for x in a]; malha("fatia_t", vs, [(0, k + 2, k + 1) for k in range(n)], [mat("#ff3b4a", .45, emite=.25)], r); malha("fatia_v", vs, [(0, k + 1, k + 2) for k in range(n)], [mat("#ff3b4a", .45, emite=.25)], r)



def _relogio(r, c, corda=0, doze=True):
    """despertador de dois sinos; os ponteiros andam (r.ponteiro guarda minuto, hora e segundo das duas faces); corda 1 = chave de dar corda do lado esquerdo (r.chave)"""
    r.ponteiro = []
    if corda:  # borboleta grande, virada um pouco para a câmera: o giro se vê
        b = vazio("eixo_c", (-.32, -.06, .02), r); b.rotation_euler = (0, 0, .75); r.chave = k = vazio("chave", (0, 0, 0), b); k.rotation_mode = "XYZ"; r.eixo_c = b; Ac = mat("#e8413c", .35, .2, verniz=.8)
        cil("haste_c", .02, .16, (-.07, 0, 0), mat(*ACO), (0, math.pi / 2, 0), k, 16)
        for z in (-1, 1): tubo("asa_c", [(-.15, .0 + .055 * math.sin(q * W2 / 12), z * .088 + .074 * math.cos(q * W2 / 12)) for q in range(12)], .023, Ac, k, True, lados=12)
        esfera("no_c", .034, (-.15, 0, 0), Ac, pai=k, seg=18)
    A, P = M(c or OURO), mat("#231a3a", .4, verniz=.5); torno("aro", [(.262, -.035), (.262, -.062), (.285, -.064), (.302, -.045), (.313, 0), (.302, .045), (.285, .064), (.262, .062), (.262, .035)], A, (0, 0, 0), (math.pi / 2, 0, 0), r, 56)
    for y, sy in ((-.04, -1), (.062, 1)):  # as duas faces são mostrador: de costas ainda é relógio
        f = vazio("face", (0, y, 0), r); f.rotation_euler = (0, 0, 0 if sy < 0 else math.pi)
        cil("disco", .264, .012, (0, 0, 0), mat("#fff6e2", .55, tex="papel", verniz=.35), (math.pi / 2, 0, 0), f, 48)
        for k in range(12):
            a = W2 * k / 12
            if k % 3 and (doze or k not in (1, 2)): esfera("h", .011, (.225 * math.sin(a), -.008, .225 * math.cos(a)), P, (1, .5, 1), f, 12)
            elif k % 3 == 0 and (k or doze): texto("hora", str(k or 12), .115, (.205 * math.sin(a), -.008, .205 * math.cos(a)), P, prof=.005, pai=f)
        for nome, cp, l, v, cr, y2 in (("minuto", .19, .022, .55, P, -.02), ("hora", .125, .028, .046, P, -.014), ("segundo", .2, .009, 2.6, mat("#ff3d3d", .4), -.027)):
            h = gira_sempre(vazio(nome, (0, y2, 0), f), 1, v); h.rotation_euler = (0, 1.57 if nome == "hora" else .02, 0); giros[-1] = (h, 1, v, tuple(h.rotation_euler)); r.ponteiro.append(h); caixa(nome + "_p", (l, .007, cp), (0, 0, cp * .42), cr, .003, h)
        esfera("eixo", .02, (0, -.03, 0), mat("#ff3d3d", .4), (1, .6, 1), f, 16)
    for x in (-1, 1):
        s = vazio("sino", (x * .175, 0, .285), r); s.rotation_euler = (0, x * .5, 0); torno("campana", [(0, .085), (.045, .076), (.078, .045), (.092, 0), (.096, -.008), (.088, -.008)], A, pai=s, seg=36); esfera("botao", .016, (0, 0, .092), A, pai=s, seg=14); cil("haste", .012, .07, (0, 0, -.03), mat(*ACO), pai=s, seg=12)
        p = cil("pe", .02, .12, (x * .19, 0, -.275), A, (0, -x * .5, 0), r, 16, .03)
    tubo("alca", [(-.07, 0, .31), (-.05, 0, .385), (.05, 0, .385), (.07, 0, .31)], .012, mat(*ACO), r); cil("martelo", .008, .1, (0, 0, .32), mat(*ACO), pai=r, seg=10); esfera("cabeca", .022, (0, 0, .365), A, pai=r, seg=16)


def _ampulheta(r, c):
    Md = mat("#a8622e", .5, tex="madeira", verniz=.5); O2 = mat(*OURO)
    for z, k in ((-.275, 1), (.275, -1)): torno("tampa", [(0, -.025), (.2, -.025), (.215, -.012), (.215, .004), (.195, .016), (.18, .025), (0, .025)] if k > 0 else [(0, -.025), (.18, -.025), (.195, -.016), (.215, -.004), (.215, .012), (.2, .025), (0, .025)], Md, (0, 0, z), pai=r, seg=48); tubo("anel", [(.17 * math.cos(a), .17 * math.sin(a), z + k * .03) for a in [q * W2 / 12 for q in range(12)]], .012, O2, r, True)
    torno("vidro", [(.15, -.25), (.158, -.2), (.15, -.13), (.11, -.07), (.05, -.025), (.022, 0), (.05, .025), (.11, .07), (.15, .13), (.158, .2), (.15, .25)], mat("#dff4ff", .06, alfa=.28, verniz=1), pai=r, seg=44)
    A = mat(c or "#ffb83a", .95, tex="reboco"); torno("areia", [(0, -.245), (.14, -.245), (.146, -.2), (.13, -.165), (.06, -.11), (0, -.085)], A, pai=r, seg=36); torno("areia2", [(0, .02), (.03, .03), (.1, .075), (.135, .125), (.13, .13), (0, .105)], A, pai=r, seg=36); cil("fio", .006, .2, (0, 0, -.05), A, pai=r, seg=8)
    for a in range(3): x, y = .19 * math.cos(a * W2 / 3 + .5), .19 * math.sin(a * W2 / 3 + .5); torno("haste", [(.014, -.26), (.02, -.2), (.012, -.12), (.024, 0), (.012, .12), (.02, .2), (.014, .26)], Md, (x, y, 0), pai=r, seg=18)


def _moeda(r, c, pos=(0, 0, 0), raio=.28, rot=(math.pi / 2, 0, 0)):
    cil("moeda", raio, raio * .16, pos, M(c or OURO), rot, r, 24); cil("miolo", raio * .78, raio * .18, pos, mat(c or "#e2ac3a", .35, 1), rot, r, 24)


def _moedas(r, c):
    for k in range(6): _moeda(r, c, (-.12 + (k % 2) * .03, 0, -.28 + k * .05), .17, (0, 0, 0))
    for k in range(4): _moeda(r, c, (.16 - (k % 2) * .03, .05, -.28 + k * .05), .15, (0, 0, 0))
    _moeda(r, c, (.02, -.2, -.13), .16, (math.pi / 2.3, 0, .4))


def _dinheiro(r, c):
    """maço de notas em pé, verde-dólar, com cifrão grande e cinta (nota inventada, sem desenho de cédula real)"""
    V = c or "#1f7a3d"
    for k in range(5): caixa("nota", (.58, .03, .3), (k * .012 - .024, k * .03 - .06, k * .01 - .02), M(V if k else "#2a9a50"), .006, r, (0, 0, 0))
    caixa("borda", (.5, .034, .22), (-.024, -.062, -.02), M("#b8e6c0"), .004, r); caixa("miolo", (.47, .036, .19), (-.024, -.063, -.02), M("#2a9a50"), .004, r)
    texto("cifrao", "$100", .15, (-.024, -.085, -.02), M("#f4fff0"), prof=.01, pai=r)
    caixa("cinta", (.09, .2, .32), (.2, 0, -.02), M(CREME), .004, r)


def _nota(r, c): _dinheiro(r, c)


def _gaveta(r, c):
    """gaveta aberta de cômoda: corpo, gaveta puxada e puxador"""
    Md = c or "#7a5030"; caixa("corpo", (.58, .36, .5), (0, .06, -.05), M(Md), .015, r)
    caixa("gaveta", (.5, .34, .17), (0, -.16, .05), M("#8f6238"), .01, r); caixa("fundo", (.44, .28, .02), (0, -.16, .11), M("#3a2616"), 0, r)
    for z in (-.2, .05): esfera("puxador", .03, (0, -.34 if z > 0 else -.13, z), M(OURO), pai=r, seg=8)
    caixa("frente2", (.5, .02, .17), (0, -.12, -.2), M("#8f6238"), .01, r)


def _ouro(r, c):
    for j in range(3):
        for i in range(3 - j): caixa("barra", (.26, .5, .15), (-.27 + i * .27 + j * .135, 0, -.22 + j * .155), M(c or OURO), .025, r)


def _garrafa(r, c):
    torno("garrafa", [(0, -.3), (.1, -.3), (.11, -.26), (.11, .02), (.07, .12), (.04, .19), (.04, .27), (0, .27)], mat(c or "#2e7a4e", .15, alfa=.9), pai=r, seg=18)
    cil("rotulo", .113, .13, (0, 0, -.12), M("#f4ead2"), pai=r, seg=18); cil("tampa", .045, .035, (0, 0, .285), M(OURO), pai=r, seg=12)


def _lata(r, c):
    cil("lata", .17, .52, (0, 0, -.03), M(c or "#e8413c"), pai=r, seg=20); cil("topo", .155, .03, (0, 0, .24), M(ACO), pai=r, seg=20); cil("faixa", .173, .14, (0, 0, 0), M("#f4f6f7"), pai=r, seg=20)


def _copo(r, c):
    torno("copo", [(0, -.3), (.13, -.3), (.19, .22), (.2, .24), (.17, .22), (.12, -.26), (0, -.26)], M(c or "#f4f6f7"), pai=r, seg=18); cil("canudo", .018, .4, (.05, 0, .2), M("#e8413c"), (0, .25, 0), r, 8)


def _carrinho(r, c):
    """carrinho de mercado com compras coloridas dentro (lê como compra, não como placa)"""
    A = M(c or ACO)
    for y in (-.17, .17): caixa("lado", (.5, .012, .24), (0, y, .0), M("#9aa4aa"), 0, r)
    for x in (-.25, .25): caixa("ponta", (.012, .34, .24), (x, 0, .0), M("#9aa4aa"), 0, r)
    for k, (x, y, cor, h) in enumerate(((-.14, -.06, "#e8413c", .3), (.0, .05, "#f2c14e", .24), (.13, -.04, "#3aa0e0", .34), (-.03, -.09, "#49b56a", .2))): caixa("compra", (.11, .11, h), (x, y, -.1 + h / 2), M(cor), .01, r)
    tubo("alca", [(-.25, 0, .12), (-.36, 0, .28), (-.4, 0, .28)], .018, M("#e8413c"), r)
    for x in (-.2, .2):
        for y in (-.14, .14): cil("roda", .055, .04, (x, y, -.245), M(PRETO), (math.pi / 2, 0, 0), r, 12)
    caixa("base", (.5, .34, .03), (0, 0, -.14), A, .01, r)


def _cartao(r, c):
    caixa("cartao", (.58, .03, .36), (0, 0, 0), M(c or "#3a5fd0"), .02, r); caixa("tarja", (.58, .034, .06), (0, 0, .08), M(PRETO), 0, r); caixa("chip", (.09, .036, .07), (-.17, -.002, -.04), M(OURO), .005, r)


def _celular(r, c):
    caixa("corpo", (.3, .04, .58), (0, 0, 0), M(c or PRETO), .03, r); caixa("tela", (.26, .042, .5), (0, -.002, .01), mat("#8fd0ff", .2, emite=1.6), .02, r)


def _grafico(r, c):
    caixa("base", (.6, .1, .03), (0, 0, -.285), M("#3a3f44"), 0, r)
    for k, h in enumerate((.14, .22, .34, .52)): caixa("barra", (.11, .1, h), (-.22 + k * .15, 0, -.27 + h / 2), M(c or ("#49b56a", "#f2c14e", "#ff8a3c", "#e8413c")[k]), .01, r)
    tubo("seta", [(-.26, -.06, -.1), (-.06, -.06, 0), (.08, -.06, .12), (.27, -.06, .3)], .016, M("#f4f6f7"), r)


def _grafico_queda(r, c):
    caixa("base", (.6, .1, .03), (0, 0, -.285), M("#3a3f44"), 0, r)
    for k, h in enumerate((.52, .34, .22, .1)): caixa("barra", (.11, .1, h), (-.22 + k * .15, 0, -.27 + h / 2), M(c or ("#7b8ca0", "#7b8ca0", "#7b8ca0", "#e8413c")[k]), .01, r)
    tubo("seta", [(-.26, -.06, .32), (-.06, -.06, .16), (.08, -.06, .04), (.27, -.06, -.1)], .016, M("#f4f6f7"), r)


def _bolo(r, c):
    """bolo de dois andares com cobertura escorrida, granulado e velas acesas"""
    rd = random.Random(5); Ro, Cr, Ch = mat(c or "#ff8fb0", .6, tex="pele", verniz=.35), mat("#fff3df", .6, tex="pele", verniz=.3), mat("#6a3220", .35, verniz=.8)
    torno("prato", [(0, -.3), (.2, -.3), (.33, -.285), (.34, -.278), (.32, -.275), (0, -.28)], mat("#ffffff", .2, verniz=.8), pai=r, seg=48)
    for ra, z0, z1, m in ((.28, -.275, -.09, Ro), (.185, -.09, .07, Cr)):
        torno("andar", [(0, z0), (ra - .01, z0), (ra, z0 + .012), (ra, z1 - .025), (ra - .008, z1 - .007), (ra - .025, z1), (0, z1)], m, pai=r, seg=52)
    for ra, z, n, m in ((.283, -.095, 13, Ch), (.188, .066, 10, Ro)):
        torno("cobertura", [(0, z + .014), (ra - .02, z + .012), (ra + .003, z), (ra + .004, z - .02), (ra - .004, z - .024)], m, pai=r, seg=52)
        for k in range(n): a = k * W2 / n + .2; h = rd.uniform(.03, .085); esfera("gota", .021, (ra * math.cos(a), ra * math.sin(a), z - h * .55), m, (1, 1, h / .03), r, 14)
    for ra, z in ((.28, -.262), (.185, -.076)):
        for k in range(int(ra * 74)): a = k * W2 / int(ra * 74); esfera("chantili", .02, (ra * math.cos(a), ra * math.sin(a), z), mat("#ffffff", .6, tex="pele"), pai=r, seg=10)
    cs = [mat(k, .4) for k in ("#3aa0ff", "#ffc21f", "#19c4a8", "#ff3d6a", "#ffffff")]
    for _ in range(46): a, q = rd.uniform(0, W2), rd.uniform(.05, .165); caixa("granulado", (.022, .007, .007), (q * math.cos(a), q * math.sin(a), .083), rd.choice(cs), .002, r, (0, 0, rd.uniform(0, 3)))
    for k in range(5): a = k * W2 / 5 + .3; esfera("cereja", .027, (.232 * math.cos(a), .232 * math.sin(a), -.055), mat("#e8182f", .2, verniz=1), pai=r, seg=18)
    for k in range(3):
        x, y = .09 * math.cos(k * 2.1 + .5), .09 * math.sin(k * 2.1 + .5); cil("vela", .014, .15, (x, y, .155), cs[k], pai=r, seg=16)
        for q in range(4): cil("listra", .0146, .012, (x, y, .1 + q * .036), mat("#ffffff", .5), (.25, 0, 0), r, 16)
        cil("pavio", .003, .02, (x, y, .238), mat("#231a3a", .8), pai=r, seg=6); torno("chama", [(0, -.03), (.012, -.022), (.018, -.006), (.012, .016), (0, .045)], mat("#ffb02e", .3, emite=2.2), (x, y, .272), pai=r, seg=16); torno("chama2", [(0, -.018), (.008, -.012), (.009, 0), (0, .02)], mat("#fff2b0", .3, emite=3), (x, y - .012, .264), pai=r, seg=12)


def _pao_forma(r, c):
    for k in range(6): caixa("fatia", (.34, .07, .36), (0, -.2 + k * .08, -.1), M(c or "#e8c48a"), .05, r)


def _banana(r, c): tubo("banana", [(-.26, 0, .12), (-.12, 0, -.08), (.1, 0, -.1), (.27, 0, .1)], .055, M(c or "#f2d048"), r)


def _camisa(r, c):
    V = c or "#d8f23a"; caixa("corpo", (.4, .1, .46), (0, 0, -.06), M(V), .04, r)
    for x in (-1, 1): caixa("manga", (.2, .1, .15), (x * .27, 0, .1), M(V), .03, r, (0, x * .5, 0))
    cil("gola", .08, .04, (0, 0, .18), M("#f4f6f7"), pai=r, seg=12)
    cil("estampa", .15, .02, (0, -.052, -.06), M("#ff4fa3"), (math.pi / 2, 0, 0), r, 20); cil("rosto", .09, .024, (0, -.054, -.06), M("#ffe24a"), (math.pi / 2, 0, 0), r, 16)  # estampa boba: rosto de bolinha, sem pessoa real
    for x in (-1, 1): esfera("olho", .018, (x * .035, -.07, -.04), M(PRETO), pai=r, seg=6)
    tubo("riso", [(-.045, -.07, -.08), (0, -.07, -.105), (.045, -.07, -.08)], .008, M(PRETO), r)


def _carro(r, c):
    caixa("corpo", (.6, .28, .16), (0, 0, -.12), M(c or "#e8413c"), .04, r); caixa("cabine", (.32, .25, .14), (-.03, 0, .02), mat("#9fd8e8", .2), .04, r)
    for x in (-.19, .19):
        for y in (-.14, .14): cil("roda", .075, .05, (x, y, -.22), M(PRETO), (math.pi / 2, 0, 0), r, 14)


def _predio(r, c):
    caixa("corpo", (.3, .3, .6), (0, 0, 0), M(c or "#7b8ca0"), .01, r)
    for j in range(5):
        for i in range(3): caixa("janela", (.06, .02, .07), (-.09 + i * .09, -.151, -.22 + j * .11), mat("#ffe9a0", .3, emite=1.5), 0, r)


def _casa(r, c):
    caixa("corpo", (.46, .4, .34), (0, 0, -.13), M(c or "#f4ead2"), .01, r); cil("telhado", .36, .24, (0, 0, .16), M("#c8321f"), (0, 0, math.pi / 4), r, 4, 0); caixa("porta", (.1, .02, .18), (0, -.201, -.21), M("#6b4526"), 0, r)


def _livro(r, c):
    C1 = mat(c or "#d8324a", .6, tex="pano", verniz=.2); O2 = mat(*OURO)
    for y in (-.055, .055): caixa("capa", (.44, .018, .58), (0, y, 0), C1, .008, r)
    torno("lombada", [(.063, -.29), (.066, -.28), (.066, .28), (.063, .29)], C1, (-.2, 0, 0), pai=r, seg=28); caixa("folhas", (.4, .092, .54), (.008, 0, 0), mat("#fff2d8", .9, tex="papel"), .004, r)
    for k in range(9): caixa("folha", (.402, .003, .542), (.009, -.036 + k * .009, 0), mat("#d8c8a4", .9), 0, r)
    for z in (-.2, .2): tubo("nervo", [(-.2 + .068 * math.cos(a), .068 * math.sin(a), z) for a in (1.6, 2.4, 3.14, 3.9, 4.7)], .008, O2, r)
    for x in (-1, 1):
        for z in (-1, 1): caixa("canto", (.07, .13, .07), (x * .19, 0, z * .26), O2, .008, r)
    cil("selo", .1, .02, (.01, -.064, .05), O2, (math.pi / 2, 0, 0), r, 40); texto("titulo", "?", .24, (.01, -.078, .05), C1, prof=.008, pai=r); caixa("filete", (.3, .012, .02), (.01, -.064, -.14), O2, .004, r); caixa("fita", (.03, .006, .16), (.1, 0, -.33), mat("#ffc21f", .6, tex="pano"), .002, r)


def _bau(r, c):
    caixa("caixa", (.56, .36, .28), (0, 0, -.16), M(c or "#6b4526"), .02, r); cil("tampa", .18, .56, (0, 0, -.02), M(c or "#7a5030"), (0, math.pi / 2, 0), r, 16)
    for x in (-.2, .2): caixa("cinta", (.05, .37, .3), (x, 0, -.15), M(OURO), .005, r)
    caixa("fecho", (.07, .03, .08), (0, -.185, -.06), M(OURO), .01, r)


def _trofeu(r, c):
    caixa("base", (.24, .24, .08), (0, 0, -.26), M("#3a2a1e"), .01, r); cil("haste", .03, .14, (0, 0, -.15), M(c or OURO), pai=r, seg=10)
    torno("taca", [(0, -.08), (.05, -.08), (.17, .08), (.19, .26), (.17, .26), (.14, .1), (0, -.04)], M(c or OURO), pai=r, seg=18)
    for x in (-1, 1): tubo("asa", [(x * .17, 0, .2), (x * .27, 0, .16), (x * .22, 0, .02), (x * .13, 0, .02)], .018, M(c or OURO), r)


def _lampada_ideia(r, c):
    esfera("bulbo", .22, (0, 0, .06), mat(c or "#fff0a0", .2, emite=4), pai=r, seg=18); cil("rosca", .1, .14, (0, 0, -.2), M(ACO), pai=r, seg=12)
    for k in range(8): a = W2 * k / 8; caixa("raio", (.02, .02, .1), (.36 * math.cos(a), 0, .06 + .36 * math.sin(a)), mat("#ffd84a", .3, emite=3), 0, r, (0, math.pi / 2 - a, 0))


def _globo(r, c):
    esfera("mar", .24, (0, 0, .04), M(c or "#3aa0e0"), pai=r, seg=20)
    for k, (a, b, s) in enumerate(((.4, .3, .1), (2.2, -.2, .12), (3.6, .5, .08), (5.0, -.1, .11), (1.2, -.6, .07))): esfera("terra", s, (.2 * math.cos(a) * math.cos(b), .2 * math.sin(a) * math.cos(b), .04 + .2 * math.sin(b)), M("#49b56a"), (1.2, 1.2, .8), r, 8)
    tubo("arco", [(.3 * math.cos(a), 0, .04 + .3 * math.sin(a)) for a in (-1.3, -.6, 0, .6, 1.3)], .015, M(OURO), r); cil("pe", .16, .04, (0, 0, -.28), M("#6b4526"), pai=r, seg=14); cil("haste", .015, .1, (0, 0, -.24), M(OURO), pai=r, seg=6)


def _mapa(r, c):
    caixa("papel", (.6, .02, .44), (0, 0, 0), M(c or "#f1e2b8"), .01, r)
    for x, z, s in ((-.14, .05, .1), (.1, -.04, .13), (.18, .12, .06)): esfera("terra", s, (x, -.012, z), M("#8fbf6a"), (1, .08, .8), r, 8)
    tubo("rota", [(-.2, -.02, -.12), (-.05, -.02, .0), (.1, -.02, -.1), (.22, -.02, .08)], .008, M("#e8413c"), r)


def _pino(r, c): esfera("cabeca", .16, (0, 0, .12), M(c or "#e8413c"), pai=r, seg=14); cil("ponta", .11, .34, (0, 0, -.13), M(c or "#e8413c"), (math.pi, 0, 0), r, 14, 0); esfera("furo", .06, (0, -.12, .12), M("#f4f6f7"), pai=r, seg=8)


# bandeiras de faixas (desenho público): direção das faixas e cores, de cima para baixo ou da esquerda para a direita
BANDEIRAS = {"holanda": ("h", ["#ae1c28", "#ffffff", "#21468b"]), "belgica": ("v", ["#111111", "#fdda24", "#ef3340"]), "franca": ("v", ["#0055a4", "#ffffff", "#ef4135"]),
             "alemanha": ("h", ["#111111", "#dd0000", "#ffce00"]), "italia": ("v", ["#009246", "#ffffff", "#ce2b37"]), "irlanda": ("v", ["#169b62", "#ffffff", "#ff883e"]),
             "russia": ("h", ["#ffffff", "#0039a6", "#d52b1e"]), "austria": ("h", ["#ed2939", "#ffffff", "#ed2939"]), "polonia": ("h", ["#ffffff", "#dc143c"]),
             "ucrania": ("h", ["#0057b7", "#ffd700"]), "indonesia": ("h", ["#ff0000", "#ffffff"]), "luxemburgo": ("h", ["#ed2939", "#ffffff", "#00a1de"]),
             "hungria": ("h", ["#ce2939", "#ffffff", "#477050"]), "romenia": ("v", ["#002b7f", "#fcd116", "#ce1126"]), "nigeria": ("v", ["#008751", "#ffffff", "#008751"]),
             "peru": ("v", ["#d91023", "#ffffff", "#d91023"]), "colombia": ("h", ["#fcd116", "#fcd116", "#003893", "#ce1126"]), "estonia": ("h", ["#0072ce", "#111111", "#ffffff"]),
             "lituania": ("h", ["#fdb913", "#006a44", "#c1272d"]), "bulgaria": ("h", ["#ffffff", "#00966e", "#d62612"]), "japao": ("o", ["#ffffff", "#bc002d"])}


def _pano(cor):
    """cor de bandeira: a luz da cena lava vermelho e amarelo (o juiz viu salmão); entra mais escura e fosca"""
    v = [int(cor.lstrip("#")[k:k + 2], 16) for k in (0, 2, 4)]
    if min(v) < 200: v = [int(x * .62) for x in v]  # branco fica branco
    return mat("#%02x%02x%02x" % tuple(v), .95)


def _bandeira(r, c, faixas=None):
    cil("mastro", .016, .6, (-.22, 0, 0), M("#6b4526"), pai=r, seg=8); esfera("ponta", .03, (-.22, 0, .31), M(OURO), pai=r, seg=8)
    if not faixas: caixa("pano", (.4, .015, .26), (-.01, 0, .15), M(c or "#e8413c"), .01, r); return
    d, cs = faixas; n = len(cs)
    if d == "o": caixa("pano", (.4, .015, .26), (-.01, 0, .15), _pano(cs[0]), 0, r); cil("disco", .075, .02, (-.01, 0, .15), _pano(cs[1]), (math.pi / 2, 0, 0), r, 20); return
    for k, cor in enumerate(cs):
        if d == "h": caixa("faixa", (.4, .015, .26 / n), (-.01, 0, .28 - .26 / n * (k + .5)), _pano(cor), 0, r)
        else: caixa("faixa", (.4 / n, .015, .26), (-.21 + .4 / n * (k + .5), 0, .15), _pano(cor), 0, r)


def _fronteira(r, c):
    """linha de fronteira pintada no chão, com cruzes brancas (vai da câmera para o fundo)"""
    caixa("linha", (.05, .6, .012), (0, 0, -.294), M(c or "#f4f6f7"), 0, r)
    for k in range(5): caixa("cruz", (.16, .03, .014), (0, -.24 + k * .12, -.293), M(c or "#f4f6f7"), 0, r)


def _linha_tempo(r, c):
    """linha do tempo deitada no chão: 6 blocos em fila com seta na ponta; só o último é claro (o 'depois')"""
    for k in range(6):
        ult = k == 5
        caixa("bloco", (.05, .1, .035), (-.15 + k * .058, 0, -.28), mat(c or "#f5b800", .4, emite=.35) if ult else M("#33415c" if k % 2 else "#27324a"), .008, r)
        if k: caixa("risco", (.006, .12, .06), (-.179 + k * .058, 0, -.275), M("#f4f6f7"), 0, r)
    cil("seta", .055, .07, (.2, 0, -.28), mat(c or "#f5b800", .4, emite=.35), (0, math.radians(90), 0), r, 3, 0)


def _plateia(r, c):
    """quatro pessoas de pino: só uma acesa olhando (mostra '1 em 4' sem legenda)"""
    for k in range(4):
        m = mat(c or "#ffd84a", .3, emite=1.6) if k == 0 else M("#6b7280"); x = -.225 + k * .15
        cil("corpo", .06, .34, (x, 0, -.13), m, pai=r, seg=10, r2=.03); esfera("cabeca", .065, (x, 0, .1), m, pai=r, seg=10)


def _mapa_enclaves(r, c):
    """mapa de retalhos: pedaços de um país dentro do outro"""
    caixa("papel", (.6, .02, .46), (0, 0, 0), M(c or "#f2d98a"), .01, r)
    for k, (x, z, w, h) in enumerate(((-.18, .1, .14, .1), (.02, .13, .1, .08), (.17, .05, .12, .13), (-.1, -.06, .12, .1), (.08, -.1, .16, .09), (-.21, -.15, .08, .07), (.2, -.16, .07, .06))):
        caixa("enclave", (w, .026, h), (x, -.003, z), M("#e8693c"), .01, r, (0, .2 * (k % 3 - 1), 0))
        if k % 2 == 0: caixa("miolo", (w * .35, .03, h * .35), (x, -.005, z), M("#f2d98a"), 0, r)


def _planeta(r, c):
    esfera("planeta", .23, (0, 0, 0), M(c or "#e0905a"), pai=r, seg=20); torno("anel", [(.3, 0), (.4, 0)], M("#f1d9a0"), rot=(.4, .2, 0), pai=r, seg=24)


def _lua(r, c):
    esfera("lua", .27, (0, 0, 0), M(c or "#e6e2d2"), pai=r, seg=20)
    for a, b in ((.3, .4), (1.5, -.3), (-.9, .1), (2.6, .5)): esfera("cratera", .06, (.25 * math.sin(a) * math.cos(b), -.25 * math.cos(a) * math.cos(b), .25 * math.sin(b)), M("#bdb8a6"), (1, .4, 1), r, 8)


def _regua(r, c):
    caixa("regua", (.62, .03, .13), (0, 0, 0), mat(c or "#ffc21f", .4, verniz=.6), .01, r)
    for k in range(25): caixa("marca", (.006, .034, .055 if k % 4 == 0 else .035 if k % 2 == 0 else .022), (-.288 + k * .024, 0, .04 if k % 4 == 0 else .048), mat("#231a3a", .5), .001, r)
    for k in range(7): texto("n", str(k), .05, (-.288 + k * .096, -.017, -.02), mat("#231a3a", .5), prof=.002, pai=r)


def _lupa(r, c):
    tubo("aro", [(.17 * math.cos(a), 0, .1 + .17 * math.sin(a)) for a in [k * W2 / 10 for k in range(10)]], .025, M(c or PRETO), r, True)
    cil("lente", .16, .012, (0, 0, .1), mat("#bfe8f4", .1, alfa=.4), (math.pi / 2, 0, 0), r, 20); cil("cabo", .03, .26, (.17, 0, -.16), M("#6b4526"), (0, -.7, 0), r, 10)


def _cerebro(r, c):
    for x in (-1, 1):
        esfera("lobo", .19, (x * .11, 0, .02), M(c or "#f08aa8"), (1, 1.25, .95), r, 14)
        for k in range(3): tubo("dobra", [(x * (.06 + k * .07), -.2, .02), (x * (.1 + k * .06), -.1, .17 - k * .02), (x * (.07 + k * .07), .1, .19 - k * .03)], .018, M("#d86a8c"), r)
    esfera("cerebelo", .09, (0, .16, -.12), M("#d86a8c"), pai=r, seg=10)


def _coracao(r, c):
    for x in (-1, 1): esfera("lobo", .17, (x * .11, 0, .08), M(c or "#e8413c"), pai=r, seg=14)
    cil("ponta", .235, .32, (0, 0, -.12), M(c or "#e8413c"), (math.pi, 0, 0), r, 4, 0).scale = (1, .7, 1)


def _estrela(r, c):
    for k in range(5): a = W2 * k / 5; cil("ponta", .1, .22, (.17 * math.sin(a), 0, .17 * math.cos(a)), mat(c or "#ffd84a", .3, emite=1.5), (0, a, 0), r, 4, 0)
    esfera("miolo", .14, (0, 0, 0), mat(c or "#ffd84a", .3, emite=1.5), (1, .5, 1), r, 10)


def _pedra(r, c): esfera("pedra", .28, (0, 0, -.08), M(c or "#8a8f94"), (1.1, .9, .75), r, 8)


def _arvore(r, c):
    cil("tronco", .05, .26, (0, 0, -.17), M("#6b4526"), pai=r, seg=8)
    for k, (z, ra) in enumerate(((0, .2), (.12, .16), (.22, .1))): esfera("copa", ra, (0, 0, z), M(c or "#49b56a"), pai=r, seg=10)


def _porta(r, c, estrago=0):
    """porta de cofre com batente, rebites, volante e placa; a folha gira na dobradiça (`mov` abre) e deixa ver a luz de fora"""
    Fe, Fo, Am = mat("#3a2f6a", .45, tex="vinil", verniz=.4), mat(c or "#12a89a", .42, tex="vinil", verniz=.7), mat("#ffb400", .35, .2, verniz=.6); Aco = mat(*ACO)
    if estrago in (4, 6):  # saída de luz: não se vê o que há do outro lado
        plano("clarao", .275, .57, (0, .052, -.005), mat("#ffffff", 1, emite=1.5, ceu=dict(cores=("#ffffff", "#fff6cf", "#ffe08a", "#ffb84a"), nuvem=0, semente=2)), r, (math.pi / 2, 0, 0))
        r.facho = vazio("facho_v", (0, 0, 0), r); malha("facho", [(-.13, -.03, -.293), (.13, -.03, -.293), (.24, -.42, -.293), (-.24, -.42, -.293)], [(0, 1, 2, 3)], [mat("#fff0b0", 1, emite=.75, alfa=.5)], r.facho)
    else:
        fu_ = .20 if estrago == 10 else 0  # 10: porta de vidro, com a Bélgica inteira do lado de fora
        if fu_:
            for x in (-1, 1): caixa("tunel", (.02, .22, .60), (x * .147, .15, 0), Fe, .004, r)
            caixa("tunel", (.30, .22, .02), (0, .15, .30), Fe, .004, r); caixa("degrau", (.30, .22, .02), (0, .15, -.298), mat("#c8b48a", .8, tex="reboco"), .004, r)
        plano("la_fora", .275 + fu_ * .1, .57 + fu_ * .15, (0, .052 + fu_, -.005), mat("#ffffff", 1, emite=1.35, ceu=dict(cores=("#fff6c8", "#c8f0ff", "#7ccaff", "#3f9cf0"), nuvem=.8, semente=6)), r, (math.pi / 2, 0, 0))  # céu do lado de fora
        esfera("morro", .16, (-.05, .05 + fu_, -.36), mat("#5fd06a", .8, emite=.5), (1, .06, 1), r, 28); esfera("morro2", .13, (.1, .046 + fu_, -.345), mat("#3fb857", .8, emite=.45), (1, .06, 1), r, 28)
    for x in (-1, 1): caixa("batente", (.045, .1, .62), (x * .155, .02, 0), Fe, .008, r)
    caixa("verga", (.355, .11, .05), (0, .02, .295), Fe, .008, r); caixa("soleira", (.33, .1, .012), (0, .01, -.294), Fe, .004, r)
    for z in (-.24, -.12, 0, .12, .24):
        for x in (-1, 1): esfera("rebite", .008, (x * .155, -.032, z), Aco, pai=r, seg=10)
    f = vazio("folha", (-.133, -.03, 0), r); f.rotation_mode = "XYZ"; r.folha = f
    if estrago == 10:
        for x in (.015, .251): caixa("montante", (.030, .035, .56), (x, 0, -.005), Fo, .006, f)
        for z in (-.27, .26): caixa("travessa", (.266, .035, .034), (.133, 0, z), Fo, .006, f)
        caixa("vidro", (.21, .006, .50), (.133, 0, -.005), mat("#dff6ff", .05, alfa=.05), .001, f)
        for x, l in ((.075, .16), (.105, .09)): caixa("reflexo", (.010, .002, l), (x, -.006, .12), mat("#ffffff", .4, emite=.8, alfa=.45), 0, f, (0, .5, 0))
        for z in (-.2, .2): caixa("dobradica", (.05, .02, .03), (.02, -.022, z), Am, .004, f)
        caixa("puxador", (.018, .03, .10), (.251, -.03, -.03), Am, .006, f); return
    caixa("chapa", (.266, .035, .56), (.133, 0, -.005), Fo, .01, f)
    for z in (-.18, .19): caixa("painel", (.2, .012, .14), (.133, -.02, z), mat(c or "#0e8f84", .5, tex="vinil", verniz=.5), .006, f)
    for z in (-.2, .2): caixa("dobradica", (.05, .02, .03), (.02, -.022, z), Am, .004, f)
    v = vazio("volante", (.133, -.035, 0), f); aro_ = [(.056 * math.cos(a), 0, .056 * math.sin(a)) for a in [k * W2 / 12 for k in range(12)]]; tubo("roda", aro_, .0085, Am, v, True, lados=12)
    for k in range(3): cil("raio", .005, .11, (0, 0, 0), Am, (0, k * math.pi / 3, 0), v, 10)
    esfera("miolo", .015, (0, -.006, 0), Aco, pai=v, seg=16)
    caixa("trinco", (.05, .03, .022), (.245, -.02, 0), Aco, .004, f)
    if estrago == 19:  # poeira que salta das frestas do batente em cada pancada
        r.mexe2 = []
        for k in range(42): q = vazio("po", (0, 0, 0), r); [esfera("po_m", r_, v_, mat("#ffe6bd", 1, tex="liso", alfa=.34, emite=.25), (1, 1, .85), q, 12) for r_, v_ in ((.62, (0, 0, 0)), (.46, (-.62, .1, .12)), (.40, (.60, -.1, .20)), (.36, (.12, .1, .62)), (.30, (-.30, 0, -.55)))]; r.mexe2.append(q)
    if estrago in (6, 7):  # tranca: duas barras de aço atravessadas e um cadeado; caem sozinhas quando a porta abre (6 = clarão atrás, 7 = clarão e sem folha solta)
        r.trava = t = vazio("trava", (0, 0, 0), r); Lj, Za = mat("#ffb400", .35, .2, verniz=.8), mat("#231a3a", .5)
        for z in (.205, -.235):
            caixa("barra_t", (.40, .03, .044), (0, -.082, z), Aco, .008, t)
            for x in (-1, 1): caixa("garra", (.04, .06, .075), (x * .165, -.066, z), Fe, .008, t); esfera("rebite", .010, (x * .165, -.1, z), Lj, pai=t, seg=12)
        k = r.cadeado = vazio("cadeado", (0, -.10, .20), t); tubo("argola", [(-.032, 0, -.05), (-.032, 0, -.005), (-.018, 0, .022), (.018, 0, .022), (.032, 0, -.005), (.032, 0, -.05)], .0095, Aco, k, lados=12)
        caixa("cad", (.105, .04, .088), (0, 0, -.085), Lj, .016, k); esfera("fech", .014, (0, -.02, -.075), Za, (1, .5, 1), k, 14); caixa("fech2", (.010, .012, .034), (0, -.018, -.095), Za, .002, k)
    if estrago == 8:  # janela na folha, com a Bélgica furiosa espiando do lado de fora
        plano("vidro", .19, .17, (.133, -.0195, .145), mat("#ffffff", 1, emite=1.3, ceu=dict(cores=("#e8fbff", "#a8e4ff", "#5fb8f5"), nuvem=.5, semente=6)), f, (math.pi / 2, 0, 0))
        for x in (-1, 1): caixa("jan", (.02, .05, .20), (.133 + x * .102, -.03, .145), Am, .004, f)
        for z in (-1, 1): caixa("jan", (.224, .05, .02), (.133, -.03, .145 + z * .092), Am, .004, f)
        q = vazio("espia", (.133, -.034, .135), f); q.scale = (.30, .30, .30); mapas.belgica(q, None, 6); r.mexe2 = [q]
    if estrago in (4, 6): return
    # estrago 1 e 2: a pancada de fora estufa a chapa num calombo redondo; no 3 (sem calombo: ninguém entendia o que era) duas presas furam a chapa e abrem pétalas de metal
    Vi, Mf, Cl = mat("#2a1a5e", .7), mat("#fff0d0", .3, verniz=.7), mat(clareia(c or "#12a89a", .5), .5, emite=.45)
    for x, z, q, g in (((.133, -.16, .1, 1),) if estrago == 1 else ((.133, .165, .105, 1), (.12, -.17, .09, 2)) if estrago == 2 else ((.10, .155, .085, 1), (.165, -.165, .095, 2), (.133, .0, .10, 3)) if estrago in (9, 19) else ()):
        if estrago in (9, 19): pf = vazio("amasso", (0, 0, 0), f); r.amassos = getattr(r, "amassos", []) + [pf]  # 9: um calombo por pancada, na hora dela ('arromba')
        else: pf = f
        n, m = 60, 12; borda = lambda a: q * (1 + .1 * math.sin(2 * a + g) + .06 * math.sin(3 * a + 2 * g)); vs = []
        for u in range(m):
            e = 1 - u / m  # 1 na beira, 0 na ponta
            for k in range(n): a = k * W2 / n; vs.append((x + borda(a) * e * math.cos(a), -.0165 - q * (.2 * (1 - e ** 6) + .08 * (1 - e)) - .004 * (e > .99), z + borda(a) * e * math.sin(a)))  # beira dura e topo chato: chapa empurrada por algo pesado
        vs.append((x, -.0165 - q * .28, z)); L = len(vs) - 1
        malha("amassado", vs, [(u * n + k, u * n + (k + 1) % n, (u + 1) * n + (k + 1) % n, (u + 1) * n + k) for u in range(m - 1) for k in range(n)], [Fo], pf, True); malha("ponta", vs, [((m - 1) * n + k, (m - 1) * n + (k + 1) % n, L) for k in range(n)], [Fo], pf, True)
    for x, z, e in ((.085, .17, -1), (.181, .17, 1)) if estrago in (3, 5) else ():
        if e < 0: g = vazio("presas", (0, 0, 0), f); r.presas = g if estrago == 3 else None  # a cena faz as presas furarem na hora da pancada
        cil("furo", .036, .006, (x, -.0275, z), mat("#0d0820", .9), (math.pi / 2, 0, 0), g, 28)
        for k in range(9):  # chapa rasgada em pontas, dobradas para dentro da sala (o avesso do metal é claro)
            a = k * W2 / 9 + .2; P = lambda b, d, y: (x + d * math.cos(b), y, z + d * math.sin(b)); malha("lasca", [P(a - .35, .032, -.029), P(a + .35, .032, -.029), P(a, .06, -.05)], [(0, 1, 2)], [Cl], g); malha("lasca2", [P(a - .35, .032, -.029), P(a + .35, .032, -.029), P(a, .06, -.05)], [(0, 2, 1)], [Cl], g)
        if estrago == 3: tubo("presa", [(x, .0, z), (x + e * .012, -.07, z - .035), (x + e * .04, -.13, z - .05), (x + e * .07, -.18, z - .015), (x + e * .068, -.2, z + .045), (x + e * .05, -.2, z + .08)], .025, Mf, g, lados=20, passos=8, fim=.16)


def _sofa(r, c):
    caixa("assento", (.6, .3, .14), (0, 0, -.2), M(c or "#8a5ad0"), .04, r); caixa("encosto", (.6, .1, .3), (0, .12, -.05), M(c or "#8a5ad0"), .04, r)
    for x in (-1, 1): caixa("braco", (.1, .3, .22), (x * .27, 0, -.15), M(c or "#7a4ac0"), .04, r)


def _geladeira(r, c):
    caixa("corpo", (.3, .28, .6), (0, 0, 0), M(c or "#e6ecef"), .02, r); caixa("fresta", (.3, .285, .012), (0, 0, .1), M("#8a949a"), 0, r)
    for z in (.2, -.05): caixa("puxador", (.02, .03, .12), (-.1, -.15, z), M(ACO), .005, r)


def _microondas(r, c):
    caixa("corpo", (.56, .34, .32), (0, 0, -.14), M(c or "#e6ecef"), .02, r); caixa("porta", (.36, .02, .24), (-.07, -.171, -.14), mat("#22262b", .2), .01, r); caixa("painel", (.1, .02, .24), (.2, -.171, -.14), M("#8a949a"), 0, r)


def _mamute(r, c, tromba=None):
    """mamute de lã: corpo em mechas, presas curvas e olhos. Cabeça, tromba e patas giram (r.mexe)"""
    P, P2, Mf = mat(c or "#b0602e", .95, tex="trico"), mat("#8a4420", .95, tex="trico"), mat("#fff0d0", .3, verniz=.7); rd = random.Random(3)
    H = vazio("cab_m", (0, -.1, .1), r); T = vazio("tromba_m", (0, -.225, -.03 if tromba else 0), H); h = lambda x, y, z: (x, y + .1, z - .1); r.mexe = dict(cabeca=H, tromba=T, patas=[])
    esfera("corpo", .2, (0, .06, 0), P, (1, 1.3, .95), r); esfera("corcova", .13, (0, .0, .13), P2, (1, 1.2, .8), r); esfera("cabeca", .145, h(0, -.21, .11), P, pai=H); esfera("topete", .085, h(0, -.2, .235), P2, (1, 1, .8), H)
    for k in range(5): esfera("mecha", .03, h((k - 2) * .035, -.285, .235 - abs(k - 2) * .012), P2, (.7, .7, 1.7), H)
    cam = tromba or [(0, .02, .0), (.0, -.07, -.09), (.01, -.075, -.2), (.03, -.1, -.27), (.055, -.16, -.275), (.06, -.19, -.23)]; tubo("tromba", cam, .05, P, T, lados=22, passos=10, fim=.5)
    esfera("bico", .026, cam[-1], mat("#e58a8a", .7), pai=T, seg=16); esfera("raiz", .052, cam[0], P, pai=T, seg=24)
    for x in (-1, 1):
        pr = [h(x * .085, -.28, .06), h(x * .125, -.35, -.01), h(x * .175, -.43, -.05), h(x * .21, -.52, -.03), h(x * .2, -.58, .04), h(x * .165, -.6, .11)]  # presa curva que afina até a ponta
        tubo("presa", pr, .031, Mf, H, lados=18, passos=8, fim=.22); esfera("ponta", .0075, pr[-1], Mf, pai=H, seg=12)
        o = esfera("orelha", .1, h(x * .165, -.17, .13), P2, (.28, .8, 1.05), H); o.rotation_euler = (0, 0, x * .5)
        esfera("olho", .022, h(x * .06, -.325, .155), mat("#ffffff", .15, verniz=1), pai=H); esfera("pupila", .013, h(x * .062, -.342, .155), mat("#17100e", .1, verniz=1), pai=H)
        for y in (-.09, .2):
            L = vazio("pata_m", (x * .105, y, -.06), r); r.mexe["patas"].append(L); torno("pata", [(0, -.24), (.062, -.24), (.07, -.225), (.064, -.14), (.075, -.02)], P, (0, 0, 0), pai=L)
            for q in range(3): esfera("unha", .015, ((q - 1) * .03, -.06, -.227), Mf, (1, .6, .9), L)
    for k in range(26): a = k * W2 / 26; esfera("franja", .034, (.185 * math.sin(a), .06 + .245 * math.cos(a), -.085 + rd.uniform(-.015, .015)), P2, (.7, .7, 1.8), r)
    tubo("rabo", [(0, .31, .05), (0, .37, -.02), (0, .37, -.1)], .016, P2, r)


def _fumaca(r, c):
    for k, (x, z, q) in enumerate(((0, -.12, .2), (-.18, .0, .15), (.18, .02, .16), (0, .14, .14), (.12, -.2, .1), (-.12, -.22, .11), (.27, -.12, .08), (-.27, -.14, .08))): esfera("puff", q * .85, (x, .03 * k - .1, z), mat("#fff3e2", 1, tex="pele", verniz=0), (1, .8, .92), r, 24)


def _holofote(r, c):
    cil("corpo", .13, .26, (0, 0, .1), M(PRETO), (math.radians(70), 0, 0), r, 14, .19); cil("luz", .18, .02, (0, -.13, .15), mat(c or "#fff6c8", .2, emite=5), (math.radians(70), 0, 0), r, 14); cil("pe", .02, .3, (0, .03, -.14), M(ACO), pai=r, seg=6); cil("base", .13, .03, (0, .03, -.285), M(PRETO), pai=r, seg=12)
    cil("facho", .18, .34, (0, -.29, .21), mat(c or "#fff6c8", .2, emite=.5, alfa=.1), (math.radians(70), 0, 0), r, 16, .3)


def _codigo_barras(r, c):
    caixa("papel", (.58, .02, .38), (0, 0, 0), M("#f4f6f7"), .01, r)
    for k, w in enumerate((3, 1, 2, 1, 3, 2, 1, 1, 3, 1, 2, 3, 1, 2)): caixa("barra", (.006 * w, .024, .28), (-.25 + k * .038, 0, .02), M(PRETO), 0, r)


def _gota(r, c): esfera("gota", .2, (0, 0, -.08), mat(c or "#5fc8f0", .1, alfa=.9), pai=r, seg=14); cil("ponta", .185, .3, (0, 0, .14), mat(c or "#5fc8f0", .1, alfa=.9), pai=r, seg=14, r2=0)


def _gelo(r, c): caixa("gelo", (.42, .42, .42), (0, 0, -.09), mat(c or "#cfeef8", .1, alfa=.75), .05, r, (0, 0, .4))


def _sol(r, c):
    esfera("sol", .2, (0, 0, 0), mat(c or "#ffc84a", .3, emite=3), pai=r, seg=16)
    for k in range(10): a = W2 * k / 10; cil("raio", .035, .1, (.28 * math.sin(a), 0, .28 * math.cos(a)), mat("#ffc84a", .3, emite=3), (0, a, 0), r, 4, 0)


def _nuvem(r, c):
    for x, z, s in ((-.16, -.04, .15), (0, .03, .2), (.17, -.03, .15), (0, -.08, .16)): esfera("puff", s, (x, 0, z), M(c or "#f4f6f7"), pai=r, seg=10)


def _caixa(r, c):
    caixa("caixa", (.5, .5, .5), (0, 0, -.05), M(c or "#c8a06a"), .02, r); caixa("fita", (.52, .09, .52), (0, 0, -.05), M("#8a6a3a"), .01, r)


def _etiqueta(r, c):
    caixa("etiqueta", (.5, .03, .32), (.03, 0, 0), M(c or "#f2c14e"), .04, r); cil("furo", .03, .04, (-.16, 0, 0), M(PRETO), (math.pi / 2, 0, 0), r, 10); tubo("fio", [(-.16, 0, 0), (-.26, 0, .1), (-.3, 0, .24)], .008, M("#f4f6f7"), r)


def _cronometro(r, c):
    cil("aro", .28, .08, (0, 0, -.03), M(c or ACO), (math.pi / 2, 0, 0), r); cil("face", .24, .02, (0, -.04, -.03), M(CREME), (math.pi / 2, 0, 0), r)
    caixa("ponteiro", (.02, .02, .2), (0, -.055, .06), M("#e8413c"), 0, r); cil("botao", .05, .09, (0, 0, .29), M(c or ACO), pai=r, seg=10)
    for a in (-.6, .6): cil("botao2", .03, .06, (.26 * math.sin(a), 0, -.03 + .28 * math.cos(a)), M(c or ACO), (0, a, 0), r, 8)
    for k in range(12): a = W2 * k / 12; caixa("marca", (.012, .02, .04), (.2 * math.sin(a), -.052, -.03 + .2 * math.cos(a)), M(PRETO), 0, r, (0, a, 0))


def _pergaminho(r, c):
    caixa("folha", (.44, .02, .52), (0, 0, 0), M(c or "#ead9a8"), .005, r)
    for z in (-.27, .27): cil("rolo", .04, .5, (0, 0, z), M("#c9a870"), (0, math.pi / 2, 0), r, 10)
    for k in range(6): caixa("linha", (.32 - (k % 3) * .06, .024, .02), (-.02 * (k % 3), -.004, .17 - k * .07), M("#5a3a22"), 0, r)


def _tabua_pedra(r, c):
    caixa("argila", (.44, .09, .56), (0, 0, -.02), M(c or "#c99a66"), .07, r)
    for j in range(5):
        for i in range(6): cil("cunha", .016, .05, (-.15 + i * .06 + (j % 2) * .015, -.046, .2 - j * .095), M("#6a4326"), (math.pi / 2, 0, 0), r, 3, 0)


def _piramide(r, c):
    """pirâmide de blocos em degraus, com a ponta clara"""
    rd = random.Random(2); n = 18
    for j in range(n):
        q = .3 * (1 - j / n); cor = "#f6e3b0" if j >= n - 2 else rd.choice(("#e8b865", "#e0ad58", "#eec274")); caixa("degrau", (2 * q, 2 * q, .46 / n), (0, 0, -.3 + (j + .5) * .46 / n), mat(c or cor, .9, tex="reboco"), .004, r)
        for k in range(max(1, int(q * 24))): x = -q + (k + .5 + (j % 2) * .3) * 2 * q / max(1, int(q * 24)); caixa("junta", (.0025, .004, .022), (min(q - .01, x), -q - .0005, -.3 + (j + .5) * .46 / n), mat("#a8742e", .9), 0, r)


def prisma(nome, pl, y0, y1, m, pai):
    """contorno (x, z) no sentido do relógio, com espessura de y0 a y1"""
    k = len(pl); vs = [(x, y, z) for y in (y0, y1) for x, z in pl]; malha(nome, vs, [(0, i + 1, i) for i in range(1, k - 1)] + [(0, i, i + 1) for i in range(1, k - 1)], [m], pai); malha(nome + "_l", vs, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [(k + i, k + (i + 1) % k, (i + 1) % k, i) for i in range(k)], [m], pai)


def _relogio_vida(r, c):
    """macro no 12 do relógio gigante, para tam 1.148 em quadro 'corpo' (1 unidade = 1 metro; o chão é z = -0,3): trilho dos minutos onde a gente fica em pé,
    a marca do 12, o MESMO ponteiro preto e grosso saindo dela 0,9 grau e a fatia vermelha entre os dois (80 de 31.700 anos). O eixo fica 5,3 m abaixo do trilho"""
    Pp, P, A, Vm, V = mat("#fff6e2", .55, tex="papel", verniz=.35), mat("#231a3a", .4, verniz=.5), M(c or OURO), mat("#ff1f33", .4, emite=.25), .95; a1 = math.radians(.9); R = 5.3; pv = V - R
    arco = lambda q, y, x1=1.6, n=16: [((q) * math.sin(k * x1 / q / n), y, pv + q * math.cos(k * x1 / q / n)) for k in range(-n, n + 1)]
    caixa("disco", (4.4, .06, 4.6), (0, .30, 1.0), Pp, 0, r); tubo("trilho", arco(R - .035, .02), .042, A, r, lados=16); tubo("trilho2", arco(R - .035, .16), .042, A, r, lados=16)
    n = 16; t0, t1 = arco(R, -.02), arco(R, .28); malha("piso_t", t0 + t1, [(k, k + 1, 2 * n + 2 + k, 2 * n + 1 + k) for k in range(2 * n)], [A], r); tubo("aro_g", arco(R + 1.12, .1), .10, A, r, lados=20)
    texto("hora", "12", .36, (.0, .262, V + .62), P, prof=.02, pai=r)
    for k in range(-3, 4):
        if k: x = R * math.sin(k * math.radians(6)); m = caixa("minuto_m", (.05, .02, .2), (x * .97, .255, pv + (R - .2) * math.cos(k * math.radians(6))), P, .01, r, (0, k * math.radians(6), 0))
    for k in range(9): caixa("partida", (.020, .02, .07), (-.012, .255, V - .12 - k * .105), P, .003, r)
    F = lambda z: (z - pv) * math.tan(a1)  # largura da fatia em cada altura
    r.vida = [malha("fatia", [(0, .25, -.6), (0, .25, V - .09), (F(V), .25, V - .09), (F(-.6), .25, -.6)], [(0, 2, 1), (0, 3, 2), (0, 1, 2), (0, 2, 3)], [Vm], r), None, a1]
    h = vazio("agulha", (0, .20, pv), r); h.rotation_euler = (0, a1, 0); r.vida[1] = h; zt = R - .085  # corpo grosso como o dos outros relógios, ponta longa e fina
    pf = [(-.115, 3.6), (-.115, zt - .62), (-.03, zt - .48), (-.014, zt - .10), (0, zt), (.014, zt - .10), (.03, zt - .48), (.115, zt - .62), (.115, 3.6)]
    prisma("haste", pf, -.03, .03, P, h)
    # uma placa só, com o bico na fatia: a vida inteira cabe ali
    pl = [(-.60, .17), (-.13, .17), (-.03, .03), (-.13, -.38), (-.60, -.38)]; z0 = V - .29
    prisma("placa_b", [(x, z0 + z) for x, z in pl], .16, .22, mat("#ffffff", .5), r); prisma("placa_v", [(-.34 + (x + .34) * .95, z0 - .10 + (z + .10) * .93) for x, z in pl], .14, .17, mat("#e8102a", .4, verniz=.6), r)
    texto("et_t", "<1°", .46, (-.36, .12, z0 - .02), mat("#ffffff", .5, emite=.35), prof=.012, pai=r); texto("et_u", "YOUR LIFE", .132, (-.365, .12, z0 - .275), mat("#ffe27a", .5, emite=.3), prof=.008, pai=r)
    r.area = (-.60, -.05, z0 - .37, z0 + .16); r.placa = r; r.conta = True  # a legenda desvia da placa


def _placa(r, c, estrago=0):
    """a placa do palpite, a mesma do número que pende do teto, agora caída no chão; estrago 1 = riscada com um X"""
    lg = .62; caixa("num_m", (lg, .05, .44), (0, .03, -.03), mat("#ffb400", .4, verniz=.6), .025, r); caixa("num_f", (lg - .05, .05, .39), (0, .015, -.03), mat("#1a1240", .7), .02, r)
    for x in (-1, 1):
        for z in (-.19, .13): esfera("parafuso", .013, (x * .265, -.012, z), mat("#e8ecf4", .2, 1), pai=r, seg=12)
        for k in range(3): esfera("elo", .02, (x * (.2 + .012 * k), .03, .205 + k * .045), mat("#c8d0dc", .25, 1), (.62, .3, 1.35) if k % 2 else (.3, .62, 1.35), r, 12)  # corrente arrebentada
    if estrago:
        for sx in (-1, 1): caixa("x", (.036, .03, .60), (0, -.004, -.03), mat("#ff1f33", .4, emite=.15, verniz=.6), .012, r, (0, sx * .92, 0))


def _calendario(r, c):
    """folhinha com 11 dias riscados e o 12º pela metade"""
    Br, Vm = mat("#fffaf0", .7, tex="papel"), mat("#ff2d3d", .4, emite=.2); caixa("base", (.5, .05, .56), (0, 0, -.02), Br, .012, r); caixa("topo", (.52, .07, .11), (0, 0, .235), mat(c or "#ff4a4a", .4, verniz=.7), .015, r)
    for x in (-.16, 0, .16): tubo("argola", [(x, -.04, .27), (x, -.05, .31), (x, .02, .31), (x, .03, .27)], .008, mat(*ACO), r, lados=8)
    r.area = (-.24, .24, -.27, -.1); r.placa = r
    for k in range(12):
        x, z = -.18 + (k % 4) * .12, .115 - (k // 4) * .145; caixa("dia", (.105, .012, .125), (x, -.026, z), mat("#e4ecff", .6), .008, r); texto("n", str(k + 1), .06, (x, -.034, z), mat("#231a3a", .5), prof=.002, pai=r)
        for sx in ((-1, 1) if k < 11 else (1,)):
            b = caixa("x", (.018, .008, .15), (x, -.045, z), Vm, .003, r, (0, sx * .62, 0))
            if k == 11: r.risco = b  # o meio dia é riscado na frente de quem vê


def _estouro(r, c):
    """balão de pancada em estrela (KNOCK!)"""
    for k, (ra, y, cor) in enumerate(((.33, 0, "#ff5a1f"), (.285, -.014, "#ffd23c"))):
        n = 12; q = [(ra * (1 if i % 2 == 0 else .68) * math.sin(i * math.pi / n), ra * (.72 if i % 2 == 0 else .5) * math.cos(i * math.pi / n)) for i in range(2 * n)]
        vs = [(0, y, 0)] + [(x, y, z) for x, z in q] + [(x, y + .012, z) for x, z in q]; m = 2 * n
        malha("estrela", vs, [(0, 1 + (i + 1) % m, 1 + i) for i in range(m)] + [t for i in range(m) for t in ((1 + i, 1 + (i + 1) % m, 1 + m + (i + 1) % m), (1 + i, 1 + m + (i + 1) % m, 1 + m + i))], [mat(c or cor, .5, emite=.45)], r)


def _pegada(r, c):
    """pegada funda de mamute na neve: parede inclinada, fundo escuro, sola redonda com quatro dedos na frente e neve empurrada em volta"""
    Fd, Pr, B = mat(c or "#5f86c9", .95, tex="neve"), mat("#3f64a8", .95, tex="neve"), mat("#f4faff", .7, tex="neve"); rd = random.Random(2)
    for x0, y0, q in ((0, .045, .19), (-.2, -.14, .058), (-.075, -.225, .064), (.075, -.225, .064), (.2, -.14, .058)):
        n = 36; a, b = ([(x0 + e * q * math.cos(t), y0 + e * q * math.sin(t)) for t in [k * W2 / n for k in range(n)]] for e in (1, .8)); malha("parede", [(x, y, -.296) for x, y in b] + [(x, y, -.272) for x, y in a], [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], [Pr], r)
        malha("fundo", [(x, y, -.2955) for x, y in b] + [(x0, y0, -.2955)], [(k, (k + 1) % n, n) for k in range(n)], [Fd], r)
        if q < .1:  # unha: marca clara e curta na ponta de cada dedo, para a pegada ler como pata
            malha("unha", [(x0 + q * .62 * math.cos(t), y0 - q * .42 + q * .4 * math.sin(t), -.287) for t in [k * W2 / 20 for k in range(20)]] + [(x0, y0 - q * .42, -.281)], [(k, (k + 1) % 20, 20) for k in range(20)], [mat("#ffe9c0", .6)], r)
        if q > .1: tubo("borda", [(x0 + (x - x0) * 1.05, y0 + (y - y0) * 1.05, -.283 + rd.uniform(-.003, .003)) for x, y in a[::3]], .018, B, r, True, lados=10)
    for k in range(9): t = rd.uniform(0, W2); esfera("torrao", rd.uniform(.01, .024), (.27 * math.cos(t), .27 * math.sin(t), -.288), B, pai=r, seg=10)


def _texas(r, c, estrago=0): mapas.texas(r, c, estrago)


def _alasca(r, c): mapas.alasca(r, c)


def _alasca_chao(r, c, estrago=0): (mapas.alasca_neve if estrago == 15 else mapas.alasca_chao)(r, c)


def _vao_maior(r, c, estrago=0): mapas.vao_aceso(r, estrago == 14)


def _vaos5(r, c): mapas.vaos5(r)


def _sombra_alasca(r, c): mapas.sombra_alasca(r)


def _prateleira(r, c):
    """prateleira de parede com globo, livros e bússola: a cada pancada na porta, um deles despenca ('arromba')"""
    Ma, Ou = mat("#a8683a", .6, tex="lambri", verniz=.2), mat("#ffc23d", .4, .3, verniz=.5); caixa("tabua", (.62, .2, .03), (0, 0, 0), Ma, .006, r)
    for x in (-.22, .22): caixa("mao_f", (.03, .16, .10), (x, .02, -.06), Ou, .006, r)
    r.cai = []
    for x, faz_ in ((.20, "livro"), (-.03, "livros"), (-.21, "globo")):
        q = vazio("solto", (x, -.01, .015), r); r.cai.append(q)
        if faz_ == "globo": esfera("bola", .085, (0, 0, .115), mat("#3fa9e0", .3, verniz=.8), pai=q, seg=28); esfera("terra", .045, (-.02, -.055, .13), mat("#7fcf5a", .6), (1, .5, 1), q, 14); cil("pe", .05, .02, (0, 0, .01), Ou, pai=q, seg=20)
        elif faz_ == "livro": caixa("capa", (.045, .13, .17), (0, 0, .086), mat("#ff4a4a", .5, verniz=.4), .004, q); caixa("folhas", (.032, .124, .15), (0, -.006, .086), mat("#fff3df", .8), .002, q)
        else:
            for k, (cor, h) in enumerate((("#ffc23d", .19), ("#a77bff", .16))): caixa("capa", (.045, .13, h), (-.026 + k * .052, 0, h / 2), mat(cor, .5, verniz=.4), .004, q)


def _pais(r, c, nome=None): mapas.pais(r, c, nome)


def _belgica(r, c, estrago=0): mapas.belgica(r, c, estrago)


def _lua_mapa(r, c, nome=None, estrago=0): LM.lua_mapa(r, c, nome, estrago)


def _folha_mapa(r, c, nome=None, estrago=0): LM.folha_mapa(r, c, nome, estrago)


def _manhattan(r, c, estrago=0): CI.manhattan(r, c, estrago)


def _alce(r, c, estrago=0): LM.alce(r, c, estrago)


def _placa_dia(r, c, nome=None, estrago=0): ES.placa_dia(r, c, nome, estrago)


def _monte_neve(r, c): ES.monte_neve(r, c)


def _bandeira_eua(r, c): ES.bandeira_eua(r, c)


def _bola_neve(r, c): ES.bola_neve(r, c)


def _urso(r, c): ES.urso(r, c)


def _batente(r, c): r_ = PT.vazio("bt", (0, 0, -.3), r); r_.scale = (.40,) * 3; PT.batente(r_, 0, 0)


def _porteiro(r, c): PT.porteiro(r, c)


def _pensamento(r, c, nome=None): PT.pensamento(r, c, nome)


def _casa_moeda(r, c): MQ.casa_moeda(r, c)


def _pilha_moedas(r, c): MQ.pilha_moedas(r, c)


def _maquina_moeda(r, c, nome=None, estrago=0): MQ.maquina(r, c, nome, estrago)


def _tomada(r, c, estrago=0): MQ.tomada(r, c, estrago)


def _veados(r, c, nome=None, estrago=0): VE.mundo(r, c, nome, estrago)


def _maquina_cola(r, c, nome=None, estrago=0): MC.mundo(r, c, nome, estrago)


def _tunel(r, c, nome=None, estrago=0): TU.mundo(r, c, nome, estrago)


def _neve_dobra(r, c, nome=None, estrago=0): DB.neve_dobra(r, c, nome, estrago)


def _centavo(r, c, estrago=0): MQ.centavo(r, c, estrago)


def _holofote_vivo(r, c): MT.holofote_vivo(r, c)


def _plateia_viva(r, c, metade=0): MT.plateia_viva(r, c, metade)


def _painel_cem(r, c): MT.painel_cem(r, c)


def _cabo(r, c): MT.cabo(r, c)


def _olhos_poucos(r, c): MT.olhos_poucos(r, c)


def _olhos_muitos(r, c): MT.olhos_muitos(r, c)


def _corvo(r, c, estrago=0): CV.corvo(r, c, estrago)


def _filhote(r, c, estrago=0): CV.corvo(r, c, estrago, "filhote")


def _mae_corvo(r, c, estrago=0): CV.corvo(r, c, estrago, "mae")


def _bando(r, c, nome=None): CV.bando(r, c, nome)


def _gaiola(r, c): CV.gaiola(r, c)


def _cadeia(r, c): CV.cadeia(r, c)


def _trilha(r, c): CV.trilha(r, c)


def _letreiro(r, c, nome=None): CV.letreiro(r, c, nome)


def _penas(r, c): CV.penas(r, c)


def _ano(r, c): CV.ano(r, c)


def _bloco(r, c, nome=None): CV.bloco(r, c, nome)


def _sombra_corvo(r, c): CV.sombra_corvo(r, c)


def _vassoura(r, c):
    """vassoura de palha ao longo de +Z: cabo de 0 a 1, palha na ponta (quem segura dá o rumo)"""
    P_ = mat("#ffc64a", .9, tex="trico"); cil("vs_cabo", .024, 1.05, (0, 0, .52), mat(c or "#ff5a4a", .4, verniz=.7), pai=r, seg=14); cil("vs_gola", .062, .10, (0, 0, 1.06), mat("#3bceac", .5, verniz=.5), pai=r, seg=18, r2=.075)
    for k in range(9): x = -.16 + k * .04; tubo("vs_palha", [(x * .32, 0, 1.08), (x * .85, .012 * (k % 3 - 1), 1.24), (x * 1.25, .020 * (k % 3 - 1), 1.42)], .031, P_, r, lados=8, fim=.8)
    tubo("vs_fita", [(-.115, -.045, 1.20), (.115, -.045, 1.20), (.115, .045, 1.20), (-.115, .045, 1.20)], .012, mat("#ff5a4a", .6), r, True, lados=8, passos=1)


def _prancheta(r, c):
    """prancheta de laboratório: madeira, presilha, papel com o desenho do corvo e linhas"""
    caixa("pc_m", (.40, .025, .54), (0, 0, 0), mat("#b9793f", .6, tex="madeira"), .012, r); caixa("pc_p", (.34, .028, .45), (0, -.004, -.025), mat("#ffffff", .8, tex="papel"), .004, r); caixa("pc_c", (.16, .05, .06), (0, -.012, .235), mat("#d4dbe8", .2, 1), .012, r)
    Pr = mat("#262042", .6); esfera("pc_k", .050, (-.06, -.018, .08), Pr, (1.15, .12, 1), r, 18); esfera("pc_k2", .033, (-.012, -.019, .125), Pr, (1, .12, 1), r, 16); cil("pc_b", .014, .05, (.032, -.020, .122), mat("#ffb23c", .5), (0, math.pi / 2, 0), r, 8, 0)
    for k in range(4): caixa("pc_l", (.25 - .05 * (k % 2), .030, .016), (-.01 * (k % 2), -.005, -.03 - k * .048), mat("#8a93ad", .7), .003, r)


def _teia(r, c):
    """teia de aranha com a dona dela pendurada: faz tempo que ninguém se mexe ali"""
    r = vazio("te", (0, -.27, 0), r); m = mat("#ffffff", .6, emite=.35); pt = lambda a, k: (k * .30 * math.cos(a), 0, k * .30 * math.sin(a)); A_ = [math.pi / 2 * k / 5 for k in range(6)]
    for a in A_: tubo("te_r", [(0, 0, 0), pt(a, 1.0)], .0055, m, r, lados=5, passos=1)
    for k in (.35, .58, .80, .98): tubo("te_a", [(p[0] * (.94 if j % 2 else 1), 0, p[2] * (.94 if j % 2 else 1)) for j in range(11) for p in [pt(math.pi / 2 * j / 10, k)]], .0050, m, r, lados=5, passos=2)
    tubo("te_f", [(.20, -.01, .20), (.20, -.01, .03)], .004, m, r, lados=5, passos=1); esfera("te_b", .026, (.20, -.01, .01), mat("#2a1a3a", .4, verniz=.6), pai=r, seg=14)
    for x in (-1, 1):
        for q in (-1, 0, 1): tubo("te_p", [(.20, -.01, .01), (.20 + x * .035, -.01, .025 + q * .012), (.20 + x * .048, -.01, -.005 + q * .022)], .004, mat("#2a1a3a", .5), r, lados=5, passos=2)


def _folha_dia(r, c):
    """folha arrancada do calendário: faixa vermelha, argolas e o número do dia"""
    caixa("fd_p", (.42, .012, .48), (0, 0, 0), mat("#ffffff", .8, tex="papel"), .008, r); caixa("fd_f", (.42, .018, .12), (0, 0, .18), mat("#ff3b4e", .6), .008, r)
    for y in (-1, 1): texto("fd_n", c and "7" or "31", .25, (0, y * .010, -.05), mat("#1b1464", .6), (math.pi / 2, 0, 0 if y < 0 else math.pi), prof=.004, pai=r)
    for x in (-.11, .11): esfera("fd_o", .022, (x, -.008, .19), mat("#1b1464", .4), (1, .6, 1), r, 12)



def _rede(r, c): CV.rede(r, c)


def _mourao(r, c): CV.mourao(r, c)


def _arbusto(r, c): CV.arbusto(r, c)


def _cartaz(r, c, estrago=0): CV.cartaz(r, c, estrago)


def _tesoura(r, c):
    """tesoura aberta em X, cabo colorido"""
    Ac, Cb = mat("#dfe6f2", .2, 1), mat(c or "#ff5a7a", .4, verniz=.7)
    for sx in (-1, 1):
        g = vazio("lamina", (0, sx * .008, 0), r); g.rotation_euler = (0, sx * .38, 0); caixa("fio", (.05, .012, .34), (0, 0, .15), Ac, .005, g); caixa("cabo", (.04, .02, .12), (0, 0, -.06), Cb, .01, g)
        tubo("argola", [(-sx * .02 + .065 * math.cos(k * W2 / 16), 0, -.17 + .075 * math.sin(k * W2 / 16)) for k in range(16)], .018, Cb, g, True, lados=10)
    cil("pino", .018, .05, (0, 0, 0), mat("#ffc23d", .3, .5), (math.pi / 2, 0, 0), r, 16)


def _floco(r, c):
    for a in range(3): caixa("braco", (.5, .03, .05), (0, 0, 0), mat(c or "#ffffff", .6, emite=.25), .01, r, (0, a * math.pi / 3, 0))


def _berco(r, c):
    """berço de grade com colchão e móbile"""
    Md, Az = mat("#f6f2ff", .5, verniz=.4), mat(c or "#7fd4f5", .85, tex="trico"); caixa("colchao", (.5, .3, .07), (0, 0, -.13), Az, .02, r); esfera("almofada", .07, (-.17, 0, -.075), mat("#ffffff", .85, tex="pano"), (1, 1.4, .4), r, 20)
    for y in (-.16, .16):
        caixa("barra", (.56, .022, .025), (0, y, .06), Md, .008, r); caixa("barra2", (.56, .022, .025), (0, y, -.18), Md, .008, r)
        for k in range(8): cil("grade", .007, .24, (-.245 + k * .07, y, -.06), Md, pai=r, seg=10)
    for x in (-.28, .28):
        for y in (-.16, .16): cil("pe", .015, .42, (x, y, -.09), Md, pai=r, seg=12); esfera("bola", .022, (x, y, .125), mat("#ffb400", .4, verniz=.6), pai=r, seg=14)


def _mamute_velho(r, c):
    """o mamute que esperou 31.700 anos: barba branca comprida, sobrancelha brava e bafo"""
    _mamute(r, c or "#a86a3e", [(0, .02, 0), (-.03, -.08, -.03), (-.085, -.15, -.07), (-.085, -.19, -.14), (-.03, -.21, -.165), (.03, -.2, -.13)]);  # a tromba dá a volta e segura a alça do relógio
    B = mat("#ffffff", .95, tex="trico"); Pt = mat("#ffffff", .9, tex="trico"); H = r.mexe["cabeca"]; h = lambda x, y, z: (x, y + .1, z - .1)
    for x, a, z in ((-.075, .12, .0), (-.04, .16, -.02), (0, .18, -.03), (.04, .16, -.02), (.075, .12, .0)): tubo("barba", [h(x, -.33, z + .02), h(x * 1.15, -.375, z - a * .35), h(x * .9, -.36, z - a * .75), h(x * .4, -.35, z - a)], .026, B, H, lados=12)
    for x in (-1, 1): tubo("sobr", [h(x * .022, -.352, .172), h(x * .06, -.36, .196), h(x * .1, -.335, .206)], .0155, Pt, H, lados=12)
    esfera("goela", .034, h(0, -.336, -.03), mat("#4a0c12", .9), (1.2, .5, .9), H, 24)


def _cofre(r, c, estrago=0): PV.cofre(r, c, estrago)


def _compras(r, c, sinal=None): PV.compras(r, c, sinal)


def _nota100(r, c): PV.nota100(r, c)


def _preco(r, c, nome=None, estrago=0): PV.preco(r, c, nome, estrago)


def _vara_pesca(r, c): PV.vara_pesca(r, c)


def _lanterna(r, c): PV.lanterna(r, c)


def _cartao3(r, c): PV.cartao3(r, c)


def _bolso(r, c): PV.bolso(r, c)


def _etiqueta_fio(r, c): PV.etiqueta_fio(r, c)


def _folha_cal(r, c): PV.folha_cal(r, c)


def _cao(r, c, estrago=0): PV.cao(r, c, estrago)


def _livro_1494(r, c): PV.livro_1494(r, c)


def _conta_72(r, c): PV.conta_72(r, c)


def _cracha(r, c): PV.cracha(r, c)


def _pistola_preco(r, c): PV.pistola_preco(r, c)


def _forno(r, c, nome=None, estrago=0): FN.forno(r, c, nome, estrago)


def _lasanha(r, c, nome=None, estrago=0): FN.lasanha(r, c, nome, estrago)


def _magnetron(r, c, nome=None, estrago=0): FN.magnetron(r, c, nome, estrago)


def _onda(r, c, nome=None, estrago=0): FN.onda(r, c, nome, estrago)


def _agua(r, c, nome=None, estrago=0): FN.agua(r, c, nome, estrago)


def _corte_lasanha(r, c, nome=None, estrago=0): FN.corte(r, c, nome, estrago)


def _pontos(r, c, nome=None, estrago=0): FN.pontos(r, c, nome, estrago)


def _carrossel(r, c, nome=None, estrago=0): FN.carrossel(r, c, nome, estrago)


def _garfo(r, c): FN.garfo(r, c)
def _leque(r, c): FN.leque(r, c)


FEITOS = {k[1:]: v for k, v in globals().items() if k.startswith("_") and callable(v) and k not in ("_moeda",)}
FEITOS["moeda"] = lambda r, c: _moeda(r, c)
for _p, _f in BANDEIRAS.items(): FEITOS["bandeira_" + _p] = lambda r, c, f=_f: _bandeira(r, c, f)
PARECIDOS = {"pote_ouro": "ouro", "lampada": "lampada_ideia", "lampada_led": "lampada_ideia", "pote_mel": "garrafa", "gema": "estrela", "fruta": "banana", "chama": "sol", "fogueira": "sol",
             "tocha": "holofote", "carta": "cartao", "coroa": "trofeu", "planta": "arvore", "cheiro": "fumaca", "redemoinho": "fumaca", "tampa_caneta": "regua", "caneta": "regua", "cedula": "dinheiro", "notas": "dinheiro", "comoda": "gaveta", "caixa_registradora": "gaveta", "grafico_desce": "grafico_queda", "tabua_argila": "tabua_pedra", "linha_do_tempo": "linha_tempo", "publico": "plateia"}


# onde a mão encosta em cada objeto: (mão esquerda, mão direita) no espaço dele; "folha" = no espaço da folha da porta
PEGAS = {
    ("porta", "volante"): ((.083, -.05, .03), (.18, -.05, -.02)), ("porta", "folha"): ((.05, -.035, .06), (.05, -.035, -.06)), ("porta", "segura"): ((.045, -.05, -.05), (.05, -.05, .07)), ("calendario", "risca"): ((-.2, -.06, -.16), (-.21, -.06, -.12)), ("porta", "ouvido"): ((.05, -.035, .02), (.03, -.035, -.09)),
    ("relogio", "ponteiro"): ((-.03, -.1, .1), (-.02, -.1, .15)), ("relogio", "lado"): ((-.31, -.05, .06), (-.29, -.06, -.06)), ("relogio", "sino"): ((-.2, -.05, .375), (-.16, -.06, .38)), ("relogio", "empurra"): ((-.325, -.09, .0), (-.325, -.03, .12)), ("relogio", "abraca"): ((-.25, -.12, -.02), (-.2, -.1, .2)), ("porta", "agarra"): ((.08, -.055, -.02), (.12, -.055, .055)), ("mamute_velho", "agarra"): ((-.13, -.58, .05), (.13, -.58, .05)), ("relogio", "corda"): ((-.17, -.03, .14), (-.17, -.03, -.14)), ("relogio", "placa"): ((-.285, -.128, -.09), (-.2, -.128, -.09)),
    ("pais", "empurra"): ((-.27, -.05, .08), (-.26, -.06, -.04)), ("pais", "segura"): ((-.15, -.05, .0), (.15, -.05, .0)), ("texas", "lado"): ((-.3, -.05, .06), (-.29, -.06, .0)), ("texas", "empurra"): ((-.315, -.07, .0), (-.24, -.05, .1)), ("belgica", "empurra"): ((-.27, -.05, .06), (-.25, -.06, -.05)), ("alasca", "lado"): ((-.5, -.05, .0), (-.48, -.06, -.06)),
    ("cofre", "agarra"): ((.385, -.11, -.03), (.395, -.11, .06)), ("cofre", "cobre"): ((-.235, -.14, .30), (.185, -.14, .30)), ("cofre", "abraca"): ((-.17, -.10, .315), (.10, -.10, .315)), ("cofre", "segura"): ((.44, -.05, .10), (.44, -.05, -.08)), ("cofre", "empurra"): ((.10, -.05, .15), (.13, -.05, -.02)), ("cofre", "lado"): ((-.27, -.10, .20), (-.27, .02, .14)), ("etiqueta_fio", "segura"): ((-.23, -.03, -.02), (.23, -.03, -.02)), ("conta_72", "beirada"): ((-.375, -.150, .105), (.03, -.03, .335)), ("conta_72", "segura"): ((-.34, -.02, .335), (.34, -.02, .335)), ("compras", "empurra"): ((-.365, -.13, .175), (-.365, .06, .175)), ("cracha", "segura"): ((-.33, -.02, -.02), (.33, -.02, -.02)), ("nota100", "segura"): ((-.335, -.005, -.03), (.335, -.005, -.03)), ("preco", "segura"): ((-.29, -.05, .02), (-.29, -.05, .13)), ("livro_1494", "lado"): ((-.27, -.08, .16), (-.27, .02, .06)), ("preco", "lado"): ((-.29, -.05, .02), (-.28, -.05, .13)),
    ("gaiola", "lado"): ((-.65, -.12, 1.08), (-.65, -.12, .92)), ("cartaz", "segura"): ((-.21, -.03, .02), (.21, -.03, .02)), ("cartaz", "lado"): ((-.21, -.03, .06), (-.20, -.03, -.06)),
    **FN.PEGAS,
    ("caixa", "lado"): ((-.29, -.12, .16), (-.29, .05, .1)), ("mamute_velho", "tromba"): ((-.06, -.44, -.08), (-.05, -.44, -.14)),
}


def tem(nome): return nome in FEITOS or nome in PARECIDOS


def etiqueta(r, s, cor):
    """nome do objeto escrito nele: placa na base da frente (relógio, porta) ou número em cima (bolo)"""
    if r.nome_obj == "bolo": texto("vela_n", s, .48, (0, -.19, .25), mat("#f0145a", .35, verniz=.8), prof=.035, pai=r); return
    if r.nome_obj == "porta" and s == "OPEN": caixa("et_m", (.2, .03, .06), (0, -.055, .3), mat("#2fe36b", .4, verniz=.6), .01, r); caixa("et_f", (.186, .034, .047), (0, -.057, .3), mat("#0c3a22", .5), .008, r); texto("et_t", s, .044, (0, -.078, .3), mat("#7dffa8", .5, emite=.9), prof=.004, pai=r); return
    if r.nome_obj == "porta" and s.startswith("No."):  # número da casa: a mesma placa dos letreiros, pregada em cima da porta
        q = r.numero = vazio("num_porta", (-.08, -.06, .385), r); C1, C2 = mat("#ff6b35", .4, verniz=.6), mat("#0f5c57", .75); caixa("num_m", (.235, .024, .17), (0, 0, 0), C1, .012, q); caixa("num_f", (.213, .026, .148), (0, -.003, 0), C2, .01, q)
        for x in (-1, 1):
            for z in (-1, 1): esfera("parafuso", .0055, (x * .094, -.018, z * .062), mat("#e8ecf4", .2, 1), pai=q, seg=12)
        texto("num_s", s[3:].strip(), .145, (.005, -.018, -.021), mat("#33130a", .6), prof=.006, pai=q); texto("num", s[3:].strip(), .145, (0, -.032, -.016), mat("#ff6b35", .35, emite=.32, tex="vinil", verniz=.6), prof=.012, pai=q); texto("rot", "NO.", .036, (0, -.02, .053), mat("#ffffff", .5, emite=.25), prof=.004, pai=q); return
    if r.nome_obj == "estouro": texto("et_t", s, .95 / max(4, len(s)), (0, -.052, 0), mat("#d3122e", .9), prof=.006, pai=r).rotation_euler = (math.pi / 2, .12, 0); return
    if r.nome_obj == "mamute_velho":  # o relógio dele pendurado no peito, com o nome
        tubo("corda", [(-.18, -.08, .12), (-.175, -.27, .05), (-.09, -.44, .015), (0, -.5, .005), (.09, -.44, .015), (.175, -.27, .05), (.18, -.08, .12)], .021, mat("#ff4a4a", .8, tex="trico"), r, lados=10)
        m = vazio("medalha", (0, -.5, -.02), r); q = r.medalhao = vazio("medalhao", (0, 0, -.165), m); q.scale = (.40, .40, .40); _relogio(q, cor or "#ffb400"); q.nome_obj = "relogio"; etiqueta(q, s, cor or "#ffb400"); r.ponteiro = q.ponteiro; r.placa = q; r.mexe["medalha"] = m  # balança pela alça, não pelo meio: antes parecia solto no ar
        tubo("argola_m", [(.03 * math.cos(k * W2 / 12), 0, .03 * math.sin(k * W2 / 12) - .004) for k in range(12)], .010, mat(*ACO), m, True, lados=10); return
    if r.nome_obj == "relogio": r.placa = r
    if r.nome_obj == "relogio" and " " in s:  # duas linhas: nome grande, unidade embaixo
        a, b = s.split(" ", 1); cx = mat(cor or "#ffb400", .4, verniz=.6); caixa("et_m", (.6, .02, .2), (0, -.1, -.2), cx, .012, r); caixa("et_f", (.575, .024, .176), (0, -.102, -.2), mat("#1a1240", .5), .01, r)
        nu = r.conta = a[0].isdigit(); texto("et_t", a, .21 if nu and len(a) < 8 else min(.125, .54 / (.66 * len(a))), (0, -.118, -.172 if nu else -.165), mat("#ffd23c" if nu else "#ffffff", .5, emite=.35), prof=.012 if nu else .004, pai=r); texto("et_u", b, .05 if nu else .062, (0, -.118, -.268 if nu else -.252), mat("#ffffff" if nu else "#ffd23c", .5, emite=.35), prof=.003, pai=r); return
    if r.nome_obj == "placa": a, b = (s.split(" ", 1) + [""])[:2]; texto("et_t", a, .29, (0, -.022, .02), mat("#ffb400", .35, emite=.32, tex="vinil", verniz=.6), prof=.03, pai=r); texto("et_u", b, .08, (0, -.02, -.145), mat("#ffffff", .5, emite=.25), prof=.01, pai=r); r.placa = r; r.area = (-.3, .3, -.25, .19); return
    lg = min(.62, .1 + .075 * len(s)); z = {"porta": .115}.get(r.nome_obj, -.19); y = {"porta": -.075}.get(r.nome_obj, -.1); q = {"porta": .5}.get(r.nome_obj, 1)
    if r.nome_obj == "porta": cor = "#ff2d3d"
    caixa("et_m", (lg * q, .02, .15 * q), (0, y, z), mat(cor or "#ffb400", .4, verniz=.6), .012, r); caixa("et_f", (lg * q - .02, .024, .15 * q - .02), (0, y - .002, z), mat("#1a1240", .5), .01, r); texto("et_t", s, min(.13, .86 * lg / (.62 * len(s))) * q, (0, y - .017, z), mat("#ffffff", .5, emite=.35), prof=.004, pai=r)


def faz(nome, cor, pai, rotulo=None, estrago=0, andou=None):
    """monta o objeto sob um vazio novo; nome fora da lista vira uma caixa de papelão (nunca quebra o vídeo)"""
    r = vazio("o_" + nome, pai=pai); r.rotation_mode = "XYZ"
    FEITOS.get(nome, FEITOS.get(PARECIDOS.get(nome, ""), _caixa))(r, cor, *([estrago] if nome in ("porta", "belgica", "texas", "alasca_chao", "vao_maior", "placa", "alce", "manhattan", "tomada", "centavo", "cofre", "cao", "corvo", "filhote", "mae_corvo", "cartaz", "plateia_viva") else [rotulo, estrago] if nome in ("lua_mapa", "folha_mapa", "preco", "placa_dia", "maquina_moeda", "neve_dobra", "veados", "maquina_cola", "tunel") or nome in FN.FEITOS else [estrago] if nome == "relogio" and estrago else [rotulo] if nome in ("pais", "pensamento", "bando", "letreiro", "bloco", "compras") else []))
    r.nome_obj = nome
    if rotulo and nome not in ("corvo", "filhote", "mae_corvo", "letreiro", "bloco", "bando", "rede", "cabo", "plateia_viva", "pais", "alasca", "lua_mapa", "folha_mapa", "preco", "compras", "placa_dia", "maquina_moeda", "neve_dobra", "veados", "maquina_cola", "tunel", "pensamento") and nome not in FN.FEITOS: etiqueta(r, rotulo, cor)
    if rotulo and nome == "alasca": mapas.cara_alasca(r)
    if nome == "relogio" and isinstance(andou, str): rastro_volta(r, float(andou[5:] or 1)); andou = None
    if nome in ("relogio", "mamute_velho") and andou and andou > .02: q = r.mexe["medalha"] if nome != "relogio" and "medalha" in r.mexe else r; q = getattr(r, "medalhao", q); fatia_tempo(q, andou) if andou < .98 else volta_completa(q)
    return r

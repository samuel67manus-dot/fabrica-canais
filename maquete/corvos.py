"""Peças vivas do Tiny Big Facts: o corvo rancoroso, o bando que passa a gritar um por um, a rede da captura, o cartaz de procurado
e a máscara de homem das cavernas (desenho próprio, sem semelhança com ninguém). Tudo em código.
Corvo e bando respondem a `mov` a cada quadro, como as peças de mentes.py: r.mexe2 = nós animados, r.mente = estado."""
import random
from kit import *

W2, S, C_ = math.pi * 2, math.sin, math.cos
CORVOS = {"corvo", "filhote", "mae_corvo"}  # o mesmo bicho: adulto, filhote de penugem e a mãe de avental e bobes
VIVOS = CORVOS | {"bando", "rede", "gaiola", "cadeia", "trilha", "letreiro", "penas", "sombra_corvo", "ano", "bloco"}
suave = lambda u: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, u)))
salta = lambda t: 0 if t <= 0 else 1 - math.exp(-11 * t) * (C_(17 * t) + .6 * S(17 * t))
PENA, ASA, BARRIGA, BICO = "#262042", "#352c5c", "#4a4078", "#8f8ab0"
VERMELHO = "#ff3b4e"


# ------------------------------------------------------------ o corvo
def corvo_faz(pai, anel=False, simples=False, tipo=None, reflexo=False):
    """corvo de pé em (0,0,0), olhando para -Y, 0,66 de altura. Devolve os nós que a pose mexe"""
    Pn, As, Ba, Bi = mat(PENA, .42, tex="vinil", verniz=.7), mat(ASA, .45, tex="vinil", verniz=.6), mat(BARRIGA, .7, tex="vinil", verniz=.2), mat(BICO, .35, tex="vinil", verniz=.8)
    if tipo == "filhote": Pn, As, Ba, Bi = mat("#5a4f8c", .9, tex="trico"), mat("#6b5fa3", .9, tex="trico"), mat("#8a7fc0", .9, tex="trico"), mat("#ffb23c", .4, tex="vinil", verniz=.8)
    g = vazio("corvo", (0, 0, 0), pai); cp = vazio("cv_corpo", (0, 0, .12), g); sg = 18 if simples else 30
    esfera("cv_tronco", .150, (0, .005, .155), Pn, (1, 1.05, 1.18), cp, sg); esfera("cv_barriga", .128, (0, -.042, .140), Ba, (.92, 1, 1.12), cp, sg)
    for k in () if tipo == "filhote" else (-1, 0, 1): e = esfera("cv_rabo", .045, (k * .036, .215, .035), As, (.75, 2.6, .28), cp, 14); e.rotation_euler = (.55, 0, -k * .16)
    if not simples and tipo != "mae":  # as pintas furavam o avental
        for i, (x, z) in enumerate(((-.05, .20), (.05, .20), (0, .155), (-.055, .11), (.055, .11))): e = esfera("cv_peito", .024, (x, -.165 + .008 * (i > 2), z), Pn, (1, .35, 1.25), cp, 12)
    h = vazio("cv_cab", (0, -.01, .300), cp); esfera("cv_cranio", .140, (0, 0, .085), Pn, (1.04, 1, .97), h, sg)
    if tipo == "filhote":  # penugem: tufos em volta da cabeça e do corpo
        rd = random.Random(5)
        for k in range(34): a, b = rd.uniform(0, W2), rd.uniform(.15, 1.75); n_ = V((S(b) * C_(a), S(b) * S(a), C_(b))); n_.y < -.45 and b > .5 or esfera("fl_t", .030, (n_.x * .138, n_.y * .134, .085 + n_.z * .134), As if k % 2 else Pn, (.8, .8, 1.5), h, 9)
        for k in range(26): a, b = rd.uniform(0, W2), rd.uniform(.7, 2.3); n_ = V((S(b) * C_(a), S(b) * S(a), C_(b))); esfera("fl_t", .032, (n_.x * .146, n_.y * .150, .155 + n_.z * .165), As if k % 2 else Pn, (1, 1, 1.3), cp, 9)
        for k in (-1, 0, 1): tubo("fl_p", [(k * .012, 0, .20), (k * .035, .01, .262), (k * .062, -.01, .292)], .013, As, h, lados=7, passos=3, fim=.4)
    elif tipo == "mae":  # bobes no cabelo e avental florido
        Bo = mat("#ff7ab0", .6, tex="trico")
        for x, y, z, a in ((-.078, -.02, .212, .5), (0, -.035, .240, 0), (.078, -.02, .212, -.5), (-.05, .085, .205, .4), (.05, .085, .205, -.4)): q = vazio("mae_b", (x, y, z), h); q.rotation_euler = (0, a, 0); cil("mae_bc", .036, .088, (0, 0, 0), Bo, (0, math.pi / 2, 0), q, 16); [cil("mae_ba", .040, .010, (k * .040, 0, 0), mat("#ffd0e4", .5), (0, math.pi / 2, 0), q, 16) for k in (-1, 1)]
        esfera("mae_av", .138, (0, -.044, .118), mat("#fff3e4", .85, tex="pano"), (.98, 1, 1.02), cp, 30); tubo("mae_faixa", [(.158 * S(a), .012 - .176 * C_(a), .150) for a in [k * W2 / 18 for k in range(18)]], .014, mat("#ff5a86", .8, tex="pano"), cp, True, lados=8)
        for x, z in ((-.05, .085), (.04, .070), (0, .115), (.075, .110), (-.085, .115), (-.02, .050)): esfera("mae_fl", .014, (x, -.044 - .138 * math.sqrt(max(0, 1 - (x / .135) ** 2 - ((z - .118) / .141) ** 2)), z), mat("#ff5a86", .7), (1, .45, 1), cp, 10)
        for x in (-1, 1): tubo("mae_al", [(x * .060, -.160, .185), (x * .085, -.125, .245), (x * .075, -.05, .285)], .013, mat("#ff5a86", .8, tex="pano"), cp, lados=8, passos=3)
    if not tipo: [tubo("cv_topete", [(k * .022, -.01, .20), (k * .045, .02, .250 + .012 * (k == 0)), (k * .075, .075, .275 + .02 * (k == 0))], .024, As, h, lados=8, passos=3, fim=.25) for k in (-1, 0, 1)]
    olhos, palp, sob = [], [], []
    for x in (-1, 1):
        c = vazio("cv_olhoc", (x * (.074 if tipo == "filhote" else .066), -.108, .112), h); c.scale = (1.26,) * 3 if tipo == "filhote" else (1, 1, 1); esfera("cv_olho", .060, (0, 0, 0), mat("#fffdf4", .12, verniz=1), (1, .72, 1.12), c, sg); q = vazio("cv_olhar", (0, 0, 0), c)
        esfera("cv_iris", .034, (0, -.032, 0), mat("#ffb81f", .2, emite=.12, verniz=1), (1, .42, 1.05), q, 20); esfera("cv_pup", .031 if reflexo else .025 if tipo == "filhote" else .021, (0, -.041, 0), mat("#0d0a18", .1, verniz=1), (1, .4, 1.1), q, 16); esfera("cv_br", .008, (-.012, -.048, .016), mat("#ffffff", .2, emite=1.5), (1, .5, 1), q, 8); olhos.append(q)
        if reflexo: rf = vazio("cv_reflexo", (0, -.0535, -.002), q); rf.scale = (.19, .19, .19); rosto_bit(rf)  # o Bit refletido na pupila
        p = torno("cv_palp", [(.0655 * S(a), .0655 * C_(a)) for a in [k * math.pi / 20 for k in range(11)]], As, pai=c, seg=24); p.scale = (1, .80, 1.12); palp.append(p)
        b = vazio("cv_sob", (x * .068, -.160, .182), h); tubo("cv_sobr", [(-.050, .006, -.002), (0, -.006, .006), (.050, .006, -.002)], .0165, mat("#0f0b1e", .5, verniz=.3), b, lados=10, passos=4); sob.append(b)
    b1 = vazio("cv_bico1", (0, -.118, .058), h); tubo("cv_bico_c", [(0, .01, .004), (0, -.07, .010), (0, -.135, -.004), (0, -.165, -.030)], .046, Bi, b1, lados=16, passos=5, fim=.22)
    b2 = vazio("cv_bico2", (0, -.112, .036), h); tubo("cv_bico_b", [(0, .01, 0), (0, -.06, -.008), (0, -.118, -.012)], .034, Bi, b2, lados=14, passos=4, fim=.30); esfera("cv_ling", .021, (0, -.058, .014), mat("#ff7a90", .4, verniz=.6), (.8, 2.0, .5), b2, 12)
    if tipo == "filhote": b1.scale = b2.scale = (1.15, .52, 1.0)
    go = esfera("cv_goela", .046, (0, -.122, .036), mat("#c4203c", .5, emite=.12), (1, 1, 1), h, 18)
    asas = []
    for x in (-1, 1):
        a = vazio("cv_asa", (x * .128, .005, .245), cp); a.rotation_mode = "QUATERNION"; esfera("cv_ombro", .078, (0, 0, -.055), As, (.50, .98, 1.15), a, sg)
        m = vazio("cv_mao", (0, 0, -.090), a); ps = []
        for i, (f, l) in enumerate(((-.30, .80), (-.10, 1.0), (.10, 1.0), (.30, .84))): d = vazio("cv_dedo", (0, (i - 1.5) * .022, 0), m); esfera("cv_pena", .030, (0, 0, -.075 * l), As if i % 2 else Pn, (.42, 1, 3.0 * l), d, 14); ps.append((d, f))
        asas.append((a, m, ps))
    pernas = []
    for x in (-1, 1):
        q = vazio("cv_perna", (x * .062, .005, .135), g); cil("cv_canela", .0135, .125, (0, 0, -.068), Bi, pai=q, seg=10); esfera("cv_coxa", .040, (0, 0, -.004), Pn, (1, 1, 1.1), q, 14); pe = vazio("cv_pe", (0, 0, -.128), q)
        for r_ in (-.5, 0, .5): tubo("cv_garra", [(0, 0, .010), (S(r_) * .045, -C_(r_) * .045, .010), (S(r_) * .078, -C_(r_) * .078, -.004)], .0125, Bi, pe, lados=8, passos=3, fim=.5)
        tubo("cv_garra", [(0, 0, .010), (0, .032, .010), (0, .052, -.004)], .0125, Bi, pe, lados=8, passos=3, fim=.5)
        if anel == 4 and x > 0:  # anilha de verdade: luva do diâmetro da canela, com os dois rebordos
            torno("cv_anilha", [(.0136, -.108), (.0205, -.108), (.0225, -.104), (.0225, -.099), (.0195, -.096), (.0195, -.064), (.0225, -.061), (.0225, -.056), (.0205, -.052), (.0136, -.052)], mat(VERMELHO, .3, emite=.25, verniz=.8), pai=q, seg=20)
        elif anel and x > 0: tubo("cv_anel", [(.022 * C_(a), .022 * S(a), -.066) for a in [k * W2 / 12 for k in range(12)]], .021, mat(VERMELHO, .3, emite=.25, verniz=.8), q, True, lados=10)
        if anel in (2, 3) and x > 0:  # anilha grande e etiqueta pendurada, para se ler no celular
            ra = .034 if anel == 2 else .046; tubo("cv_anel_g", [(ra * C_(a), ra * S(a), z - .060) for z in (0, .026) for a in [k * W2 / 12 for k in range(13)]], .020, mat(VERMELHO, .3, emite=.25, verniz=.8), q, lados=10)
            if anel == 2: tubo("cv_fio_e", [(.03, -.03, -.05), (.09, -.10, -.035), (.13, -.13, -.020)], .006, mat("#fff3df", .7), q, lados=6); t_ = vazio("cv_etiq", (.262, -.140, -.040), q); t_.rotation_euler = (-.12, 0, 0); caixa("cv_et", (.300, .014, .120), (0, 0, 0), mat(VERMELHO, .5, emite=.12), .012, t_); caixa("cv_et2", (.276, .016, .098), (0, -.001, 0), mat("#fff6e4", .6), .010, t_); texto("cv_ett", "CAUGHT", .064, (0, -.013, -.002), mat("#c3152c", .6), prof=.004, pai=t_)
        pernas.append((q, pe))
    M = dict(g=g, corpo=cp, cab=h, olhos=olhos, palp=palp, sob=sob, b1=b1, b2=b2, goela=go, asas=asas, pernas=pernas)
    M["nos"] = [g, cp, h, *olhos, *palp, *sob, b1, b2, go] + [n for a, m, ps in asas for n in (a, m, *[d for d, _ in ps])] + [q for p in pernas for q in p]
    return M


# pose neutra: ângulos em graus. asa = (abertura para o lado, para a frente, comprimento, leque)
POSE = dict(inc=0, giro=0, lado=0, cab=(0, 0, 0), bico=0, brava=.0, pal=.0, olho=(0, 0), asa_e=(6, 0, 1, 0), asa_d=(6, 0, 1, 0), perna=(0, 0), encolhe=0, estica=1.0, erg=0)
CARA = dict(bravo=dict(brava=.75, pal=.10), manso=dict(brava=-.35, pal=.0), dorme=dict(brava=0, pal=1.0), desconfia=dict(brava=.45, pal=.46), susto=dict(brava=-.6, pal=-.25), triste=dict(brava=-.8, pal=.30), esnobe=dict(brava=.1, pal=.55))


def corvo_poe(M, p):
    p = {**POSE, **p}; r = math.radians
    M["corpo"].location = (0, 0, .12 - .05 * p["encolhe"]); M["corpo"].rotation_euler = (r(p["inc"]), r(p["lado"]), r(p["giro"])); e = p["estica"]; M["corpo"].scale = (1 / math.sqrt(e), 1 / math.sqrt(e), e)
    a, b, c = p["cab"]; M["cab"].rotation_euler = (r(a - .6 * p["inc"]), r(b), r(c)); o = max(0, p["bico"])
    M["b1"].rotation_euler = (r(-15 * o), 0, 0); M["b2"].rotation_euler = (r(34 * o), 0, 0); M["goela"].scale = (1.0, 1.0, .25 + 1.15 * o); M["goela"].location = (0, -.122 - .022 * o, .040 - .022 * o)
    for g in M["olhos"]: g.rotation_euler = (r(18 * p["olho"][1]), 0, r(24 * p["olho"][0]))
    for q in M["palp"]: q.rotation_euler = (r(-58 + 108 * p["pal"]), 0, 0)
    for x, q in zip((-1, 1), M["sob"]): q.location = (x * .068, -.160, .182 - .016 * max(0, p["brava"]) + .018 * max(0, -p["brava"])); q.rotation_euler = (0, r(-x * 30 * p["brava"]), 0)
    if p["erg"]: M["sob"][1].location = (.070, -.150, .182 + .036 * p["erg"]); M["sob"][1].rotation_euler = (0, r(-10 * p["erg"]), 0)  # uma só, erguida
    for sx, k, (n, m, ps) in ((-1, "asa_e", M["asas"][0]), (1, "asa_d", M["asas"][1])):
        ab, fr, l, lq, *cot = p[k]; u = 0 if cot else max(0, min(1, (ab - 15) / 45)); n.rotation_quaternion = Euler((0, r(-sx * ab), 0)).to_quaternion() @ Euler((r(-fr), 0, 0)).to_quaternion() @ Euler((0, 0, r(90 * u * sx))).to_quaternion(); n.scale = (1, 1 + .15 * u, l); m.rotation_euler = (0, r(sx * cot[0]), 0) if cot else (0, 0, 0)  # 5º número: dobra do cotovelo (asa na cintura)
        for d, f in ps: d.rotation_euler = (f * (.35 + 1.5 * lq), 0, 0)
    for (q, pe), v in zip(M["pernas"], p["perna"]): q.rotation_euler = (r(v), 0, 0); pe.rotation_euler = (r(-v * .6), 0, 0)


def grito(t, per=.40):
    """0 a 1: abre de estalo e fecha devagar, um 'có' por vez"""
    u = (t % per) / per; return suave(u / .18) * (1 - suave((u - .45) / .45))


def mira(o, alvo, yaw):
    """olho e cabeça para um ponto do mundo: (giro da cabeça em graus, olhar -1 a 1)"""
    d = alvo - o; a = math.degrees(math.atan2(d.x, -d.y)) - yaw; a = (a + 180) % 360 - 180; c = max(-46 - yaw, min(46 - yaw, a)); c = max(-50, min(50, c)); return c, max(-1, min(1, (a - c) / 24))


def tique(t, fase=0, n=1.1):
    """bicho não balança: vira a cabeça de estalo e segura"""
    k = int(t * n + fase); a, b = (S(k * 12.9 + fase * 7) * 43758.5) % 1, (S((k + 1) * 12.9 + fase * 7) * 43758.5) % 1; return (a + (b - a) * suave(((t * n + fase) % 1) / .16)) * 2 - 1


def voo(t, f=4.6):
    """asas batendo, com leque aberto"""
    k = S(t * W2 * f); return dict(asa_e=(78 + 46 * k, 0, 1.55, .8), asa_d=(78 + 46 * k, 0, 1.55, .8), perna=(55, 62), inc=26)


# ------------------------------------------------------------ cartaz e máscara
def _disco(nome, r, pos, cor, esc, pai, **k): return esfera(nome, r, pos, mat(cor, .6, **k), esc, pai, 26)


def rosto_bit(q, e=1.0, y=-.012):
    """o rosto do Bit desenhado: gorro amarelo com pompom, pele e colete verde-água"""
    f = 9e-3; d = lambda n, r, x, z, cor, a=1, b=1, k=0: _disco(n, r * e, (x * e, y - k * .004, z * e), cor, (a, .10, b), q)
    d("ct_colete", .092, 0, -.125, "#3bceac", 1.25, .62, 0); d("ct_ziper", .010, 0, -.12, "#d4dbe8", 1, 4.5, 1.6); d("ct_pele", .092, 0, -.005, "#b97a56", 1, 1.0, 1)
    for x in (-1, 1): d("ct_orelha", .022, x * .094, -.012, "#b97a56", 1, 1.1, .5); d("ct_olho", .026, x * .036, .000, "#ffffff", 1, 1.15, 2.6); d("ct_pup", .013, x * .036 + .003, -.002, "#17100e", 1, 1.1, 3.4)
    d("ct_gorro", .100, 0, .062, "#ffd23f", 1.0, .72, 2); caixa("ct_barra", (.200 * e, .016, .036 * e), (0, y - .010, .035 * e), mat("#e8b41f", .9, tex="trico"), .010, q); d("ct_pom", .030, 0, .142, "#f7ead0", 1, 1, 1.5)
    d("ct_nariz", .013, 0, -.030, "#9c6242", 1, 1, 3); caixa("ct_boca", (.044 * e, .012, .008 * e), (0, y - .012, -.056 * e), mat("#17100e", .6), .003, q)


def rosto_caverna(q, e=1.0, y=-.012):
    """a máscara no cartaz: cabeleira, testa grossa, nariz de batata, barba e dois dentes"""
    d = lambda n, r, x, z, cor, a=1, b=1, k=0: _disco(n, r * e, (x * e, y - k * .004, z * e), cor, (a, .10, b), q)
    for i in range(12): a = i * W2 / 12; d("ct_mecha", .044, .100 * S(a), .012 + .108 * C_(a), "#5a3218", 1, 1.1, 0)
    d("ct_pele", .096, 0, .006, "#d09a68", 1, 1.05, 1); caixa("ct_testa", (.150 * e, .020, .030 * e), (0, y - .012, .050 * e), mat("#3d2110", .8), .012, q)
    for x in (-1, 1): d("ct_olho", .024, x * .038, .018, "#ffffff", 1, 1, 2.8); d("ct_pup", .010, x * .032, .016, "#17100e", 1, 1, 3.6)
    d("ct_barba", .070, 0, -.072, "#5a3218", 1.2, .75, 2); d("ct_nariz", .026, 0, -.014, "#b87848", 1.15, .9, 4); d("ct_boca", .026, 0, -.058, "#3a0f14", 1.5, .75, 3.4)
    for x in (-1, 1): caixa("ct_dente", (.016 * e, .012, .020 * e), (x * .011 * e, y - .020, -.050 * e), mat("#fff6e0", .4), .003, q)


def cartaz_faz(q, tipo, e=1.0):
    """papel amarelado, WANTED em cima e o rosto; origem no meio do papel"""
    caixa("ct_papel", (.34 * e, .010, .46 * e), (0, 0, 0), mat("#f6e2b0", .85, tex="papel"), .004, q); caixa("ct_borda", (.302 * e, .012, .420 * e), (0, -.001, 0), mat("#e9cd8e", .85, tex="papel"), .003, q)
    texto("ct_w", "WANTED", .074 * e, (0, -.012, .172 * e), mat("#a3162a", .7), prof=.003, pai=q); f = vazio("ct_rosto", (0, 0, -.022 * e), q); (rosto_bit if tipo == 1 else rosto_caverna)(f, e * .98)


def cartaz(r, c, estrago=0):
    """o cartaz grande, sozinho: estrago 0 = Bit, 2 = máscara"""
    q = vazio("ct", (0, 0, 0), r); cartaz_faz(q, 2 if estrago == 2 else 1, 1.32); esfera("ct_prego", .020, (0, -.02, .285), mat("#d4dbe8", .2, 1), pai=r, seg=12); r.placa = r; r.area = (-.2, .2, -.12, .28)


def mascara(r):
    """máscara de homem das cavernas na medida da cabeça do boneco (origem = pescoço). O gorro fica de fora, por cima"""
    Pl, Cb, Cl = mat("#d8a06c", .55, tex="pele", verniz=.2), mat("#5a3218", .75, tex="vinil", verniz=.2), mat("#7a4a26", .75, tex="vinil", verniz=.2)
    esfera("mc_cara", .226, (0, -.088, .115), Pl, (1.0, .72, 1.02), r, 36)
    tubo("mc_borda", [(.312 * S(a), -.035 - .115 * max(0, -C_(a)) ** 1.5, .088 + (.268 if C_(a) > 0 else .238) * C_(a)) for a in [k * W2 / 28 for k in range(28)]], .021, mat("#fff0cf", .5, verniz=.5), r, True, lados=12)  # borda recortada: é máscara, não é gente
    tubo("mc_elastico", [(.300 * S(a), .012 - .262 * C_(a), .115 + .02 * -C_(a)) for a in [1.45 + k * (W2 - 2.9) / 14 for k in range(15)]], .017, mat("#ff3b4e", .6, tex="trico"), r, lados=10)
    for x in (-1, 1): esfera("mc_rebite", .032, (x * .300, -.045, .112), mat("#ffd23f", .3, 1), (1, .8, 1), r, 14)
    for k in range(12):  # cabeleira só dos lados: atrás aparece a cabeça de quem usa
        a = (.82 + (k % 6) * .17) * (1 if k < 6 else -1); x, y = .222 * S(a), -.215 * C_(a) - .01; tubo("mc_mecha", [(x * .92, y * .92, .245), (x * 1.10, y * 1.08, .16), (x * 1.14, y * 1.10, .04), (x * 1.02, y, -.070 - .03 * (k % 3))], .048, Cb if k % 2 else Cl, r, lados=9, passos=3, fim=.35)
    for k in range(7): x = -.150 + k * .05; tubo("mc_franja", [(x * .9, -.17, .300), (x, -.236 + abs(x) * .32, .262), (x * 1.10, -.250 + abs(x) * .40, .214 + .012 * (k % 2))], .032, Cl if k % 2 else Cb, r, lados=9, passos=3, fim=.4)
    tm_ = vazio("mc_tc", (0, 0, 0), r); tubo("mc_testa", [(-.150, -.170, .176), (-.075, -.236, .196), (0, -.240, .180), (.075, -.236, .196), (.150, -.170, .176)], .030, mat("#3d2110", .7), tm_, lados=12)
    r.mente = dict(abre=[], testa=tm_)  # olhos pelos furos, pupilas, testa e boca: arregalam no susto (cena.py)
    for x in (-1, 1):
        q = vazio("mc_oc", (x * .076, -.206, .138), r); esfera("mc_furo", .0545, (0, .008, 0), mat("#2a1408", .8), (1, .70, 1.06), q, 24); esfera("mc_olho", .046, (0, 0, 0), mat("#ffffff", .15, verniz=1), (1, .75, 1.05), q, 24); u = vazio("mc_pc", (-x * .012, -.037, -.002), q); esfera("mc_pup", .017, (0, 0, 0), mat("#17100e", .1, verniz=1), (1, .5, 1.1), u, 14); r.mente["abre"] += [q, u]
        esfera("mc_boch", .046, (x * .125, -.178, .072), mat("#e8876a", .6), (1, .5, .8), r, 18)
    esfera("mc_nariz", .056, (0, -.262, .088), mat("#c98656", .5, tex="pele", verniz=.3), (1.25, .95, .85), r, 24)
    for k in range(11): a = -1.25 + k * .25; x, y = .185 * S(a), -.205 * C_(a) - .01; tubo("mc_barba", [(x, y, .030), (x * 1.08, y * 1.10, -.025), (x * .96, y * 1.08, -.100 - .035 * C_(a))], .042, Cb if k % 2 else Cl, r, lados=9, passos=3, fim=.35)
    r.mente["boca"] = vazio("mc_bc", (0, -.236, .012), r); esfera("mc_boca", .048, (0, 0, 0), mat("#4a1018", .5), (1.45, .5, .72), r.mente["boca"], 22)
    for x in (-.024, .024): caixa("mc_dente", (.034, .020, .040), (x, -.258, .020), mat("#fff6e0", .3, verniz=.6), .006, r)


# ------------------------------------------------------------ objetos vivos
def corvo(r, c, estrago=0, tipo=None):
    """estrago: 1 = segura o cartaz do Bit; 2 = segura o cartaz da máscara; 4 = anel vermelho na perna (foi capturado); 8 = o Bit refletido nos olhos (plano de bem perto)"""
    M = corvo_faz(r, bool(estrago & 4), False, tipo, bool(estrago & 8)); r.mente = M; r.mexe2 = list(M["nos"]); M["cartaz"] = None
    if estrago & 3: q = vazio("cv_cartaz", (0, -.30, .10), M["corpo"]); cartaz_faz(q, estrago & 3, .92); M["dedos"] = [esfera("ct_dedo", .019, (.140, -.012, z), mat(ASA, .45, tex="vinil", verniz=.6), (1.5, .55, .8), q, 14) for z in (-.03, .03, .09)]; M["cartaz"] = q; r.mexe2.append(q)
    if estrago & 3: r.mexe2 += M["dedos"]
    M["raios"] = _raios(M["cab"], tipo == "mae") if tipo == "mae" else None
    if M["raios"]: r.mexe2.append(M["raios"])
    r.placa = M["cab"]; r.area = (-.15, .15, -.02, .23)


def _alvo(X, p0): return X["pe"] or V((X["cam_x"], -5.5, 1.4))


def anima_corvo(o, r, X):
    M, tl, d, mov = r.mente, X["tl"], X["d"], o.get("mov", "fica"); s = o.get("tam", 1) * X["hq"] / 3.1; pr = o.get("prof") or 0; q0, u = o.get("q", 0), tl / d; dt = tl - q0 * d
    p0 = V((X["chao_x"](o["x"], pr, X["wq"]), pr * 5.0, max(0, (1400 - o["y"]) / 1920 * X["hq"]))); yaw = o.get("rumo") or 0; fase = o["x"] * .013; cara = o.get("rotulo") or "bravo"
    olho = p0 + V((0, 0, .5 * s)); alvo = _alvo(X, p0) if X["host"] else V((X["cam_x"], -5.5, 1.4)); cab, ol = mira(olho, alvo, yaw); lado = 1 if (alvo.x - p0.x) * C_(math.radians(yaw)) + (alvo.y - p0.y) * S(math.radians(yaw)) > 0 else -1; pisca = 1 if (tl + fase) % 2.9 < .09 else 0
    A = dict(CARA.get(cara, CARA["bravo"])); A.update(cab=(0, 7 * tique(tl, fase), cab + 5 * tique(tl, fase + .4)), olho=(ol, .1), estica=1 + .012 * S(tl * 5 + fase)); pos = p0; gira = 0; sombra = 1
    baixo = math.degrees(math.atan2(olho.z - alvo.z + (.0 if X["host"] else 0), max(.6, math.hypot(alvo.x - olho.x, alvo.y - olho.y)))); A["cab"] = (max(-20, min(38, baixo * .7)), *A["cab"][1:])
    if mov in ("grita", "aponta"):
        k = grito(max(0, dt), .42) if dt >= 0 else 0; A.update(bico=.18 + .82 * k if dt >= 0 else 0, inc=6 + 12 * k, estica=1 + .10 * k, pal=-.12, brava=.95)
        ab = 34 + 40 * k; A["asa_e"] = A["asa_d"] = (ab, 0, 1.10 + .25 * k, .55 * k)
        if mov == "aponta": A["asa_d" if lado > 0 else "asa_e"] = (104 + 6 * S(tl * 17), -14, 1.38, .12); A["asa_e" if lado > 0 else "asa_d"] = (36 + 8 * k, -10, 1.05, .2)
    elif mov == "mostra":  # estende o cartaz com a asa de cá, para o lado de quem ele acusa, e aponta com o bico de longe
        k = grito(max(0, dt), .46) if dt >= 0 else 0; A.update(bico=.18 + .75 * k, inc=2 + 5 * k, estica=1 + .06 * k, pal=-.05, brava=.95); A["asa_e"] = (92 + 3 * S(tl * 14), 16, 1.30, .15); A["asa_d"] = (30 + 34 * k, 0, 1.15, .5 * k)
    elif mov == "ergue":  # o cartaz no alto, com as duas asas: a aula
        k = grito(max(0, dt), .44) if dt >= 0 else 0; A.update(bico=.15 + .8 * k, inc=3, estica=1 + .06 * k, brava=.9, pal=-.05, asa_e=(148, 14, 1.35, .15), asa_d=(148, 14, 1.35, .15), cab=(4, 0, 0))
    elif mov == "grava":  # de bem perto: o olho fecha um pouco e guarda o rosto
        A.update(brava=1.0, pal=.02 + .16 * suave(dt / .3), cab=(2, 0, 0), olho=(0, 0), estica=1 + .006 * S(tl * 23), bico=0)
    elif mov == "acena":  # a mãe: asa no peito, orgulhosa
        A.update(inc=-3, asa_e=(62, 8, 1.35, .1, 112), asa_d=(62, 8, 1.35, .1, 112), brava=.15, pal=.46 - .40 * suave((tl - .10) / .10), erg=1.25 * suave((tl - .12) / .12), estica=1 + .07 * S(math.pi * max(0, min(1, (tl - .06) / .20))), cab=(-3, 8 * suave((tl - .10) / .14), 52 - (52 + yaw) * suave((tl - .04) / .14)), olho=(.8 - .8 * suave((tl - .04) / .12), 0))  # as duas asas nos quadris do avental
    elif mov == "cochicha":  # bico no ouvido do vizinho, asa tapando
        w = suave(dt / .18); k = abs(S(tl * 15))
        if (o.get("andou") or 0) > .5: A.update(lado=16 * w, inc=4, cab=(2, 4 * w, 0), bico=.12 + .34 * k * w, olho=(.9, 0), brava=.5, pal=.35, asa_e=(8, 0, 1, 0)); A["asa_e"] = (40 * w + 6, 96 * w, 1.25, .30)  # quem conta, de três quartos: a asa de cá sobe e tapa o bico
        else: v = suave((dt - .30) / .14); A.update(lado=9 * w, inc=0, cab=(0, 9 * w, 0), bico=.30 * v, olho=(-.95 + 1.2 * v, 0), brava=.5 - 1.1 * v, pal=.40 - .60 * v, asa_e=(6, 0, 1, 0), asa_d=(6, 0, 1, 0), estica=1 + .07 * v)  # quem ouve: orelha para o outro, e o olho arregala
    elif mov == "xinga":  # a mãe de perfil: grita e aponta com a asa de cá para quem está lá embaixo
        k = grito(tl, .42); A.update(bico=.35 + .65 * k, inc=8 + 8 * k, estica=1 + .08 * k, brava=1, pal=-.1, cab=(8, 0, -10), olho=(-.3, .3), asa_e=(14, 99 + 5 * S(tl * 17), 1.75, .12), asa_d=(30 + 20 * k, 0, 1.1, .4))
    elif mov == "acusa":  # grita uma sílaba por vez e a asa aponta quem está lá embaixo: a ponta da asa fica na linha que vai da câmera até ele
        k = grito(tl + .06, .30); A.update(bico=.10 + .90 * k, inc=4 + 7 * k, estica=1 + .09 * k, brava=1, pal=-.1, cab=(6 - 6 * k, 0, -8), olho=(-.3, .1), asa_e=(26 + 24 * k, 0, 1.1, .4)); A["acusa"] = k
    elif mov == "aula":  # filhote de costas: olha a mãe e, um depois do outro, olha para onde ela aponta
        w = suave(dt / .16); A.update(CARA["susto"]); A.update(cab=(8 * w, 6 * tique(tl, fase), 82 - 116 * w), bico=.4 * w, estica=1.02 + .16 * S(math.pi * min(1, max(0, dt / .2))), asa_e=(14 + 24 * w * abs(S(tl * 14)), 0, 1, .2), asa_d=(14 + 24 * w * abs(S(tl * 14 + 1)), 0, 1, .2)); pos = p0 + V((0, 0, .13 * s * S(math.pi * min(1, max(0, dt / .22)))))
    elif mov == "espia":  # esticado, conferindo quem está embaixo
        A.update(estica=1.10 + .04 * S(tl * 6), inc=14, bico=0, pal=.38, brava=.6)
    elif mov == "pousa":  # chega do alto, freia de asa aberta, amassa e fecha
        v = max(0, 1 - dt / .24) if dt < .24 else 0; pos = p0 + V((.9 * s * v, .3 * v, 1.25 * s * v * v))
        if v > 0: A.update(voo(tl, 6.5)); A.update(inc=-14, perna=(-30, -24))
        else: q = math.exp(-9 * (dt - .24)); A.update(estica=1 - .22 * q * C_(22 * (dt - .24)), asa_e=(6 + 78 * q, 0, 1 + .5 * q, .7 * q), asa_d=(6 + 78 * q, 0, 1 + .5 * q, .7 * q))
        sombra = 0 if v > .5 else 1
    elif mov == "foge":  # espantado: agacha, salta e sobe batendo asa
        if dt < 0: A.update(cara and CARA["manso"]); A.update(inc=34 * abs(S(tl * 7)), bico=.2)
        else:
            v = dt / max(.3, d - q0 * d); ld = 1 if (o.get("andou") if o.get("andou") is not None else 1) > .5 else -1; pos = p0 + V((ld * .22 * v ** 1.3, .5 * v, .22 * suave(dt / .12) + .62 * v ** 1.2)); A.update(voo(tl, 6)); A.update(CARA["susto"]); A.update(bico=.9, inc=-10, cab=(10, 0, cab)); sombra = 0
    elif mov == "rasante":  # mergulha do fundo, passa rente e sai pela câmera
        v = suave(u * .9 + .05); a = V((p0.x - 1.5, 4.2, 3.4)); b = V((p0.x, p0.y, p0.z)); f = V((p0.x + 1.3, -3.2, 1.9)); pos = a * ((1 - v) ** 2) + b * (2 * v * (1 - v)) + f * (v * v); A.update(voo(tl, 3.2)); A.update(brava=1, pal=0, bico=.5 + .5 * grito(tl, .3), inc=38, cab=(-22, 0, 0), olho=(0, 0)); A["asa_e"] = A["asa_d"] = (96 + 20 * S(tl * 19), 0, 1.75, .9); gira = -10; yaw = 16; sombra = 0
    elif mov == "treme": A.update(estica=1 + .05 * S(tl * 31), brava=1, pal=.12, inc=8 + 2 * S(tl * 37), asa_e=(26 + 5 * S(tl * 29), 0, 1.05, .2), asa_d=(26 + 5 * S(tl * 29 + 1), 0, 1.05, .2))
    elif mov in ("enche", "vira"):  # filhote aprendendo: olha para o lado e, na hora q, imita o grito
        dt = -1 if mov == "vira" else dt; k = grito(max(0, dt), .34) if dt > 0 else 0; A.update(bico=.15 + .85 * k if dt > 0 else 0, inc=10 * k, estica=1 + .14 * k, brava=.9 if dt > 0 else -.45, pal=-.1); A["asa_e"] = A["asa_d"] = (30 + 48 * k if dt > 0 else 8, 0, 1.0, .5 * k)
        if dt < 0: A["cab"] = (-14, 0, -48 if (o.get("andou") or 0) < .5 else 48)
    elif mov == "aponta_cartaz" or M["cartaz"]: pass
    if M["cartaz"]:  # as duas asas seguram o papel pelas beiradas
        k = 1 + (.07 * S(tl * 26) if mov in ("bate", "grita", "aponta") else 0); z = .10 + (.05 * abs(S(tl * 8)) if mov == "bate" else 0); M["cartaz"].location = (0, -.27, z); M["cartaz"].rotation_euler = (-.10, .05 * S(tl * 6), 0); A["asa_e"] = A["asa_e"] if mov == "aponta" and lado < 0 else (22, 52, 1.30 * k, .1); A["asa_d"] = A["asa_d"] if mov == "aponta" and lado > 0 else (22, 52, 1.30 * k, .1); A["inc"] = min(A.get("inc", 0), 8)
        M["cartaz"].scale = (1, 1, 1)
        for q in M["dedos"]: q.scale = (1.5, .55, .8) if mov == "mostra" else (0, 0, 0)
        if mov == "mostra": bt = salta((tl - .10) * 1.5); bl = 3 * S(tl * 14) * min(1, tl * 3) - 34 * (1 - bt) * (1 if o.get("andou") is None else o["andou"]); zz = .245 - .30 * S(math.radians(bl)); M["cartaz"].scale = (1.10,) * 3; M["cartaz"].location = (-.350, -.125, zz - .150); M["cartaz"].rotation_euler = (.05 * S(tl * 11), math.radians(bl), 0); A["lado"] = 0; A["inc"] = 0; A["cab"] = (A["cab"][0] * .4, A["cab"][1], max(-20, min(20, A["cab"][2]))); A["asa_e"], A["asa_d"] = (90 - bl, 0, 1.75, .06), (30 + 34 * grito(max(0, dt), .46), 0, 1.15, .4)
        if mov == "ergue": M["cartaz"].location = (0, -.10, .80 + .015 * S(tl * 12)); M["cartaz"].scale = (1.45,) * 3; M["cartaz"].rotation_euler = (.03, .05 * S(tl * 9), 0); A["asa_e"] = A["asa_d"] = (150, 10, 1.45, .1)
    if o.get("ate", 1) < 1 and mov == "grita" and u > o["ate"]: A.update(bico=0, asa_e=(8, 0, 1, 0), asa_d=(8, 0, 1, 0), inc=0)
    if pisca and A["pal"] < .7 and mov not in ("grita", "aponta", "rasante", "mostra", "grava", "ergue"): A["pal"] = 1
    corvo_poe(M, A); r.location = tuple(pos); r.scale = (s,) * 3; r.rotation_euler = (0, math.radians(gira), math.radians(yaw))
    if "acusa" in A and X.get("alvo_mundo") and X.get("cam"):
        n, m, ps = M["asas"][1]; Rb = Euler((0, 0, math.radians(yaw))).to_matrix() @ Euler(M["corpo"].rotation_euler).to_matrix(); om = pos + Rb @ (V(n.location) * s) + V((0, 0, .12 * s)); a_, c_ = X["alvo_mundo"], X["cam"]; k_ = (om.y + .12 * s - c_.y) / (a_.y - c_.y); ali = c_ + (a_ - c_) * k_; v_ = (ali - om).normalized()
        v_ = (v_ + V((0, 0, -.55 * (1 - A["acusa"])))).normalized(); R_ = Rb.l; n.rotation_quaternion = V([-sum(R_[i_][j_] * v_[i_] for i_ in range(3)) for j_ in range(3)]).to_track_quat("Z", "Y"); n.scale = (1, 1, 2.15)  # entre uma sílaba e outra a asa cai; na sílaba, aponta
    if M.get("raios"): k_ = A.get("acusa", 0); M["raios"].scale = (1.5 * k_,) * 3; M["raios"].rotation_euler = (0, 0, -math.radians(yaw + A["cab"][2]))
    M["sombra"] = [(pos.x, pos.y, pos.z - p0.z, .62 * s)] if sombra and p0.z < .05 else []


# lugares do bando, em metros do cenário: (x, y, z, escala, rumo)
FIO_Z, FIO_Y = (1.80, 2.52, 3.24), 2.6
LUGARES = {
    "fio": [((i - 1.5) * .60 + .07 * (j % 2 * 2 - 1), FIO_Y, FIO_Z[j] - .03 * math.cos((i - 1.5) * .7) + .02, 1.02, (i - 1.5) * -7) for j in (0, 1, 2) for i in range(4)],
    "cerca": [((i - 2.5) * .74, 2.62, 1.03, 1.22, (i - 2.5) * -6) for i in range(6)],
    "rede": [(.62 * S(k * W2 / 6 + .3), 1.0 - .52 * C_(k * W2 / 6 + .3), 0, .82, 40 * S(k * 2.1)) for k in range(6)] + [(0, 1.0, 0, .82, 0)],
    "costas": [(x, FIO_Y, FIO_Z[1] - .01, .95, 180 + x * 8) for x in (-.96, -.50, .50, .96)],
    "multidao": [(-.20, -.15, 0, 1.75, 6)] + [((i - 2) * .70 + .1, 1.05 + .08 * (i % 2), 0, 1.15, (i - 2) * -5) for i in range(5)] + [((i - 2.5) * .72, 2.05, 0, 1.2, (i - 2.5) * -5) for i in range(6)] + [((i - 2.5) * .84 + .3, 3.2, 0, 1.3, (i - 2.5) * -4) for i in range(6)],
    "telhados": [(x, y - .02, .87 * e, .95, 0) for k, (x, y, g, e) in enumerate(__import__("cenarios")._bairro_casas()) if k < 36 and k % 2 == (k // 6) % 2],
    "fila": [((i - 1) * .43, .10 + .05 * (i % 2), 0, 1.0, (i - 1) * -8) for i in range(3)],
    "nunca": [(-.56, .05, 0, 1.58, 10), (.23, .05, 0, 1.58, -4), (-.46, 1.05, 1.24, 1.58, 6), (.46, 1.05, 1.24, 1.58, -6), (.67, -.50, 0, .80, -6)],  # quatro grandes de patas limpas; o último, pequeno no canto, é o da anilha
    "debrucados": [(x, FIO_Y, FIO_Z[1] + .01, 1.30, x * -10) for x in (-1.14, -.40, .40, 1.14)] + [(x, FIO_Y + 1.1, 3.72, 1.62, x * -10) for x in (-1.02, 1.02)],  # no meio de cima fica a placa
    "revoada": [((i - 2) * .56 - .12, 2.62, 1.03, 1.15, (i - 2) * -6) for i in range(5)] + [(-2.45, 5.9, 2.93, 1.7, 12), (.42, 6.9, 3.18, 1.7, 0), (1.55, 6.9, 3.06, 1.7, -8)],
    "atras": [(x, y, z, e, x * -14) for x, y, z, e in ((-.74, .70, 0, 2.0), (.74, .70, 0, 2.0), (-.36, 1.05, .66, 1.45), (.38, 1.05, .66, 1.45), (0, 1.5, .92, 1.45))],
    "cerca3": [(-1.66, 2.62, 1.03, 1.10, 8), (-.98, 2.62, 1.03, 1.10, 5), (-2.45, 5.9, 2.93, 1.5, 12)],
    "longe": [((i - 1.5) * .74 + .1 * (j % 2 * 2 - 1), 2.6 + 4.2 * k, FIO_Z[j] - .01, 1.02 + .12 * k, 0) for k in range(4) for j in (1, 2) for i in range(4)],
}
ANILHADO = {("fio", 5), ("costas", 1), ("debrucados", 2), ("nunca", 4)}  # um só foi capturado, e ele também grita (no estudo os capturados gritam): a prova é plantada antes do NEVER CAUGHT
ANILHA_JUSTA = {"fio", "debrucados", "nunca"}  # anel do diâmetro da canela; em "costas" fica o antigo
ORDEM = {"fio": [2, 5, 8, 4, 9, 3, 11, 1, 0, 6, 7, 10], "debrucados": [4, 2, 0, 5, 1, 3], "nunca": [0, 4, 3, 1, 2]}  # quem grita primeiro: espalhado, para a conta (3 de 12, 8 de 12) se ler nos três fios


def _raios(cab, grande=False):
    """três riscos amarelos de cada lado do bico: quem grita se acha de longe, mesmo sem som"""
    q = vazio("bd_raios", (0, -.13, .045), cab); m = mat("#ffe23c", .4, emite=1.0)
    for x in (-1, 1):
        for a in (-.45, .05, .55): tubo("bd_r", [(x * .185 * C_(a), 0, .185 * S(a)), (x * .295 * C_(a), 0, .295 * S(a))], .018, m, q, lados=7, passos=1, fim=.55)
    q.scale = (0, 0, 0); return q


def bando(r, c, nome=None):
    """vários corvos nos lugares do cenário; 'de' e 'andou' = que fração está gritando no começo e no fim"""
    ls = LUGARES.get(nome or "fio", LUGARES["fio"]); r.mexe2, G = [], []; n = len(ls); ordem = ORDEM.get(nome) or (list(range(n)) if nome in ("longe", "fila", "telhados", "multidao") else sorted(range(n), key=lambda i: (i * 7) % n))
    for i, (x, y, z, e, ru) in enumerate(ls):
        q = vazio("bd", (x, y, z), r); q.scale = (e,) * 3; M = corvo_faz(q, (4 if nome in ANILHA_JUSTA else 3) if (nome, i) in ANILHADO else 2 if nome == "multidao" and i == 0 else nome == "rede" or (nome == "fila" and i == 0), True);
        M["raios"] = [_raios(M["cab"])] if nome in ("fio", "telhados", "multidao", "nunca", "revoada", "debrucados") and not (nome == "multidao" and i == 0) else []; M["nos"] += M["raios"]; r.mexe2 += [q] + M["nos"]; G.append(dict(q=q, M=M, p=V((x, y, z)), e=e, ru=ru, k=ordem.index(i), i=i))
    if nome == "nunca":
        Md = mat("#c98a52", .7, tex="madeira"); caixa("bd_tabua", (3.0, .26, .07), (0, 1.05, 1.205), mat("#fffaf0", .6, tex="madeira"), .02, r)
        for x in (-1.3, 0, 1.3): caixa("bd_pe", (.12, .12, 1.18), (x, 1.07, .59), mat("#fffaf0", .6, tex="madeira"), .015, r)
    if nome == "debrucados": tubo("bd_fio", [(-3.2, FIO_Y + 1.1, 3.71), (3.2, FIO_Y + 1.1, 3.71)], .022, mat("#1c1630", .6), r, lados=8, passos=1)
    if nome == "atras": [caixa("bd_caixote", (.50, .44, z), (x, y, z / 2), mat("#c98a52", .7, tex="madeira"), .02, r) for x, y, z, e, _ in ls if z > 0]  # ninguém flutua: quem está mais alto pisa num caixote
    r.mente = dict(gente=G, nome=nome or "fio")


def anima_bando(o, r, X):
    G, tl, d, mov = r.mente["gente"], X["tl"], X["d"], o.get("mov", "fica"); n = len(G); nome = r.mente["nome"]; fim = 0 if o.get("andou") is None else o["andou"]; de = o["de"] if o.get("de", 1) < 1 else fim; a0, a1 = round(de * n), round(fim * n); q0, q1 = o.get("q", 0), min(.9, o.get("ate", 1)); dx = (o["x"] - 540) / 1080 * X["wq"]; r.location = (dx, 0, 0); r.scale = (1, 1, 1); som = []
    for g in G:
        k, f = g["k"], g["i"] * 1.7; w = 1 if k < min(a0, a1) else 0
        if a0 <= k < a1: t1 = (q0 + (q1 - q0) * (k - a0) / max(1, a1 - a0)) * d; w = suave((tl - t1) / .12)
        p = g["p"]; olho = p + V((dx, 0, .5)); alvo = X["pe"] or V((X["cam_x"], -5.5, 1.2)); cab, ol = mira(olho, alvo, g["ru"]); baixo = max(-10, min(40, math.degrees(math.atan2(olho.z - alvo.z, max(.5, math.hypot(alvo.x - olho.x, alvo.y - olho.y)))))); pos = p
        kk = grito(tl + f * .13, .40); longe = 70 * (1 if g["i"] % 2 else -1)
        calmo = {**CARA["esnobe" if g["i"] % 3 else "dorme"], "cab": (0, 5 * tique(tl, f), longe * .55 + 10 * tique(tl, f + .3)), "estica": .94 + .01 * S(tl * 3 + f)}
        A = {**calmo}
        if w > 0: A = dict(brava=.95 * w, pal=-.12, bico=(.2 + .8 * kk) * w, inc=(10 + 10 * kk) * w, estica=1 + .10 * kk * w, cab=(baixo * .8, 4 * tique(tl, f), cab), olho=(ol, .2), asa_e=(20 + (34 + 34 * kk) * w, 0, 1 + .22 * w, .6 * w), asa_d=(20 + (34 + 34 * kk) * w, 0, 1 + .22 * w, .6 * w)); pos = p + V((0, 0, .05 * S(math.pi * min(1, max(0, w))) if w < 1 else 0))
        for q_ in g["M"].get("raios") or []: q_.scale = (w * (.55 + .55 * kk),) * 3
        if nome == "debrucados":  # grandes, tombados para a frente, todos de olho em quem está embaixo
            A["inc"] = 26 + 12 * kk * w; A["cab"] = (24, 4 * tique(tl, f), cab); A["asa_e"] = A["asa_d"] = (18 + (20 + 22 * kk) * w, 0, 1.1, .5 * w); A["estica"] = 1 + .06 * kk * w
            if w <= 0: A.update(brava=.6, pal=.30, olho=(ol, .1))
        if nome == "cerca3" and w > 0: A["asa_e"] = A["asa_d"] = (18 + 26 * kk * w, 0, 1.1, .4)  # asa curta: um não encosta no outro
        if nome == "nunca" and w > 0: A["asa_e"] = A["asa_d"] = (16 + (20 if g["i"] < 2 else 26) * kk * w, 0, 1.12, .4)
        if nome == "multidao" and g["i"] == 0: A["asa_e"] = (24 + 40 * kk, 0, 1.1, .5); A["asa_d"] = (24 + 40 * kk, 0, 1.1, .5)
        if nome == "costas":  # vistos por trás, calmos, olhando a rua; um só vira a cabeça para cá
            v = suave((tl - q0 * d) / .16) if g["i"] == 2 else 0; A = dict(brava=.8 * v, pal=.30 - .25 * v, inc=10 + 3 * S(tl * 3 + f), cab=(16 * (1 - v), 5 * tique(tl, f), 16 * tique(tl, f + .3) * (1 - v) + 142 * v), olho=(.5 * v, 0), estica=1 + .08 * v, asa_e=(8, 0, 1, 0), asa_d=(8, 0, 1, 0))
        if mov == "vira":  # todos viram a cabeça para ele, um atrás do outro, sem gritar ainda
            t1 = (q0 + (0 if nome == "atras" else .45) * k / n) * d; v = suave((tl - t1) / .10); A = {**A, **CARA["bravo" if v > .5 else "esnobe"], "cab": (baixo * .7 * v, 0, calmo["cab"][2] * (1 - v) + cab * v), "olho": (ol * v, .1), "estica": 1 + .10 * S(math.pi * min(1, max(0, (tl - t1) / .2)))} if w <= 0 else A
        if mov == "decola":  # encaram, abrem o bico e saem todos do poleiro atrás dele, um logo depois do outro
            t1 = (q0 + .30 * k / n) * d; v = max(0, tl - t1); A = {**CARA["bravo"], "bico": .3 + .7 * kk, "inc": 14 * suave(tl / .1), "cab": (baixo * .7, 0, cab), "olho": (ol, .2), "asa_e": (30 + 30 * kk, 0, 1.1, .5), "asa_d": (30 + 30 * kk, 0, 1.1, .5)}
            if v > 0: A = {**voo(tl + f, 5.5), **CARA["bravo"], "bico": .4 + .6 * kk, "inc": 16, "cab": (4, 0, cab * .6), "olho": (ol, .2)}; pos = p + V((-.10 * p.x * v, -.95 * v ** 1.4, .10 * suave(v / .1) + .42 * v ** 1.1 + .03 * S(tl * 34 + f)))
            for q_ in g["M"].get("raios") or []: q_.scale = (.55 + .55 * kk,) * 3
        if mov == "treme": A = dict(brava=-.6, pal=-.25, bico=.3 + .7 * kk, inc=8, cab=(-10, 8 * S(tl * 9 + f), 30 * S(tl * 5 + f)), asa_e=(50 + 40 * S(tl * 26 + f), 0, 1.1, .5), asa_d=(50 + 40 * S(tl * 26 + f), 0, 1.1, .5)); pos = p + V((0, 0, .06 * abs(S(tl * 11 + f))))
        if mov == "abre":  # soltos: a rede sobe e eles saem voando, cada um para um lado
            t1 = (q0 + .22 * k / n) * d; v = max(0, (tl - t1) / (.75 * d)); A = {**CARA["susto"], "bico": .4, "cab": (-8, 0, 0)}
            if v > 0: A = {**voo(tl + f, 6), **CARA["bravo"], "bico": .5 * kk, "inc": 4, "cab": (6, 0, 0)}; pos = p + V(((p.x * 1.6 + .2 * S(f)) * v * 1.4, .6 * v, 3.4 * v ** 1.15))
        if mov == "espia" and nome == "fila":  # cada um levanta a perna: só o primeiro tem o anel
            t1 = (q0 + .13 * g["i"]) * d; v = suave((tl - t1) / .14); A = {**CARA["esnobe"], "cab": (18 * v, 0, -14), "perna": (0, -52 * v), "lado": -5 * v, "asa_e": (10 + 20 * v, 0, 1, .2)}
        if mov == "cochicha": t1 = (q0 + .5 * k / n) * d; v = suave((tl - t1) / .1); lt = 1; A = {**CARA["desconfia"], "lado": 9 * lt * v, "cab": (4, 8 * v, 50 * lt * v), "bico": .35 * abs(S(tl * 15 + f)) * v, "asa_d": (70 * v + 6, 45 * v, 1.1, .3), "olho": (-.8 * v, 0)}
        corvo_poe(g["M"], A); g["q"].location = tuple(pos); g["q"].rotation_euler = (0, 0, math.radians(g["ru"]))
        if p.z < .05: som.append((p.x + dx, p.y, pos.z - p.z, .56 * g["e"]))
    r.mente["sombra"] = som


def rede(r, c):
    """rede de captura em cúpula, com barra de argolas; 'cai' despenca na hora q, 'abre' sobe de novo"""
    q = vazio("rd", (0, 0, 0), r); Fi, Ba = mat("#fff3c8", .7, emite=.10, tex="pano"), mat("#ff8a2a", .4, verniz=.7); R, H = 1.12, .98; pt = lambda a, k: (R * S(k) * C_(a), .86 * R * S(k) * S(a), H * C_(k))
    for i in range(14): a = i * W2 / 14; tubo("rd_m", [pt(a, k * math.pi / 2 / 5) for k in range(6)], .013, Fi, q, lados=6, passos=3)
    for k in range(1, 5): tubo("rd_p", [pt(a, k * math.pi / 2 / 5) for a in [j * W2 / 16 for j in range(16)]], .013, Fi, q, True, lados=6, passos=2)
    tubo("rd_b", [(R * C_(a), .86 * R * S(a), .03) for a in [j * W2 / 18 for j in range(18)]], .034, Ba, q, True, lados=10)
    for i in range(9): a = i * W2 / 9; esfera("rd_peso", .055, (R * C_(a), .86 * R * S(a), .045), mat("#5a34ac", .4, verniz=.7), pai=q, seg=14)
    r.mexe2 = [q]; r.mente = dict(q=q, sombra=[])


def anima_rede(o, r, X):
    tl, d, mov = X["tl"], X["d"], o.get("mov", "fica"); dt = tl - o.get("q", 0) * d; q = r.mente["q"]; r.location = ((o["x"] - 540) / 1080 * X["wq"], 1.0, 0); r.scale = (1, 1, 1); z, e = 0, 1; t = 0
    if mov == "cai": z = 3.2 * (1 - min(1, max(0, dt) / .24) ** 2); b = dt - .24; e = 1 - .16 * math.exp(-8 * b) * C_(20 * b) if b > 0 else 1.12; t = .05 * S(tl * 23) * (b > 0)
    if mov == "abre": v = suave(dt / (.5 * d)); z = 2.9 * v; t = -.5 * v
    if mov == "fica": t = .03 * S(tl * 23)
    q.location = (0, 0, z); q.scale = (1, 1, e); q.rotation_euler = (0, t, 0)


def mourao(r, c):
    """mourão branco da cerca, com chapéu: poleiro no primeiro plano; o alto fica em 0,6 da caixa"""
    M = mat(c or "#fffaf0", .6, tex="madeira"); caixa("mr_c", (.17, .17, .52), (0, 0, -.04), M, .015, r); caixa("mr_t", (.24, .24, .05), (0, 0, .245), M, .012, r); caixa("mr_b", (.19, .19, .03), (0, 0, .285), mat("#3bceac", .5, verniz=.5), .010, r)
    for z in (-.12, .10): caixa("mr_r", (.60, .05, .07), (.33, .03, z), M, .010, r)


def arbusto(r, c):
    """moita redonda e florida, da altura do peito do Bit: esconderijo"""
    rd = random.Random(2); F = [mat(k, .85, tex="grama") for k in ("#3fae50", "#2f9444", "#55c463")]
    for k in range(13): a = k * W2 / 12; esfera("ab", .155 if k < 12 else .24, ((.27 if k < 12 else 0) * C_(a), .10 * S(a), -.14 + (.13 * S(a) if k < 12 else .02)), F[k % 3], (1, .8, .95), r, 20)
    for k in range(12): x, z = rd.uniform(-.34, .34), rd.uniform(-.2, .10); esfera("ab_f", .024, (x, -.21 + .10 * abs(x), z), mat(rd.choice(("#ffffff", "#ff8fc0", "#ffd23f")), .6), (1, .5, 1), r, 10)


# ------------------------------------------------------------ gaiola, corrente do cochicho, trilha no mapa, letreiro
GA_L = [(-.19, .06), (.19, .06), (-.33, .56), (0, .56), (.33, .56), (-.19, 1.07), (.19, 1.07)]  # 2 + 3 + 2: sete se contam de uma vez


def gaiola(r, c):
    """gaiola alta com sete corvos em três andares e um punho de cada lado; 'cai' bate no chão na mão de quem segura, 'abre' solta todos por cima"""
    Lt, Ti, Mp = mat("#ffb52e", .3, .6, verniz=.6), mat("#6a3fc0", .4, verniz=.7), mat("#b07a48", .8, tex="madeira"); L, F, H = .56, .34, 1.60
    caixa("ga_b", (2 * L + .10, 2 * F + .10, .07), (0, 0, .03), Ti, .02, r)
    for z in (.08, .58, 1.09, H): tubo("ga_a", [(-L, -F, z), (L, -F, z), (L, F, z), (-L, F, z)], .017 if z < H else .026, Lt if z < H else Ti, r, True, lados=8, passos=1)
    for x in [-L + k * 2 * L / 8 for k in range(9)]: tubo("ga_t", [(x, F, .06), (x, F, H)], .011, Lt, r, lados=6, passos=1); k_ = abs(x) > L - .01 or min(abs(abs(x) - .14), abs(x)) < .001; k_ and tubo("ga_f", [(x, -F, .06), (x, -F, H)], .010 if abs(x) < L - .01 else .02, Lt, r, lados=6, passos=1)
    for x in (-L, L):
        for y in (-.12, .12): tubo("ga_l", [(x, y, .06), (x, y, H)], .011, Lt, r, lados=6, passos=1)
        s_ = 1 if x > 0 else -1; tubo("ga_p", [(x, -.10, 1.16), (x + s_ * .09, -.10, 1.13), (x + s_ * .09, -.10, .87), (x, -.10, .84)], .024, Ti, r, lados=10)
    for z in (.55, 1.06): cil("ga_pol", .022, 2 * L, (0, -.02, z), Mp, (0, math.pi / 2, 0), r, 12)
    t = vazio("ga_tampa", (0, F, H), r)
    for x in [-L + k * 2 * L / 6 for k in range(7)]: tubo("ga_d", [(x, 0, 0), (x * .55, -F * .55, .20), (0, -F, .29)], .012, Lt, t, lados=6, passos=3); tubo("ga_d", [(x, -2 * F, 0), (x * .55, -F * 1.45, .20), (0, -F, .29)], .012, Lt, t, lados=6, passos=3)
    tubo("ga_arg", [(.07 * C_(a), -F, .37 + .07 * S(a)) for a in [k * W2 / 12 for k in range(12)]], .018, Ti, t, True, lados=8); G = []; r.mexe2 = [t]
    for i, (x, z) in enumerate(GA_L): q = vazio("ga_c", (x, -.02, z), r); q.scale = (.76,) * 3; M = corvo_faz(q, True, True); r.mexe2 += [q] + M["nos"]; G.append((q, M, x, z))
    r.mente = dict(t=t, G=G, sombra=[])


def anima_gaiola(o, r, X):
    tl, d, mov = X["tl"], X["d"], o.get("mov", "fica"); q0 = o.get("q", 0) * d; dt = tl - q0; x0 = (o["x"] - 540) / 1080 * X["wq"]; y0 = (o.get("prof") or 0) * 5; z = 0; g_ = 0; b = 9
    if mov == "cai": z = .46 * (1 - min(1, max(0, dt) / .16) ** 2); b = dt - .16; z += .05 * abs(S(b * 16)) * math.exp(-9 * b) if b > 0 else .012 * S(tl * 40); g_ = -.09 * (1 - suave(dt / .16)) + (.05 * S(b * 22) * math.exp(-7 * b) if b > 0 else 0)
    r.location = (x0, y0, z); r.scale = (1, 1, 1); r.rotation_euler = (0, g_, 0); v0 = suave(dt / (.22 * d)) if mov == "abre" else 0; r.mente["t"].rotation_euler = (-1.9 * v0, 0, 0)
    ld = 1 if o.get("andou") is None or o["andou"] > .5 else -1  # de que lado está quem prendeu
    for i, (q, M, x, z_) in enumerate(r.mente["G"]):
        f = i * 1.7; kk = grito(tl + f * .2, .5); pos = V((x, -.02, z_))
        if mov == "abre":
            t1 = q0 + (.10 + .05 * (6 - i)) * d; v = max(0, (tl - t1) / (.62 * d)); A = {**CARA["susto"], "bico": .3}
            if v > 0: A = {**voo(tl + f, 6), **CARA["bravo"], "bico": .6 * kk, "inc": 4, "cab": (6, 0, 0)}; sd = S(i * 2.4 + .5); pos += V((sd * 1.05 * max(0, v - .22), -.10 * v, (2.6 - z_ * .35) * v ** 1.1 + .1))
        else:
            medo = max(0, 1 - max(0, b) / .30) if mov == "cai" else 0; A = dict(brava=.95 if medo < .5 else -.5, pal=.06 if medo < .5 else -.2, inc=5, bico=.7 * kk if medo > .3 else .22 * kk, cab=(-14 + 12 * z_, 4 * tique(tl, f), 38 * ld), olho=(.7 * ld, .1), estica=1 + .03 * S(tl * 7 + f), asa_e=(10 + 34 * medo * abs(S(tl * 24 + f)), 0, 1, .3 * medo), asa_d=(10 + 34 * medo * abs(S(tl * 24 + f + 1)), 0, 1, .3 * medo)); pos.z += .05 * medo * abs(S(tl * 18 + f))
        corvo_poe(M, A); q.location = tuple(pos); q.rotation_euler = (0, 0, math.radians((26 * ld) if mov != "abre" else 0)); q.scale = (.76 * (1 + .35 * min(1, max(0, pos.z - z_))),) * 3
    r.mente["sombra"] = [(x0, y0, z, 1.25)]


CAD = [(-.84, 2.62, 1.03, 1.12), (-.28, 2.62, 1.03, 1.12), (.28, 2.62, 1.03, 1.12), (.84, 2.62, 1.03, 1.12), (-2.45, 5.9, 3.00, 2.0), (.42, 6.9, 3.22, 2.0), (1.55, 6.9, 3.10, 2.0)]  # quatro na cerca, três nos telhados do quintal
CAD_CARA = ("bravo", "susto", "desconfia", "grito", "bravo", "susto", "bravo")


def cadeia(r, c):
    """vizinhos na cerca e nos telhados: o cartaz da máscara passa de asa em asa, cada um vira a cabeça na sua vez e avisa o seguinte"""
    r.mexe2, G = [], []
    for i, (x, y, z, e) in enumerate(CAD): q = vazio("cd_c", (x, y, z), r); q.scale = (e,) * 3; M = corvo_faz(q, False, True); r.mexe2 += [q] + M["nos"]; G.append((q, M))
    p = vazio("cd_cart", (0, 0, 0), r); cartaz_faz(p, 2, .98); r.mexe2.append(p); r.mente = dict(G=G, p=p, sombra=[])


def anima_cadeia(o, r, X):
    tl, d = X["tl"], X["d"]; u = tl / d; r.location = ((o["x"] - 540) / 1080 * X["wq"], 0, 0); r.scale = (1, 1, 1); T = [.0, .20, .42, .64]; at = max(i for i in range(4) if u >= T[i]); k = suave((u - T[at]) / .12) if at else 1; xa, xb = CAD[max(0, at - 1)][0], CAD[at][0]; x = xa + (xb - xa) * k; p = r.mente["p"]
    p.location = (x, 2.62 - .30, 1.03 + .235 + .03 * S(math.pi * k)); p.rotation_euler = (-.05, .10 * S(math.pi * k) + .03 * S(tl * 11), 0)
    for i, (q, M) in enumerate(r.mente["G"]):
        f = i * 1.7; viu = T[i] if i < 4 else .16 + .20 * (i - 4); v = suave((u - viu) / .08); da = i < 4 and at == i + 1 and k < 1; pega_ = i == at and k < 1; tem = i == at and k >= 1; passou = i < 4 and at > i; pulo = .07 * S(math.pi * min(1, max(0, (u - viu) / .12))); fala = abs(S(tl * 15 + f)); ca = CAD_CARA[i]
        antes = -34 if i < 4 else 40 * tique(tl, f); A = {**CARA["esnobe" if i % 2 else "desconfia"], "cab": (4, 0, antes)}
        if i < 4 and v > 0:
            A = {**CARA.get(ca, CARA["bravo"]), "cab": (12, 0, 0), "estica": 1.04}
            if tem or pega_ or da: A.update(asa_e=(22, 58, 1.35, .1), asa_d=(22, 58, 1.35, .1), bico=.5 if ca == "susto" else 0)
            if pega_: A.update(asa_e=(84, 30, 1.7, .15), cab=(6, 0, -40))
            if da: A.update(asa_d=(84, 30, 1.7, .15), cab=(6, 0, 44), bico=.5 * fala)
            if passou and not da: A.update(cab=(4, 6, 44), brava=.8, pal=.15, bico=.55 * fala, asa_d=(40, 52, 1.15, .3))
            if ca == "grito" and tem: kk = grito(tl, .36); A = dict(brava=1, pal=-.1, bico=.3 + .7 * kk, inc=5, cab=(4, 0, 0), asa_e=(22, 58, 1.35, .1), asa_d=(34 + 40 * kk, 0, 1.2, .6), estica=1 + .08 * kk)
        elif v > 0: kk = grito(tl + f, .4); A = dict(brava=.95, pal=-.1, bico=.25 + .75 * kk, inc=8, cab=(14, 0, max(-40, min(40, -CAD[i][0] * 9))), asa_e=(24 + 40 * kk, 0, 1.15, .5), asa_d=(24 + 40 * kk, 0, 1.15, .5))
        corvo_poe(M, A); q.location = (CAD[i][0], CAD[i][1], CAD[i][2] + (pulo if v > 0 else 0)); q.rotation_euler = (0, 0, 0)


TR_A, TR_B = V((-.88, 1.7, .12)), V((1.12, 4.7, .12))  # as duas pontas do rancor no bairro visto do alto


def trilha(r, c):
    """linha amarela que cresce entre dois alfinetes no bairro"""
    m = mat("#ffd400", .4, emite=.75); n = 26; L_ = (TR_B - TR_A).length; r.mexe2, seg = [], []; ang = math.atan2(TR_B.y - TR_A.y, TR_B.x - TR_A.x); ya = lambda k: .55 * S(math.pi * k)
    for i in range(n): k = (i + .5) / n; p = TR_A + (TR_B - TR_A) * k; q = vazio("tr_s", (p.x - .55 * S(math.pi * k), p.y, 1.62), r); q.rotation_euler = (0, 0, ang + .16 * C_(math.pi * k)); caixa("tr_c", (L_ / n * .74, .17, .07), (0, 0, 0), m, .02, q); seg.append(q)
    pin = []
    for p in (TR_A, TR_B):
        q = vazio("tr_p", (p.x, p.y, 1.62), r)
        if p is TR_A:  # onde tudo começou: o alfinete é o rosto da máscara, virado para a câmera do alto
            cil("tr_h", .055, .50, (0, 0, .22), mat(VERMELHO, .3, emite=.25, verniz=.9), pai=q, seg=16, r2=.03); h = vazio("tr_masc", (0, 0, .62), q); h.rotation_euler = (-.62, 0, 0); h.scale = (1.45,) * 3; mascara(h); pin.append(q); continue
        cil("tr_h", .016, .74, (0, 0, .10), mat("#e8ecf4", .25, .6), pai=q, seg=14, r2=.05); cil("tr_corpo", .10, .20, (0, 0, .50), mat(VERMELHO, .3, emite=.18, verniz=1), pai=q, seg=24, r2=.07); cil("tr_topo", .17, .07, (0, 0, .63), mat(VERMELHO, .25, emite=.18, verniz=1), pai=q, seg=28); esfera("tr_cab", .15, (0, 0, .67), mat(VERMELHO, .25, emite=.18, verniz=1), pai=q, seg=28); cil("tr_gola", .17, .05, (0, 0, .39), mat("#c4203c", .3, verniz=.8), pai=q, seg=24); esfera("tr_o", .05, (-.05, -.08, .79), mat("#ffffff", .3, emite=.6), pai=q, seg=12); q.rotation_euler = (-.42, .16, 0); pin.append(q)
    r.mexe2 = seg + pin; r.mente = dict(seg=seg, pin=pin)


def anima_trilha(o, r, X):
    u = max(0, min(1, (X["tl"] / X["d"] - o.get("q", 0)) / max(.05, min(.9, o.get("ate", 1)) - o.get("q", 0)))); r.location = (0, 0, 0); r.scale = (1, 1, 1); n = len(r.mente["seg"])
    for i, q in enumerate(r.mente["seg"]): q.scale = (suave((u * 1.02 - i / n) * 14),) * 3
    a, b = r.mente["pin"]; a.scale = (1, 1, 1); k = salta(X["tl"] - min(.9, o.get("ate", 1)) * X["d"]); b.scale = (1.25 + .35 * max(0, k),) * 3


def letreiro(r, c, nome=None):
    """palavra dita em letras grossas, uma linha por palavra; salta na hora q"""
    ls = (nome or "").split(); r.mexe2 = []; r.mente = dict(l=[])
    for i, w in enumerate(ls): q = vazio("lt", (0, 0, ((len(ls) - 1) / 2 - i) * .80), r); texto("lt_a", w, .86, (0, 0, 0), mat("#ffd23f", .35, emite=.8, tex="vinil", verniz=.6), prof=.10, pai=q); texto("lt_s", w, .86, (.035, .13, -.04), mat("#1b1464", .6), prof=.12, pai=q, esp=1.12); r.mexe2.append(q); r.mente["l"].append(q)


def anima_letreiro(o, r, X):
    s = .85 * o.get("tam", 1); pr = o.get("prof") or 0; r.location = (X["chao_x"](o["x"], pr, X["wq"]), pr * 5 - .75, (1400 - o["y"]) / 1920 * X["hq"]); r.scale = (s,) * 3  # na frente de tudo
    for i, q in enumerate(r.mente["l"]): k = salta(X["tl"] - (o.get("q", 0) + .12 * i) * X["d"]); q.scale = (max(0, k),) * 3; q.rotation_euler = (0, .02 * S(X["tl"] * 3 + i), 0)


def penas(r, c):
    """penas que sobram do susto: estouram na hora q e descem balançando"""
    r.mexe2 = []
    for i in range(7): q = vazio("pn", (0, 0, 0), r); esfera("pn_a", .05, (0, 0, 0), mat(ASA if i % 2 else "#4d4284", .5, tex="vinil", verniz=.4), (.85, .22, 2.5), q, 12); tubo("pn_b", [(0, -.012, -.17), (0, -.014, .10)], .006, mat("#d8d2f0", .5), q, lados=6); r.mexe2.append(q)
    r.mente = {}


def anima_penas(o, r, X):
    pr = o.get("prof") or 0; s = o.get("tam", 1); r.location = (X["chao_x"](o["x"], pr, X["wq"]), pr * 5, (1400 - o["y"]) / 1920 * X["hq"]); r.scale = (s,) * 3; t = X["tl"] - o.get("q", 0) * X["d"]
    for i, q in enumerate(r.mexe2):
        a = i * W2 / 7 + .4; e = 1 - math.exp(-5 * max(0, t)); q.scale = (min(1, max(0, t) * 12),) * 3; q.location = (C_(a) * (.25 + .30 * (i % 3) / 2) * e + .05 * S(t * 5 + i), -.1 * S(a), S(a) * .30 * e + .12 * e - .35 * max(0, t)); q.rotation_euler = (0, a + 1.6 * S(t * 4 + i), .3)


def ano(r, c):
    """calendário único pendurado na rua: faixa YEARS e o número que vira 1, 2, 3"""
    q = vazio("an", (0, 0, 0), r); caixa("an_p", (.84, .05, .92), (0, 0, 0), mat("#fffdf4", .8, tex="papel"), .02, q); caixa("an_f", (.88, .07, .25), (0, -.01, .36), mat(VERMELHO, .5), .02, q); texto("an_t", "YEARS", .20, (0, -.055, .355), mat("#ffffff", .5), prof=.02, pai=q)
    for x in (-.26, .26): tubo("an_a", [(x, -.05, .42), (x, -.05, .54), (x, .05, .54), (x, .05, .42)], .020, mat("#d4dbe8", .2, 1), q, lados=8); cil("an_c", .010, 1.5, (x, 0, 1.24), mat("#fff3df", .7), pai=q, seg=8)
    ns = []
    for k in (1, 2, 3): g = vazio("an_n", (0, -.035, .22), q); caixa("an_fl", (.80, .012, .66), (0, 0, -.35), mat("#fffdf4", .8, tex="papel"), .008, g); texto("an_d", str(k), .62, (0, -.014, -.35), mat("#1b1464", .5), prof=.02, pai=g); ns.append(g)
    r.mexe2 = [q] + ns; r.mente = dict(q=q, ns=ns, sombra=[])


def anima_ano(o, r, X):
    pr = o.get("prof") or 0; s = o.get("tam", 1); u = X["tl"] / X["d"]; r.location = (X["chao_x"](o["x"], pr, X["wq"]), pr * 5, (1400 - o["y"]) / 1920 * X["hq"]); r.scale = (s,) * 3; r.mente["q"].rotation_euler = (0, .03 * S(X["tl"] * 3), 0)
    for k, g in enumerate(r.mente["ns"]):  # a folha da vez sobe pela argola e some; a de baixo já é o ano seguinte
        v = suave((u - (.14 + .20 * k)) / .14) if k < 2 else 0; g.location = (0, -.035 - .045 * (2 - k), .22); g.rotation_euler = (-2.6 * v, 0, 0); g.scale = (0, 0, 0) if v >= 1 else (1, 1, 1)


def bloco(r, c, nome=None):
    """bloco de brinquedo pendurado por uma corda, com um número grande na frente"""
    q = vazio("bl", (0, 0, 0), r); caixa("bl_c", (.66, .40, .66), (0, 0, -.31), mat(c or "#ffd23f", .45, tex="vinil", verniz=.7), .06, q); texto("bl_n", nome or "7", .80, (0, -.23, -.31), mat("#5a2fb0", .4, tex="vinil", verniz=.6), prof=.07, pai=q); cil("bl_f", .018, 3.0, (0, 0, 1.5), mat("#fff3df", .7), pai=q, seg=8); esfera("bl_a", .05, (0, 0, .02), mat(VERMELHO, .4), pai=q, seg=14); r.mexe2 = [q]; r.mente = dict(q=q, sombra=[])


def anima_bloco(o, r, X):
    pr = o.get("prof") or 0; s = o.get("tam", 1); dt = X["tl"] - o.get("q", 0) * X["d"]; r.location = (X["chao_x"](o["x"], pr, X["wq"]), pr * 5, (1400 - o["y"]) / 1920 * X["hq"] + 2.2 * (1 - salta(dt))); r.scale = (s,) * 3; r.mente["q"].rotation_euler = (0, .10 * S(max(0, dt) * 7) * math.exp(-1.5 * max(0, dt)) + .02 * S(X["tl"] * 3), 0)


def sombra_corvo(r, c):
    """sombras de corvo voando que varrem o chão e param em volta de quem está em cena (os donos ficam fora do quadro)"""
    M = mat("#04120a", 1, alfa=.62); lado = [(0, .34), (.07, .20), (.30, .30), (.62, .20), (.86, .02), (.66, .04), (.60, -.07), (.46, -.01), (.38, -.12), (.24, -.05), (.10, -.14), (.13, -.40), (.05, -.36), (0, -.42)]; P = lado + [(-x, y) for x, y in lado[-2:0:-1]]; r.mexe2 = []
    for i in range(4): q = vazio("sc", (0, 0, 0), r); malha("sc_m", [(0, 0, 0)] + [(x, y, 0) for x, y in P], [(0, (k + 1) % len(P) + 1, k + 1) for k in range(len(P))], [M], q); r.mexe2.append(q)
    r.mente = {}


def anima_sombra_corvo(o, r, X):
    t = X["tl"]; r.location = (0, 0, 0); r.scale = (1, 1, 1)
    for i, (q, (x, y, e, g)) in enumerate(zip(r.mexe2, ((.10, .75, 1.05, .3), (-.62, 1.35, .95, -.4), (.72, 1.60, 1.0, .6), (-.50, .10, .8, .1)))): v = 1 - suave(t / .22); q.location = (x - 1.6 * v, y - .9 * v, .034 + .003 * i); q.scale = (e * (.86 + .14 * S(t * 24 + i)), e, 1); q.rotation_euler = (0, 0, g)


ANIMA = {**{k: anima_corvo for k in CORVOS}, "bando": anima_bando, "rede": anima_rede, "gaiola": anima_gaiola, "cadeia": anima_cadeia, "trilha": anima_trilha, "letreiro": anima_letreiro, "penas": anima_penas, "sombra_corvo": anima_sombra_corvo, "ano": anima_ano, "bloco": anima_bloco}

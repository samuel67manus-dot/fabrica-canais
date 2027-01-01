"""veados.py: a floresta cortada por uma cerca que já não existe (canal mind-bugs). Um mundo só, em metros; cada plano pede uma cena pelo nome ('rotulo')."""
import math, random
import numpy as np
from kit import mat, caixa, esfera, cil, tubo, texto, vazio, torno
from dobra import juntas
import maquina_cola as MC
S, C = math.sin, math.cos
sua = lambda k: max(0, min(1, k)) ** 2 * (3 - 2 * max(0, min(1, k)))
def mola(t): return 1 - math.exp(-7 * t) * C(13 * t) if t > 0 else 0


def veado(pai, nome="veado", chifre=False, filhote=False, colar=False):
    """corça de brinquedo, 1 m de altura; olha para +x. patas[4], cabeça e rabo mexem"""
    g = vazio(nome, (0, 0, 0), pai); Pe, Cl, Ca, Br, Pr = mat("#c8743a" if not filhote else "#d98a4a", .75), mat("#ffe6c4", .8), mat("#4a2a1c", .5), mat("#ffffff", .25, verniz=1), mat("#1a1018", .2, verniz=1)
    esfera("corpo", .24, (0, 0, .74), Pe, (1.55, .78, .86), g, 36); esfera("barriga", .19, (.02, 0, .66), Cl, (1.5, .72, .75), g, 28); esfera("anca", .20, (-.24, 0, .76), Pe, (1, .85, 1), g, 28); r_ = vazio("rabo", (-.42, 0, .84), g); esfera("r", .075, (-.02, 0, .01), Cl, (.8, .7, 1.25), r_, 18)
    if filhote:
        rd = random.Random(4)
        for _ in range(16): a, x = rd.uniform(-.2, 1.0), rd.uniform(-.34, .22); esfera("pinta", .020, (x, -.17 * C(a) * (1 - .6 * abs(x)), .76 + .17 * S(a)), Cl, (1, .5, 1), g, 10)
    ps = []
    for x, y in ((.20, -.10), (.20, .10), (-.27, -.10), (-.27, .10)):
        p = vazio("pata", (x, y, .62), g); tubo("perna", [(0, 0, .05), (.01 if x > 0 else -.03, 0, -.26), (0, 0, -.55)], .042, Pe, p, lados=12); esfera("casco", .052, (.012, 0, -.585), Ca, (1.2, .95, .7), p, 16); ps.append(p)
    h = vazio("cab", (.30, 0, .88), g); tubo("pescoco", [(-.08, 0, -.10), (.02, 0, .08), (.07, 0, .26)], .095, Pe, h, lados=18); esfera("peito", .09, (.02, 0, .0), Cl, (.8, .8, 1.5), h, 20)
    c = vazio("c", (.09, 0, .34), h); esfera("cabeca", .145, (0, 0, .02), Pe, (1.05, .95, 1), c, 32); torno("foc", [(0, 0), (.060, .01), (.072, .10), (.098, .22), (.10, .26), (0, .27)], Pe, (.315, 0, -.055), (0, -1.50, 0), c, 24); esfera("queixo", .062, (.235, 0, -.085), Cl, (1.35, .9, .55), c, 20); esfera("nariz", .042, (.325, 0, -.040), Pr, (.8, 1.15, .9), c, 18); pl_ = vazio("pelo", (0, 0, 0), g); [cil("esp", .030, .16, (-.34 + k * .085, (k % 3 - 1) * .07, .98 - .012 * abs(k - 4)), Pe, (0, -.25, 0), pl_, 8, r2=.002) for k in range(9)]
    ol = []
    for s in (-1, 1):
        o = vazio("olho", (.075, s * .098, .062), c); ol.append(o); esfera("b", .050, (0, 0, 0), Br, (.9, .8, 1.15), o, 24); esfera("p", .034, (.018, s * .020, 0), Pr, (.8, .8, 1.1), o, 20); esfera("g", .010, (.040, s * .034, .016), Br, pai=o, seg=10)
        q = vazio("orelha", (-.05, s * .09, .12), c); w_ = vazio("w", (-.02, s * .02, .01), q); w_.rotation_euler = (s * -.95, 0, 0); esfera("o", .085, (0, 0, .13), Pe, (.38, .68, 1.75), w_, 24); esfera("i", .060, (.022, 0, .13), mat("#ffc9b8", .8), (.28, .62, 1.75), w_, 20); ol.append(q)
        if chifre:
            H_ = mat("#9a6a40", .6); tubo("ch", [(-.02, s * .05, .12), (-.10, s * .15, .26), (-.08, s * .25, .42), (.02, s * .26, .60)], .026, H_, c, lados=10, fim=.45)
            for p0, p1, p2 in (((-.07, s * .11, .20), (.05, s * .13, .25), (.10, s * .14, .36)), ((-.10, s * .19, .33), (.03, s * .24, .36), (.10, s * .27, .46)), ((-.08, s * .25, .42), (-.14, s * .32, .50), (-.13, s * .33, .60))): tubo("ch2", [p0, p1, p2], .018, H_, c, lados=8, fim=.4)
    if colar: tubo("colar", [(.02 + .11 * C(a), .11 * S(a), .10 + .05 * C(a)) for a in np.linspace(0, 6.283, 20)], .022, mat("#1f6fe0", .4), h, True, lados=10); luz = vazio("luz", (.13, 0, .10), h); caixa("gps", (.07, .09, .08), (-.01, 0, .0), mat("#1a2a50", .4), .02, h); luz.location = (.15, 0, .13); esfera("l", .032, (0, 0, 0), mat("#ff3a3a", .3, emite=2.5), pai=luz, seg=14)
    else: luz = None
    if filhote: g.scale = (.62,) * 3
    return dict(pelo=pl_, g=g, patas=ps, cab=h, c=c, rabo=r_, olhos=ol, luz=luz, esc=.62 if filhote else 1, mexe=[g, pl_, *ps, h, c, r_, *ol, *([luz] if luz else [])])


def poe(v, x, y, rumo=0, anda=0, cab=0, vira=0, t=0, pula=0, treme=0, grande=1, sobe_pata=0, dz=0, pelo=0):
    """anda = passos por segundo x t (fase); cab = cabeça para baixo (+) ou para cima (-); vira = olha para a câmera (1)"""
    e = v["esc"] * grande * .80; g = v["g"]; rumo = -24 if rumo == 0 else rumo; g.scale = (e,) * 3; g.location = (x + .012 * treme * S(t * 61), y, dz + pula + .03 * e * abs(S(anda * math.pi)) * (1 if anda else 0)); g.rotation_euler = (0, 0, math.radians(rumo))
    for k, p in enumerate(v["patas"]): p.rotation_euler = (0, (.48 * S(anda * math.pi + (0, math.pi, math.pi, 0)[k])) if anda else 0, 0)
    v["pelo"].scale = (1, 1, 1) if pelo else (0, 0, 0)
    if sobe_pata: v["patas"][0].rotation_euler = (0, -.9 * sobe_pata, 0)
    v["cab"].rotation_euler = (0, cab + .04 * S(t * 3.1), -vira * .55); v["c"].rotation_euler = (0, -cab * .5 + .05 * S(t * 2.3), -vira * .75); v["rabo"].rotation_euler = (0, .3 * S(t * 9) if not treme else -1.3, 0)
    for k, o in enumerate(v["olhos"]):
        if k % 2 == 0: o.scale = (1, 1, .08) if (t * .43 + .1) % 1 < .045 else (1, 1, 1 + .25 * (treme > 0))
        else: o.rotation_euler = (.25 * S(t * 5 + k) * ((t * .7) % 1 < .2), 0, 0)
    if v["luz"]: v["luz"].scale = (1, 1, 1) if t % .5 < .28 else (.15,) * 3


def _cerca(pai, x, cor="#aab4c8", fantasma=False):
    """20 m de cerca elétrica ao longo de y, 1,9 m de altura"""
    g = vazio("cerca", (x, 0, 0), pai); P = mat("#8fe6ff", .4, emite=1.0, alfa=.38) if fantasma else mat("#e9eef8", .7); W_ = mat("#c8f4ff", .3, emite=1.5, alfa=.50) if fantasma else mat(cor, .3, .7); I = mat("#8a5a2c", .4)
    juntas("poste", [(0, y, 0, .11, .11, 1.95) for y in np.arange(-3.4, 13, 1.7)], P, g); juntas("fio", [(-.07, 4.6, z, .020, 16.6, .020) for z in (.35, .65, .95, 1.25, 1.55, 1.85)], W_, g)
    if not fantasma: juntas("isol", [(-.06, y, z - .03, .07, .09, .08) for y in np.arange(-3.4, 13, 1.7) for z in (.35, .65, .95, 1.25, 1.55, 1.85)], I, g); juntas("farpa", [(-.07, y, z - .025, .07, .012, .07) for y in np.arange(-3.3, 12, .55) for z in (.65, 1.25, 1.85)], W_, g)
    return g


def _raio(pai):
    g = vazio("raio", (0, 0, 0), pai); A = mat("#fff27a", .3, emite=3); rd = random.Random(1)
    for k in range(7): a = k * .9; pts = [(0, 0, 0)]; [pts.append((pts[-1][0] + .13 * C(a) + rd.uniform(-.06, .06), pts[-1][1] - .03, pts[-1][2] + .13 * S(a) + rd.uniform(-.06, .06))) for _ in range(4)]; tubo("z", pts, .016, A, g, lados=6, passos=1)
    esfera("n", .08, (0, 0, 0), mat("#ffffff", .3, emite=3), pai=g, seg=14); return g


def _placa(pai, s, sub, pos, cor="#1f3f8f", larg=1.5):
    g = vazio("placa", pos, pai); caixa("poste", (.09, .07, 1.2), (0, .06, -.75), mat("#8a5a34", .8, tex="madeira"), .01, g); caixa("m", (larg + .1, .08, .78), (0, .02, 0), mat("#ffffff", .5), .05, g); caixa("f", (larg, .1, .68), (0, 0, 0), mat(cor, .6), .04, g)
    texto("s", sub, .20 if len(sub) < 11 else .17, (0, -.06, .20), mat("#ffe08a", .5, emite=.2), prof=.02, pai=g, casa=True); texto("n", s, .40 if len(s) < 6 else .32, (0, -.06, -.09), mat("#ffffff", .5, emite=.25), prof=.025, pai=g, casa=True); return g


ANO = {"gps": ("#d9b45a", "#e6c46a", "#e0762a", "#c8502a"), "idade": ("#d9b45a", "#e6c46a", "#e0762a", "#e8a02e"), "filha": ("#eef4ff", "#e2ecfc", "#2f7a6a", "#3a8a78"), "final": ("#eef4ff", "#e2ecfc", "#2f7a6a", "#3a8a78")}  # outono e inverno: os anos passam e a linha fica
CENAS = ("voce", "para", "pata", "tres", "choque", "cai", "gps", "idade", "mae", "filha", "final")


def mundo(r, c, nome=None, estrago=0):
    nome = nome if nome in CENAS else "para"; rd = random.Random(9); mexe, D = [], {}; antigo = nome in ("tres", "choque")
    juntas("chao", [(-60, 40, -.05, 120, 120, .056)], mat("#9fb0a8" if antigo else ANO[nome][0] if nome in ANO else "#9be36a", .95, tex="neve"), r); juntas("chao2", [(60, 40, -.05, 120, 120, .056)], mat("#aab8b0" if antigo else ANO[nome][1] if nome in ANO else "#b6f07a", .95, tex="neve"), r)
    V1, V2 = ("#2f9a5a", "#3fb56a") if not antigo else ("#3f6a62", "#4a7a70")
    if nome in ANO: V1, V2 = ANO[nome][2:]
    frio = nome in ("filha", "final")
    for k in range(46):  # pinheiros dos dois lados e no fundo, com o corredor da cerca limpo
        s = -1 if k % 2 else 1; x, y = s * rd.uniform(1.5, 9), rd.uniform(3.6, 17); e = rd.uniform(1.5, 2.7)
        cil("tr", .10 * e, .6 * e, (x, y, .3 * e), mat("#7a4a2a", .85), pai=r, seg=10)
        for j in range(3):
            cil("pi", (.62 - j * .15) * e, .78 * e, (x, y, (.78 + j * .46) * e), mat(V1 if k % 3 else V2, .9), pai=r, seg=18, r2=0)
            if frio: cil("ne", (.62 - j * .15) * e * .66, .52 * e, (x, y, (.93 + j * .46) * e), mat("#ffffff", .8), pai=r, seg=18, r2=0)
    for _ in range(60):
        x, y = rd.uniform(-3.4, 3.4), rd.uniform(-1.6, 3.4)
        if abs(x) < .25: continue
        if antigo or frio: esfera("pedra", rd.uniform(.03, .07), (x, y, .01), mat("#b8c2c8", .9), (1.2, 1, .6), r, 10)
        else: cil("h", .010, .14, (x, y, .07), mat("#4fae4a", .8), pai=r, seg=6); esfera("fl", .045, (x, y, .15), mat(rd.choice(("#ffffff", "#ffd84a", "#ff8fb0", "#b79bff")), .7), (1, 1, .6), r, 12)
    if not antigo and nome != "cai" and not frio:  # do outro lado, morangos enormes: o que ela quer
        for x, y, e in ((.52, .30, 1), (.72, -.28, 1.1), (1.0, .45, .95)):
            m = vazio("mor", (x, y, 0), r); m.scale = (e,) * 3; torno("m", [(0, .02), (.08, .06), (.15, .18), (.14, .27), (.06, .31), (0, .31)], mat("#ff2f45", .35, verniz=.8), pai=m, seg=26)
            for k in range(5): esfera("f", .07, (.07 * C(k * 1.257), .07 * S(k * 1.257), .315), mat("#3aa84a", .7), (1.1, .6, .25), m, 12)
            for k in range(18): a, z = k * 2.4, .08 + (k % 6) * .035; q = .10 + .05 * S((z - .05) * 9); esfera("s", .008, (q * C(a), q * S(a), z), mat("#ffe08a", .5), pai=m, seg=6)
    if nome in ("tres", "choque"): D["cercas"] = [_cerca(r, x) for x in ((0, .9, 1.8) if nome == "tres" else (0, .9, 1.8))]; mexe += D["cercas"]
    if nome == "cai": D["cercas"] = [_cerca(r, x) for x in (0, .9, 1.8)]; mexe += D["cercas"]
    if nome in ("voce", "para", "pata", "gps", "mae", "filha", "final"): D["fant"] = _cerca(r, 0, fantasma=True); mexe.append(D["fant"])
    if nome == "choque": D["raio"] = _raio(r); mexe.append(D["raio"])
    if nome == "tres":
        t_ = vazio("torre", (4.2, 8.5, 0), r)
        for sx in (-.6, .6):
            for sy in (-.6, .6): cil("p", .07, 3.6, (sx, sy, 1.8), mat("#4a4038", .8), pai=t_, seg=8)
        caixa("cab", (1.7, 1.7, 1.1), (0, 0, 4.1), mat("#6a5a4a", .8), .03, t_); caixa("jan", (1.3, .06, .5), (0, -.86, 4.2), mat("#ffe08a", .3, emite=1.6), .01, t_); cil("tel", 1.45, .7, (0, 0, 5.0), mat("#3a3038", .8), (0, 0, .785), t_, 4, r2=0)
        D["sinal"] = _placa(r, "3 FENCES", "COLD WAR", (-.50, 2.4, 1.75), "#7a1f2c", 1.75)
    vs = []
    if nome in ("para", "pata", "choque", "cai"): vs = [veado(r, chifre=True)]
    if nome == "voce": vs = [veado(r, filhote=True)]; D["pai"] = MC.gente(r, "#2f7fe0", None, "#c98a5c"); D["fi"] = MC.gente(r, "#ffb52e", None, "#c98a5c"); mexe += D["pai"]["mexe"] + D["fi"]["mexe"]
    if nome == "gps": vs = [veado(r, colar=True), veado(r, colar=True, chifre=True), veado(r, colar=True)]; D["sinal"] = _placa(r, "300", "GPS COLLARS", (-.75, 2.9, 2.25), "#1f3f8f", 1.5); D["sinal"].scale = (1.45,) * 3
    if nome == "idade": vs = [veado(r, colar=True)]; D["sinal"] = _placa(r, "1989", "FENCE GONE", (-.62, 1.1, 2.18), "#7a1f2c", 1.5); D["s2"] = _placa(r, "LATER", "THE DEER BORN", (-.62, .95, 1.36), "#1f6f4f", 1.5); mexe += [D["sinal"], D["s2"]]
    if nome == "mae": vs = [veado(r), veado(r, filhote=True)]
    if nome == "filha": vs = [veado(r), veado(r), veado(r, filhote=True)]
    if nome == "final": vs = [veado(r, filhote=True)]
    D["e"] = estrago; D["vs"] = vs; mexe += [m for v in vs for m in v["mexe"]]; r.dobra = [nome, D]; r.mexe2 = mexe


def anima(r, tl, d, q=0, ate=1):
    nome, D = r.dobra; u = tl / d; vs = D["vs"]; f = D.get("fant")
    def pisca(forte): k = .55 + .45 * S(tl * 5); f.scale = (1, 1, 1) if forte and (tl * 11) % 1 < .5 + .5 * k else (0, 0, 0)
    if nome == "para":  # dois passos felizes e freia de repente, sem nada na frente; a cerca lembrada acende por um instante
        k = sua(u / .36); x = -.92 + .30 * k; fr = max(0, tl - .36 * d); on = 0 < fr < .55; poe(vs[0], x - .12 * (1 - mola(fr)) * (fr > 0), 0, 0, (x + 2.3) * 5 if k < 1 else 0, -.08 if k < 1 else -.20, 0 if fr < .6 else .8 * sua((fr - .6) / .25), tl, treme=1 if 0 < fr < .45 else 0); f.scale = (1, 1, 1) if on else (0, 0, 0)
    if nome == "pata":  # estica o focinho, não há nada, e mesmo assim recua
        k = sua((u - .10) / .22) - sua((u - .58) / .10); poe(vs[0], -.66 + .05 * k - .16 * sua((u - .58) / .12), 0, 0, 0, .40 * k, .9 * (u > .74), tl, treme=1 if .58 < u < .76 else 0); f.scale = (1, 1, 1) if .56 < u < .78 else (0, 0, 0)
    if nome == "voce":  # a pessoa para na mesma linha; quem vem atrás, menor, copia sem saber por quê
        k = sua(u / .40); b = sua((u - .30) / .34); so = D["e"] & 1; A = MC.atua; ps_ = lambda a: .05 * abs(S(a * 11)); A(D["pai"], -.98 + .46 * k if so else -.50, .30, 62 - 30 * sua((u - .6) / .2) * so, tl, (.5 * S(tl * 9) * (k < 1), -.5 * S(tl * 9) * (k < 1)) if so else (1.2, .2), cab=(0, 0, -.3 * (u > .6)), susto=.7 * (u > .4) if so else .2, z=ps_(tl) * (k < 1) * so)
        D["pai"]["g"].scale = (1.0,) * 3; A(D["fi"], -2.2 if so else -1.55 + .68 * b, -.35, 62 - 40 * sua((u - .72) / .15), tl, (.5 * S(tl * 10), -.5 * S(tl * 10)) if b < 1 else (1.2, .2), cab=(0, 0, 0), susto=.5 * (b >= 1), z=ps_(tl) * (0 < b < 1)); D["fi"]["g"].scale = (.64,) * 3
        poe(vs[0], -.50, 1.35 if not so else -.55, 0, 0, .1, .6 * (u > .55), tl); f.scale = (1, 1, 1) if (.38 if so else .05) < u < (.75 if so else .9) else (0, 0, 0)
    if nome == "tres":
        for i, c_ in enumerate(D["cercas"]): k = mola(max(0, tl + .30 - i * .30)); c_.scale = (1, 1, max(.001, k))
    if nome == "choque":  # encosta o nariz no fio: choque na palavra 'shock', pelo em pé, pulo para trás
        so = D["e"] & 1; t0 = 9e9 if so else .70 * d; c_ = tl - t0; x = -1.25 + .50 * sua(u / .75) if so else -.75 + .13 * sua((u - .30) / .38) - (.34 * sua(c_ / .25) if c_ > .16 else 0); z = .85 + .3 * S(tl * 50)
        poe(vs[0], x, 0, 0, (x + 1.5) * 3.4 if so and u < .74 else 0, (.1 if so else .25 * sua((u - .30) / .38)) if c_ < 0 else -.35, 0, tl, pula=.30 * max(0, S(min(1, max(0, c_ - .10) / .40) * math.pi)) if c_ > .1 else 0, treme=1 if c_ > 0 or so and u > .76 else 0, pelo=c_ > 0); D["raio"].location = (-.10, -.30, .92); D["raio"].scale = (z,) * 3 if 0 < c_ < .50 else (0, 0, 0); D["raio"].rotation_euler = (0, int(tl * 24) * 1.1, 0)
    if nome == "cai":  # no 1º plano elas tombam; no 2º já sumiram no gramado e ele estica o pescoço, esperançoso
        so = D["e"] & 1
        for i, c_ in enumerate(D["cercas"]): k = min(1, max(0, (tl - .12 - .32 * i) / .5)) ** 2 if so else 1; c_.rotation_euler = (0, 1.53 * k, 0); c_.location = ((0, .9, 1.8)[i], 0, -.34 * (0 if so else sua((u + .05) / .35)))
        k = 0 if so else sua((u - .30) / .40); poe(vs[0], -.95 + .30 * k, -.1, 0, k * 3 if 0 < k < 1 else 0, -.10 if so else -.25, .7 * (not so and u > .78), tl, treme=1 if so and u < .5 else 0)
    if nome == "gps":  # três chegam juntos; no plano seguinte a cerca lembrada acende e os três dão meia-volta
        so = D["e"] & 1
        for i, v in enumerate(vs):
            y = (-.55, .45, 1.45)[i]
            if so: k = sua((u - .05 * i) / .8); x = -1.55 + .80 * k; poe(v, x, y, -24, (x + 9) * 3 if 0 < k < 1 else 0, .05, 0, tl + i)
            else: a = .30 + .09 * i; volta = sua((u - a) / .14); sai = max(0, u - a - .15); x = -.78 + .10 * sua(u / .22) - .55 * sai; poe(v, x, y, -24 - 125 * volta, (x + 9) * 3.4 if u < .22 or sai > 0 else 0, .05 - .3 * (.20 < u < a), .5 * (sai > .1), tl + i, treme=1 if .20 < u < a else 0)
        f.scale = (1, 1, 1) if not so and .18 < u < .62 else (0, 0, 0)
    if nome == "idade":
        poe(vs[0], -.66, -.45, -52, 0, 0, .2, tl, grande=.95); a, b = mola(max(0, tl + .1)), mola(max(0, tl - .40 * d)); D["sinal"].scale = (max(.001, a),) * 3; D["s2"].scale = (max(.001, b),) * 3
    if nome == "mae":  # a mãe para na linha; o filhote passa por ela e ela barra com o focinho
        poe(vs[0], -.56, .42, 0, 0, .55 * sua((u - .45) / .12), .0, tl); k = sua(u / .45); b = sua((u - .50) / .10); x = -1.0 + .72 * k - .34 * b; poe(vs[1], x, -.25, 0, (x + 3) * 5 if k < 1 else 0, -.15, .8 * (u > .68), tl + .3, treme=1 if .48 < u < .60 else 0); f.scale = (1, 1, 1) if .44 < u < .64 else (0, 0, 0)
    if nome == "filha":  # três gerações paradas na mesma linha
        for i, (v, x, y) in enumerate(zip(vs, (-.56, -.56, -.40), (1.75, .65, -.40))): k = sua((u + .12 - .16 * i) / .28); xx = x - .8 * (1 - k); poe(v, xx, y, 0, (xx + 4) * (3 if i < 2 else 5) if 0 < k < 1 else 0, .05, .7 * (u > .8), tl + i * .7)
        f.scale = (1, 1, 1) if u > .66 else (0, 0, 0)
    if nome == "final":  # o filhote encosta o focinho no nada, a cerca lembrada acende, e ele encara quem assiste
        so = D["e"] & 1; k = sua((u - .10) / .25); poe(vs[0], -.52 + .10 * k - .08 * sua((u - .5) / .12) if so else -.50, -.35, 0, (u * 9) if so and .10 < u < .35 else 0, .15 * k * (1 - sua((u - .5) / .1)) if so else 0, 0 if so else .9 * sua((u - .20) / .25), tl, treme=1 if so and .50 < u < .66 else 0); f.scale = (1, 1, 1) if u > (.42 if so else -1) else (0, 0, 0)

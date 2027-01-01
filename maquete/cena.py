"""Motor maquete: lê os props do motor 2.5D (a mesma prancheta) e escreve cena.glb + quadros.json para o ffmaquete.
uso: python maquete/cena.py <props.json> <pasta de saída> [largura altura]
A geometria é exportada uma vez; por quadro vai só a pose dos nós que saíram do repouso, a câmera e as luzes."""
import sys, os, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from kit import *
import kit as KIT
import boneco as B, cenarios as C, objetos as O
import cenarios_lendas as CL
import mentes as MT
import palcos as PC
import forno as FN
import corvos as CV
import cara as CR

ARG = sys.argv[1:]
P = json.loads(pathlib.Path(ARG[0]).read_text(encoding="utf-8")); SAIDA = pathlib.Path(ARG[1]); SAIDA.mkdir(parents=True, exist_ok=True)
LARG, ALT = (int(ARG[2]), int(ARG[3])) if len(ARG) > 3 else (720, 1280)
FPS, K, S = int(os.environ.get("FABRICA_MAQUETE_FPS", 30)), B.K, math.sin
EN = None
if P.get("encomendas"):  # peças que a IA fez (só passos conferidos, nunca código): entram no catálogo deste vídeo; nome da casa não é trocado
    import encomenda as EN
    for n_, e_ in P["encomendas"].items():
        if O.tem(n_): continue
        O.FEITOS[n_] = EN.montador(e_["peca"]); (e1, e2, d1, d2) = e_["mao"]; m_ = lambda e, d: (-(abs(e[0]) + abs(d[0])) / 2 - .01, e[1], e[2])
        O.PEGAS[(n_, "lado")] = (m_(e1, d1), m_(e2, d2)); O.PEGAS[(n_, "segura")] = O.PEGAS[(n_, "abraca")] = ((e1[0] - .01, *e1[1:]), (d1[0] + .01, *d1[1:]))
CR.usa(P.get("cara"))  # identidade do canal; sem ela, o visual de sempre
PLANOS = P["planos"]
for p in PLANOS:  # dois jeitos de contar a mesma ideia do Map Twist: o próprio plano diz qual; aqui ele vira número interno (o "estrago" do pedido + 10)
    cs_ = p.get("coisas") or []; tem_ = lambda n_, e_=None, m_=None: next((c_ for c_ in cs_ if c_["obj"] == n_ and (e_ is None or c_.get("estrago") == e_) and (m_ is None or c_.get("mov") == m_)), None)
    if tem_("belgica", 5, "treme") and tem_("alasca_chao"):  # já de pé na neve, tremendo, soltando vapor ('treme'); com 'encaixa' ela ainda cai do céu
        for c_ in cs_:
            if c_["obj"] in ("belgica", "alasca_chao", "floco"): c_["estrago"] = 15
    if tem_("belgica", 4, "encaixa") and tem_("vao_maior") and p["d"] >= 1.5:  # com tempo, o vão fica vazio meio segundo e ela desce em cima dele
        tem_("belgica", 4)["estrago"] = tem_("vao_maior")["estrago"] = 14
    if tem_("porta", 9, "arromba") and not tem_("prateleira") and not tem_("sombra_alasca"):  # sem prateleira nem sombra, quem conta as pancadas é a porta: estufa, solta poeira e joga a pessoa para trás
        tem_("porta", 9, "arromba")["estrago"] = 19
O.mapas.FIXAS.update({n_["n"]: c_["cor"] for p in PLANOS for c_ in p.get("coisas") or [] if c_["obj"] == "pais" and c_.get("cor") for n_ in O.mapas.M["pecas"] if n_["n"].lower() == (c_.get("rotulo") or "").rstrip(".").lower()})  # o país que aparece sozinho tem a mesma cor dentro da mala
N = max(1, int(round(P["duracao"] * FPS)))
# enquadramento: altura do quadro no plano dos atores e altura do centro, em metros
HQ = {"geral": 4.4, "corpo": 2.7, "medio": 1.55, "close": 1.05}; ZC = {"geral": 1.65, "corpo": 1.0, "medio": 1.06, "close": 1.13}
FOV = 38.0; TAN = math.tan(math.radians(FOV / 2)); FUNDO_Y = 5.0
PALETA = {"price": ("#f2c14e", "#1f5135"), "scale": ("#ffb400", "#0a1f44"), "map": ("#ff6b35", "#0f5c57"), "mind": ("#ff4f8b", "#3a1e5e"), "corte": ("#ff8c42", "#0b3d2e")}.get((P.get("direcao") or {}).get("paleta"), ("#ffd84a", "#1d1512"))
LUZ = {  # céu, horizonte, chão, ambiente, cor do sol, força, de onde vem
    "dia": ("#bcd9f2", "#e8f1f8", "#8a8f94", .85, "#fff2dc", 3.0, (-.45, -.6, 1.0)),
    "por_do_sol": ("#f2a86a", "#ffd0a0", "#6a4a3a", .6, "#ffb070", 3.0, (-.9, -.35, .45)),
    "lampiao": ("#3a2a1c", "#5a3f26", "#2a1c12", .42, "#ffc890", 2.0, (-.5, -.7, .9)),
    "noite": ("#0b1430", "#1a2a55", "#070a18", .36, "#9fb8ff", 1.7, (.55, -.5, .9)),
    "agua": ("#1a6a8a", "#4ab0c8", "#0c3a4a", .6, "#bff4ff", 1.9, (-.3, -.5, 1.0)),
}
suaviza = lambda u: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, u)))
mola = lambda t: 0 if t <= 0 else 1 - math.exp(-13 * t) * (math.cos(20 * t) + .65 * S(20 * t))
back = lambda t: 0 if t < 0 else mola(t + .02)
tremor = lambda t, a, dur=.35: 0 if t < 0 or t > dur else (S(t * 46) * .7 + S(t * 71 + 1) * .3) * a * (1 - t / dur) ** 2
# luz de três pontos dos cenários novos: chave (cor, força, de onde), contraluz (cor, força, de onde), rosto (cor), ambiente (céu, horizonte, chão, força), céu pintado
TRIO = {
    "dia": dict(chave=("#fff0da", 2.75, (-.8, -.6, .8)), contra=("#ffffff", 2.2, (.75, .75, .42)), rosto="#fff4e6", amb=("#7ab4ff", "#bcdcff", "#a08c78", .40), ceu=dict(cores=("#e8f6ff", "#a8dcfb", "#4aa8f0", "#1f78dc"), nuvem=.9, semente=4), nevoa="#cfeaff"),
    "por_do_sol": dict(chave=("#ffe8d0", 2.4, (-.6, -.85, .8)), contra=("#ff9440", 4.2, (-.5, .8, .30)), rosto="#fff8ee", amb=("#8a6ae0", "#ff9a6a", "#a0586a", .55), ceu=dict(cores=("#ffd07a", "#ff9a52", "#ff5f6a", "#b0439a", "#4a2f9e", "#241a6a"), nuvem=.75, semente=7, cor_nuvem="#ffd9a8"), nevoa="#ff9a6a"),
    "lampiao": dict(chave=("#ffd6a0", 2.4, (-.6, -.8, .85)), contra=("#8a7cff", 3.2, (.75, .7, .38)), rosto="#ffeed8", amb=("#5a4fd0", "#c06aa8", "#6a3f6a", .5), ceu=dict(cores=("#ff8a5a", "#d0508a", "#6a35a8", "#2a2080", "#120f4a"), nuvem=.45, estrelas=90, semente=12, cor_nuvem="#ff9aa8"), nevoa="#c0508a"),
    "noite": dict(chave=("#e4e9ff", 2.3, (.55, -.8, .95)), contra=("#4f9cff", 3.6, (-.75, .7, .40)), rosto="#fff0e0", amb=("#2f46c0", "#4a6af0", "#28306a", .5), ceu=dict(cores=("#3f6af0", "#2a3fb8", "#1a2480", "#0c1048"), nuvem=.35, estrelas=260, semente=21, cor_nuvem="#6a8cff"), nevoa="#2f4fc8"),
    "agua": dict(chave=("#d8fbff", 2.2, (-.4, -.7, 1.0)), contra=("#38e0ff", 3.0, (.7, .7, .45)), rosto="#f0fbff", amb=("#1fa8d0", "#5fe0f0", "#0f5a78", .6), ceu=dict(cores=("#7ff0f0", "#2fb8d8", "#1478b0", "#0a3f78"), nuvem=.3, semente=30), nevoa="#3fc0d8"),
}
PRONTOS = {"mt_sala_mapas", "mt_fronteira", "mt_montanha", "mt_estreito", "ptm_cofre", "ptm_mercado", "ptm_biblioteca", "ptm_rua73", "mb_auditorio", "mb_porta", "mb_corredor", "mb_cerebro", "cdc_cozinha", "cdc_oficina", "cdc_microondas", "cdc_lasanha", "tbf_bairro", "tbf_quintal", "tbf_rua", "tbf_campus", "tbf_ninho"}
NOVO = lambda nome: nome.startswith(("ss_", "palco_")) or nome in PRONTOS  # cenários já refeitos com textura; os outros seguem com a luz antiga até a vez deles

# ------------------------------------------------------------ montagem
bonecos = {f["id"]: B.Boneco(f) for f in P["elenco"]}
sets, luz_set = {}, {}
for nome in dict.fromkeys(p["fundo"] for p in PLANOS):
    r = vazio("set_" + nome); f = C.CENARIOS.get(nome) or PC.palco(nome) or CL.cenario(nome)
    luz_set[nome] = f(r); sets[nome] = r
if any(o["obj"] == "lua_mapa" for p in PLANOS for o in p.get("coisas", [])):  # com a Lua em cena, o disco do sol lê como segunda lua
    for o in KIT._objetos:
        if o.name.split(".")[0] == "sol" and o.parent in sets.values(): o.scale = (0, 0, 0)
ceus = {}
for p in PLANOS:  # um céu pintado por luz, só para cenário aberto
    ls = luz_set[p["fundo"]]; k = "espaco" if ls.get("espaco") else p["luz"]
    if NOVO(p["fundo"]) and ls.get("fora") and k not in ceus:
        c = dict(cores=("#3a1f7a", "#1a1458", "#0a0a30", "#05051a"), estrelas=420, nuvem=.55, semente=33, cor_nuvem="#a04ad0") if k == "espaco" else TRIO[k]["ceu"]
        r = vazio("ceu_" + k); plano("ceu", 120, 74, (0, 62, 31), mat("#ffffff", 1, emite=1.0, ceu=c), r, (math.pi / 2, 0, 0)); ceus[k] = r
tanque, usados = {}, {}


def pega(chave, faz):
    """objeto do tanque: o mesmo modelo serve a todos os planos (um por vez em cena)"""
    k = usados.get(chave, 0); usados[chave] = k + 1; l = tanque.setdefault(chave, [])
    if k >= len(l): l.append(faz())
    return l[k]


xis = []  # riscos do palpite errado


def numero3d(n):
    """número dito, em bloco 3D com sombra e rótulo; devolve a raiz e a largura medida (tamanho 1)"""
    if NOVO(PLANOS[0]["fundo"]) and (feita := CR.placa(n)):
        if n.get("nega"):
            for sx in (-1, 1): b = caixa("x", (.17, .05, 1.35), (0, .02, .02), mat("#ff1f33", .4, emite=.15, verniz=.6), .03, feita[0], (0, sx * .85, 0)); xis.append(b)
        return feita
    r = vazio("numero"); cor, borda = PALETA
    t = texto("num", n["texto"], 1, (0, 0, 0), mat(cor, .35, emite=.32, tex="vinil", verniz=.6), prof=.09, pai=r)  # sem emissão: o brilho borrava o número
    texto("num_s", n["texto"], 1, (.035, .1, -.035), mat("#33130a" if NOVO(PLANOS[0]["fundo"]) else borda, .6), prof=.1, pai=r)
    ln = t.dimensions.x; C2 = mat(borda, .75 if NOVO(PLANOS[0]["fundo"]) else .5, verniz=0 if NOVO(PLANOS[0]["fundo"]) else .4); C1 = mat(cor, .4, verniz=.6)
    if NOVO(PLANOS[0]["fundo"]):  # número e unidade numa placa só
        so = not n["rotulo"].strip(); lg = ln if so else max(ln, texto("rot", n["rotulo"].upper(), .3, (0, -.02, -.56), mat("#ffffff", .5, emite=.25), prof=.02, pai=r).dimensions.x)  # sem rótulo a placa é só o número, mais baixa
        caixa("num_m", (lg + .5, .1, .92 if so else 1.3), (0, .24, 0 if so else -.21), C1, .06, r); caixa("num_f", (lg + .38, .1, .80 if so else 1.18), (0, .2, 0 if so else -.21), C2, .05, r)
        for x in (-1, 1):
            for z in (-.3 if so else -.72, .3): esfera("parafuso", .028, (x * (lg / 2 + .13), .15, z), mat("#e8ecf4", .2, 1), pai=r, seg=12)
        for x in (-1, 1):
            for k in range(11): e = esfera("elo", .05, (x * lg * .36, .2, .52 + k * .13), mat("#c8d0dc", .25, 1), (.62, .3, 1.35) if k % 2 else (.3, .62, 1.35), r, 12)  # corrente: a placa pende do teto
        if n.get("nega"):
            for sx in (-1, 1): b = caixa("x", (.17, .05, 1.35), (0, .02, .02), mat("#ff1f33", .4, emite=.15, verniz=.6), .03, r, (0, sx * .85, 0)); xis.append(b)
        return r, lg + .5
    rot = texto("rot", n["rotulo"].upper(), .27, (0, -.03, -.66), mat("#ffffff", .5), prof=.02, pai=r); lr = rot.dimensions.x
    # placa de letreiro: moldura da cor do canal, miolo escuro, parafusos; o número lê em qualquer cenário
    caixa("num_m", (ln + .62, .1, .86), (0, .24, 0), C1, .05, r); caixa("num_f", (ln + .5, .1, .74), (0, .2, 0), C2, .05, r)
    for x in (-1, 1):
        for z in (-1, 1): esfera("parafuso", .028, (x * (ln / 2 + .19), .15, z * .31), mat("#e8ecf4", .2, 1), pai=r, seg=12)
    caixa("rot_m", (lr + .36, .06, .42), (0, .07, -.66), C1, .05, r); caixa("rot_f", (lr + .28, .06, .34), (0, .04, -.66), C2, .05, r)
    return r, max(ln + .62, lr + .36)


def mancha_curva(n=10):
    """sombra de contato que acompanha a curva de uma bola: disco abaulado de lado 1 (z = -r²/2); a escala z = largura² / raio cola nela"""
    g = [i / n - .5 for i in range(n + 1)]; vs = [(x, y, -(x * x + y * y) / 2) for y in g for x in g]; fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    uv = np.array([[(vs[k][0] + .5, .5 - vs[k][1]) for k in f] for f in fs]); o = vazio("mancha_c"); KIT.Obj("mancha_cp", [KIT._faces(vs, fs, True, 0, uv)], [mat("#000000", 1, alfa=1, tex="sombra")], o); o.rotation_mode = "QUATERNION"; return o


cena = []  # por plano: o que ele usa
for p in PLANOS:
    usados.clear(); c = dict(coisas=[], maos=[], fx=[], num=None)
    for o in p.get("coisas", []):
        n = (9 if o["obj"] == "floco" and any(c_["obj"] == "alasca_chao" and c_.get("estrago") != 15 for c_ in p["coisas"]) else 26 if o["obj"] == "floco" else 6) if o.get("mov") == "chove" else 1
        c["coisas"].append([pega((o["obj"], o.get("cor"), None if o["obj"] in MT.VIVOS and o["obj"] != "bando" else o.get("rotulo"), o.get("estrago"), None if o["obj"] in ("texas", "alasca", "lua_mapa") or o["obj"] in MT.VIVOS else f"volta{o.get('andou') or ''}" if o.get("mov") == "volta" else o.get("andou") or None), lambda o=o: O.faz(o["obj"], o.get("cor"), None, o.get("rotulo"), o.get("estrago") or 0, f"volta{o.get('andou') or ''}" if o.get("mov") == "volta" else o.get("andou"))) for _ in range(n)])
    for a in p.get("atores", []):
        c["maos"].append([pega((a[m], None), lambda a=a, m=m: O.faz(a[m], None, None)) if a.get(m) else None for m in ("mao_esq", "mao_dir")])
    for e in p.get("efeitos", []):
        if e["tipo"] in ("exclama", "interroga"):
            s = "!" if e["tipo"] == "exclama" else "?"
            c["fx"].append(pega(("fx", s), lambda s=s: (lambda r: (texto("fx", s, .6, (0, 0, 0), mat("#ffc23a", .4, emite=1.2), prof=.06, pai=r), r)[1])(vazio("fx"))))
        elif e["tipo"] == "poeira": c["fx"].append(pega(("fumaca", "#e8c9a0"), lambda: O.faz("fumaca", "#e8c9a0", None)))
        else: c["fx"].append(None)
    if p.get("numero"): c["num"] = numero3d(p["numero"])
    cena.append(c)
M_BEL = O.mapas.meio(O.mapas.M["belgica"])[2] / .54  # tamanho da Bélgica para a mesma escala do Texas e do Alasca
manchas = [vazio("mancha") for _ in range(28 if any(p["fundo"].startswith("tbf_") for p in PLANOS) else 14)]
for o in manchas: plano("mancha_p", 1, 1, (0, 0, 0), mat("#000000", 1, alfa=.62, tex="sombra"), o)
manchas_c = [mancha_curva() for _ in range(8)]
cavernas = {f: vazio("caverna_" + f) for f in dict.fromkeys(a["fig"] for p in PLANOS for a in p.get("atores", []) if a.get("caverna") is not None)}  # máscara de cada figura que usa
for r in cavernas.values(): CV.mascara(r); r.rotation_mode = "QUATERNION"
pos_ = []  # poeira de quem corre de verdade ('dispara')
if any(a.get("dispara") for p in PLANOS for a in p.get("atores", [])):
    for _ in range(12):
        o = vazio("po73"); Po_ = mat("#fff0dc", 1, tex="pano"); [esfera("po", r_, v_, Po_, (1, 1, .85), o, 16) for r_, v_ in ((.5, (0, 0, .35)), (.36, (-.5, .1, .25)), (.33, (.48, -.1, .22)), (.28, (.1, -.2, .72)))]; pos_.append(o)
raizes = pos_ + list(cavernas.values()) + manchas + manchas_c + list(ceus.values()) + list(sets.values()) + [o for l in tanque.values() for o in l] + [c["num"][0] for c in cena if c["num"]]
folhas = [o.folha for l in tanque.values() for o in l if getattr(o, "folha", None)]  # porta que abre
partes = [x for l in tanque.values() for o in l if getattr(o, "mexe", None) for v in o.mexe.values() for x in (v if isinstance(v, list) else [v])]  # mamute: cabeça, tromba, patas
partes += [x for l in tanque.values() for o in l for n_ in ("trava", "cadeado", "chave", "facho") for x in [getattr(o, n_, None)] if x is not None]  # tranca da porta e chave de dar corda
partes += [x for l in tanque.values() for o in l for n_ in ("sobra", "numero", "sinal") for x in [getattr(o, n_, None)] if x is not None] + [x for l in tanque.values() for o in l for n_ in ("amassos", "cai") for x in getattr(o, n_, None) or []]  # peça que não cabe, número da porta, calombos e coisas da prateleira
partes += [o.agasalho for l in tanque.values() for o in l if getattr(o, "agasalho", None)]
partes += [x for l in tanque.values() for o in l for x in getattr(o, "arcos", [])]  # rastro da volta do relógio
partes += [o for r in raizes for q in ((getattr(r, "vida", None) or [])[:2], [getattr(r, "risco", None)], [getattr(r, "presas", None)], getattr(r, "pecas", None) or []) for o in q if o is not None]
partes += [x for l in tanque.values() for o in l for L_ in [getattr(o, "lm", None)] if L_ for x in [q for _, q in L_["cols"] + L_["letras"] + L_["marcos"]] + L_["vao"] + [L_[k] for k in ("rolo", "sobra", "ponta", "liga", "alce", "desliza") if L_.get(k)] + (L_.get("pisa") or []) + (L_.get("patas") or [])]
partes += [x for l in tanque.values() for o in l for x in getattr(o, "mexe2", None) or []]
partes += [x for l in tanque.values() for o in l for x in getattr(o, "linhas", None) or []]
partes += [q_[0] for l in tanque.values() for o in l for q_ in getattr(o, "partes", None) or []]  # partes que mexem das peças encomendadas
partes += [x for r in sets.values() for x in getattr(r, "mexe2", None) or []]
partes += [x for r in cavernas.values() for x in (*r.mente["abre"], r.mente["testa"], r.mente["boca"])]
moveis = raizes + folhas + partes + xis + [o for b in bonecos.values() for o in b.moveis] + [g[0] for g in giros]


repouso = [trs(o) for o in moveis]
pecas0 = {id(x): tuple(x.location) for l in tanque.values() for o in l for x in getattr(o, "pecas", None) or []}
n_obj, n_tri = exporta_glb(SAIDA / "cena.glb")
print("EXPORTOU", n_obj, "objetos,", n_tri, "triângulos,", round((SAIDA / "cena.glb").stat().st_size / 1e6, 1), "MB", flush=True)

# ------------------------------------------------------------ atuação
yup = lambda v: [round(v[0], 4), round(v[2], 4), round(-v[1], 4)]
rgb = lambda c: [round(x, 4) for x in lin(c)]


def chao_x(x, pr, wq): return (x - 540) / 1080 * wq * (1 + pr * 1.1)


def pisca(t, sem):
    """piscada de 0,16 s a cada 2,4 a 4 s, nunca no mesmo compasso"""
    q, k = .9 + sem * .7, 0
    while q < t: q2 = q; q += 2.4 + 1.6 * abs(S(k * 7.3 + sem * 3 + 1)); k += 1
    x = (t - q2) / .16 if k else 2; return S(math.pi * x) if 0 <= x <= 1 else 0


PANCADAS, FIM_P, AMASSO_ATE = (.10, .38, .66), .905, 1.07  # as três pancadas de 'arromba', em segundos do plano; tudo assenta antes de a porta abrir


def trancos(p): return any(c_.get("mov") == "arromba" and c_.get("estrago") == 19 for c_ in p.get("coisas", []))


def pancadas(p, tl):
    """(tranco de agora, [quanto cada pancada já fez], janela que zera tudo quando a porta abre) do plano com porta 'arromba'; None nos outros"""
    if not trancos(p) or tl >= FIM_P: return None
    w = suaviza((FIM_P - tl) / .09); return sum((.70 + .30 * i) * math.exp(-8.5 * (tl - q)) * (tl >= q) for i, q in enumerate(PANCADAS)) * w, [suaviza((tl - q) / .06) for q in PANCADAS], w


def laje(p, wq, hq):
    """o Alasca deitado do plano: (x, y, escala) no mundo, ou None"""
    o = next((c_ for c_ in p.get("coisas", []) if c_["obj"] == "alasca_chao"), None)
    return (chao_x(o["x"], o.get("prof") or 0, wq), (o.get("prof") or 0) * FUNDO_Y, o.get("tam", 1) * hq / 3.1) if o else None


def na_laje(L, x, y):
    """(longitude, latitude) no mapa do ponto do mundo e a altura do amarelo ali; None fora do contorno"""
    MP = O.mapas; mx, h = (x - L[0]) / L[2] + MP.LAJE_X0, (y - L[1]) / L[2] / math.cos(MP.LAJE) + MP.LAJE_H0; b = max(MP.M["alasca"], key=lambda z: len(z["p"]))["p"]; d = False
    for (x0, y0), (x1, y1) in zip(b, b[1:] + b[:1]):
        if (y0 > h) != (y1 > h) and mx < (x1 - x0) * (h - y0) / (y1 - y0) + x0: d = not d
    return (mx, h, MP.laje_ponto(mx, h)[2] * L[2]) if d else None


def mapa_mundo(L, mx, h, d=0.0): q = O.mapas.laje_ponto(mx, h, d); return V((L[0] + q[0] * L[2], L[1] + q[1] * L[2], q[2] * L[2]))


POUSO, BEL = .28, (.108, -.150)  # segundos até a Bélgica bater no amarelo e onde (longitude, latitude do mapa): o meio da maior área livre
sombra_laje = []  # quem está em cima da laje neste quadro: (longitude, latitude, altura acima dela, largura)


def queda():
    """(quando o Texas começa a cair, quando bate): ele cai por mais de um plano e bate no "top" da fala"""
    ps = [p for p in PLANOS if any(c_["obj"] == "alasca_chao" and c_.get("mov") == "enche" for c_ in p.get("coisas", []))]; b = next((p for p in ps if "top" in p["trecho"].lower().replace(",", "").split()), ps[-1]); return ps[0]["t"], hora_dita(b, "top") + .05


def batidas(p):
    """[(instante no plano, ponto do mapa, raio, força)] do que cai na laje: o Texas no "top", a Bélgica no pouso"""
    o = next((c_ for c_ in p.get("coisas", []) if c_["obj"] == "alasca_chao"), None)
    if not o: return []
    r = [(queda()[1] - p["t"], (.21, .14), .30, 1.0)] if o.get("mov") == "enche" else []
    if any(c_["obj"] == "belgica" and c_.get("estrago") != 15 for c_ in p["coisas"]): r += [(POUSO, BEL, .075, .42)]
    return r


def deita(o, r, p, tl, d, wq, hq):
    """o Alasca deitado: Texas que despenca inteiro e bate, países que pulam dentro dele, neve que voa em cada batida, parte livre que acende em onda, sombras coladas"""
    L = laje(p, wq, hq); r.location = (L[0], L[1], 0); r.scale = (L[2],) * 3; r.rotation_euler = (0, 0, 0); tx, x0 = r.mexe2[0], r.tex0; bt = batidas(p); cai_ = o.get("mov") == "enche"
    if cai_:
        T0, T1 = queda(); q = tl + p["t"] - T1; u = max(0, (tl + p["t"] - T0 + .12) / (T1 - T0 + .12)); alt = 1.05 * (1 - u * u) if q < 0 else .05 * abs(S(q * 15)) * math.exp(-8 * q); k = max(0, 1 - u) if q < 0 else 0
        tx.location = (x0[0] + .10 * k, -alt, x0[2] - .10 * k); tx.rotation_euler = (.50 * k, -.45 * k, .30 * k)
        sombra_laje.append((.235, .155, alt * .35, 1.05)); sombra_laje.append((.235, .155, alt * .7, .80))
        for i, x_ in enumerate(r.pulo):  # a pancada joga os países para cima, cada um na sua hora; eles voltam para o lugar
            v = q - .03 - .012 * (i % 6); h = (.10 + .022 * (i * 7 % 5)) * abs(S(v * 9.5)) * math.exp(-4.2 * v) if v > 0 else 0; x_.location = (0, -h, 0); x_.rotation_euler = (0, 0, 0)
    else:
        tx.location = x0; tx.rotation_euler = (0, 0, 0)
        for x_ in r.pulo: x_.location = (0, 0, 0)
    onda = bool(p.get("numero")); n_ = max(1, len(r.livre))
    for i, x_ in enumerate(r.livre): k = max(0, min(1, (tl - .10 - .55 * i / n_) / .10)) if onda else 1; x_.scale = (1, 1, 1) if k > 0 else (0, 0, 0); x_.location = (0, 0, .035 * S(math.pi * k) if onda else 0)
    for x_ in r.neve_v: x_.scale = (0, 0, 0)
    for t0, (mx, h), ra, f in bt:
        q = tl - t0
        if not 0 <= q < .75: continue
        for i, x_ in enumerate(r.neve_v):
            a = i * 2.399; rr = ra * (.85 + .3 * ((i * 7) % 5) / 5); v = f * (.35 + .35 * ((i * 11) % 7) / 7); X, Y, Z = O.mapas.laje_ponto(mx + rr * math.cos(a), h + rr * S(a) * .9, .01); z_ = Z + (1.0 + 1.1 * ((i * 5) % 9) / 9) * f * q - 3.4 * q * q
            if z_ < Z - .03: continue
            x_.location = (X + math.cos(a) * v * q, Y + S(a) * v * q * .7 - .05 * q, z_); k = f * (.016 + .022 * ((i * 3) % 7) / 7) * min(1, q / .05) * (1 - .8 * max(0, (q - .35) / .4)); x_.scale = (k, k, k)
    for x_, dado in zip(r.sombras, sombra_laje + [None] * 3):
        if not dado: x_.scale = (0, 0, 0); continue
        mx, h, alt, lg = dado; k = 1 - min(1, max(0, alt) / 1.1); x_.location = (mx - O.mapas.LAJE_X0, -.006, h); x_.scale = (lg * (.45 + .55 * k), 1, lg * .62 * (.45 + .55 * k))


def pousa(o, r, p, tl, d, wq, hq):
    """a Bélgica cai de pé no meio do amarelo no "Belgium?", treme olhando para a câmera, o casaco aberto cai nela no "coat", ela puxa as beiradas e sorri. Tamanho de verdade: quem chega perto é a câmera"""
    L = laje(p, wq, hq); s = o.get("tam", 1) * hq / 3.1; q = tl - POUSO; u = min(1, (tl + .22) / (POUSO + .22)); pe = mapa_mundo(L, *BEL, .004); a0, a1 = hora_dita(p, "pack") - p["t"], hora_dita(p, "coat") - p["t"] + .06; m = tl - a1; tp = a1 + .24; g_ = tl - tp
    alt = .75 * (1 - u * u) if q < 0 else 0; am = -.20 * math.exp(-10 * q) * math.cos(20 * q) if q >= 0 else .08
    if m > 0: am += -.09 * math.exp(-11 * m) * math.cos(22 * m)
    if g_ > 0: am += .07 * math.exp(-7 * g_) * math.cos(17 * g_)
    frio = (1 if g_ < 0 else math.exp(-6 * g_)) if q > .08 else 0; ez = 1 + am; r.location = (pe.x + frio * S(tl * 44) * .009 * s, pe.y - .03 * s, pe.z + alt + .30 * s * ez); r.scale = (s * (1 - .45 * am), s, s * ez); r.rotation_euler = (-math.radians(4), frio * S(tl * 39) * .022 + (.05 * S(g_ * 5) * math.exp(-1.2 * g_) if g_ > 0 else 0), 0)
    k = max(0, min(1, (tl - a0) / (a1 - a0))); com = k > 0; ap = suaviza(g_ / .16) if g_ > 0 else 0; r.agasalho.scale = (1.10 - .16 * ap, 1, 1) if com else (0, 0, 0); r.mexe2[0].scale = (1, 1, 1) if com else (0, 0, 0); r.agasalho.location = (0, 0, 1.25 * (1 - k * k)); k2 = max(0, min(1, (tl - a0 - .04) / (a1 - a0))); r.mexe2[0].location = (0, 0, 1.35 * (1 - k2 * k2))
    b_ = "bracos_puxa" if g_ > 0 else "bracos_ar"; O.mapas.mostra_viva(r, b_, *([b_ + "_c"] if m > -.02 else []), "boca_ri" if g_ > .10 else "boca_frio", *(["neve_pes"] if q >= 0 else []))
    sombra_laje.append((BEL[0], BEL[1] + .004, alt, .74 * s / L[2])); sombra_laje.append((BEL[0], BEL[1] - .014, alt * 2, .56 * s / L[2]))


def viva(o, r, p, tl, d, wq, hq):
    """a Bélgica de corpo inteiro: 8 = do lado de fora, esmurra o vidro da porta; 7 = ao lado dos moldes, comemora no "five" e murcha no "not one gap" da fala"""
    s = o.get("tam", 1) * hq / 3.1
    if o["estrago"] == 8:
        pt_ = next(c_ for c_ in p["coisas"] if c_["obj"] == "porta"); sp = pt_.get("tam", 1) * hq / 3.1; x, y = chao_x(pt_["x"], pt_.get("prof") or 0, wq), (pt_.get("prof") or 0) * FUNDO_Y; f = tl * 3.6; b = f % 1; esq = int(f) % 2
        pu = math.exp(-((b - .5) / .16) ** 2); r.location = (x + (.012 if esq else -.012) * sp * pu, y + (.115 - .025 * pu) * sp, .012 * sp + .30 * s + .02 * s * abs(S(tl * 11))); r.scale = (s,) * 3; r.rotation_euler = (.10 * pu, (.07 if esq else -.07) * pu, 0)
        O.mapas.mostra_viva(r, "sobr_brava", "boca_feliz", "soco_e", "soco_d"); r.trocas["soco_e"].location = (0, -.09 * pu * esq, .02 * (1 - esq)); r.trocas["soco_d"].location = (0, -.09 * pu * (1 - esq), .02 * esq); return
    x, y = chao_x(o["x"], o.get("prof") or 0, wq), (o.get("prof") or 0) * FUNDO_Y; tri = "not" in p["trecho"].lower().split(); h5 = hora_dita(p, "five") - p["t"] if not tri else 9; q = tl - h5; m = suaviza((tl - .12) / .30) if tri else 0
    pulo = .30 * s * abs(S(q * 8.5)) * math.exp(-.9 * q) if q > 0 else 0; ez = 1 - .16 * m + (.05 * S(tl * 9) if not tri else 0); r.location = (x, y, .036 + .30 * s * ez + pulo); r.scale = (s * (1 + .05 * m), s, s * ez); r.rotation_euler = (-math.radians(18) + .30 * m, .10 * S(q * 8.5) if q > 0 else .13 * m, -.12)
    O.mapas.mostra_viva(r, *(("sobr_triste", "boca_triste", "braco_baixo") if tri and m > .4 else ("sobr_feliz", "boca_feliz", "braco_alto") if q > 0 or tri else ("sobr_feliz", "boca_feliz", "braco_baixo"))); mancha(x, y, pulo, .72 * s, .030); mancha(x, y - .02, pulo, .50 * s, .032)


MOLDES = ((-.235, -.250), (-.105, -.375), (.235, -.265), (-.225, -.500), (-.030, -.525))  # três e dois, logo abaixo da mala; o sexto lugar é da Bélgica


def cacos(o, r, p, tl, d, wq, hq):
    """os vãos saem da mala como cacos tortos, pairam, e se juntam em cinco moldes contados de 1 a 5; 'esvazia' = os moldes se quebram e os cacos voltam"""
    a_ = next(c_ for c_ in p["coisas"] if c_["obj"] == "texas"); s = a_.get("tam", 1) * hq / 3.1; x, y, z = deitada(a_, s, wq); r.location = (x, y, z); r.rotation_euler = (-math.pi / 2, 0, 0); r.scale = (s,) * 3; ch = (z - .038) / s; volta = o.get("mov") == "esvazia"
    h5 = hora_dita(p, "five") - p["t"] if not volta else 0; tk = [h5 - .56 + .17 * k for k in range(5)]
    for i, (n, k, c0) in enumerate(r.cacos):
        mx, mh = MOLDES[k]; g = (i * 37 % 11 - 5) / 5
        if volta: u = suaviza((tl - .16 - .008 * i) / .34); w = u; sobe = S(math.pi * u); some = u >= 1 or tl < .12
        else: ini = .06 + .010 * i; sobe = suaviza((tl - ini) / .22); w = 1 - suaviza((tl - tk[k] + .30) / .30); some = tl < ini or w <= .02
        # w = 1 no Texas, 0 no molde
        n.location = (mx + (c0[0] - mx) * w + .012 * g * sobe * w, -.030 - .10 * sobe + (ch + .03) * (1 - w) * (1 - .3 * sobe), mh + (c0[1] - mh) * w); n.rotation_euler = (0, .9 * g * sobe * (.35 + .65 * (1 - w)), 0); n.scale = (0, 0, 0) if some else (1, 1, 1)
    for k, (mo, nu) in enumerate(zip(r.moldes, r.nums)):
        mx, mh = MOLDES[k]; v = (1 if tl < .14 else 0) if volta else back((tl - tk[k]) * 1.3) if tl > tk[k] else 0; mo.location = nu.location = (mx, ch, mh); mo.scale = nu.scale = (v, 1 if v else 0, v) if v > 0 else (0, 0, 0)
        if v > 0: w_ = r.matrix_basis @ V((mx, 0, mh)); mancha(w_.x + .015 * s, w_.y - .015 * s, 0, .20 * s, .030)


def deitada(o, s, wq):
    """meio da mala deitada: 1 = em cima da mesa, 2 = no tapete"""
    pr = o.get("prof") or 0; return chao_x(o["x"], pr, wq), pr * FUNDO_Y, (O.mapas.MESA_MT if o.get("estrago") == 1 else .052) * s + (.036 if o.get("estrago") == 2 else .034)


def na_neve(o, r, p, tl, d, wq, hq, chao):
    """a Bélgica de pé na parte livre do Alasca, no tamanho de verdade (quem chega perto é a câmera): treme e solta vapor; em 'coat' o casaco cai, fecha abaixo da boca e ela se abraça"""
    L = laje(p, wq, hq); s = M_BEL * L[2]; q_ = O.mapas.laje_ponto(*BEL, .004); pe = V((L[0] + q_[0] * L[2], L[1] + q_[1] * L[2], q_[2] * L[2]))
    a1 = hora_dita(p, "coat") - p["t"] + .10; a0 = a1 - .26; m = tl - a1; g_ = tl - a1 - .14; k = max(0, min(1, (tl - a0) / (a1 - a0))); com = k > 0
    am = (.05 * math.exp(-9 * tl) * math.cos(17 * tl)) + (-.12 * math.exp(-10 * m) * math.cos(21 * m) if m > 0 else 0); frio = 1 if g_ < 0 else .25 + .75 * math.exp(-5 * g_); ez = 1 + am
    r.location = (pe.x + frio * S(tl * 46) * .012 * s, pe.y - .03 * s, pe.z + .30 * s * ez); r.scale = (s * (1 - .45 * am), s, s * ez); r.rotation_euler = (-math.radians(4), frio * S(tl * 39) * .026 + (.035 * S(g_ * 6) * math.exp(-1.5 * g_) if g_ > 0 else 0), 0)
    r.agasalho.scale = (1, 1, 1) if com else (0, 0, 0); r.agasalho.location = (0, 0, .95 * (1 - k * k)); gk = max(0, min(1, (tl - a0 - .10) / (a1 - a0))); r.mexe2[0].scale = (1, 1, 1) if gk > 0 else (0, 0, 0); r.mexe2[0].location = (0, 0, .75 * (1 - gk * gk))
    b_ = "bracos_puxa" if g_ > 0 else "bracos_ar"; O.mapas.mostra_viva(r, b_, *([b_ + "_c"] if m > -.02 else []), "boca_ri" if g_ > .12 else "boca_frio", "neve_pes", *(["coxas"] if m <= -.02 else []))
    for i, v in enumerate(r.vapor):  # um sopro a cada 0,48 s: cinco bolas macias que saem da boca, abrem para o lado e somem
        c = (tl + .34 - .035 * (i % 5) - .48 * (i // 5)) % 1.44 / .70; f, h_ = ((0, 0), (.9, .5), (-.7, .9), (.5, -.8), (-.2, -.5))[i % 5]
        if 0 < c < 1: a_ = 1 - (1 - c) ** 1.6; v.location = (.04 + .33 * a_ + .055 * f * c, -.13 - .10 * a_, .010 + .11 * c + .055 * h_ * c); e_ = (.018 + .062 * a_) * math.sin(math.pi * min(1, .10 + .90 * c)) ** .6; v.scale = (e_, e_, e_)
        else: v.scale = (0, 0, 0)
    for x_, (dy, lg) in zip(chao.sombras, ((-.010, .84), (-.016, .58))): x_.location = (BEL[0] - O.mapas.LAJE_X0, -.006, BEL[1] + dy); x_.scale = (lg * M_BEL, 1, lg * .60 * M_BEL)


def mancha(x, y, alt, tam, chao=0):
    """sombra de contato: some e encolhe quando a coisa sobe"""
    k = 1 - min(1, max(0, alt) / 1.1)
    if k > .05 and usadas[0] < len(manchas): o = manchas[usadas[0]]; usadas[0] += 1; o.location = (x, y, chao + .008 + .001 * usadas[0]); o.scale = (tam * (.45 + .55 * k), tam * .72 * (.45 + .55 * k), 1)


usadas, usadas_c = [0], [0]


def mancha_bola(centro, raio, n, alt, tam):
    """a mesma sombra de contato, colada na curva de uma bola: centro, raio até a superfície e direção (unitária) do pé"""
    k = 1 - min(1, max(0, alt) / 1.1)
    if k > .05 and usadas_c[0] < len(manchas_c): o = manchas_c[usadas_c[0]]; usadas_c[0] += 1; w = tam * (.45 + .55 * k); o.location = centro + n * (raio + .006); o.rotation_quaternion = n.to_track_quat("Z", "Y"); o.scale = (w, w * .8, w * w / raio)


def pega_em(a, objs, x):
    """pontos do mundo onde as mãos encostam ("0:volante" = 1º objeto do plano, no volante); espelha se o ator está do outro lado"""
    i, onde = a["toca"].split(":"); o = objs[int(i)][0]; m = o.matrix_basis
    if getattr(o, "lm", None):  # 'lado' = o gancho da beirada esquerda; 'agarra' e 'empurra' = a ponta solta da faixa; 'segura' = a sobra
        if onde == "lado": return [m @ V((-.36, -.06, .04)), m @ V((-.33, -.08, -.03)), True]
        if onde == "segura" and not o.lm["nome"]: return [m @ V((-.29, -.05, -.05)), m @ V((.29, -.05, -.05)), True]  # a bola inteira entre as duas mãos
        if onde == "segura":
            q = o.lm["sobra"].matrix_basis; l_ = o.lm["l_sobra"]; k = m @ (q @ V((l_ * .8, -.07, .004)))
            if o.lm["extra"] & 8: h_ = o.lm["ponta"].matrix_basis; return [m @ (q @ (h_ @ V((l_ * .4 + .0004, k_, .0012)))) for k_ in ((.0175, -.0175) if x > k.x else (-.0175, .0175))] + [True]  # uma mão em cada lado da tira, na ponta
            if x < k.x - .05: return [None, k, True]  # quem está na frente da Lua, à esquerda da beirada, usa uma mão só
            return [m @ (q @ V((.030, -.10, -.012))), m @ (q @ V((.045, -.06, .022))), True]
        if onde == "beirada": k = m @ V((O.LM.R * .97, -.13, .055)); return [k, None, True] if x > k.x else [None, k, True]  # uma mão pousada na beirada direita da Lua
        if onde == "pino": return [m @ V((O.LM.R + .012, -.075, -.055)), m @ V((O.LM.R + .030, -.075, .060)), True]  # prende a ponta da trena no pino verde: uma mão embaixo, outra em cima
        T_ = Euler((O.LM.TOMBO[o.lm["nome"]], 0, 0)).to_matrix(); return [m @ (T_ @ V(O.LM.esf(o.lm["a"] - .02, k, O.LM.R * 1.06))) for k in (((.28, .10) if x > o.location.x else (.10, .28)) if onde == "agarra" else (-.34, .02))] + [True]  # puxando, as mãos pegam o canto de cima: o vão até o pino fica limpo
    if o.nome_obj == "maquina_moeda": k = m @ (o.mexe2[0].matrix_basis @ V((.02, -.03, .255))); return [k, m @ (o.mexe2[0].matrix_basis @ V((.02, -.03, .20))), True] if onde == "agarra" else [k, None, True] if x > k.x else [None, k, True]
    if o.nome_obj == "tomada": q_ = o.mexe2[0].matrix_basis; return [m @ (q_ @ V((-.085, -.02, .01))), m @ (q_ @ V((.085, -.02, .01))), True]
    if o.nome_obj == "pensamento": kx, kz = (.055, -.17) if getattr(o, "solta", 0) else (.275, -.04); return [None, m @ V((0, -.05, -.17)), True] if onde == "lado" else [m @ V((-kx, -.06, kz)), m @ V((kx, -.06, kz)), True]  # o balão entre as duas mãos, ou a tesoura de verdade pelos anéis
    if o.nome_obj == "cabo": return [*o.mente["maos"], True] if o.mente["maos"] else None
    pts = O.PEGAS.get((o.nome_obj, onde))
    if not pts: return None
    if o.nome_obj == "pais" and abs(o.rotation_euler[0] + math.pi / 2) < .01: e_ = o.scale[0]; return [V((o.location.x - max(.19 * e_, .062), o.location.y - .015, o.location.z - .020)), V((o.location.x + max(.19 * e_, .062), o.location.y - .015, o.location.z - .020)), True]
    if onde == "empurra" and o.nome_obj in ("texas", "belgica", "pais"):  # as mãos vão à altura do peito de quem empurra, na beirada do objeto; ele pode girar, elas não
        r = []
        for h in (.60, .82):
            z = max(-.26, min(.24, (h * a.get("tam", 1) - o.location.z) / o.scale[0])); b = [q[0] for q in O.mapas.M["texas"][0]["p"] if abs(q[1] - z) < .03] if o.nome_obj == "texas" else [-.25]
            r.append(V((o.location.x + (min(b) if b else -.2) * o.scale[0], o.location.y - .06 * o.scale[0], o.location.z + z * o.scale[0])))
        return r + [True]
    if o.nome_obj == "belgica": return [V((o.location.x + q[0] * o.scale[0], o.location.y + q[1] * o.scale[0], o.location.z + q[2] * o.scale[0])) for q in pts] + [True]  # ela gira, as mãos não
    if o.nome_obj == "porta" or (o.nome_obj == "cofre" and onde not in ("lado", "abraca", "cobre")): m = m @ o.folha.matrix_basis
    if o.nome_obj == "conta_72" and onde == "beirada":  # tapa no 72: a mão desce na hora da palavra e fica ao lado do número
        q_ = o.tapa; k = V(pts[0]) + V((.10, -.16, .30)) * (1 - suaviza(q_ / .10)) + V((0, 0, .02 * abs(S(q_ * 24)) * math.exp(-7 * q_) if q_ > .1 else 0)); return [m @ k, m @ V(pts[1]), True]
    if onde == "corda": m = m @ o.eixo_c.matrix_basis @ o.chave.matrix_basis
    if onde == "ponteiro" and abs(o.ponteiro[0].rotation_euler[1]) > .05: pt_ = o.ponteiro[0]; return [m @ (pt_.matrix_basis @ V((0, -.05, k))) for k in (.17, .12)] + [True]  # ponteiro fora do 12: as duas mãos vão nele, onde ele estiver
    esp = -1 if o.nome_obj != "porta" and (o.nome_obj != "cofre" or onde in ("lado", "abraca", "cobre")) and onde != "corda" and x > o.location.x else 1
    if o.nome_obj in FN.FEITOS:
        if len(pts) == 1:  # um dedo no prato, os nós dos dedos no gelo, a mão na borda: só a mão do lado do objeto
            q_ = FN.peca_da_mao(o, onde); v = V(pts[0]); v.x *= -1 if (o.nome_obj, onde) == ("lasanha", "lado") and x > o.location.x else 1; k = m @ (q_.matrix_basis @ v) if q_ is not None else m @ v; a["_mao"] = o.mente.get("mao_s") or (.95, 1 if o.nome_obj in ("forno", "pontos") else 0) if o.nome_obj != "lasanha" or o.mente.get("punho") else (.12, 0); return [k, None, True] if x > k.x else [None, k, True]
        q_ = FN.peca_da_mao(o, onde); m = m @ q_.matrix_basis if q_ is not None else m; esp = -1 if q_ is None and onde not in ("segura", "abraca") and x > o.location.x else 1
    r = [m @ V((q[0] * esp, q[1], q[2])) for q in (pts if esp > 0 else pts[::-1])]
    return r + [True] if onde in ("abraca", "cobre", "agarra", "empurra", "segura", "corda") else r  # 3 itens: as duas mãos vão, mesmo cruzando o corpo


MAO = {"aberta": (.22, 0), "punho": (.95, 0), "aponta": (.95, 1)}


def garras(a, tl, d, pt, b):
    """forma de cada mão: fecha no objeto que segura; no resto segue a tabela de poses (h1/h2), trocando em 0,12 s"""
    if pt and a.get("_mao"): return [a["_mao"] if q is not None else (.22, 0) for q in pt[:2]]
    if a.get("_mao"): a = {**a, "toca": None}
    if pt or a.get("toca"): return [((.12 if (a.get("toca") or "").endswith(("empurra", "rolo", "beirada")) else .85), 0)] * 2
    ks = [c for c in a["chaves"] if c.get("q", 0) * d <= tl + .01] or a["chaves"][:1]; r = []
    for i in (0, 1):
        f = lambda c: MAO.get({**b.BASE, **b.CORPOS.get(c["corpo"], {})}[f"h{i + 1}"], MAO["aberta"])
        x, y = f(ks[-1]), f(ks[-2]) if len(ks) > 1 else f(ks[-1]); u = min(1, max(0, (tl - ks[-1].get("q", 0) * d) / .12)) if len(ks) > 1 else 1
        r.append((y[0] + (x[0] - y[0]) * u, x[1]))
    return r


def ator(a, b, p, tl, d, wq, hq, ab, maos, t=0, objs=None):
    mov, pr = a.get("mov", "fica"), a.get("prof", 0); dr = -1 if mov.endswith("_esq") else 1; dr = -dr if mov.startswith("entra") and p["fundo"].startswith("ptm_") else dr; corre = not mov.startswith("anda")
    vel = min(620 if mov.startswith("corre") else (125 if (p.get("zoom") or 1) >= 1.5 else 200) if a.get("ponta") else 300, 640 / d)  # de perto, na ponta dos pés, o passo é curto
    dis, bre = a.get("dispara") or 0, a.get("breca"); tb_ = (bre or 2) * d
    if dis and mov.startswith("entra"): dr = 1 if mov == "entra_esq" else -1
    def px(q):
        if dis and mov.startswith("corre"): return a.get("x", 540) + (q / d - .5) * dis * dr
        if dis and mov.startswith("entra_"): tf_ = min(tb_, d); c = max(0, q - tf_) / max(.05, d - tf_); return a.get("x", 540) - dr * (dis - (dis - 90) * min(1, q / tf_) - 90 * (1 - (1 - min(1, c)) ** 2))
        if mov.startswith(("anda", "corre")): return a.get("x", 540) + (q - d / 2) * vel * dr
        if mov.startswith("entra_"): u = 1 - min(1, q / min(.6, d * .6)); return a.get("x", 540) + (-1 if mov == "entra_esq" else 1) * u * u * 900
        if mov in ("sai_dir", "sai_esq"): u = max(0, (q - max(0, d - .5)) / min(.5, d)); return a.get("x", 540) + dr * u * u * 1100
        return a.get("x", 540)
    e = b.E * a.get("tam", 1); u = suaviza(tl / max(.2, d * .9)); voo = 0; crista = a["toca"].split(":") if (a.get("toca") or "").endswith(("crista", "rolo", "puxa")) else None
    if mov == "vem": pr = max(pr, .36 if p["fundo"] == "mb_auditorio" else .7) * (1 - u) + (.60 if p["fundo"] == "tbf_rua" else .04) * u
    if mov == "vai": pr = pr * (1 - u) + max(pr, .75) * u
    x, y, z = chao_x(px(tl), pr, wq), pr * FUNDO_Y, -a.get("dy", 0) / 1920 * hq
    if dis and mov == "vem":  # foge para a câmera: um susto parado, vira e dispara; 'dispara' = pontos de tela que ele anda para cá
        t0_ = .16; r_ = max(0, (tl - t0_) / max(.2, d - t0_)) ** 1.25; pr = a.get("prof", 0); andou_ = dis / 1080 * wq * r_; y = pr * FUNDO_Y - andou_; x = chao_x(a.get("x", 540), 0, wq) + .12 * andou_ if dis < 2600 else (lambda x0: x0 + (miolo(p, hq, wq) + (p.get("mira_x") or 0) / 1920 * hq + S(.162) * (andou_ - .4) - x0) * min(1, r_ * 1.3))(chao_x(a.get("x", 540), 0, wq))  # corrida comprida: vem direto na lente e enche o quadro no corte
    if mov == "sobe": z -= (1 - mola(tl)) * .4 * hq
    if crista:  # em pé na bola, na linha do contorno; 'rolo' = logo atrás do rolo que desenrola
        ob_ = objs[int(crista[0])][0]; rs_ = O.LM.R * ob_.scale[1]; nm_ = ob_.lm["nome"]; an = min(2.36, max(.62, O.LM.cume(nm_, max(.3, ob_.lm["a"] - .56)))) if crista[1] == "rolo" else min(2.0, max(.8, O.LM.cume(nm_, max(.35, ob_.lm["a"] + .02)))) if crista[1] == "puxa" else math.radians(a["x"] / 6) + (suaviza(tl / d) * .5 * min(1, .72 / rs_) if mov == "anda_dir" else 0)
        fi = .13; dirl_ = lambda k: (-math.cos(k) * math.cos(fi), -math.sin(fi), math.sin(k) * math.cos(fi))  # um passo para cá do contorno: a sola e a sombra aparecem
        alt_ = (min if crista[1] == "rolo" else max)(O.LM.altura(nm_, dirl_(an + k * .075 * e / rs_), ob_.lm["a"] + .001, ob_.lm["alt"]) for k in (-1, 0, 1)) * ob_.scale[1] - (.03 * e if crista[1] == "rolo" else 0)  # passo largo: o pé da frente e o de trás ficam abaixo do plano que toca a bola
        yw = ob_.rotation_euler[2]; nw_ = lambda k: V(Euler((0, 0, yw)).to_matrix() @ V(dirl_(k))); nb_ = nw_(an); ct_ = V(ob_.location); x, y, z = ct_ + nb_ * alt_
    if mov == "cai": voo = (1 - min(1, (tl + .33) / .5) ** 2) * .78 * hq
    if mov == "sai_cima": voo = max(0, (tl - (d - .34)) / .34) ** 2 * hq
    if mov == "flutua" or b.fig.get("jeito") == "fantasma": voo += .12 + S(tl * 2.6) * .04; x += S(tl * 1.7) * .03
    acs, vira = [], a.get("rumo") or 0  # movimentos capturados: cada um entra na sua hora, com peso, e pode levar o corpo junto (empurrão, voo, recuo)
    for k in a.get("acoes") or []:
        t1 = k.get("q", 0) * d; dt = tl - t1
        if dt < 0: continue
        w = 1 if t1 < .02 else suaviza(dt / .1)
        if k.get("ate", 1) < 1: w *= 1 - suaviza((tl - k["ate"] * d) / .18)
        u = min(1, dt / k.get("dura", .5)); s_ = 1 - (1 - u) ** 2 if k.get("voa") is None else u
        x += k.get("dx", 0) / 1080 * wq * s_; pr2 = k.get("dprof", 0) * s_; pr += pr2; y += pr2 * FUNDO_Y; voo += (k.get("voa") or 0) / 1920 * hq * 4 * u * (1 - u); vira += k.get("rumo", 0) * w
        if w > .001: acs.append((k["nome"], min(k.get("para", 9), dt * k.get("vel", 1) + k.get("ini", 0)) + .012 * S(tl * 9), w, k.get("queixo", 0)))
    L_ = laje(p, wq, hq); nl_ = L_ and na_laje(L_, x, y)
    if L_ and not nl_: z += O.mapas.laje_neve((x - L_[0]) / L_[2], (y - L_[1]) / L_[2]) * L_[2] - .01  # no monte de neve, ao lado ou atrás dele
    if nl_: z += nl_[2] + (.05 * e if any(k_['nome'] == 'cai' for k_ in a.get('acoes') or []) else 0); sombra_laje.append((nl_[0], nl_[1], voo, .95 * e / L_[2]))  # em cima do Alasca: o chão é o amarelo, não a neve
    pn_ = pancadas(p, tl)
    if pn_: x += (.17 - .045 * pn_[1][0] - .055 * pn_[1][1] - .07 * pn_[1][2]); voo += sum(.055 * S(math.pi * (tl - q_) / .15) for q_ in PANCADAS if 0 < tl - q_ < .15)  # cada pancada o joga um passo para trás
    viaja = mov in ("vem", "vai") or mov.startswith(("anda", "corre", "entra", "sai_d", "sai_e"))
    anda = None
    if viaja and not a.get("caido"):
        if mov in ("vem", "vai"): dist, v = abs(pr * FUNDO_Y - a.get("prof", 0) * FUNDO_Y) + tl * .6, min(1, 6 * min(tl, d * .95 - tl) + .05)
        else: dist = chao_x(px(tl), pr, wq) - chao_x(px(0), pr, wq); v = suaviza(abs(px(tl + .017) - px(max(0, tl - .017))) / .034 / 240)
        anda = dict(dist=abs(dist) / (K * e) + .01, v=max(0, v), corre=corre and mov not in ("vem", "vai"), livre=b.fig.get("uma_perna") or b.fig.get("jeito") == "bicho")
    if crista and crista[1] == "puxa" and ob_.lm["a"] < 2.5: vira += 38; n_inc = 1
    else: n_inc = 0
    if crista: vira += -34 * dr if viaja and mov not in ("vem", "vai") else 0
    chaves = a["chaves"] if crista or not (viaja and mov not in ("vem", "vai")) else [{**k, "vira": .12 * dr} for k in a["chaves"]]
    n, ar = B.atua(b.perna, chaves, d, tl, b.J, ab, 99 if a.get("caido") else 1 if mov == "cai" else 0, anda)
    if a.get("passo") == "largo": n["p1x"], n["p2x"] = -215, 205; n["ag"] += 74; n["inc"] += 9
    if a.get("passo") == "recua":  # o cartaz bate na frente dele: pulo para trás, de pés no ar, e cai de perna aberta
        k_ = max(0, min(1, (tl - .17) / .26)); x += .26 * e * (1 - suaviza(k_)); voo += .20 * e * S(math.pi * k_); n["p1x"], n["p2x"] = -60 - 80 * k_, 60 + 50 * k_; n["inc"] -= 12 * S(math.pi * k_)
    if a.get("passo") == "foge":  # pernas já correndo no lugar: um pé sempre no ar, o corpo puxando para fora do quadro
        k_ = S(tl * 17 + .9); n["p1x"], n["p2x"] = -120 - 60 * max(0, k_), 105 + 60 * max(0, -k_); n["p1y"], n["p2y"] = -(18 + 150 * max(0, k_)), -(150 * max(0, -k_)); n["p1y"] = -150 * max(0, k_); n["inc"] += -14 + 3 * k_; n["y"] -= 14 * abs(k_)
    if mov == "cai" and not a.get("caido"):
        c = tl - .17
        if c > 0: n["ey"] -= .16 * math.exp(-9 * c) * math.cos(c * 20); n["ag"] += 80 * math.exp(-8 * c)
        else: n["ey"] += .1
    ps = pisca(t, len(b.fig["id"]) % 5) * min(1, max(0, n["pal"] / .06))  # olho arregalado (susto, admirado, grito) não pisca
    if pn_ is None and tl < AMASSO_ATE and trancos(p): n["pal"], n["pal2"], n["sob"], n["mx"] = 0, 0, 27, .75; n["boca"] = "bico" if n["boca"] == "seria" else n["boca"]  # segue de olho arregalado até a cara de medo
    if pn_: k_ = pn_[0]; n["inc"] -= 17 * k_; n["cab"] -= 9 * k_; j_ = min(1, pn_[1][0]); n["pal"] += (0 - n["pal"]) * j_; n["pal2"] += (0 - n["pal2"]) * j_; n["mx"] += (.75 - n["mx"]) * j_; n["sob"] += (27 - n["sob"]) * j_; n["boca"] = "bico" if j_ > .5 else n["boca"]  # o tranco dobra o corpo para trás e arregala os olhos
    if n["pal"] < .8: n["pal"] += (1 - n["pal"]) * ps; n["pal2"] += (1 - n["pal2"]) * ps
    if acs: f_ = 1 - max(k[2] for k in acs); n["y"] *= f_; ar *= f_
    if (a.get("toca") or "").endswith("agarra") and objs and objs[int(a["toca"][0])][0].nome_obj == "forno": ob_ = objs[int(a["toca"][0])][0]; x -= (FN.SAI - ob_.mente["parede"].location[0]) * ob_.scale[0]  # quem arranca a parede recua junto com ela
    pt = pega_em(a, objs, x) if a.get("toca") and not crista and objs and tl < a.get("toca_ate", 1.01) * d else None
    if pt and len(pt) > 2 and a["toca"].endswith("agarra"): lado = 1 if objs[int(a["toca"][0])][0].location.x > x else -1; lm_a = getattr(objs[int(a["toca"][0])][0], "lm", None); n["inc"] -= 0 if objs[int(a["toca"][0])][0].nome_obj == "cofre" or lm_a else (17 + 3 * S(tl * 13)) * lado; n["ag"] += 34; n["torce"] = (84 if lm_a else 58) * lado; n["inc_frente"] = n.get("inc_frente", 0) - (12 + 3 * S(tl * 13) if lm_a else 0)  # puxa com o peso do corpo; na Lua, de frente para ela e com as costas para trás
    if pt and a["toca"].endswith("empurra") and objs[int(a["toca"][0])][0].nome_obj == "carrossel": lado = 1 if objs[int(a["toca"][0])][0].location.x > x else -1; n["inc"] += (20 + 6 * S(tl * W2 / .5)) * lado; n["inc_frente"] = 14; n["ag"] += 22; n["torce"] = 34 * lado  # empurra a borda com o peso do corpo
    if pt and a["toca"].endswith("placa") and objs[int(a["toca"][0])][0].mente.get("puxa") is not None: lado = 1 if objs[int(a["toca"][0])][0].location.x > x else -1; n["inc"] += lado * (17 - 26 * objs[int(a["toca"][0])][0].mente["puxa"])  # debruça até o gelo e puxa o dedo grudado
    if pt and objs[int(a["toca"][0])][0].nome_obj == "pontos": n["inc_frente"] = n.get("inc_frente", 0) + 13  # atrás da lasanha comprida: debruça para encostar nela
    ob_r = objs[int(a["toca"][0])][0] if pt and a["toca"].endswith(("placa", "lado")) else None
    if ob_r is not None and ob_r.nome_obj == "corte_lasanha" and ob_r.mente.get("mao_s"): n["boca"] = "dentes"; n["pal"], n["pal2"] = .86, .55; n["raiva"] = -.9; n["cab"] += 5 * S(tl * 40)  # bateu com os nós no gelo: careta
    if ob_r is not None and ob_r.nome_obj == "pontos" and ob_r.mente.get("ai"): k_ = ob_r.mente["tranco"]; n["inc_frente"] -= 24 * k_ + 8; n["y"] -= 90 * k_; n["cab"] += 4 * S(tl * 46)  # queimou: o corpo pula para trás
    if ob_r is not None and ob_r.nome_obj == "pontos" and a["toca"].endswith("placa"): n["pal"] = n["pal2"] = .50; n["my"] = -.55; n["inc_frente"] += 8; n["cab"] += 9 + 2 * S(tl * 3); n["sob"] = -4  # nada acontece: tédio
    if a.get("mao_dir") == "leque": n["ex2"], n["ey2"] = 128 + 16 * S(tl * 22), -36; n["cab"] += 3 * S(tl * 3)  # se abana
    if getattr(b, "suor", None): b.suor.scale = (1, 1, 1) if a.get("mao_dir") == "leque" else (0, 0, 0)
    if pt and a["toca"].endswith("segura") and objs[int(a["toca"][0])][0].nome_obj == "magnetron": n["inc"] += 7 * S(tl * 15); n["cab"] += 6 * S(tl * 15 + 1); n["y"] -= 14 * abs(S(tl * 15)); n["ag"] += 14  # quem segura a onda treme com ela
    if pt and a["toca"].endswith("beirada") and objs[int(a["toca"][0])][0].nome_obj == "conta_72": n["inc"] = -4; n["inc_frente"] = 20 + 8 * suaviza(objs[int(a["toca"][0])][0].tapa / .1); n["torce"] = 0  # debruçado no livro
    if pt and a["toca"].endswith("segura") and p["coisas"][int(a["toca"][0])].get("mov") == "tranco" and objs[int(a["toca"][0])][0].nome_obj == "etiqueta_fio":  # cabo de guerra com a linha
        u_ = tl / d; x += cabo_de_guerra(u_); k_ = suaviza(u_ / .3) * (1 - suaviza((u_ - .44) / .08)); g_ = suaviza((u_ - .46) / .10); n["inc"] += -20 * k_ + 16 * g_; n["p1x"] -= 70 * k_; n["p2x"] += 60 * k_ - 60 * g_; n["ag"] += 34 * k_; c = (u_ - .46) * d; voo += .16 * S(math.pi * c / .24) if 0 < c < .24 else 0
    if pt and a["toca"].endswith("cobre"): n["inc"] = 1.5 * S(tl * 5); n["inc_frente"] = 27 + 2 * S(tl * 5); n["my"] = max(-1, n["my"] - .9)  # debruçado por cima do cofre, os dois braços na tampa
    ob_t = objs[int(a["toca"][0])][0] if pt and a["toca"].endswith("agarra") else None
    if ob_t is not None and ob_t.nome_obj == "cofre" and p["coisas"][int(a["toca"][0])].get("mov") == "tranco":  # as mãos não largam a alavanca: a porta abre e leva o corpo junto
        f_ = ob_t.folha.matrix_basis; q_ = V((.39, -.11, .015)); dv = ob_t.matrix_basis @ (f_ @ q_) - ob_t.matrix_basis @ (V(ob_t.folha.location) + q_); c = tl - TRANCO * d; x += dv.x * 1.50; y += dv.y * .75 - .28 * S(math.pi * max(0, min(1, c / .34))); lado = max(-1, min(1, (ob_t.location.x - x) / .3)); n["torce"] = 58 * lado
        n["inc"] -= lado * (22 * suaviza(tl / (TRANCO * d)) if c < 0 else 24 * math.exp(-5 * c) + 6); n["pal"] = n["pal"] if c < 0 else 0; n["pal2"] = n["pal2"] if c < 0 else 0; n["ag"] += 40 * suaviza(tl / (TRANCO * d)) if c < 0 else 0; voo += .14 * S(math.pi * c / .26) if 0 < c < .26 else 0; solta_pe = max(0, 1 - c / .1) if c > 0 else 1
    else: solta_pe = 1
    ob_f = objs[int(a["toca"][0])][0] if pt and a["toca"].endswith("empurra") else None
    if ob_f is not None and ob_f.nome_obj == "cofre":  # empurra a porta e vai junto com ela
        q_ = V((.115, -.05, .06)); dv = ob_f.matrix_basis @ (ob_f.folha.matrix_basis @ q_) - ob_f.matrix_basis @ (V(ob_f.folha.location) + q_); x += dv.x; y += dv.y * .55; n["inc"] += 9; n["torce"] = 34
    vara = next((o for o in maos if o and o.nome_obj == "vara_pesca"), None) if NOVO(p["fundo"]) and any(o["obj"] == "compras" for o in p["coisas"]) else None
    if vara:  # de lado para a linha, vara cruzada na barriga nas duas mãos, corpo para trás a cada puxada
        T_ = ponta_vara(p, wq, hq, tl); px_ = .5 + .5 * S(tl * 7.5 + 2.6); yv = math.degrees(math.atan2(T_.x - x, y - T_.y)) + 50; n["torce"] = 0; n["v"] = 0; n["inc"] = 16 + 16 * px_; n["inc_frente"] = -3; n["ag"] += 30 * px_
        Rz_ = Euler((0, 0, math.radians(yv))).to_matrix(); l0_ = V((x, y, z + voo - n["y"] * K * e)); m1 = l0_ + Rz_ @ (V((.075 + .05 * px_, -.215, .575 - .02 * px_)) * e); dv = (T_ - m1).normalized(); m0 = m1 + dv * (.235 * e)
        pt = [m0, m1, True, True]; vara_r = (m1, T_, yv)
    lant = next((k for k, o in enumerate(maos) if o and o.nome_obj == "lanterna"), None)
    if lant is not None:  # vigia: o punho na frente do peito, a lanterna atravessada nele, e o facho varre a sala da esquerda para a direita (e volta um pouco)
        lz = 1 if lant else -1; az = math.radians(-186 + 200 * suaviza((tl / d - .04) / .84)); fz = V((math.cos(az), S(az), .14)).normalized(); l0_ = V((x, y, z + voo - n["y"] * K * e)); mz = l0_ + V((lz * .22 + .09 * math.cos(az), -.27, .74)) * e
        pt = [mz, pt[1] if pt else None, True] if lant == 0 else [pt[0] if pt else None, mz, True]; n["inc"] = 5 * math.cos(az); n["v"] = .75 * math.cos(az); n["mx"] = .9 * math.cos(az)
    b.gira_chapeu = None if not dis else (0, 0, 0)
    if dis and mov == "vem":
        if tl > t0_:
            R_ = n["corrida"] = B.corrida(.36 + andou_ / (B.PASSADA * e) * 1.15); n["y"] = 0; n["passo"] = None; n["ey"] = 1; n["ex"] = 1; R_["inc"] *= .6
            for k in range(min(6, len(pos_))):  # poeira que fica para trás a cada passada
                q = tl - .07 * k - (tl % .07); u_ = (tl - q) / .45
                if q > t0_ and u_ < 1: g = (.10 + .26 * u_) * (1 - u_) * e * 1.6; o = pos_[k]; o.scale = (g,) * 3; o.location = (x + (.16 if int(q / .07 + .5) % 2 else -.16) * e, pr * FUNDO_Y - dis / 1080 * wq * max(0, (q - t0_) / max(.2, d - t0_)) ** 1.25 + .2, .03 + .15 * u_ * e); o.rotation_euler = (0, 0, q * 40)
        else: n["passo"] = None; voo += .13 * S(math.pi * tl / t0_)
    elif dis and viaja:
        qf = min(tl, tb_); fase = .36 + abs(chao_x(px(qf), pr, wq) - chao_x(px(0), pr, wq)) / (B.PASSADA * e) * (1.3 if bre else 1); fr = suaviza((tl - tb_) / .10) if bre else 0; R_ = n["corrida"] = B.corrida(fase, fr); n["y"] = 0; n["passo"] = None; n["ey"] = 1; n["ex"] = 1
        if fr: c = tl - tb_; k = math.exp(-3.2 * c); b.gira_chapeu = (.42 * k * S(c * 21 + .4), .20 * k * S(c * 17), 0)
        else: b.gira_chapeu = (-.10 + .05 * S(W2 * 2 * fase), 0, 0)
        poeira(px, pr, wq, tl, d, tb_ if bre else 9, dr, e, y)
        if any(o["obj"] == "preco" and o.get("mov") == "vira" for o in p.get("coisas", [])):  # a mão de cá bate no alto de cada placa quando passa
            xs_ = x + dr * .20 * e
            for o, l_ in zip(p["coisas"], objs):
                if o["obj"] != "preco": continue
                r = l_[0]; w_ = 1 - suaviza((abs(xs_ - r.location.x) - .10 * e) / (.26 * e))
                if w_ > 0: v_ = V((r.location.x + .3 * (xs_ - r.location.x), r.location.y + .03, r.location.z + .30 * r.scale[0])) - V((x, y, z)); R_["alvo"] = (0 if dr > 0 else 1, Euler((0, 0, -math.radians(80 * dr))).to_matrix() @ v_ * (1 / e), w_)
    if pt and len(pt) > 2 and (a.get("toca") or "").endswith("abraca"): lado = 1 if objs[int(a["toca"][0])][0].location.x > x else -1; n["inc"] += 15 * lado; n["cab"] += 13 * lado; n["torce"] = 40 * lado; n["v"] = max(-.35, min(.35, n["v"]))  # abraço: o corpo encosta no objeto
    if n_inc: n["inc"] += 16 + 3 * S(tl * 13); n["ag"] += 26  # leva a ponta solta adiante, com o corpo inclinado para o caminho
    cap = None
    if a.get("perde_chapeu") is not None and tl >= a["perde_chapeu"] * d:
        tv = tl - a["perde_chapeu"] * d; ld = a.get("chapeu_lado", 1); q0 = V((chao_x(a.get("x", 540), pr, wq), y - .1, z + 1.42 * e)); chg = .1 * e; vz = 2.6; g_ = 8.5; tq = (vz + math.sqrt(vz * vz + 2 * g_ * max(.1, q0.z - chg))) / g_; tt = min(tv, tq); r_ = (-(tt * 7.5), tt * 2.2 * ld, tt * 1.5)
        pg = q0 + V((ld * 1.05 * tt, -.35 * tt, vz * tt - g_ / 2 * tt * tt)); cap = (pg - Euler(r_).to_matrix() @ V((0, 0, .27 * e)), r_)
    if crista:
        q_ = voo + max(0, -n["y"]) * K * e; mancha_bola(ct_, alt_, nb_, q_, .85 * e)
        for k in (-1, 1): mancha_bola(ct_, alt_ + .002, nw_(an + k * (.16 if crista[1] == "rolo" else .087) * e / alt_), q_ * 3, .34 * e)  # e uma menor, escura, embaixo de cada pé
    elif p["fundo"] == "tbf_ninho" and z < -1: [mancha(x, y - .02, z - C.NINHO_Z + voo + max(0, -n["y"]) * K * e, q_ * e, C.NINHO_Z) for q_ in (1.25, .80)]
    elif NOVO(p["fundo"]) and z > -1: nl_ or L_ or mancha(x, y - .02, z + voo + max(0, -n["y"]) * K * e, 1.02 * e)
    rumo = vira + ((22 if b.fig.get("mascara") else 48 if mov.startswith("entra") and NOVO(p["fundo"]) else 62) * dr if viaja and mov not in ("vem", "vai") else 180 if mov == "vai" else 0) + (180 if a.get("costas") else 0)
    caido = min(1, tl / .2) ** 2 if a.get("caido") else 0
    b.raiz.rotation_mode = "XYZ"
    if crista:
        q_t = Euler((0, an - math.pi / 2, 0)).to_quaternion()
        if crista[1] == "rolo":  # as duas mãos no rolo; os pontos vão para o espaço do corpo já inclinado
            bh = O.LM.na_faixa(dirl_(an), nm_)[1]; T_ = Euler((O.LM.TOMBO[nm_], 0, 0)).to_matrix(); qi = Quaternion((q_t.w, -q_t.x, -q_t.y, -q_t.z)).to_matrix(); l0 = V((x, y, z))
            pt = [l0 + qi @ (ob_.matrix_basis @ (T_ @ V(O.LM.esf(ob_.lm["a"] - .13, bh + k, ob_.lm["q_rolo"] + .012))) - l0) for k in (-.20, .02)] + [True]
        if n_inc:
            bh = O.LM.na_faixa(dirl_(an), nm_)[1]; T_ = Euler((O.LM.TOMBO[nm_], 0, 0)).to_matrix(); qi = Quaternion((q_t.w, -q_t.x, -q_t.y, -q_t.z)).to_matrix(); l0 = V((x, y, z)); pt = [l0 + qi @ (ob_.matrix_basis @ (T_ @ (Euler((0, ob_.lm["a"] - math.pi / 2, 0)).to_matrix() @ V((.205, k, O.LM.R * 1.04 + .18)))) - l0) for k in (-.10, .10)] + [True]
    if dis and mov == "vem": rumo = (a.get("rumo") or 0) * (1 - suaviza((tl - .08) / .16))
    elif dis and viaja: rumo = a.get("rumo") or 80 * dr  # com 'rumo' ele corre em três quartos: a estampa e o rosto aparecem
    if vara: rumo = vara_r[2]
    if a.get("ponta") and not caido: rumo = 48 * dr if viaja else rumo + (-40 if a.get("x", 540) > 540 else 40)  # de lado o calcanhar no alto aparece
    b.na_ponta = .80 if a.get("ponta") and not caido else 0
    if b.na_ponta: n["y"] = 0; n["ey"] *= 1.05; n["ag"] = min(n["ag"], 6)
    gr = garras(a, tl, d, pt, B) if NOVO(p["fundo"]) else None
    if a.get("cobre") is not None:  # as mãos correm para tapar a estampa, e ela é maior do que as mãos
        k = suaviza((tl / d - a["cobre"]) / .16); Rz_ = Euler((0, 0, math.radians(rumo))).to_matrix(); l0_ = V((x, y, z + voo)); q_ = .035 * S(tl * 11)
        if k > .02: pt = [l0_ + Rz_ @ (V((-.115 + q_, -.275, .435 + .02 * S(tl * 9) - .22 * (1 - k))) * e), l0_ + Rz_ @ (V((.125 + q_, -.275, .455 + .03 * S(tl * 8 + 1) - .22 * (1 - k))) * e), True]; gr = [(.15, 0)] * 2
    if "bolso" in (a.get("mao_dir"), a.get("mao_esq")): l0_ = V((x, y, z + voo - n["y"] * K * e)); ab_ = suaviza((tl / d - .18) / .16); pt = [l0_ + Euler((0, 0, math.radians(rumo))).to_matrix() @ (V((k * (.20 + .22 * ab_), -.17, .50 + .03 * ab_)) * e) for k in (-1, 1)] + [True]; gr = [(.95, 0)] * 2  # vira os bolsos do avesso: vazios
    if a.get("labios"): q_ = V((.016, -.262, .985 + .15 * S(b.na_ponta))); an_ = math.radians(n["v"] * 54 + rumo); pt = [None, V((x, y, z)) + V((q_.x * math.cos(an_) - q_.y * S(an_) + .30 * S(math.radians(n["inc"] * .6)), q_.x * S(an_) + q_.y * math.cos(an_), q_.z)) * e, True]; gr = [gr[0], (.95, 1)]
    if pt and (a.get("toca") or "").endswith("agarra") and objs[int(a["toca"][0])][0].nome_obj == "cofre": lado = 1 if objs[int(a["toca"][0])][0].location.x > x else -1; n["boca"] = "dentes" if solta_pe > .5 else "grito"; k_ = 2 if lado > 0 else 1; n[f"p{k_}x"] += (lado * 205 - n[f"p{k_}x"]) * solta_pe; n[f"p{k_}y"] = -150 * solta_pe  # força de verdade: um pé na lateral do cofre, dentes cerrados
    cbc = (a.get("cabeca") or 0) + ((a["cabeca_fim"] - (a.get("cabeca") or 0)) * suaviza((tl / d - a.get("cabeca_q", .4)) / a.get("cabeca_dura", .2)) if a.get("cabeca_fim") is not None else 0)
    def inclina_():
        if a.get("queixo"): b.cab.rotation_euler = (b.cab.rotation_euler[0] - math.radians(a["queixo"] * suaviza(tl / .35)), b.cab.rotation_euler[1], b.cab.rotation_euler[2])
        if a.get("encosta"): b.raiz.rotation_euler = (math.radians(-a["encosta"]), 0, b.raiz.rotation_euler[2])
    cob_ = 0
    if a.get("gesto") == "cobre":  # um susto por grito: pula, afunda mais um pouco e as mãos sobem para a cabeça
        bd_ = next((o_ for o_ in p.get("coisas", []) if o_["obj"] == "bando" and o_.get("mov") == "acende"), None); q0_, q1_ = (bd_.get("q", 0), bd_.get("ate", 1)) if bd_ else (0, .5); m_n = {"fio": 12, "debrucados": 6}.get((bd_ or {}).get("rotulo"), 3); de_ = bd_.get("de", 0) if bd_ and bd_.get("de", 1) < 1 else 0; ng = max(1, round(((bd_ or {}).get("andou") or .25) * m_n) - round(de_ * m_n))
        for i_ in range(ng):
            t_ = tl - (q0_ + (q1_ - q0_) * i_ / ng) * d
            if t_ > 0: s_ = math.exp(-7 * t_) * suaviza(t_ / .05); n["ag"] += 26 * suaviza(t_ / .10) * 3 / max(3, ng) + 22 * s_; n["inc"] += (-1 if i_ % 2 else 1) * 9 * s_; voo += .05 * S(math.pi * min(1, t_ / .16)); cob_ += suaviza(t_ / .12)
        cob_ = min(1, cob_ / max(1, ng - 1)) if ng > 1 else min(1, cob_)
    mc = cavernas.get(a["fig"]) if a.get("caverna") is not None else None; pose_ = lambda pt__, gr__: (b.poe(n, ar, (x, y, z + voo + (.2 * caido * e)), rumo, a.get("tam", 1), ab if n["boca"] == "fala" else 0, tl, caido, a.get("sem_cabeca", False), pt__, acs, cap, gr__, cbc), inclina_())
    if mc:  # a máscara vai do peito ao alto e desce no rosto (ou sobe direto, com uma mão só); 'testa' = levantada como viseira. As mãos seguram pelas beiradas
        pose_(None, gr); cb_ = b.raiz.matrix_basis @ (b.quad.matrix_basis @ b.cab.location); q_ = b.raiz.giro @ b.quad.giro @ b.cab.giro; Rq = q_.to_matrix(); no = lambda v: cb_ + Rq @ (V(v) * e); uma = bool(a.get("mao_esq")); tc = a["caverna"] * d; dt_ = tl - tc
        rx = lambda g: q_ @ Euler((g, 0, 0)).to_quaternion()
        def fica(g, alvo): c0 = Euler((g, 0, 0)).to_matrix() @ V((0, -.09, .11)); return V(alvo) - c0
        mv_ = a.get("mascara_vem"); abre_ = 0
        if a["caverna"] <= 0: pm, gm, segura = V((0, 0, 0)), 0, tl < .0
        elif uma: k = suaviza((dt_ + .30) / .30); s0 = suaviza((tl + .15) / .40); pm = V((.40, -.16, -.50)) * (1 - s0) + V((.315, -.13, -.115)) * s0; pm = pm * (1 - k); gm = .10 * (1 - k); segura = dt_ < .22
        elif mv_ == "alto":  # as duas mãos já na borda: um palmo acima do rosto, e desce de estalo na palavra
            k = max(0, min(1, (dt_ + .26) / .26)) ** 1.7; q0 = suaviza(tl / max(.1, tc - .26)); pm = V((0, -.17, .315 - .02 * q0 + .006 * S(tl * 23))) * (1 - k); gm = -.30 * (1 - k); cai_ = k; pm.z -= .018 * math.exp(-9 * max(0, dt_)) * abs(math.cos(24 * max(0, dt_))) if dt_ > 0 else 0; segura = True
        elif mv_ == "moita":  # pousada na moita; as mãos vazias passam por cima, fecham dos lados e puxam
            tg = a.get("pega", .2) * d; k0 = suaviza((tl - tg) / .10); k1 = max(0, min(1, (tl - tg - .06) / max(.12, tc - tg - .06))); k1 = k1 * k1 * (3 - 2 * k1); lo = V((0, -.24, -.43)); cai_ = 1; pm = lo * (1 - k1) + V((0, -.08, .02)) * S(math.pi * k1); gm = .16 * (1 - k1); segura = True; abre_ = 1 - suaviza((tl - tg + .20) / .20)
        else:
            k0, k1 = suaviza((dt_ + .90) / .24), suaviza((dt_ + .20) / .20); lo, hi = V((0, -.30, -.66)), V((0, -.32, -.42)); pm = (lo + (hi - lo) * k0) * (1 - k1); pm.x += .012 * S(tl * 38) * (1 - k0); gm = (.22 - .10 * k0) * (1 - k1); segura = True  # sai da moita aos trancos, sobe até a frente do rosto e veste
        if a.get("testa") is not None:
            k2 = 1 if a["testa"] <= 0 else suaviza((tl - a["testa"] * d) / .16); gm = gm * (1 - k2) - 1.02 * k2; pm = pm * (1 - k2) + fica(-1.02, (0, -.19, .375 + .012 * S(tl * 26))) * k2; segura = a["testa"] <= 0 or tl > a["testa"] * d - .12
        mc.location = no(pm); mc.rotation_quaternion = rx(gm); mc.scale = (e,) * 3
        w_ = 1 if a["chaves"][0]["rosto"] in ("grito", "susto", "medo", "admirado") and a["caverna"] <= 0 else 0; mc.mente["testa"].location = (0, .004 * w_, .040 * w_); mc.mente["boca"].scale = (1 + .1 * w_, 1, 1 + 1.05 * w_); mc.mente["boca"].location = (0, -.236 - .006 * w_, .012 - .020 * w_)
        for i_, q in enumerate(mc.mente["abre"]): q.scale = ((1 + .34 * w_) if i_ % 2 == 0 else (1 - .30 * w_),) * 3
        if segura and mv_: na_ = 1 if mv_ == "alto" else k1; m_ = lambda v: mc.location + mc.rotation_quaternion.to_matrix() @ (V(v) * e); pt = [m_((k_ * (.292 - .05 * (1 - cai_) + .06 * abre_ - .02 * na_), -.085 - .02 * abre_ - .085 * na_, .09 - .17 * (1 - cai_) + .46 * abre_)) for k_ in (-1, 1)] + [True]; gr = [(.95 - .85 * abre_, 0)] * 2  # dedos fechados por cima da borda clara
        elif segura: m_ = lambda v: mc.location + mc.rotation_quaternion.to_matrix() @ (V(v) * e); al = -.02 if a.get("testa") is None else .10; pt = [None if uma else m_((-.232, -.125, al - .07)), m_((.232, -.125, al - .07) if not uma else (.325, -.045, -.02)), True]; gr = [gr[0] if uma and gr else (.95, 0), (.95, 0)]
    ge_ = a.get("gesto")  # mãos no próprio rosto ou no peito, medidas da cabeça depois de posto o corpo
    if ge_:
        if ge_ == "si": k = suaviza((tl + .06) / .22); n["inc"] -= 15 * k; n["p1x"] -= 55 * k; n["p2x"] += 25 * k; n["ag"] += 16 * k; n["cab"] += 5 * k
        if ge_ == "orelha": n["inc"] += 20; n["cab"] += 9; n["p2x"] += 50; n["ag"] += 14
        pose_(None, gr); cb_ = b.raiz.matrix_basis @ (b.quad.matrix_basis @ b.cab.location); Rq = (b.raiz.giro @ b.quad.giro @ b.cab.giro).to_matrix(); m_ = lambda v: cb_ + Rq @ (V(v) * e); t_ = .008 * S(tl * 31)
        if ge_ == "cobre" and cob_ > .02: k_ = .30 + .70 * cob_; pt = [m_((lx_ * .335, .03, -.12 + .30 * k_ + t_) if a.get("costas") else (lx_ * (.29 - .09 * k_), -.285, -.16 + .33 * k_ + t_)) for lx_ in (-1, 1)] + [True]; gr = [(.25, 0)] * 2; gv = Euler((0, 0, -math.radians(rumo))).to_matrix(); l0 = V((x, y, z)); pt = [l0 + gv @ (v_ - l0) for v_ in pt[:2]] + [True] if a.get("costas") else pt
        if ge_ == "bochechas": pt = [m_((-.215, -.235, -.015 + t_)), m_((.215, -.235, -.015 - t_)), True]; gr = [(.15, 0), (.15, 0)]
        if ge_ == "orelha": pt = [None, m_((.255, -.075, .085)), True]; gr = [gr[0], (.30, 0)]
        if ge_ == "si": pt = [None, m_((.075, -.285, -.20 + 2 * t_)), True]; gr = [(.1, 0), (.95, 1)]
    vs_ = next((i_ for i_, m__ in enumerate(("mao_esq", "mao_dir")) if a.get(m__) == "vassoura"), None)
    if vs_ is not None:  # varrida de espantar: do alto para a frente, e de volta
        ld_ = 1 if vs_ else -1; c_ = tl - .16 * d; fi_ = math.radians(62 - 60 * mola(max(0, c_) * .9) + (16 * S((c_ - .30) * 13) if c_ > .30 else 0)); vv = V((ld_ * math.cos(fi_), -.16, S(fi_))).normalized(); p0_ = V((x + ld_ * .10 * e, y - .30 * e, z + (.66 + .12 * S(max(0, fi_))) * e)); pt = [p0_, p0_ + vv * (.27 * e), True] if vs_ else [p0_ + vv * (.27 * e), p0_, True]; gr = [(.9, 0), (.9, 0)]
    hm = b.poe(n, ar, (x, y, z + voo + (.2 * caido * e)), rumo, a.get("tam", 1), ab if n["boca"] == "fala" else 0, tl, caido, a.get("sem_cabeca", False), pt, acs, cap, gr, cbc + ((-40 * dr if not a.get("rumo") else 0) if dis and viaja and mov != "vem" else -.82 * vara_r[2] if vara else 0))
    inclina_()
    if b.na_ponta and (viaja or (p.get("zoom") or 1) >= 1.5):  # só os sapatos em cena: sombra escura debaixo de cada bico, senão ele parece flutuar
        def bico(sp): R_ = sp.rotation_quaternion.to_matrix(); h_ = R_.l[2]; return (V(sp.location) + R_ @ V((0, -.045, .016))).z - math.sqrt((.068 * h_[0]) ** 2 + (.112 * h_[1]) ** 2 + (.018 * h_[2]) ** 2)  # ponto mais baixo da sola
        b.raiz.location.z -= max(0, b.raiz.location.z + min(map(bico, b.sap)) * e)  # o bico que pisa encosta mesmo no chão
        for sp in b.sap: w_ = b.raiz.matrix_basis @ (V(sp.location) + sp.rotation_quaternion.to_matrix() @ V((0, -.12, 0))); al = max(0, b.raiz.location.z + bico(sp) * e); [mancha(w_.x, w_.y - .03 * e, al * 3, q_ * e) for q_ in (.42, .29, .22, .17)]
    if b.camisa:
        k = 1 if a.get("veste") is None else suaviza((tl - a["veste"] * d) / .24); l0, l1 = a.get("lampada"), a.get("lampada_fim"); l1 = l0 if l1 is None else l1
        b.veste(k, None if l0 is None else l0 + (l1 - l0) * suaviza((tl / d - a.get("lampada_q", .15)) / a.get("lampada_dura", .6)), 1 if a.get("lampada_nasce") is None else suaviza((tl - a["lampada_nasce"] * d) / .32))
    if crista: b.raiz.rotation_quaternion = q_t @ Euler(b.raiz.rotation_euler).to_quaternion(); b.raiz.rotation_mode = "QUATERNION"  # primeiro vira, depois inclina com a bola
    for o, m in zip(maos, hm):
        if o and lant is not None and o is maos[lant]:  # o cabo passa por dentro do punho; os dedos dão a volta nele
            mo = b.mao[lant]; mo.rotation_quaternion = Euler((0, 0, az - math.radians(rumo))).to_quaternion(); c_ = m + Euler((0, 0, az)).to_matrix() @ (V((0, -.020, .040)) * e); o.rotation_mode = "QUATERNION"; o.location = c_; o.rotation_quaternion = fz.to_track_quat("Z", "Y"); o.scale = (.46 * e,) * 3; b.facho = (c_ + fz * (.18 * e), fz); continue
        if o and vara is o:
            m = hm[1]; v = vara_r[1] - m; o.rotation_mode = "QUATERNION"; o.location = m; o.rotation_quaternion = v.to_track_quat("Z", "Y"); k_ = 1.0 * e; o.scale = (k_, k_, v.length); o.mexe2[0].scale = (1, 1, k_ / v.length); o.mexe2[1].rotation_euler = (tl * 15, 0, 0); continue
        if o and o.nome_obj == "vara_pesca" and any(c["obj"] == "compras" for c in p["coisas"]): v = ponta_vara(p, wq, hq, tl) - m; o.rotation_mode = "QUATERNION"; o.location = m; o.rotation_quaternion = v.to_track_quat("Z", "Y"); o.scale = (1.15 * e, 1.15 * e, v.length); continue
        if o and o.nome_obj == "bolso": v = V((x + (.17 if o is maos[1] else -.17) * e, y - .15 * e, m.z + .02 * e)) - m; o.rotation_mode = "QUATERNION"; o.location = m; o.rotation_quaternion = v.to_track_quat("Z", "Y"); o.scale = (.95 * e, .95 * e, max(.05, v.length / .37)); continue
        if o and o.nome_obj == "leque": o.location = m + V((0, -.05, .02 * e)); o.scale = (.50 * e,) * 3; o.rotation_euler = (.25 * S(tl * 22), -.55 + .42 * S(tl * 22), .3); continue
        if o and o.nome_obj == "vassoura": o.rotation_mode = "QUATERNION"; o.location = p0_ - vv * (.12 * e); o.rotation_quaternion = vv.to_track_quat("Z", "Y"); o.scale = (.86 * e,) * 3; continue
        if o and o.nome_obj == "prancheta": o.location = m + V((.02 * e, -.05 * e, .10 * e)); o.scale = (.70 * e,) * 3; o.rotation_euler = (-.10, -.12, .12); continue
        if o: o.location = m + V((0, -.04, .1 * e)); o.scale = ((.85 if o.nome_obj == "nota100" else .42) * e,) * 3; o.rotation_euler = (0, 0, .3)
    b.testa = (b.raiz.matrix_basis @ (b.quad.matrix_basis @ b.cab.location)).x  # onde a cabeça está de verdade: a câmera de perto segue ela
    return V((x, y, z + voo))


W2 = math.pi * 2
MUNDOS = ("veados", "maquina_cola", "tunel")  # mundo inteiro num objeto só: o plano escolhe a cena pelo 'rotulo'
ABRE = 1.72  # até onde ela vai, em radianos
def porta_arco(c): return suaviza(c / .32) + .05 * S(max(0, c - .32) * 14) * math.exp(-6 * max(0, c - .32))  # uns 9 quadros de arco e um tremor no fim
TRANCO = .36  # em que ponto do plano a porta do cofre cede ('tranco')


def poeira(px, pr, wq, tl, d, tb, dr, e, y):
    """uma bolinha de poeira a cada pé que sai do chão; na derrapada, uma nuvem contínua na frente do pé"""
    fase = lambda q: .36 + abs(chao_x(px(max(0, min(q, tb))), pr, wq) - chao_x(px(0), pr, wq)) / (B.PASSADA * e) * (1.3 if tb < 9 else 1); k = 0
    for j in range(13):
        q = (math.floor(tl * FPS) - j) / FPS; idade = tl - q
        if q < 0 and j or k >= len(pos_): break
        novo_ = (q >= tb and int(q * FPS) % 2 == 0) or math.floor(2 * fase(q) - .5) != math.floor(2 * fase(q - 1 / FPS) - .5)
        if not novo_ or idade > .42: continue
        u = idade / .42; o = pos_[k]; k += 1; g = (.10 + .26 * suaviza(u * 2)) * (1 - suaviza((u - .5) / .5)) * e * (.62 if q >= tb else .85); o.scale = (g,) * 3; o.location = (chao_x(px(q), pr, wq) - dr * (.18 + .5 * u) * e * (-.6 if q >= tb else 1), y + .05 * S(q * 90), .02 + .16 * u * e); o.rotation_euler = (0, 0, q * 40)


def placas_na_tela(grupos, cam, caras=()):
    """onde ficam, em altura de tela (0 no topo, 1 embaixo), as placas de nome dos relógios: a legenda desvia delas"""
    p0, f = np.array(cam["pos"]), np.array(cam["alvo"]) - np.array(cam["pos"]); f = f / np.linalg.norm(f); d = np.cross(f, (0, 1, 0)); d /= np.linalg.norm(d); c = np.cross(d, f); k = math.tan(math.radians(cam["fov"]) / 2); fora = []
    for r in (g[0] for g in grupos if g and g[0] is not None):
        q = getattr(r, "placa", None)
        if q is None or min(q.scale) < 1e-3 or min(r.scale) < 1e-3: continue
        ys = []; ar = getattr(r, "area", None) or (-.3, .3, -.3, -.1)
        for x in ar[:2]:
            for z in ar[2:]:
                v = V((x, -.1, z)); o = q
                while o is not None: v = o.matrix_basis @ v; o = o.parent
                w = np.array(yup(v)) - p0; fundo = w @ f
                if fundo > .1: ys.append(.5 - (w @ c) / (fundo * k) / 2)
        if ys and max(ys) > 0 and min(ys) < 1:
            fora.append([round(min(ys), 4), round(max(ys), 4)] + ([3] if getattr(r, "conta", None) else []))  # número escrito na placa pesa o triplo
            if getattr(r, "area", None) is None: a_ = max(ys) - min(ys); fora.append([round(min(ys) - 1.6 * a_, 4), round(min(ys), 4), .4])  # o mostrador pesa menos que o nome e o rosto
    for b in caras:  # o rosto de quem está em cena conta como placa: a legenda não tapa a boca
        ys = []
        for z in (-.02, .36):
            w = np.array(yup(b.raiz.matrix_basis @ (b.quad.matrix_basis @ (b.cab.matrix_basis @ V((0, -.2, z)))))) - p0; fundo = w @ f
            if fundo > .1: ys.append(.5 - (w @ c) / (fundo * k) / 2)
        if ys and max(ys) > 0 and min(ys) < 1: fora.append([round(min(ys), 4), round(max(ys), 4)])
    return fora


def hora_dita(p, nome):
    """instante do vídeo em que a fala diz o nome (pelas palavras da legenda); sem achar, o meio do plano"""
    for a, z, tx, ws in P["legendas"]:
        for w, t in zip(tx.split(), ws):
            if p["t"] - .05 <= t < p["t"] + p["d"] and w.strip(".,!?").lower() == nome.split()[0]: return t
    return p["t"] + .5 * p["d"]


def milhas(p):
    """a caminhada contada: cada marco sobe na palavra que a fala diz ("a thousand", "two", "three"), nunca antes"""
    q = [(hora_dita(p, n) - p["t"]) / p["d"] for n in ("thousand", "two", "three")]; m = [k * 1000 / 3426 for k in (1, 2, 3)]
    if "three" not in p["trecho"].lower() and q[0] < q[1]: return [(0, .24), (q[0], m[0]), (q[1] - .01, m[1] - .02), (q[1], m[1]), (1, m[1] + .09)]
    if not q[0] < q[1] < q[2]: q = [.28, .45, .555]
    return [(0, .24), (q[0], m[0]), (q[1] - .01, m[1] - .02), (q[1], m[1]), (q[2], m[2]), (.97, .905)]


def _quat(x, y, z):
    """giro que leva os eixos do objeto para três direções (x, y, z) já perpendiculares"""
    w = math.sqrt(max(1e-9, 1 + x.x + y.y + z.z)) / 2
    if w > .05: return Quaternion((w, (y.z - z.y) / 4 / w, (z.x - x.z) / 4 / w, (x.y - y.x) / 4 / w))
    a = math.sqrt(max(1e-9, 1 + x.x - y.y - z.z)) / 2; return Quaternion(((y.z - z.y) / 4 / a, a, (x.y + y.x) / 4 / a, (x.z + z.x) / 4 / a))


def faixa_lua(o, r, p, tl, d):
    """faixa sobre a Lua: quanto já desenrolou, o rolo, os marcos, a sobra e o alce. guarda em r.lm['a'] o ângulo da ponta"""
    L = r.lm; mov = o.get("mov", "fica"); q0 = o.get("q", 0); u = max(0, min(1, (tl / d - q0) / max(.05, (o.get("ate", 1) if o.get("ate", 1) < 1 else .92) - q0))); fim = O.LM.FIM.get(L["nome"], 0); sm = lambda i, x, v: setattr(i, "scale", (v,) * 3)
    a1 = 1 if o.get("andou") is None else o["andou"]; a0 = o.get("de", 0) if mov == "enche" and o.get("de", 1) < 1 else 0 if mov == "enche" else a1; conta = mov == "enche" and L["nome"] == "canada" and a0 == 0 and a1 > .9
    if conta: x = tl / d; M_ = milhas(p); k = next(((b[1] - a[1]) * suaviza((x - a[0]) / (b[0] - a[0])) + a[1] for a, b in zip(M_, M_[1:]) if x < b[0]), M_[-1][1])
    else: k = a0 + (a1 - a0) * suaviza(u)
    ang = L["a"] = k * fim; puxa = .035 * abs(S(tl * 7.5)) * (.6 + .4 * S(tl * 3)) if mov == "treme" else .16 * (1 - mola(max(0, tl - .10))) if mov == "bate" else 0  # 'bate': a ponta chega e prende no gancho
    if L["desliza"]: L["desliza"].rotation_euler = (0, puxa, 0)
    aberto = k >= .995
    for a, x in L["cols"]: sm(x, 0, 1 if a <= ang + .03 or aberto else 0)
    for a, x in L["letras"]: sm(x, 0, 1 if a <= ang + .03 or aberto else 0)
    ja = [a for a, _ in L["marcos"] if conta and ang >= a]
    for a, x in L["marcos"]: sm(x, 0, 2.1 * back((ang - a) / fim * d * 2.2 + .05) if ja and a == ja[-1] else 0)  # um marco por vez: o que a fala diz agora
    if L["marcos"]: r.placa = next((x for a, x in L["marcos"] if ja and a == ja[-1]), None); r.area = (-.25, .25, -.095, .095)  # a legenda desvia dele
    for i, x in enumerate(L["vao"]): sm(x, 0, back(tl - (.05 + .05 * i) * d) if p.get("numero") and L["nome"] != "canada" else 1 if L["nome"] != "canada" or ang < .833 * fim + (math.pi - .833 * fim - .16) * (i + 1) / 6 else 0)  # o mapa chega e cobre
    if L["rolo"]: sm(L["rolo"], 0, 0 if aberto or (L["nome"] == "fita" and ang >= 2.5) else 1); L["rolo"].rotation_euler = (0, ang - math.pi / 2, 0)
    pr_, w, bal = O.LM.R, 0, 0; caiu = mov == "escorrega" and o.get("de") == 0  # a sobra já dobrada: o alce está pendurado na beirada e escorrega
    if L["sobra"]:
        c = tl / d; tem_ = L["extra"] & 4 and aberto and not (mov == "dobra" and o.get("de") == 0 and not L["extra"] & 1); sm(L["sobra"], 0, 1 if tem_ and not caiu else 0); sm(L["liga"], 0, 1 if tem_ and not caiu else 0); bal = (.2 * S(tl * 8.5 + .9) if mov == "treme" else .05 * S(tl * 9)) * (1 if L["extra"] & 1 else .3) + .08; dob = bal
        if caiu: dob = 1.25 + .10 * S(tl * 11)  # dobrada para trás, mas ainda à vista
        elif mov == "dobra": dob = 2.0 if o.get("de") == 0 else bal + (math.pi / 2 - bal) * suaviza((c - .12) / .38) + (.10 if L["extra"] & 8 else .42) * suaviza((c - .62) / .3)  # 90 graus no meio do plano; depois entra por baixo da beirada
        if L["extra"] & 8:  # de perto: 'treme' = a tira cede aos poucos; 'dobra' = ele dobra de 'q' até 'ate' ('de' = quanto do ângulo todo)
            if mov == "treme": dob = .06 + .15 * suaviza(c) + .08 * S(tl * 12)
            elif mov == "dobra" and o.get("de") != 0: qd, ad = o.get("q", 0), o.get("ate", 1); fim_ = o.get("de", 1) >= .99; dob = .05 + .018 * S(tl * 23) * (1 if fim_ else suaviza((c - qd) / .2)); L["ponta"].rotation_euler = (0, 3.0 if fim_ else 3.0 * suaviza((c - qd) / max(.05, ad - qd)), 0)  # só a ponta dobra; o toco treme
            else: L["ponta"].rotation_euler = (0, 0, 0)
            if mov == "dobra" and o.get("de", 1) >= .99: t_cai = max(.2, hora_dita(p, "folded") - p["t"] + .04); dob += 1.5 * suaviza((tl - t_cai) / .16)
        L["sobra"].rotation_euler = (0, dob, 0)
    if L["alce"]:
        g = L["alce"]; sm(g, 0, 1); cab_ = cab_x = cab_y = 0; g.rotation_mode = "QUATERNION"; ry, rz = 0, 0; c = tl / d
        if caiu:  # perdeu o chão: sai para fora da beirada, vira de patas para o ar e cai inteiro no quadro
            t_ = max(.25, hora_dita(p, "sorry") - p["t"]); q_ = max(0, tl - t_); h_ = L["e_sobra"] / 2 + .2915 * L["esc"]; th = math.radians(72) * suaviza(q_ / .34); ch_ = -.3 + (.2915 - .05 * suaviza(q_ / .34)) * L["esc"]; z_ = max(ch_, h_ - 3.2 * q_ * q_); g.location = (pr_ + .085 + .01 * min(1, q_ * 3), -.02 - .08 * min(1, q_ * 3), z_ + .006 * S(tl * 31) * (q_ == 0)); cab_ = -.1; cab_y = -.92 * th; ry, rz = None, 0
            em_pe = Euler((0, 0, .45 - .05 * th)).to_quaternion() @ Euler((0, th, 0)).to_quaternion()  # 01/01: parado no ar um instante, olhando para a gente, e cai sentado: de patas para cima a galhada atravessava o corpo e parecia defeito
        elif L["extra"] & 4 and aberto:
            v_, h_ = L["l_sobra"] / 2 + .004, L["e_sobra"] / 2 + .2915 * L["esc"]; g.location = (pr_ * L["alt"] + v_ * math.cos(dob) + h_ * S(dob), .01, h_ * math.cos(dob) - v_ * S(dob)); ry = dob; rz = .45; cab_ = -.1  # de três quartos para a câmera, os quatro cascos na tira
            for i, q in enumerate(L.get("pisa") or []): c_, s_ = math.cos(rz + .35), S(rz + .35); px, py = -.03 * L["esc"], (-.07, .08)[i] * L["esc"]; q.location = (v_ + px * c_ - py * s_, px * s_ + py * c_, L["e_sobra"] / 2 + .0012)
            if mov == "dobra" and o.get("de") == 0: k = suaviza((c - .10) / .25); sm(g, 0, 1.75); g.location = (.17 + .095 * k, .24, .02 + .05 * k + .004 * S(tl * 13)); ry = .22 * k; rz = 1.45; cab_ = -1.25  # espia por trás da beirada: a cabeça inteira aparece, o corpo fica escondido
            elif mov == "dobra":  # a tira dobra debaixo dele: inclina, os cascos descem pela ponta e ele cai
                ry = min(1.15, .75 * dob); q_ = max(0, c - .34); g.location = (pr_ + .036 * math.cos(dob) + .012 + .138 * math.sin(ry) + .10 * q_, 0, -.036 * math.sin(dob) + .012 + .138 * math.cos(ry) - 3.6 * q_ * q_); ry += 2.4 * q_; rz = 1.25; cab_ = -.55
            if L["extra"] & 8:  # em pé na tira: inclina com ela, os cascos perdem o apoio e ele cai até o chão
                w_, h_ = L["l_sobra"], .2915 * L["esc"] + .0011; em = lambda a_, v_: V((O.LM.R * L["alt"] + v_ * math.cos(a_) + h_ * S(a_), 0, h_ * math.cos(a_) - v_ * S(a_))); rz = 1.30; cab_ = -.55
                if mov == "dobra": rz = 0; cab_ = -.65; g.location = em(dob, w_ * .60); ry = dob; p0_ = tuple(em(.05, w_ * .60))  # só os cascos da frente no toco
                else: g.location = em(dob, w_ * (.5 + (.06 * suaviza(c) if mov == "treme" else 0))); ry = dob
            if mov == "escorrega":  # a tábua dá um coice: ele sobe, gira de patas para o ar e cai de costas no chão
                c = max(0, min(1, (tl / d - .06) / .86)); g.location = (pr_ + .09 + .03 * c, -.04 * c, .144 - .30 * c + .80 * c * (1 - c)); ry = math.pi * suaviza(c * 1.25); rz = .3 * c
        else:  # em cima do rolo, cascos encostados: o ponto de apoio fica entre a normal da bola e o alto, como quem anda num tronco
            nm_ = L["nome"]; lt = -.04 if o.get("de") else -.16; T_ = lambda v: V(O.LM._tomba(v, O.LM.TOMBO[nm_])); eixo = T_(O.LM.esf(ang, lt, L["q_rolo"])); tg = (T_(O.LM.esf(ang, lt + .05, L["q_rolo"])) - T_(O.LM.esf(ang, lt - .05, L["q_rolo"]))).normalized()
            n_ = eixo.normalized() * .3 + V((0, 0, .7)); n_ = (n_ - tg * n_.dot(tg)).normalized(); g.location = eixo + n_ * (L["r_rolo"] + .137 + .005 * abs(S(tl * 14))) - tg * .03
            em_pe = _quat(tg, n_.cross(tg), n_); rz, ry = 0, None; cab_ = -1.2; cab_x = -.45
        g.rotation_quaternion = (Euler((0, ry, 0)).to_quaternion() if ry is not None else em_pe) @ Euler((0, 0, rz)).to_quaternion()
        v = 1 if mov == "escorrega" or L["extra"] & 8 and mov == "dobra" else .5 if L["extra"] & 8 and mov == "treme" else .42 if mov == "enche" else .12
        if L["extra"] & 4 and aberto and mov != "escorrega" and not (mov == "dobra" and not L["extra"] & 8): v = 0  # quem está na tira não pisa em falso
        for i, x in enumerate(L["patas"][:4]): x.rotation_euler = (0, .75 * v * S(tl * 16 + (0, 3.1, 3.1, 0)[i]) + ((-.35 + .4 * S(tl * 15 + 3 * i)) if v == 0 and i > 1 and rz < .4 else 0), 0)
        L["patas"][4].rotation_mode = "XYZ"; L["patas"][4].rotation_euler = (cab_x + .10 * S(tl * 5), cab_y, cab_ + .16 * S(tl * 3.3))
        if L["extra"] & 8 and mov == "dobra" and o.get("de", 1) >= .99 and tl > t_cai:  # cai de costas ao lado dele: barriga e patas para o alto, cabeça erguida olhando para a câmera, galhada inteira acima do chão
            tt = tl - t_cai; s_ = o.get("tam", 1) * hq / 3.1; z0_ = zc + (960 - o["y"]) / 1920 * hq; p0 = V(g.location); z1 = (.215 * L["esc"] * s_ - z0_) / s_; qd_ = .34; f_ = min(1, tt / qd_); r_ = max(0, tt - qd_); k = suaviza(f_)
            g.location = V((p0_[0] + CAI_X * f_ / s_, -.55 * f_ / s_, p0_[2] + (z1 - p0_[2]) * f_ * f_ + .07 * abs(S(r_ * 14)) * math.exp(-7 * r_) / s_)); q0 = Euler((0, .05, 0)).to_quaternion() @ Euler((0, 0, rz)).to_quaternion(); q1 = Euler((0, .38, 0)).to_quaternion() @ Euler((math.pi - .25, 0, .1)).to_quaternion()
            q_ = B._meio(q0, q1, k); g.rotation_quaternion = q_; h = L["patas"][4]; h.rotation_mode = "QUATERNION"; qv = L["alce"].filho_giro if hasattr(L["alce"], "filho_giro") else Euler((0, 0, .35)).to_quaternion(); w_ = q_ @ qv; inv = Quaternion((w_.w, -w_.x, -w_.y, -w_.z)); h.rotation_quaternion = B._meio(Euler((0, 0, cab_)).to_quaternion(), inv @ Euler((.10 * S(tl * 9), 0, .55)).to_quaternion(), k)
            for i, x in enumerate(L["patas"][:4]): x.rotation_euler = (0, .35 * S(tl * 17 + (0, 3.1, 3.1, 0)[i]), 0)


CAI_X = .40  # quanto o alce cai para o lado, em metros
JANELA = V((1.05, 2.93, 3.43))  # o vão da janela em ptm_cofre: por ali saem as linhas


def ponta_vara(p, wq, hq, tl):
    """ponta da vara, dentro da sala, em cima do carrinho do plano; balança com o peso"""
    c_ = next(o for o in p["coisas"] if o["obj"] == "compras"); s = c_.get("tam", 1) * hq / 3.1; pr = c_.get("prof") or 0
    return V((chao_x(c_["x"], pr, wq) - .14 * s, pr * FUNDO_Y + .12 * s, (1.22 if p is PLANOS[0] else 1.0 if c_.get("estrago") == 1 or c_.get("q") else 1.18) * s + .035 * s * S(tl * 7.5)))


def cabo_de_guerra(u):
    """quem puxa quem: ele leva a etiqueta para o lado de cá até a metade; aí a linha dá o troco e o arrasta (metros, para o lado da janela)"""
    return -.20 * suaviza(u / .34) - .02 * S(u * 60) * (.2 < u < .46) + .52 * suaviza((u - .46) / .16) - .05 * suaviza((u - .62) / .2)


def liga(n, a, b, r_loc, s):
    """estica a linha n (filha de um objeto parado em r_loc com escala s) do ponto a ao ponto b do mundo"""
    v = (b - a) * (1 / s); n.location = (a - r_loc) * (1 / s); n.rotation_quaternion = v.to_track_quat("Z", "Y"); g_ = 2.4 if PLANOS and quadros is not None and len(quadros) < PLANOS[min(3, len(PLANOS) - 1)]["t"] * FPS else 1.3; n.scale = (g_, g_, max(1e-3, v.length))  # na abertura a linha é grossa: lê no celular


def pecas_preco(o, r, pcs, p, tl, dt, d, x, s, y=0, z=0):
    """compras: 'enche' e 'esvazia' de 'de' até 'andou', peça por peça; o que é citado sai na palavra, puxado pela linha com etiqueta (ela vem da vara do ladrão, da janela da sala ou do alto). estrago 1: a peça já nasce no ar e sobe devagar; 2: comboio, uma atrás da outra.
    conta_72: cada pedaço aparece na palavra; os já ditos ficam"""
    mov, n, tr = o.get("mov", "fica"), len(pcs), (p.get("trecho") or "").lower(); gente = next((a for a in p.get("atores", []) if "vara_pesca" in (a.get("mao_dir"), a.get("mao_esq"))), None); est = o.get("estrago") or 0
    if o["obj"] == "conta_72":
        r.tapa = tl + p["t"] - hora_dita(p, "seventy") + .10
        for i, (x_, w) in enumerate(zip(pcs, r.nomes)): k = (1 - suaviza((tl + p["t"] - hora_dita(p, "twenty") + .04) / .08)) if w == "?" else (lambda u: back(u) * (1 + (1.1 if w in ("twenty", "years") else .35) * math.exp(-(max(0, u) / .10) ** 2) * (u > 0)))(tl + p["t"] - hora_dita(p, "twenty" if w == "years" else w) + (.02 if w == "years" else .06)) if w in tr else 1 if i < round(o.get("de", 0) * n + 1e-6) and o.get("de", 1) < 1 or mov == "fica" else 0; x_.scale = (max(0, k),) * 3
        return
    a1 = 1 if o.get("andou") is None else o["andou"]; a0 = o.get("de", 1) if mov == "esvazia" else o.get("de", 1) if o.get("de", 1) < 1 else 0
    if mov not in ("enche", "esvazia"): a0 = a1
    n0, n1 = round(a0 * n), round(a1 * n); L0 = V((x, y, z)); usa = 0
    for q_ in r.linhas: q_.scale = (0, 0, 0)
    if getattr(r, "sinal", None):  # a placa do carrinho vira no instante em que a primeira compra sai dele
        ts = min([hora_dita(p, w) - p["t"] for w in r.nomes[n1:n0] if w in tr] + ([.40 * d] if n1 < n0 else [])) if mov == "esvazia" and "HALF" not in (o.get("rotulo") or "") and any(w in tr for w in r.nomes[n1:n0]) else hora_dita(p, "half") - p["t"] if "HALF" in (o.get("rotulo") or "") else .10 * d if mov == "esvazia" else 99
        r.sinal.rotation_euler = (0, .03 * S(tl * 3.3), math.pi * mola(max(0, tl - ts) * .8))
    for i, (x_, isca) in enumerate(zip(pcs, r.mexe2)):
        b_ = pecas0[id(x_)]; isca.scale = (0, 0, 0); x_.rotation_euler = (0, 0, 0); x_.location = b_; x_.scale = (1, 1, 1)
        if i < min(n0, n1): continue
        if i >= max(n0, n1): x_.scale = (0, 0, 0); continue
        if mov == "enche":
            k = (dt - (.02 + .62 * (i - n0) / max(1, n1 - n0)) * d) / .22; j = 1 - suaviza(k)
            if k <= 0: x_.scale = (0, 0, 0)
            else: x_.location = (b_[0], b_[1] - .20 * j, b_[2] + .34 * j); x_.rotation_euler = (0, .6 * j * (1 if i % 2 else -1), 0)
            continue
        w = r.nomes[i]; ordem = n0 - 1 - i; t0 = min(hora_dita(p, w) - p["t"] - .10, .40 * d) if w in tr else (.04 + .42 * ordem / max(1, n0 - n1)) * d; q = tl - t0 - (o.get("q") or 0) * d
        base = L0 + V(b_) * s; alt = .40 * s
        if gente: f_ = ponta_vara(p, wq_[0], hq_w[1], tl); T1 = f_ + V((0, 0, -.42 * s)); H = V((chao_x(gente["x"], gente.get("prof", 0), hq_w[0]) - .52, 3.2, f_.z - .1 * s))
        elif p["fundo"] == "ptm_cofre": f_ = JANELA; T1 = base + V((0, .1 * s, alt)); H = V((.95, 3.3, 2.5))
        else: f_ = base + V((.1 * s * S(i), 0, 3.4)); T1 = base + V((0, 0, .8 * s)); H = base + V((0, 0, 3.3))
        if est == 1: k = (.33 + .30 * suaviza(tl / d) if p is PLANOS[0] else .20 + .26 * suaviza(tl / d)) + .012 * S(tl * 9)  # já fisgada (no quadro 0, já fora do carrinho e subindo)
        elif est == 2: q = tl + .55 - .085 * ordem * d; k = 0 if q <= 0 else .05 + q / (1.25 * d)
        else: k = 0 if q <= 0 else .03 * abs(S(q * 24)) if q < .16 else .03 + (q - .16) / .62
        if k <= 0: continue
        if k >= 1: x_.scale = (0, 0, 0); continue
        g_ = suaviza(k / .5) if k < .5 else 1; v_ = base + (T1 - base) * g_
        if k > .5: v_ = v_ + (H - v_) * suaviza((k - .5) / .5)
        lo = (v_ - L0) * (1 / s); x_.location = (lo.x, lo.y, lo.z); x_.rotation_euler = (0, .16 * S(tl * 9 + i), 0); isca.scale = (1, 1, 1) if n0 - n1 < 4 or ordem % 3 == 0 else (0, 0, 0)  # muitas de uma vez: uma etiqueta a cada três
        if usa < len(r.linhas): liga(r.linhas[usa], v_ + V((0, -.03 * s, r.altos[i] * s)), f_, L0, s); usa += 1


hq_w = [1.0, 1.0]; wq_ = hq_w


def mexe_preco(o, r, tl, dt, d):
    """etiqueta que vira ('vira', na hora 'q'), cão atento, livro que aponta, segredo do cofre; devolve um giro a mais do corpo"""
    mov, m = o.get("mov", "fica"), r.mexe2
    if o["obj"] == "preco": k = mola(max(0, dt) * .62) if mov == "vira" else 0; m[0].rotation_euler = (0, .03 * S(tl * 3.1 + o["x"]), math.pi * k); (len(m) > 1 and setattr(m[1], "location", (lambda k: (-1.55 * k, 0, .33 + 1.30 * k))(.50 - .30 * suaviza(tl / d)))); return 0
    if o["obj"] == "cao":
        if o.get("estrago"): m[0].rotation_euler = (.05 * S(tl * 2.4), 0, 0); m[1].rotation_euler = (0, 0, .05 * S(tl * 2)); return 0
        a = suaviza((tl % 1.5) / .3) - suaviza((tl % 1.5 - .75) / .3); m[0].rotation_euler = (.05 * S(tl * 5), .05 * S(tl * 3), -.42 + .84 * a); m[1].rotation_euler = (0, .25 * S(tl * 13), 0); return 0
    if o["obj"] == "livro_1494": m[0].rotation_euler = (0, (-.10 + .10 * S(tl * 9)) if mov == "aponta" else .9 - .12 * S(tl * 3), 0); return .02 * S(tl * 4)
    m[0].rotation_euler = (0, 2.2 * S(tl * 3.2) if mov == "tranca" else 0, 0)
    return -.14 * S(dt * 9) if mov == "balanca" else 0  # ele nega de leve, sem afundar o pé


def vivos(p, c, tl, d, wq, hq, cam_x, ensaio, cam=None):
    """holofote, cabo, painel e plateia: dependem de onde o apresentador está neste quadro, por isso vêm depois dele"""
    L_ = sorted(((o, objs[0]) for o, objs in zip(p.get("coisas", []), c["coisas"]) if o["obj"] in MT.VIVOS), key=lambda x: {"holofote_vivo": 0, "cabo": 1, "painel_cem": 2, "plateia_viva": 3}.get(x[0]["obj"], 4))
    if not L_: return
    a = next(iter(p.get("atores", [])), None); b = bonecos.get(a["fig"]) if a else None
    X = dict(cam=cam and V((cam["pos"][0], -cam["pos"][2], cam["pos"][1])), alvo_mundo=b.raiz.matrix_basis @ V((0, 0, .75)) if b else None, segura=bool(a and a.get("toca")), tl=tl, d=d, wq=wq, hq=hq, cam_x=cam_x, fps=FPS, ip=PLANOS.index(p), chao_x=chao_x, comeco=tl < 1 / FPS - 1e-6, ensaio=ensaio, host=b, tam_host=a.get("tam", 1) if a else 1, host_x=chao_x(a.get("x", 540), a.get("prof", 0), wq) if a else 0,
             alvo=b.raiz.matrix_basis @ (b.quad.matrix_basis @ V((0, -.15, .17))) if b else None, pe=b.raiz.matrix_basis @ V((0, 0, 1.2)) if b else None, escala=b.E * a.get("tam", 1) if b else 1, base=None, tras=None, tras2=None, ponta=None)
    for o, r in L_:
        MT.ANIMA[o["obj"]](o, r, X)
        if o["obj"] == "holofote_vivo":
            X["base"] = r.mente["base"]; X["tras"], X["tras2"] = r.mente["tras"], r.mente["tras2"]
            if not ensaio: mancha(r.location.x, r.location.y, 0, .62 * r.scale[0])
        if o["obj"] == "cabo": X["ponta"] = r.mente["ponta"]
        if o["obj"] in CV.VIVOS and not ensaio and p["fundo"] != "tbf_ninho":
            for q in r.mente.get("sombra") or []: mancha(*q)


def coisa(o, objs, p, tl, d, wq, hq, zc, dist):
    if o["obj"] in MT.VIVOS: return
    if o["obj"] == "alasca_chao" and o.get("estrago") == 15: L_ = laje(p, wq, hq); objs[0].location = (L_[0], L_[1], 0); objs[0].scale = (L_[2],) * 3; objs[0].rotation_euler = (0, 0, 0); return
    if o["obj"] == "belgica" and o.get("estrago") == 15: return na_neve(o, objs[0], p, tl, d, wq, hq, next(l_[0] for c_, l_ in zip(p["coisas"], cena[PLANOS.index(p)]["coisas"]) if c_["obj"] == "alasca_chao"))
    if o["obj"] in ("vao_maior", "belgica") and o.get("estrago") == 14:  # o maior vão, vazio e aceso por 0,5 s; ela desce em cima dele, bate, para, e o que sobra fica aceso até o fim
        a_ = next(c_ for c_ in p["coisas"] if c_["obj"] == "texas"); st = a_.get("tam", 1) * hq / 3.1; xt, yt, zt = chao_x(a_["x"], 0, wq), -.4, zc + (960 - a_["y"]) / 1920 * hq; r = objs[0]
        if o["obj"] == "vao_maior": r.location = (xt, yt, zt); r.rotation_euler = (0, 0, .28); r.scale = (st,) * 3; return
        V_, s = O.mapas.M["belgica_sobra"], M_BEL * st; q0, q1 = .52, .80; k = max(0, min(1, (tl - q0) / (q1 - q0))); r.sobra.scale = (1, 1, 1) if tl > q1 + .10 else (0, 0, 0)
        if tl < q0: r.scale = (0, 0, 0); return
        c, v = math.cos(.28), math.sin(.28); m = tl - q1; j = 1 - k * k; ap = math.exp(-((tl - q1) / .045) ** 2); u_, w_ = V_["x"] * st, -(.036 * st + .05 * s) - .30 * j
        r.location = (xt + c * u_ - v * w_, yt + v * u_ + c * w_ + .02 * ap, zt + V_["y"] * st + .62 * hq * j + (.018 * hq * abs(S(m * 15)) * math.exp(-9 * m) if m > 0 else 0))
        r.rotation_euler = (0, -math.radians(V_["a"]) + .45 * j + (.05 * S(m * 30) * math.exp(-9 * m) if m > 0 else 0), .28); r.scale = (s * (1 + .05 * ap), s, s * (1 - .09 * ap)); return
    if o["obj"] == "alasca_chao": return deita(o, objs[0], p, tl, d, wq, hq)
    if o["obj"] == "belgica" and o.get("estrago") == 5: return pousa(o, objs[0], p, tl, d, wq, hq)
    if o["obj"] == "belgica" and o.get("estrago") in (7, 8): return viva(o, objs[0], p, tl, d, wq, hq)
    if o["obj"] == "vaos5": return cacos(o, objs[0], p, tl, d, wq, hq)
    if o["obj"] == "vao_maior":  # colado na mala do plano; aceso até ela tapar o vão
        a_ = next(c_ for c_ in p["coisas"] if c_["obj"] == "texas"); s = a_.get("tam", 1) * hq / 3.1; k = 1 if tl < .30 or int(tl / .09) % 2 else .0
        objs[0].location = (chao_x(a_["x"], a_.get("prof") or 0, wq), -.4 if a_.get("prof") is None else a_["prof"] * FUNDO_Y, zc + (960 - a_["y"]) / 1920 * hq if a_.get("prof") is None else .3 * s); objs[0].rotation_euler = (0, 0, .28); objs[0].scale = (s, s, s); return
    if o["obj"] == "bola_neve" and o.get("mov") in ("cruza_dir", "cruza_esq", "vem"):  # jogada: 'cruza_dir' sai de (x, y) e cai do outro lado da linha; 'vem' nasce lá no fundo e bate em (x, y)
        s = o.get("tam", 1) * hq / 3.1; perto = (chao_x(o["x"], 0, wq), -.34, zc + (960 - o["y"]) / 1920 * hq); lx = 3 * (o.get("rumo") or 110); longe = (chao_x(540 + lx, o.get("prof") or .5, wq), (o.get("prof") or .5) * FUNDO_Y, .1 if o["mov"] == "cruza_dir" else .75)
        a_, b_ = (perto, longe) if o["mov"] == "cruza_dir" else (longe, perto); P_ = O.ES.anima_bola(objs[0], tl, d, o["mov"], o.get("q", 0), o.get("ate", 1), s, a_, b_, (.10 if o["mov"] != "cruza_dir" or o["y"] < 800 else .30) * hq)
        if o["mov"] == "cruza_esq": P_ = O.ES.anima_bola(objs[0], tl, d, "vem", o.get("q", 0), o.get("ate", 1), s, (chao_x(540 + lx, .1, wq), .2, zc + .12 * hq), (perto[0], -dist * .55, perto[2]), .03 * hq)  # sai da pata do urso e passa rente à câmera
        if tl < o.get("q", 0) * d and o["mov"] != "cruza_dir": objs[0].scale = (0, 0, 0); return
        objs[0].location = tuple(P_); objs[0].rotation_euler = (0, 0, 0); objs[0].scale = (s, s, s); mancha(P_[0], P_[1], max(0, P_[2] - .2 * s), .5 * s); return
    if o["obj"] in MUNDOS: objs[0].location = (0, 0, 0); objs[0].scale = (1, 1, 1); {"veados": O.VE, "maquina_cola": O.MC, "tunel": O.TU}[o["obj"]].anima(objs[0], tl, d); return
    if o["obj"] == "neve_dobra":  # o monte cresce e o mundo encolhe; precisa de 'cam_livre' (o placar acompanha a câmera)
        c_ = p.get("cam_livre") or [0, 0, 1, hq, 8, 0]; h_ = c_[3]; f_ = p.get("cam_fim") or c_; kc = max(0, min(1, tl / d)); hc, zc_, xc_ = (c_[i] + (f_[i] - c_[i]) * kc for i in (3, 2, 0)); az_, el_ = math.radians(c_[5]), math.radians(c_[4]); objs[0].location = (0, 0, 0); objs[0].scale = (1, 1, 1)
        O.DB.anima(objs[0], tl, d, o.get("q", 0), o.get("ate", 1), o.get("tam", 1) * .225 * h_, zc_ + .315 * hc, az_, el_, 2 * (o.get("prof") or .31), hc / 3.9, bool((o.get("estrago") or 0) & 4), xc_); return
    if o["obj"] in ("maquina_moeda", "centavo", "tomada"):
        s = o.get("tam", 1) * hq / 3.1; pr_ = o.get("prof") or 0; x, y, z = chao_x(o["x"], pr_, wq), pr_ * FUNDO_Y, .3 * s; r = objs[0]; mov, q_, g_ = o.get("mov", "fica"), o.get("q", 0), 0
        if o["obj"] == "maquina_moeda": dx, g_ = O.MQ.anima_maquina(r, mov, tl, d, q_, o.get("ate", 1), o.get("estrago") or 0); x += dx * s
        elif o["obj"] == "centavo":
            dz, g_ = O.MQ.anima_centavo(r, mov, tl, d, q_); z += dz * s; c_ = tl - q_ * d
            if mov == "cai": z += max(0, 1 - max(0, c_) / .28) ** 1 * 1.1 * hq if c_ < .28 else .06 * hq * abs(S((c_ - .28) * 14)) * math.exp(-7 * (c_ - .28))
            if mov == "vem": k = suaviza(tl / d * 1.2); y = 3.2 * (1 - k) + y * k; z += .04 * s * abs(S(tl * 10))
            if mov == "surge": s *= back(c_) if c_ > 0 else 0
        else:  # o plugue sai da tomada na hora q, num tranco
            c_ = tl - q_ * d; k = 0 if mov == "fica" else 1 if mov == "aberta" else suaviza(c_ / .12); t_ = S(tl * 38) * .008 if mov != "fica" and k == 0 else 0; r.mexe2[0].location = (.0 + t_, -.10 - .24 * k, -.09 + .16 * k); r.mexe2[0].rotation_euler = (.5 * k, 0, .2 * k)
            if mov == "solta": r.mexe2[0].location = (-.62, -.30, -.215); r.mexe2[0].rotation_euler = (1.2, .2, 1.1)  # largado no chão, longe da tomada
        r.location = (x, y, z); r.rotation_euler = (0, g_, math.radians(o.get("rumo") or 0)); r.scale = (s, s, s); mancha(x, y, 0, .62 * s); return
    if o["obj"] in ("porteiro", "pensamento", "batente"):
        s = o.get("tam", 1) * hq / 3.1; pr_ = o.get("prof") or 0; x, y, z = chao_x(o["x"], pr_, wq), pr_ * FUNDO_Y, .3 * s; r = objs[0]; mov, q_, g_ = o.get("mov", "fica"), o.get("q", 0), 0
        if o["obj"] == "batente": pass
        elif o["obj"] == "porteiro":
            dz, g_ = O.PT.anima_porteiro(r, mov, tl, d, q_); z += dz * s
            if mov == "surge": z -= (1 - mola(max(0, tl - q_ * d))) * .7 * s
        else:  # flutua em cima da cabeça do 1º ator e anda com ele; 'bate' = na hora q bate na parede de cima, cai e quica
            y -= .46 * (mov == "fica" and pr_ == 0); a_ = p["atores"][min(o.get("estrago") or 0, len(p["atores"]) - 1)] if p["atores"] and mov != "fica" else None; c_ = tl - q_ * d; t_ = min(tl, q_ * d) if mov == "bate" else tl; am = a_.get("mov", "fica") if a_ else "fica"
            if a_ and mov != "preso": ve = min(300, 640 / d) * (-1 if am.endswith("_esq") else 1) if am.startswith("anda") else 0; x, y = chao_x(a_.get("x", 540) + (t_ - d / 2) * ve, a_.get("prof") or 0, wq), (a_.get("prof") or 0) * FUNDO_Y
            z = (o.get("y", 0) if 0 < o.get("y", 0) < 400 else 134 + 31 * s) / 100; g_ = .05 * S(tl * 5); z += .03 * S(tl * 4.2); achata = 1
            if mov == "surge": s *= back(c_) if c_ > 0 else 0
            if mov == "bate" and c_ > 0:  # pancada: achata na verga, escorrega e vai ao chão
                achata = 1 - .45 * math.exp(-c_ / .07); cai = max(0, c_ - .10); ch = .24 * s; alto = z; z = max(ch, alto - 4.9 * cai * cai * 1.5); tq = math.sqrt(max(0, (alto - ch) / 7.35)); z += .16 * abs(S((cai - tq) * 9)) * math.exp(-5 * (cai - tq)) if cai > tq else 0; x -= (1 if ve >= 0 else -1) * min(.55, .9 * cai); g_ = -1.15 * (1 if ve >= 0 else -1) * min(1, cai / .45); r.mexe2[1].scale = (0, 0, 0)
            if mov == "preso":  # na hora 'q' o porteiro arranca o balão e fica com ele na luva erguida
                g0 = next((c__ for c__ in p["coisas"] if c__["obj"] == "porteiro"), None); sp = g0.get("tam", 1) * hq / 3.1; pp = g0.get("prof") or 0; a0 = math.radians(g0.get("rumo") or 0); kx, ky = .30 * sp, -.20 * sp; L_ = (chao_x(g0["x"], pp, wq) + kx * math.cos(a0) - ky * S(a0), pp * FUNDO_Y + kx * S(a0) + ky * math.cos(a0), .3 * sp + .17 * sp + .16 * s)
                k = suaviza(c_ / .16) if c_ > 0 else 0; k = 1 if q_ == 0 else k; x0, y0 = chao_x(o["x"], pr_, wq), pr_ * FUNDO_Y; x, y, z = x0 + (L_[0] - x0) * k, y0 + (L_[1] - y0) * k, z + (L_[2] - z) * k; achata = 1 - .25 * math.exp(-((c_ - .1) / .08) ** 2)
            r.mexe2[0].scale = (achata, 1, 1 + .35 * (1 - achata))
            if mov == "espreme": k = math.exp(-((tl - q_ * d) / .28) ** 2); z -= .42 * k; r.mexe2[0].scale = (1 + .25 * k, 1, 1 - .38 * k)  # abaixa e se aperta para passar
        r.location = (x, y, z); r.rotation_euler = (0, g_, math.radians(o.get("rumo") or 0)); r.scale = (s, s, s)
        if o["obj"] == "porteiro": mancha(x, y, 0, .5 * s)
        return
    if o["obj"] == "urso":
        s = o.get("tam", 1) * hq / 3.1; x, y = chao_x(o["x"], o.get("prof") or 0, wq), (o.get("prof") or 0) * FUNDO_Y; dz, g_ = O.ES.anima_urso(objs[0], o.get("mov", "fica"), tl, d, o.get("q", 0), o.get("ate", 1)); z = .3 * s
        if o.get("mov") == "sobe": z -= (1 - mola(max(0, tl - o.get("q", 0) * d))) * .66 * s
        if o.get("mov") == "vem": k = min(1, tl / d); x += (1 - k) * .5 * wq; z += .03 * s * abs(S(tl * 9)); g_ += .07 * S(tl * 9)
        objs[0].location = (x, y, z + dz * s); objs[0].rotation_euler = (0, g_, math.radians(o.get("rumo") or 0)); objs[0].scale = (s, s, s); mancha(x, y, 0, .62 * s); return
    lm_ = getattr(objs[0], "lm", None)
    if lm_: faixa_lua(o, objs[0], p, tl, d); o = {**o, "q": 0, "ate": 1}
    t0 = o.get("q", 0) * d; dt = tl - t0; fim = o.get("ate", 1) * d
    pe_ = getattr(objs[0], "partes", None)  # só peça encomendada tem
    if o["obj"] in ("porta", "cofre", "compras") or o.get("mov") == "vira" or (pe_ is not None and o.get("mov") in ("abre", "fecha")) or (o["obj"] in FN.FEITOS and o.get("mov") != "surge"): dt = max(0, dt)  # a porta já está lá, fechada; 'q' é a hora em que ela abre
    if dt < -.001 or (o.get("ate", 1) < 1 and tl > fim): return
    u = min(1, dt / max(.1, fim - t0)); s = o.get("tam", 1) * hq / 3.1; gira = math.radians(o.get("gira", 0)); yaw = .28; mov = o.get("mov", "fica")
    if o.get("prof") is not None: x, y, z = chao_x(o["x"], o["prof"], wq), o["prof"] * FUNDO_Y, .3 * s
    else:
        x, z, y = (o["x"] - 540) / 1080 * wq, zc + (960 - o["y"]) / 1920 * hq, (.9 if o.get("atras") else -.22 if mov == "espreme" else -.58 if mov == "encaixa" else -.4)
        # no 3D objeto parado no ar parece solto: sem movimento de voo ele pousa no chão, ao lado dos atores
        no_ar = o.get("obj") in ("etiqueta_fio", "sol", "lua", "nuvem", "planeta", "estrela", "fumaca", "lampada_ideia", "lampada", "coracao", "gota") or (o["obj"] == "belgica" and o.get("cor"))
        if mov in ("fica", "surge", "treme", "cresce", "balanca", "gira") + (() if no_ar else ("flutua",)) and p["quadro"] in ("corpo", "geral") and o["obj"] not in ("estouro", "etiqueta_fio", "nota100") and not (lm_ and .6 * s > wq): z = .3 * s; y = .5
        if o["obj"] == "nota100": y = -.12; gira += .02 * S(tl * 2.7)  # nas duas mãos de quem segura, na altura do peito
        if lm_ and .6 * s > wq and p["quadro"] in ("corpo", "geral"): y = .6  # Lua maior que o quadro: fica onde 'y' manda (plano rasante) e não pousa no chão
    if o["obj"] == "alasca" and o.get("prof") is not None: z -= .055 * s  # a ponta das ilhas afunda na neve: senão ele flutua
    wl = wq * (1 + (o.get("prof") or 0) * 1.1) if NOVO(p["fundo"]) else wq  # no fundo o quadro é mais largo
    if o["obj"] == "preco" and (any(a.get("dispara") for a in p.get("atores", [])) or any(q_["obj"] == "preco" and q_.get("mov") == "cresce" for q_ in p["coisas"])): wl /= min(1, p.get("zoom") or 1)  # fila de placas: vale a largura que a câmera mostra
    meia = {"onda": .1, "corte_lasanha": .50, "carrossel": .90, "pontos": .52}[o["obj"]] if o["obj"] in ("onda", "corte_lasanha", "carrossel", "pontos") else .39 if o["obj"] == "alasca" else .52 if o["obj"] == "conta_72" else .34
    x = max(-wl / 2 + meia * s, min(wl / 2 - meia * s, x)) if mov not in ("cruza_dir", "cruza_esq") and 2 * meia * s < wl else x  # inteiro dentro do quadro
    if o["obj"] == "etiqueta_fio" and mov == "tranco": x += cabo_de_guerra(tl / d)
    if o["obj"] == "compras" and o.get("estrago") == 1 and p is PLANOS[0]: x += .040 * S(tl * 17); gira += .030 * S(tl * 17 + .8)  # a linha puxa e o carrinho chacoalha
    if o["obj"] in ("prateleira", "sombra_alasca"): x = chao_x(o["x"], .9, wq); y = 4.86 if o["obj"] == "prateleira" else 5.02; z = 2.15 if o["obj"] == "prateleira" else 1.9  # presos na parede
    if o["obj"] == "alasca": x -= .176 * s  # o Panhandle puxa o contorno para a direita: centra pelo desenho inteiro
    chao = z <= .3 * s + .01; mesa = FN.BANCADA.get(p["fundo"], 0) if o["obj"] in FN.FEITOS and o["obj"] != "onda" and o.get("prof") is not None else 0
    if o["obj"] in FN.FEITOS: yaw = math.radians(o.get("rumo") or 0); z += mesa + (o["y"] == 1400 and mov == "flutua") * .12; dx_, dg_ = FN.anima(o, objs[0], tl, d); x += dx_ * s; gira += dg_; mov = "fica" if mov in ("abre", "aberta", "fecha", "treme", "gira", "escorrega", "acende", "encaixa", "entra", "volta", "balanca", "sobe") else mov
    if o["obj"] in FN.FEITOS and (o["obj"] == "onda" or o["y"] != 1400): z = zc + (960 - o["y"]) / 1920 * hq
    if o.get("rumo") is not None and o["obj"] == "mamute": yaw = math.radians(o["rumo"])
    if o["obj"] in ("teia", "mourao", "arbusto", "cartaz", "porta", "relogio_vida", "estouro", "pegada", "calendario", "placa", "cofre", "preco", "conta_72", "cracha", "nota100", "livro_1494", "compras", "cao", "etiqueta_fio", "placa_dia", "bandeira_eua") or (o["obj"] == "mamute_velho" and mov in ("ataca", "bufa")): yaw = math.radians(o.get("rumo", 0))
    if pe_ is not None: yaw += math.radians(o.get("rumo") or 0); EN.anima(objs[0], mov, tl, dt, d)
    bate = [.10, .32, .54, .76]  # pancadas do outro lado: a folha salta e a luz vaza
    if mov == "pancada": k = sum(math.exp(-7 * (tl - q * d)) * (1 if tl >= q * d else 0) for q in bate); x += S(tl * 70) * .006 * s * k * .3
    if mov == "arromba" and o.get("estrago") == 19:  # três pancadas cada vez mais fortes: a porta salta no batente, estufa e solta poeira; na hora 'q' ela abre como a 'abre'
        pn_ = pancadas(p, tl); r_ = objs[0]
        if pn_:
            x += S(tl * 74) * .010 * s * pn_[0]; gira += .030 * S(tl * 58) * pn_[0]
            for a_, k in zip(r_.amassos, pn_[1]): a_.scale = (1, max(1e-3, k * (1.15 + .9 * pn_[0])), 1) if k > .01 else (0, 0, 0)
        else:
            for a_ in r_.amassos: a_.scale = (1, 1.15, 1) if tl < AMASSO_ATE else (0, 0, 0)  # a folha abre estufada; depois ela fica de costas e o calombo não se vê
        for i, v in enumerate(r_.mexe2):
            t_ = (tl - PANCADAS[i // 14]) / .25; j_ = i % 14; f_ = (i * 9 % 14) / 14; lado = -1 if j_ % 2 else 1
            if not 0 < t_ < 1 or not pn_: v.scale = (0, 0, 0); continue
            a_ = 1 - (1 - t_) ** 2; topo = j_ > 9; x0_, z0_ = ((f_ - .5) * .30, .29) if topo else (lado * .135, -.24 + .50 * f_)
            v.location = (x0_ + (0 if topo else lado * .13 * a_), -.07 - .16 * a_, z0_ + (.07 * a_ if topo else .03 * a_)); e_ = (.016 + .018 * (i * 5 % 14) / 14) * (.8 + .25 * (i // 14)) * (.6 + .7 * a_) * math.sin(math.pi * (.12 + .88 * t_)) ** .7; v.scale = (e_,) * 3
    if o["obj"] == "estouro" and p["quadro"] in ("geral", "corpo"): x += miolo(p, hq, wq)
    if o["obj"] == "estouro": k = min((tl - q * d for q in bate if tl >= q * d), default=9); s *= back(k + .03) * (1 if k < .3 else max(0, 1 - (k - .3) * 6)); gira = .1 * S(tl * 3)
    arr = next((c_ for c_ in p.get("coisas", []) if c_.get("mov") == "arromba" and c_.get("estrago") != 19), None)  # três pancadas cada vez mais fortes: a porta treme, estufa e entorta; na hora 'q' ela arrebenta
    if arr:
        TB = (.03, .38, .555); soma = sum((.55 + .4 * i) * math.exp(-6.5 * (tl - q * d)) * (tl >= q * d) for i, q in enumerate(TB)); feitas = [suaviza((tl - q * d) / .07) for q in TB]
        if o["obj"] == "porta":
            x += S(tl * 74) * .012 * s * soma; gira += .045 * S(tl * 58) * soma + .018 * sum(feitas)
            for a_, k in zip(getattr(objs[0], "amassos", []), feitas): a_.scale = (1, max(1e-3, k * (1 + .5 * soma)), 1) if k > .01 else (0, 0, 0)
        if o["obj"] == "sombra_alasca": k = sum((.22, .30, .48)[i] * suaviza((tl - q * d) / .22) for i, q in enumerate(TB)); s *= max(.02, k) if tl < arr["q"] * d + .1 else 0
        for i, x_ in enumerate(getattr(objs[0], "cai", [])):  # cada pancada derruba uma coisa; as outras pulam na tábua
            t_ = tl - TB[i] * d - .03; x0_ = (.20, -.03, -.21)[i]; h_ = (z - .02) / s
            if t_ < 0: x_.location = (x0_, -.01, .015 + .05 * soma * abs(S(tl * 30 + i))); x_.rotation_euler = (0, .16 * soma * S(tl * 33 + i), 0)
            else: x_.location = (x0_ + .10 * t_ * (1, -.6, -.4)[i], -.01 - .55 * min(t_, .7), max(-h_ + .05, .015 + (.9 * t_ - 4.9 * t_ * t_) / s)); x_.rotation_euler = (1.5 * t_ * 3, (3.4, -2.6, -4)[i] * t_, 0)
    nu_ = getattr(objs[0], "numero", None)
    if nu_: k = sum(math.exp(-4 * (tl - q * d)) * (tl >= q * d) for q in bate) if mov == "pancada" else 0; nu_.rotation_euler = (0, .17 * k * S(tl * 26), 0)  # a placa do número chacoalha a cada pancada
    junto = suaviza(min(1, tl / d) / .92)  # 'abre_junto': a porta anda com o ponteiro da 'volta' (causa e efeito no mesmo quadro)
    tv = getattr(objs[0], "trava", None)
    if tv:  # a tranca: 'tranca' bate no quadro 0 e o cadeado balança; ao abrir, cai no chão
        b_ = -.30 if mov == "aberta" else 0
        if mov == "abre": b_ = -min(.62, 2.2 * dt * dt)
        if mov == "abre_junto": k = max(0, tl - .06 * d); b_ = -min(.62, 2.2 * k * k)
        tv.location = (0, 0, b_ + (.035 * math.exp(-9 * tl) * abs(math.cos(16 * tl)) if mov == "tranca" else 0)); tv.scale = (0, 0, 0) if b_ <= -.6 or mov == "aberta" else (1, 1, 1)
        k = sum(math.exp(-6 * (tl - q * d)) * (tl >= q * d) for q in bate) if mov == "pancada" else 1.6 * math.exp(-1.6 * tl) if mov == "tranca" else .5 if mov == "treme" else .12; objs[0].cadeado.rotation_euler = (0, .42 * k * S(tl * 13 + 1.2), 0)
    ch_ = getattr(objs[0], "chave", None)
    if ch_: q_ = dt * 1.5; ch_.rotation_euler = (2 * math.pi * .5 * (int(q_) + suaviza((q_ - int(q_)) / .72)) if mov == "corda" else .4, 0, 0)  # meia volta, pausa, meia volta
    fl = getattr(objs[0], "folha", None)
    if fl: fl.rotation_euler = (0, 0, -1.95 if mov == "aberta" else (-1.95 * mola(dt * .55) if dt > 0 or not pancadas(p, tl) else -.13 * min(1.2, pancadas(p, tl)[0])) if mov == "abre" or (mov == "arromba" and o.get("estrago") == 19) else (-2.0 * mola(dt * .8) if tl >= t0 else -.10 * min(1.3, soma) - .03 * sum(feitas)) if mov == "arromba" else -1.95 * suaviza((junto - .12) / .88) if mov == "abre_junto" else -1.95 * (1 - (lambda u_: .45 * u_ + .55 * u_ * u_)(min(1, dt / (.60 * d)))) - .06 * abs(S((tl - .60 * d) * 16)) * math.exp(-9 * (tl - .60 * d)) * (tl > .60 * d) if mov == "fecha" and o["obj"] == "cofre" and not o.get("q") else -1.95 * (1 - min(1, dt / .42) ** 2) - (.10 * abs(S((dt - .42) * 16)) * math.exp(-9 * (dt - .42)) if dt > .42 else 0) if mov == "fecha" else -(.92 * suaviza(dt / (d * .70)) + .05 * S(tl * 23) * min(1, dt * 6)) if mov == "fresta" and o["obj"] == "cofre" else (-(.045 * abs(S(tl * 33)) * min(1, tl * 8)) if tl < TRANCO * d else -ABRE * porta_arco(tl - TRANCO * d)) if mov == "tranco" else -.8 * mola(dt * .8) if mov == "fresta" else -.2 * min(1.2, k) if mov == "pancada" else 0)
    if o["obj"] == "porta" and o.get("estrago") == 10: b_ = (tl * 3.6) % 1; fl.rotation_euler = (0, 0, -.045 - .075 * math.exp(-((b_ - .56) / .11) ** 2))
    if o["obj"] == "porta" and o.get("estrago") == 8: q_ = objs[0].mexe2[0]; q_.location = (.133 + .006 * S(tl * 31), -.034, .137 + .010 * abs(S(tl * 9))); q_.rotation_euler = (0, .10 * S(tl * 23), 0)  # ela sacode a porta, furiosa, do lado de fora
    fc = getattr(objs[0], "facho", None)
    if fl and fc: k = max(0, min(1, -fl.rotation_euler[2] / 1.2)); fc.scale = (1, k, 1) if k > .02 else (0, 0, 0)  # a luz no chão só existe com a porta aberta
    if mov == "vem": k = suaviza(dt / (.24 if arr else .5)) if o["obj"] == "alasca" else suaviza(u * 1.15); y = 4.5 * (1 - k) + y * k; z += abs(S(dt * 7)) * .02 * s; gira += S(dt * 7) * .035
    mx = getattr(objs[0], "mexe", None)
    if mx:  # mamute: respira parado, bufa (cabeça e tromba), ataca (corre para a câmera com a cabeça baixa e termina de tromba erguida)
        cb, tb, pas = .03 * S(tl * 2.1), .12 * S(tl * 2.1 + .6), [0] * 4
        if mov == "bufa": k = abs(S(tl * 7)); cb = .16 * k + .05 * S(tl * 31); tb = -.5 * k + .1 * S(tl * 23)
        if mov == "bufa" and "medalha" in mx: tb = -1.75 * suaviza(tl / .25) + .16 * S(tl * 17); cb = -.3 * suaviza(tl / .25) + .05 * S(tl * 31); pas = [-.75 * abs(S(tl * 6)), 0, 0, 0]  # barre de tromba erguida e pisa forte
        if mov == "ataca":
            y0 = o.get("de", 1.0) * FUNDO_Y; k = suaviza(dt / (d - t0) / .78); y = y0 * (1 - k) + y * k; f = 9.5 * dt; v = 1 - suaviza((dt / (d - t0) - .66) / .16)
            pas = [.62 * S(f) * v, .62 * S(f + 2.6) * v, .62 * S(f + math.pi) * v, .62 * S(f + math.pi + 2.6) * v]; z += abs(S(f)) * .055 * s * v; gira += S(f) * .05 * v; g2 = suaviza((dt / (d - t0) - .72) / .17); cb = (.08 if "medalha" in mx else .34) * v - .42 * g2 + .06 * S(tl * 27) * g2; tb = (-.75 if "medalha" in mx else -.35) * v - 1.75 * g2 + .18 * S(tl * 17) * g2
        if mov == "vem": pas = [.4 * S(dt * 7 + q) * (1 - suaviza((u - .75) / .2)) for q in (0, 2.6, math.pi, 5.7)]
        mx["cabeca"].rotation_euler = (cb, 0, .05 * S(tl * 1.7)); mx["tromba"].rotation_euler = (tb * (1 if mov in ("ataca", "bufa") or "medalha" not in mx else .25), -1.0 * min(1, max(0, -tb / 1.5)) if "medalha" in mx else 0, .06 * S(tl * 2.7))
        for pa, a in zip(mx["patas"], pas): pa.rotation_euler = (a, 0, 0)
        if "medalha" in mx: k = 1 if mov in ("ataca", "bufa", "vem", "treme") else .3; mx["medalha"].rotation_euler = (.16 * k * S(tl * 8.5), .2 * k * S(tl * 6.1 + 1), 0)
    vd = getattr(objs[0], "vida", None)
    if vd: k = mola(max(0, tl - .38 * d) * 1.4); vd[0].scale = (max(1e-4, k), 1, 1); vd[1].rotation_euler = (0, vd[2] * k, 0)  # o tranco do ponteiro na hora do 'moves'
    ps_ = getattr(objs[0], "presas", None)
    if ps_: k = back(tl - .10 * d) if tl > .10 * d else 0; ps_.scale = (1, max(1e-3, k), 1) if k > 0 else (0, 0, 0)
    rs = getattr(objs[0], "risco", None)
    if rs: k = suaviza((tl - .3 * d) / .22); rs.scale = (1, 1, max(1e-3, k))
    pcs = getattr(objs[0], "pecas", None)
    if pcs and o["obj"] in ("compras", "conta_72"): pecas_preco(o, objs[0], pcs, p, tl, dt, d, x, s, y, z); pcs = None
    if o["obj"] in ("preco", "cao", "livro_1494", "cofre"): gira += mexe_preco(o, objs[0], tl, dt, d)
    if pcs:  # países entrando na mala: de 'de' até 'andou', um atrás do outro; o último entra com 85% do plano
        a0, a1 = (1 if mov == "esvazia" else o.get("de", 1) if o.get("de", 1) < 1 else 0), (1 if o.get("andou") is None else o["andou"]); n0, n1 = round(a0 * len(pcs)), round(a1 * len(pcs))
        falados = (p.get('trecho') or '').lower(); ditos = sorted((i for i, q in enumerate(getattr(objs[0], 'nomes', None) or []) if q in falados), key=lambda i: falados.index(objs[0].nomes[i])) if mov == 'enche' and not any(c_.get('mov') == 'entra' for c_ in p['coisas']) else []  # país citado entra na hora do nome, grande
        ip_ = PLANOS.index(p); prox = ' '.join((q.get('trecho') or '').lower() for q in PLANOS[ip_ + 1:ip_ + 3]); proximos = [i for i, q in enumerate(getattr(objs[0], 'nomes', None) or []) if q in prox and i >= n0 and i not in ditos] if mov == 'enche' else []  # quem vai ser chamado no plano seguinte ainda não entrou
        antes_ = ' '.join((q.get('trecho') or '').lower() for q in PLANOS[max(0, ip_ - 2):ip_]); passados = [i for i, q in enumerate(getattr(objs[0], 'nomes', None) or []) if q in antes_ and i >= n0 and i not in ditos] if mov == 'enche' and ditos else []  # quem já foi chamado continua dentro
        for i, x_ in enumerate(pcs):
            k = 1 if i in passados else 0 if i in proximos else (tl + p['t'] + .16 - max(p['t'] + .22, hora_dita(p, objs[0].nomes[i]))) / .24 if i in ditos else 1 - (dt - (.05 + .8 * (n0 - i) / max(1, n0 - n1)) * d) / .3 if i >= n1 and mov == "esvazia" else 1 if i < n0 else 0 if i >= n1 else (dt - .06 * d) / (.42 * d) if len(pcs) == 1 and mov == "enche" else (dt - (.06 + .70 * (i - n0) / max(1, n1 - n0)) * d + (.34 if p is PLANOS[0] else 0)) / .26 if mov == "enche" else 1
            if i == n0 and n1 - n0 == 1 and mov == "enche" and "click" in falados: k = (dt + .10) / .20  # a última peça já vem descendo no corte e assenta junto com o "Click"
            if k <= 0 or (mov == "esvazia" and i >= n0): x_.scale = (0, 0, 0); continue
            j = 1 - suaviza(k); b_ = x_.location; y_ = pecas0[id(x_)]; x_.location = (y_[0] + (.10 if i in ditos else .10) * j, y_[1] - .25 * j, y_[2] + .55 * j); x_.scale = (1 + (1.3 if i in ditos else .3) * j,) * 3; x_.rotation_euler = (0, math.radians(115) * j if len(pcs) == 1 else .7 * j * (1 if i % 2 else -1), 0)  # o Texas cai em pé e gira até caber no Alasca
    if o["obj"] == "texas" and o.get("estrago"): x, y, z = deitada(o, s, wq)
    if o["obj"] == "texas" and mov == "enche" and "ditos" in locals() and ditos:  # estufa a cada país que entra
        for i in ditos: q_ = tl + p["t"] - hora_dita(p, objs[0].nomes[i]) - .10; s *= 1 + (.055 * math.exp(-5.5 * q_) * math.cos(19 * q_) if q_ > 0 else 0)
        z = .3 * s
    alvo_d = next((c_ for c_ in p["coisas"] if c_["obj"] == "texas" and c_.get("estrago") == 1), None) if mov == "entra" else None
    if alvo_d:  # visto de cima, em tamanho de verdade: bate na borda de comprido, vira de lado na palavra e assenta no lugar dele
        pc = next(q for q in O.mapas.M["pecas"] if q["n"].lower() == (o.get("rotulo") or "").rstrip(".").lower()); st = alvo_d.get("tam", 1) * hq / 3.1; xt, yt, zt = deitada(alvo_d, st, wq); mx_, my_, lx_, ly_ = O.mapas.meio(pc["m"]); s = st / (.56 / max(lx_, ly_)); hs = hora_dita(p, "sideways") - p["t"]
        a_ = suaviza((tl - hs + .12) / .22); k = suaviza((tl - hs - .10) / .20); ba = math.exp(-((tl - .16) / .06) ** 2) + math.exp(-((tl - .42) / .06) ** 2)
        x, y, z = xt + mx_ * st, yt + (my_ - .03 * (1 - k)) * st - .02 * st * ba, zt + (.024 + .14 * (1 - k)) * st - .075 * st * ba; g_ = math.radians(pc["g"]); g_ = (g_ + math.pi) % W2 - math.pi; objs[0].location = (x, y, z); objs[0].scale = (s, s, s); objs[0].rotation_euler = (-math.pi / 2, 0, g_ * a_ + (1 - a_) * .10 * S(tl * 23)); return
    if mov == "entra":  # um país só: bate na mala, vira de lado e entra no lugar dele, no tamanho de verdade
        alvo = next((c_ for c_ in p["coisas"] if c_["obj"] == "texas"), None); pc = next((q for q in O.mapas.M["pecas"] if q["n"].lower() == (o.get("rotulo") or "").rstrip(".").lower()), None); q_ = tl / d
        x += .085 * hq * math.exp(-((q_ - .16) / .07) ** 2)
        if alvo and pc:
            st, pt_ = alvo.get("tam", 1) * hq / 3.1, alvo.get("prof") or 0; wt = wq * (1 + pt_ * 1.1); xt = max(-wt / 2 + .34 * st, min(wt / 2 - .34 * st, chao_x(alvo["x"], pt_, wq))) if .68 * st < wt else chao_x(alvo["x"], pt_, wq)
            mx_, my_, lx_, ly_ = O.mapas.meio(pc["m"]); e_ = .56 / max(lx_, ly_); k = suaviza((q_ - .50) / .26); a_ = suaviza((q_ - .26) / .16)
            gira += (-math.radians(pc["g"]) if abs(pc["g"]) > 25 else math.radians(90)) * a_; x += (xt + mx_ * st - x) * k; y += (pt_ * FUNDO_Y - .05 * st - y) * k; z += (.3 * st + my_ * st - z) * k + .12 * hq * math.sin(math.pi * k); s *= 1 + (st / e_ / s - 1) * k
    ag_ = getattr(objs[0], "agasalho", None)
    if ag_: a_ = hora_dita(p, "pack"); k = max(0, min(1, (tl + p["t"] - a_) / max(.2, hora_dita(p, "coat") - a_))); j = 1 - k * k; ag_.location = (0, 0, 1.9 * j); ag_.scale = (1, 1, 1) if k > 0 else (0, 0, 0); objs[0].sobra.scale = (0, 0, 0) if k >= 1 else (1, 1, 1)
    alvo = next((c_ for c_ in p["coisas"] if c_["obj"] in ("alasca", "texas")), None) if mov == "encaixa" and o.get("estrago") in (3, 4) else None
    if alvo:
        st = alvo.get("tam", 1) * hq / 3.1; em_q = alvo.get("prof") is not None
        xt, yt = chao_x(alvo["x"], alvo.get("prof") or 0, wq), alvo["prof"] * FUNDO_Y if em_q else -.4; zt = .3 * st if em_q else zc + (960 - alvo["y"]) / 1920 * hq
    if alvo and o["estrago"] == 3:  # vestida, ela pula para dentro da parte livre do Alasca e se acomoda; o tamanho é o de verdade
        zt -= .055 * st; xt -= .176 * st; e_ = .60 / .98; q_ = tl + p["t"] - hora_dita(p, "coat") - .14; k = suaviza(q_ / .40); mg = max(0, q_ - .40)
        x += (S(tl * 41) * .7 + S(tl * 63 + 1) * .3) * .004 * hq * (1 - k); gira += S(tl * 37) * .02 * (1 - k)
        x += (xt + .083 * e_ * st - x) * k; y += (yt - .10 * s - y) * k; z += (zt - .150 * e_ * st - z) * k + .20 * hq * math.sin(math.pi * k); gira += -.10 * math.sin(math.pi * k) + (.15 * S(mg * 17) * math.exp(-4.5 * mg) if mg > 0 else 0); s *= 1 + (.07 * S(mg * 21) * math.exp(-6 * mg) if mg > 0 else 0)
    elif alvo:  # a peça tenta um vão só, o maior: primeiro o vão vazio e aceso (0,3 s), depois ela chega, aperta, e o que sobra pisca em ciano; 'q' = 0,3 em diante. Com alguém empurrando: gira no "Turn", bate no "Push"
        sb = objs[0].sobra; sb.scale = (0, 0, 0)
        if p.get("atores"): z += o.get("andou") or 0; k = suaviza(tl / .22); q_ = tl - (hora_dita(p, "push") - p["t"]); gira += math.radians(-40 + 65 * k + (50 * suaviza((q_ - .16) / .16) if q_ > 0 else 0)); x += .11 * hq * (math.exp(-((q_ - .07) / .055) ** 2)) - .02 * hq * (1 - k)
        else:
            V_ = O.mapas.M["belgica_sobra"]; tc = .72; k = suaviza((tl - .32) / .32); s = s if tl > .32 else 0; xt += V_["x"] * st; zt += V_["y"] * st; yt -= .036 * st + .05 * s
            ap = math.exp(-((tl - tc) / .05) ** 2); x, y, z = xt - .10 * hq * (1 - k), yt - .22 * (1 - k) + .02 * ap, zt + .20 * hq * (1 - k); gira = -math.radians(V_["a"]) * (1 - 1.6 * (1 - k)); s *= 1 - .05 * ap
            t_ = tl - tc - .10
            if t_ > 0 and int(t_ / .12) % 2 == 0: sb.scale = (1, 1, 1)
            if t_ > 0: x += S(t_ * 60) * .006 * hq * math.exp(-5 * t_)
    elif mov == "encaixa": b_ = tl * 2.6; q_ = b_ - int(b_); x += .085 * hq * math.exp(-((q_ - .35) / .16) ** 2); gira += math.radians(52) * (int(b_) + suaviza((q_ - .62) / .3)); z += .05 * hq  # tenta, bate, gira, tenta de novo
    pt = getattr(objs[0], "ponteiro", None)
    if pt and o.get("andou") is not None and mov not in ("volta", "alarme"):  # o ponteiro é o contador da história: quanto da volta já passou
        for i, h in enumerate(pt): h.rotation_euler = (0, 2 * math.pi * o["andou"] / (1 if i % 3 == 0 else 12), 0); h.scale = (1, 1, 1) if i % 3 < 1 else (0, 0, 0)  # um ponteiro só: é ele que dá a volta
    elif pt and mov in ("volta", "alarme"):  # uma volta inteira até o 12 · tocando no 12 · quase parado
        fv = .62 if any(c_["obj"] == "porta" and c_.get("mov") != "abre_junto" for c_ in p["coisas"]) else .92  # com porta, a volta fecha antes de ela abrir
        qt = o.get("andou") or 1; ini = o.get("de", 1) if o.get("de", 1) < 1 else 0; ida = suaviza(u / fv) if qt == 1 else suaviza(u / .7) if p["fundo"] == "mb_corredor" else ini / qt + (1 - ini / qt) * mola(max(0, dt - .15) * .9)  # com 'andou' ele corre do 12 até ali e trava
        for i, x_ in enumerate(getattr(objs[0], "arcos", [])): k = min(1, max(0, ida * 12 - i)); x_.scale = (1, 1, 1) if mov == "volta" and k > .5 else (0, 0, 0)
        for i, h in enumerate(pt):
            a = (2 * math.pi * qt * ida if i % 3 == 0 else 2 * math.pi * (suaviza(u / fv) - 1) / 12 if i % 3 == 1 else 0) if mov == "volta" else 0
            h.rotation_euler = (0, a, 0); h.scale = (1, 1, 1) if i % 3 < 1 or not NOVO(p["fundo"]) else (0, 0, 0)
    if o["obj"] in ("lua_mapa", "folha_mapa"): yaw = math.radians(o.get("rumo") or 0)
    if o["obj"] == "folha_mapa" and o.get("estrago") == 2: z += .60 * s  # em pé em cima do outro mapa: compara a largura
    if o["obj"] == "alce":
        yaw = math.radians(o.get("rumo") or 0) + .1; v_ = 1 if mov in ("gira", "cai", "vem", "cruza_dir", "escorrega") else .06
        for i, x_ in enumerate(objs[0].mexe2[:4]): x_.rotation_euler = (0, .7 * v_ * S(tl * 15 + (0, 3.1, 3.1, 0)[i]), 0)
        objs[0].mexe2[4].rotation_euler = (.12 * S(tl * 4.1), 0, .22 * S(tl * 2.3))
    if lm_ and o.get("prof") is None and p["quadro"] in ("medio", "close"): y = -.30 if not lm_["nome"] else .55 if mov == "dobra" and o.get("de") == 0 else .63 if mov == "dobra" else 0
    if lm_ and lm_["extra"] & 8 and o.get("prof") is None: y = 0; x = (o["x"] - 540) / 1080 * wq - O.LM.R * lm_["alt"] * s  # de perto, o "x" da prancheta é a beirada, no plano de quem segura a tira
    if lm_ and mov == "treme" and lm_["extra"] & 4 and not lm_["extra"] & 8: gira += .06 * S(tl * 10 + .3)  # o pulo dele balança a Lua inteira
    if lm_ and mov in ("treme", "enche", "bate", "dobra", "escorrega"): mov = "fica"
    if mov == "bate": q_ = (tl * 2.6) % 1; x += .085 * hq * math.exp(-((q_ - .35) / .16) ** 2)
    if mov == "corda": x += S(tl * 44) * .0025 * hq * abs(S(dt * 4.7)); gira += .035 * S(dt * 9.4)
    if mov == "alarme": x += (S(tl * 61) * .7 + S(tl * 83 + 1) * .3) * .008 * hq; gira += S(tl * 57) * .035
    if mov == "surge" and o["obj"] == "belgica" and o.get("cor"):  # o vão sai voando da mala e cresce até o lugar dele
        alvo = next((c_ for c_ in p["coisas"] if c_["obj"] == "texas"), None)
        if alvo: k = suaviza(dt / .42); st = alvo.get("tam", 1) * hq / 3.1; x0, y0, z0 = chao_x(alvo["x"], alvo.get("prof") or 0, wq), (alvo.get("prof") or 0) * FUNDO_Y - .1 * st, .3 * st; x, y, z = x0 + (x - x0) * k, y0 + (y - y0) * k, z0 + (z - z0) * k + .1 * hq * math.sin(math.pi * k); s *= .15 + .85 * k
    elif mov == "surge": s *= back(dt)
    elif mov == "cai":
        c = min(1, dt / .26); r = dt - .26; z += (1 - c * c) * .7 * hq
        if r > 0: z += abs(S(r * 15)) * .04 * hq * math.exp(-7 * r); gira += S(r * 18) * .16 * math.exp(-6 * r)
    elif mov == "voa_camera": y -= u * u * dist * .7; z += (zc - z) * u * u; gira += dt * 7.3
    elif mov == "gira": yaw += dt * 3.2
    elif mov == "flutua": z += S(dt * 4) * .014 * hq + (.12 if chao else 0); gira += S(dt * 3) * .09
    elif mov == "cruza_dir": x = (-.62 + u * 1.24) * wq
    elif mov == "cruza_esq": x = (.62 - u * 1.24) * wq
    elif mov == "sobe": z -= (1 - mola(dt)) * .47 * hq
    elif mov == "cresce" and o["obj"] == "preco": x -= .30 * s; k = mola(max(0, tl - min(hora_dita(p, "doubles") - p["t"] - .10, .46 * d)) * .9); s *= .5 + .5 * k; objs[0].mexe2[0].rotation_euler = (0, 0, math.pi * k if ">" in (o.get("rotulo") or "") else 0); z = .3 * s; x += .30 * s  # a borda esquerda fica parada: ela cresce para o lado; do tamanho de $1 ao dobro, na palavra, com a base no chão
    elif mov == "cresce": s *= .4 + .9 * u * u
    elif mov == "treme": k = .55 + .45 * S(tl * 5.2); x += (S(tl * 41) * .7 + S(tl * 63 + 1) * .3) * .0045 * hq * k; gira += S(tl * 37 + .6) * .022 * k
    elif mov == "balanca": gira += S(dt * 9) * .24
    for k, ob in enumerate(objs):
        if mov == "chove" and o.get("estrago") == 15:  # neve que cai em volta de quem está na laje, perto da câmera
            r = lambda n: (S((k + 1) * 12.9 + n * 7.7) * 43758.5) % 1; L_ = laje(p, wq, hq); q_ = O.mapas.laje_ponto(*BEL); ob.location = (L_[0] + q_[0] * L_[2] + (r(1) - .5) * .75 + .02 * S(tl * 3 + k), L_[1] + q_[1] * L_[2] - .10 + .55 * r(5), q_[2] * L_[2] - .15 + .95 * (1 - (r(2) + tl * .42) % 1)); ob.rotation_euler = (r(3) * 6 + tl * 2, r(4) * 6, tl * 2); ob.scale = (.020 + .022 * r(6),) * 3
        elif mov == "chove":
            r = lambda n: (S((k + 1) * 12.9 + n * 7.7) * 43758.5) % 1
            ob.location = ((r(1) - .5) * wq * 1.1, -.3 + r(5) * 1.5, zc + hq * (.6 - ((r(2) + tl * .9) % 1) * 1.2)); ob.rotation_euler = (r(3) * 6 + tl * 2.8, r(4) * 6, tl * 3); ob.scale = (s * (.8 if o["obj"] != "floco" else .5 + .5 * r(6)),) * 3
        else:
            ob.location = (x, y, z); ob.rotation_euler = (0, gira, yaw); k_ = suaviza((tl + p["t"] - hora_dita(p, "breathe") + .06) / .34) if mov == "espreme" else 0; af_ = mov == "espreme"; ob.scale = (s * (1.22 - .66 * k_ + .02 * S(tl * 40) * k_) if af_ else s, s, s * (.94 + .20 * k_) if af_ else s)
            if o["obj"] == "texas" and o.get("estrago"): ob.rotation_euler = (-math.pi / 2, 0, 0); mancha(x, y, 0, (.95 if o["estrago"] == 1 else .86) * s, .03); continue
            # 'espreme': apertado entre duas mãos, afina e cresce
            if lm_ and mov == "cresce": k_ = .1 + .9 * mola(max(0, tl - .34 * d) * 1.5); s0_ = objs[0]; s = o.get("tam", 1) * hq / 3.1; s0_.scale = (s * k_, s, s); s0_.location = (x, y, z)  # prato que vira bola
            if lm_ and lm_["extra"] & 8 and o.get("prof") is None:
                if lm_["alce"]: g_ = lm_["alce"].location; mancha(x + g_.x * s, y + g_.y * s, max(0, z + g_.z * s - .19), .62)  # sombra do alce no chão, embaixo dele
            elif NOVO(p["fundo"]) and y < 9 and o["obj"] not in ("onda", "prateleira", "sombra_alasca", "nota100", "vao_maior") and not (o["obj"] in FN.FEITOS and o["y"] != 1400):
                u0_ = usadas[0]; mancha(x, y, z - .3 * s - mesa, (1.7 if o["obj"] == "carrossel" else 1.25 if o["obj"] in ("corte_lasanha", "pontos") else .92) * s)
                if mesa and usadas[0] > u0_: k_ = manchas[u0_]; k_.location = (x, y, mesa + .006)
            if o["obj"] == "etiqueta_fio": a_ = V((x, y, z)) + V((.19 * s, 0, .13 * s)); liga(ob.linhas[0], a_, JANELA, V((x, y, z)), s)


def miolo(p, hq, wq):
    """centro do quadro que põe atores e objetos da frente inteiros na tela (o que está no fundo é cenário)"""
    dist, ext = hq / 2 / TAN, []
    def junta(x, y, meia):
        e = dist / (dist + y); ext.extend((((x - meia) + y * .16) * e, ((x + meia) + y * .16) * e))
    for a in p.get("atores", []):
        if a.get("mov", "fica") in ("fica", "cai", "sobe", "vem", "vai", "flutua"): pr = .04 if a.get("mov") == "vem" else a.get("prof", 0); pr < 1 and junta(chao_x(a.get("x", 540), pr, wq), pr * FUNDO_Y, .36 * a.get("tam", 1))
    for o in p.get("coisas", []):
        if (o["obj"] in ("alasca", "texas") and any(c_.get("mov") == "arromba" and c_.get("estrago") != 19 or c_.get("mov") == "encaixa" and c_.get("estrago") for c_ in p["coisas"])): continue  # grande demais para caber: quem manda no quadro é gente e a peça
        if (o.get("prof") or 0) < .6 and o.get("mov") not in ("cruza_dir", "cruza_esq", "chove", "voa_camera") and o["obj"] not in ("estouro", "pegada", "cabo", "plateia_viva", "bando", "rede", "cadeia", "trilha", "letreiro", "penas", "sombra_corvo", "folha_dia", "teia", "ano", "bloco") and not (o["obj"] in CV.CORVOS and (o["y"] < 1200 or o.get("mov") in ("rasante", "foge"))):
            s = o.get("tam", 1) * hq / 3.1; pr = o.get("prof") or 0; lg = (.06 if p.get("atores") else .19) if o["obj"] == "porta" else .33; wl = wq * (1 + pr * 1.1); x = chao_x(o["x"], pr, wq)
            if .68 * s < wl: x = max(-wl / 2 + .34 * s, min(wl / 2 - .34 * s, x))
            if o["obj"] == "lua_mapa": sb = (o.get("estrago") or 0) & 4 and o.get("mov") != "dobra" or (o.get("estrago") or 0) & 1 and o.get("mov") == "enche"; junta(x + (.12 if o.get("mov") == "escorrega" else .09 if sb else 0) * s, pr * FUNDO_Y, (.54 if o.get("mov") == "escorrega" else .48 if sb else .38 if o.get("rotulo") else .31) * s)
            elif o["obj"] == "folha_mapa": junta(x + (.09 * s if o.get("estrago") == 2 else 0), pr * FUNDO_Y, (.48 if o.get("rotulo") == "canada" else .41) * s)
            else: junta(x, pr * FUNDO_Y, lg * s)
    return max(-.3 * wq, min(.3 * wq, (min(ext) + max(ext)) / 2)) if ext else 0


def camera(p, tl, d, alvos, hq, zc, testa=None):
    cam, q = p.get("camera", "aproxima"), p["quadro"]; dist = hq / 2 / TAN; u = suaviza(tl / d)
    vivos = [a for a in alvos if a is not None]
    cx = (sum(a.x for a in vivos) / len(vivos) * (.85 if q in ("medio", "close") else .25)) if vivos else 0
    if q in ("geral", "corpo") and NOVO(p["fundo"]): cx = miolo(p, hq, hq * LARG / ALT)
    if testa is not None and q in ("medio", "close") and NOVO(p["fundo"]): cx = testa * .92
    if q in ("medio", "close") and p.get("atores") and all(a.get("x", 540) <= 20 for a in p["atores"]): cx = 0  # só a mão entra pela borda: a câmera fica no objeto
    lua_ = next((o for o in p.get("coisas", []) if o["obj"] == "lua_mapa"), None)
    if lua_ and (q in ("medio", "close") or .68 * lua_.get("tam", 1) * hq / 3.1 >= hq * LARG / ALT): cx = 0
    if cam.startswith("segue") and vivos: cx = vivos[0].x * .9
    cy = vivos[0].y * .5 if vivos and q in ("medio", "close") else 0
    az, el, giro, dz, zalvo = (.16 if len(vivos) else .1), .07, 0, 0, zc
    if p.get("numero") and p["numero"].get("ate", 1) >= 1: dist *= (1.08 - .13 * u) if NOVO(p["fundo"]) else (1.06 - .04 * u)
    elif cam == "aproxima": dist *= 1 - min(.16, .055 * tl)
    elif cam == "afasta": dist *= .88 + min(.16, .055 * tl)
    elif cam == "parada": az += S(tl * .7) * .01
    elif cam.startswith("segue"): az += (-.1 if cam == "segue_dir" else .1); dist *= 1.06
    elif cam == "orbita": az = -.3 + .6 * u; dist *= 1.05
    elif cam == "mergulho": m = suaviza((tl - d * .2) / max(.3, d * .6)); dist *= 1 - .3 * m; zalvo += (.12 if q in ("corpo", "geral") else 0) * m
    elif cam == "inclina": giro = math.radians(-3.6 + 5.4 * u); dist *= .9
    elif cam == "contra": el = -.17 + .02 * u; zalvo += .16 * hq; dist *= 1.04 - .05 * u  # de baixo para cima: o objeto vira prédio
    elif cam == "cima": el = .62 - .06 * u; zalvo -= .1 * hq; dist *= 1.08
    elif cam == "sobe": dz = -.13 * hq * (1 - u) + .06 * hq * u; el = -.01 + .12 * u
    elif cam == "desce": dz = .2 * hq * (1 - u) - .04 * hq * u; el = .2 - .16 * u
    elif cam == "chicote": k = (1 - suaviza(tl / .24)); cx += 2.6 * k; az += .5 * k
    elif cam == "mao": cx += S(tl * 3.1) * .012 * hq; dz += S(tl * 4.3 + 1) * .012 * hq; giro = math.radians(S(tl * 2.3) * .7)
    L_ = laje(p, hq * LARG / ALT, hq)
    if L_: cx = L_[0]; cy = L_[1] + .5 * L_[2] * .85; zalvo = .42 * L_[2]  # a câmera mira o meio do Alasca deitado
    if any(c_["obj"] == "relogio_vida" for c_ in p.get("coisas") or []): zalvo += .38; cx = 0; dist *= .80  # o trilho do 12 fica no meio do quadro e o chão some
    tr = sum(tremor(tl - e.get("q", 0) * d, .012 * hq if e["tipo"] == "poeira" else .03 * hq) for e in p.get("efeitos", []) if e["tipo"] in ("treme", "impacto", "poeira")) + sum(tremor(tl - b_[0], .022 * hq * b_[3]) for b_ in batidas(p))
    pn_ = pancadas(p, tl); tr += S(tl * 63) * .012 * hq * pn_[0] if pn_ else 0
    if (p.get("avanca") or 0) > 2:  # mergulho até um detalhe: a escala não muda, é a câmera que chega
        F_ = 1 + p["avanca"]; f_ = F_ ** suaviza(tl / d / .62); k = (1 - 1 / f_) / (1 - 1 / F_); dist /= f_; cx += (p.get("avanca_x") or 0) / 1920 * hq * k; zalvo -= (p.get("avanca_y") or 0) / 1920 * hq * k
    elif p.get("avanca"): k = suaviza(tl / d); dist /= 1 + p["avanca"] * k; cx += (p.get("avanca_x") or 0) / 1920 * hq * k; zalvo -= (p.get("avanca_y") or 0) / 1920 * hq * k
    dist /= p.get("zoom") or 1; el += math.radians(p.get("angulo") or 0); cx += (p.get("mira_x") or 0) / 1920 * hq; zalvo -= (p.get("mira_y") or 0) / 1920 * hq; cy += p.get("mira_fundo") or 0
    if p.get("cam_livre"):  # câmera posta na mão: ponto mirado (m), altura do quadro (m), graus por cima e para o lado; anda até 'cam_fim'
        a_, b_ = p["cam_livre"], p.get("cam_fim") or p["cam_livre"]; k = suaviza(tl / d); cx, cy, zalvo, alt_, el, az = (u_ + (v_ - u_) * k for u_, v_ in zip(a_, b_)); el, az, dist, dz, giro = math.radians(el), math.radians(az), alt_ / 2 / TAN, 0, giro * .5; tr *= min(1, alt_ / hq)
    alvo = V((cx + tr, cy, zalvo + dz * .5 + tr * .6)); pos = alvo + V((S(az) * dist, -math.cos(az) * math.cos(el) * dist, S(el) * dist + dz * .5))
    pos.z = max(.12, pos.z)
    return dict(pos=yup(pos), alvo=yup(alvo), fov=FOV, giro=round(giro, 4), foco=yup(alvo), desfoque=(30 if any(c["obj"] == "alasca_chao" and c.get("estrago") == 15 for c in p["coisas"]) else 45) if p.get("cam_livre") and p["cam_livre"][3] < 1.2 else 0 if any(c["obj"] == "relogio_vida" for c in p.get("coisas") or []) else {"geral": 1.5, "corpo": 2.5, "medio": 1.5 if lua_ else 4, "close": 5}[q]), dist


def luz_nova(p, ls, cam, dist, hq, zc, wq, alvos, c=None):
    """três pontos: chave com sombra macia, contraluz colorida que recorta o corpo, luz de rosto que segue o ator"""
    T = CR.trio(TRIO[p["luz"]]); fora = ls.get("fora"); dirl = lambda v: V(v).normalized(); luzes = []; x0 = cam["alvo"][0]
    (kc, kw, kd), (cc, cw, cd), (a1, a2, a3, af) = T["chave"], T["contra"], T["amb"]
    vivos = [a for a in alvos if a is not None]; ax, ay = (vivos[0].x, vivos[0].y) if vivos else (x0, .3); m = max(2.2, hq * .9)
    raios = [objs[0].mente["luz"] for o, objs in zip(p.get("coisas") or [], c["coisas"] if c else []) if o["obj"] == "holofote_vivo" and objs[0].mente["luz"]]
    for de_, para_, forca_, ra_ in raios:  # o facho de verdade: duro, só na camiseta; o resto da sala escurece
        v_ = V((para_.x - de_.x, para_.y - de_.y, 0)).normalized(); v_ = V((v_.x * .6, .8 if not vivos or para_.y <= vivos[0].y else -.8, 0)).normalized(); d_ = para_ - v_ * .62 + V((0, 0, .02)); L_ = .62; luzes.append(dict(tipo="foco", pos=yup(d_), dir=yup(v_), cor=rgb("#ffeecb"), w=2.3 * forca_ ** 1.5 * L_ * L_, ang=round(math.atan(.30 / L_), 3), mistura=.35));  # de perto e na horizontal: acende a camiseta inteira e não sobra poça no chão
        kw *= 1 - .70 * forca_; cw *= 1 - .4 * forca_; af *= 1 - .5 * forca_
    pn = p.get("penumbra") or 0; acesas = [b_.brilho for b_ in bonecos.values() if getattr(b_, "brilho", None) is not None and b_.camisa and b_.raiz.scale[0] > .01]; pn *= 1.2 - .62 * sum(acesas) / len(acesas) if acesas else 1; fl = next((objs[0].mente["flash"] for o, objs in zip(p.get("coisas") or [], c["coisas"] if c else []) if o["obj"] == "cabo" and objs[0].mente["flash"]), None); pn = max(pn, .95 * fl[2]) if fl else pn; pn = min(.95, pn); kw *= 1 - pn; cw *= 1 - .75 * pn; af *= 1 - .85 * pn  # a sala acompanha as lâmpadas
    for b_ in bonecos.values():
        br_ = getattr(b_, "brilho", None)
        if b_.camisa and br_ and b_.raiz.scale[0] > .01: q_ = b_.raiz.matrix_basis @ (b_.quad.matrix_basis @ (b_.cab.matrix_basis @ V((0, -.42, .74)))); luzes.append(dict(tipo="ponto", pos=yup(q_), dir=[0, -1, 0], cor=rgb("#ffb52e" if br_ > .5 else "#ff8a1e"), w=(1.3 + 1.6 * pn) * br_ ** 1.6, ang=1.2, mistura=.6))
    if fl and fl[1] > .02: luzes.append(dict(tipo="ponto", pos=yup(fl[0] + V((-.25, -.35, .10))), dir=[0, -1, 0], cor=rgb("#fff0a0"), w=5 * fl[1] + .5, ang=1.2, mistura=.6))  # o clarão do encaixe: o corredor escurece e só ele ilumina
    if ls.get("espaco"): kc, kw, cc = "#fff2dc", 2.7, "#8a5cff"
    luzes.append(dict(tipo="sol", pos=[0, 20, 0], dir=yup(-dirl(kd)), cor=rgb(kc), w=kw * (.80 if vivos else 1.0), suave=4.5, forca=.94, mapa=2048, caixa=[yup((x0 - m, -1.6, 0)), yup((x0 + m, 5.6 + hq * .5, 4.2))]))
    luzes.append(dict(tipo="sol", pos=[0, 20, 0], dir=yup(-dirl(cd)), cor=rgb(cc), w=cw * (1 if fora else .8)))
    if CR.DADOS.get("luz"): luzes[-2]["suave"] *= CR.do("luz", "maciez", 1)
    # rosto: foco perto da câmera, um pouco acima, só no ator
    de = V((ax - .55 * hq, ay - 1.15 * hq - .8, zc + .55 * hq)); para = V((ax, ay, min(1.15, zc + .1))); dd = para - de; L = dd.length
    luzes.append(dict(tipo="foco", pos=yup(de), dir=yup(dd.normalized()), cor=rgb(T["rosto"]), w=T.get("forca_rosto", 1) * (3.3 if vivos else 1.4) * (1 - .5 * max(q_[2] for q_ in raios) if raios else 1) * (1 - .7 * pn) * (1 - .8 * fl[2] if fl else 1) * L * L, ang=round(math.atan(max(.8, .34 * hq) / L) * 1.35, 3), mistura=1))
    if p.get("preenche") and vivos and p["atores"]:  # rosto legível no escuro: um foco estreito, de frente, só na cabeça
        b_ = bonecos[p["atores"][0]["fig"]]; q_ = b_.raiz.matrix_basis @ (b_.quad.matrix_basis @ (b_.cab.matrix_basis @ V((0, -.10, .13)))); d_ = q_ + V((-.35, -1.5, .30)); v_ = (q_ - d_).normalized(); L_ = (q_ - d_).length; luzes.append(dict(tipo="foco", pos=yup(d_), dir=yup(v_), cor=rgb("#fff0dc"), w=2.2 * p["preenche"] * L_ * L_, ang=round(math.atan(.27 * b_.raiz.scale[0] / L_), 3), mistura=.5))
    for tipo, pos, cor, w in ls.get("luzes", []): luzes.append(dict(tipo=tipo, pos=yup(pos), dir=[0, -1, 0], cor=rgb(cor), w=w * (1 - .9 * pn) * (1 - .5 * max((q_[2] for q_ in raios), default=0)), ang=1.2, mistura=.6))
    for o, objs in zip(p.get("coisas") or [], c["coisas"] if c else []):  # o cofre arrombado acende o rosto de quem abriu
        if o["obj"] == "cofre" and o.get("mov") == "tranco": k_ = max(0, min(1, -objs[0].folha.rotation_euler[2] / 1.2)); q_ = objs[0].matrix_basis @ V((-.12, -.60, .34)); k_ > .05 and luzes.append(dict(tipo="ponto", pos=yup(q_), dir=[0, -1, 0], cor=rgb("#ffd870"), w=1.5 * k_, ang=1.2, mistura=.6))
    for b_ in bonecos.values():
        if getattr(b_, "facho", None) and b_.raiz.scale[0] > .01: luzes.append(dict(tipo="foco", pos=yup(b_.facho[0]), dir=yup(b_.facho[1]), cor=rgb("#ffe9a0"), w=26, ang=.42, mistura=.5))
    if fora: ceus["espaco" if ls.get("espaco") else p["luz"]].scale = (1, 1, 1)
    if ls.get("espaco"): a1, a2, a3, af = "#5a4fd0", "#8a7ae0", "#8a84b0", .75
    if not fora: a1, a2 = "#ffffff", ls["ceu"]; af = .75 * (1 - .60 * max(q_[2] for q_ in raios) if raios else 1) * (1 - .85 * pn)
    if any(o["obj"] == "lua_mapa" for o in p.get("coisas") or []): a3 = "#a9a7ba"  # o rebote do chão pintava de marrom a sombra da Lua; ela é cinza em qualquer cenário
    x = dict(ceu=rgb(T["nevoa"] if fora else ls["ceu"]), horizonte=rgb(a2), chao=rgb(a3), amb=af, luzes=luzes, pos=dict(brilho=.10, exposicao=1.15, limiar=1.35, tom="neutro"),
             caixas=[dict(dir=yup((-.6, -.75, .7)), l=34, a=26, cor=[c * 2.4 * (1 - .8 * pn) for c in rgb(kc)]), dict(dir=yup((.95, .15, .35)), l=16, a=60, cor=[c * 1.8 * (1 - .6 * pn) for c in rgb(cc)]), dict(dir=yup((.1, -.3, 1)), l=60, a=30, cor=[.5 * (1 - .8 * pn)] * 3)])
    if CR.DADOS.get("luz"): CR.ilumina(x, fora and not ls.get("espaco"))
    x["espelho"] = p["fundo"] == "ss_salar"
    if fora and not ls.get("espaco"): x["nevoa"] = dict(cor=rgb(T["nevoa"]), perto=dist + 9, longe=dist + (130 if p["fundo"] == "ss_salar" else 60))
    return x


quadros, ip, segue = [], 0, None
for f in range(N):
    t = f / FPS
    while ip + 1 < len(PLANOS) and t >= PLANOS[ip + 1]["t"] - 1e-6: ip += 1
    p, c = PLANOS[ip], cena[ip]; tl, d = max(0, t - p["t"]), max(.2, p["d"]); q = p["quadro"]; hq, zc = HQ[q], ZC[q]; wq = hq * LARG / ALT
    for o in raizes: o.scale = (0, 0, 0)
    usadas[0] = usadas_c[0] = 0; sombra_laje.clear()
    for o, e, v, b0 in giros: a = list(b0); a[e] += v * t; o.rotation_euler = a
    for b in bonecos.values(): b.esconde(); b.facho = None
    for x_ in getattr(sets[p["fundo"]], "mexe2", None) or []: x_.scale = (0, 0, 0) if any(o_.get("rotulo") in ("costas", "debrucados") for o_ in p.get("coisas", [])) else (1, 1, 1)  # rua: o fio de baixo cruzaria o rosto de quem passa
    sets[p["fundo"]].scale = (1, 1, 1); hq_w[:] = [wq, hq]
    bs = P.get("boca", []); q30 = t * 30; fala = lambda k: bs[max(0, min(len(bs) - 1, k))] if bs else 0; i30 = int(q30 + 1e-6); ab = fala(i30) + (fala(i30 + 1) - fala(i30)) * (q30 - i30)  # a boca foi medida a 30 por segundo
    ab = .25 * fala(i30 - 1) + .5 * ab + .25 * fala(i30 + 1)
    alvos, testas, caras = [], [], []
    antes = any(a.get("toca") for a in p.get("atores", []))
    if antes:  # a mão precisa saber onde o objeto está neste quadro
        for o, objs in zip(p.get("coisas", []), c["coisas"]): coisa(o, objs, p, tl, d, wq, hq, zc, hq / 2 / TAN)
        vivos(p, c, tl, d, wq, hq, 0, True)
    for a, maos in zip(p.get("atores", []), c["maos"]):
        b = bonecos.get(a["fig"]) or bonecos[P["elenco"][0]["id"]]
        if a.get("aparece") is not None and tl < a["aparece"] * d: alvos.append(None); continue
        if a.get("encolhe") is not None: k_ = min(1, tl / (.8 * d)) * 5; k_ = (int(k_) + suaviza((k_ % 1) / .5)) / 5; a = {**a, "tam": a.get("tam", 1) * (1 + (a["encolhe"] - 1) * min(1, k_))}  # murcha em trancos
        pos = ator(a, b, p, tl, d, wq, hq, ab, maos, t, c["coisas"]); alvos.append(None if a.get("caido") or pos.z < -1 else pos); testas.append(b.testa); caras.append(b)
    if len(testas) == 1:  # a câmera de perto acompanha a cabeça com peso (0,3 s de atraso), sem copiar o tremor dela
        segue = testas[0] if tl < 1.5 / FPS or segue is None else segue + (testas[0] - segue) * (1 - math.exp(-1 / FPS / .30))
    else: segue = None
    cam, dist = camera(p, tl, d, alvos, hq, zc, segue); cam_x = cam['alvo'][0]
    if not antes:
        for o, objs in zip(p.get("coisas", []), c["coisas"]): coisa(o, objs, p, tl, d, wq, hq, zc, dist)
    vivos(p, c, tl, d, wq, hq, cam["pos"][0], False, cam)
    for e, o in zip(p.get("efeitos", []), c["fx"]):
        dt = tl - e.get("q", 0) * d
        if o is None or dt < 0: continue
        ex, ez = (e.get("x", 540) - 540) / 1080 * wq, zc + (960 - e.get("y", 1650)) / 1920 * hq
        if e["tipo"] == "poeira":
            if dt < .5: o.location = (ex, -.2, max(.1, ez)); o.scale = ((.25 + dt * 1.6) * hq / 3,) * 3; o.rotation_euler = (0, 0, dt * 2)
        elif dt < .7: o.location = (ex, -.5, ez); o.scale = (back(dt) * hq / 2.7,) * 3; o.rotation_euler = (0, math.radians(8), 0)
    if c["num"]:
        r, larg = c["num"]; g_ = p["numero"].get("tam") or 1; mb_ = p["fundo"].startswith(("mb_", "tbf_")) or (p["fundo"].startswith("ptm_") and q in ("medio", "close")); hn, zn = (hq / (p.get("zoom") or 1), cam["alvo"][1]) if mb_ else (hq, zc); dist = dist * (1 + p["avanca"]) ** suaviza(tl / d / .62) if (p.get("avanca") or 0) > 2 else dist; tam = min(hn * .25, .86 * wq * hn / hq * (dist - .6) / dist / larg) * g_
        # sempre no alto (não tapa o objeto do plano); no 1º plano já nasce inteiro: o quadro 0 precisa do número
        r.location = (cam_x if NOVO(p["fundo"]) else 0, -.6, zn + hn * (.305 - (p["numero"].get("desce") or 0)) * (1.25 * (dist - .6) / dist if p["fundo"].startswith("ptm_") and q in ("medio", "close") else 1) + .45 * tam * (1 / g_ - 1)); r.scale = (tam * (1 if ip == 0 or (p["fundo"].startswith("ptm_") and not p["numero"].get("q")) else back(tl - max(.1, (p["numero"].get("q") or 0) * d))),) * 3; r.rotation_euler = (math.radians(-4), 0, math.radians(S(tl * 1.3) * 2))
        if mb_ and p.get("mira_fundo"):  # câmera do alto: a placa fica presa à câmera, a meio caminho, sempre no topo do quadro
            po, al_ = (V((v[0], -v[2], v[1])) for v in (cam["pos"], cam["alvo"])); f_ = (al_ - po).normalized(); el_ = math.asin(-f_.z); c_ = V((0, 0, 1)) - f_ * f_.z; c_ = c_.normalized(); r.location = po + f_ * (dist * .4) + c_ * (.30 * .4 * 2 * dist * TAN); r.scale = tuple(v * .4 * 2 * dist * TAN / hn for v in r.scale); r.rotation_euler = (-el_, 0, math.atan2(-f_.x, f_.y))
        if p.get("cam_livre") or any(c_["obj"] == "alasca_chao" for c_ in p["coisas"]):  # câmera por cima: a placa fica de frente para ela, no alto do quadro
            V3 = lambda v: V((v[0], -v[2], v[1])); a_, b_ = V3(cam["pos"]), V3(cam["alvo"]); f_ = (b_ - a_).normalized(); up_ = V((0, 0, 1)); up_ = (up_ - f_ * up_.dot(f_)).normalized(); D_ = .72 * (b_ - a_).length; alto = 2 * D_ * TAN; tam = min(.15 * alto, .62 * alto * LARG / ALT / larg) * g_ / .75
            r.location = a_ + f_ * D_ + up_ * (alto * .5 - .62 * tam - .03 * alto); r.scale = tuple(tam * back(tl - (p["numero"].get("q") or 0) * d) for _ in range(3)); r.rotation_euler = (-math.asin(max(-1, min(1, -f_[2]))), 0, 0)
        if (p.get("avanca") or 0) > 2: f_ = (1 + p["avanca"]) ** suaviza(tl / d / .62); r.location = (cam_x, -cam["alvo"][2] - .6 / f_, cam["alvo"][1] + hq / f_ * .285); r.scale = tuple(v / f_ for v in r.scale)  # a placa viaja com a câmera
        if p["numero"].get("ate", 1) < 1:  # desce do alto na palavra, fica, e sobe antes do próximo plano; a câmera não sabe dela
            q_ = tl - p["numero"].get("q", 0) * d; sai = max(0, (tl - p["numero"]["ate"] * d) / .16); alto = hq * .62 * ((1 - mola(q_ * .8)) if q_ > 0 else 1) + hq * .62 * sai * sai; r.location = (cam_x, -.6, zc + hq * .305 + .45 * tam * (1 / g_ - 1) + alto); r.scale = (tam,) * 3 if q_ > 0 and sai < 1.1 else (0, 0, 0)
        if p["numero"].get("nega"):  # palpite errado: na metade a placa cai de um lado e leva o X
            z = tl - d * (p["numero"].get("q_nega") or .42); r.rotation_euler = (math.radians(-4), .3 * mola(z * .8) if z > 0 else 0, 0)
            for b in xis: b.scale = (back(z),) * 3 if z > 0 else (0, 0, 0)
    L, ls = LUZ[p["luz"]], luz_set[p["fundo"]]; extra = {}
    if NOVO(p["fundo"]): extra = luz_nova(p, ls, cam, dist, hq, zc, wq, alvos, c)
    else:
        dentro = not ls.get("fora"); ceu = ls["ceu"] if dentro else L[0]
        sol = V(L[6]).normalized()
        luzes = [dict(tipo="sol", pos=yup(sol * 20), dir=yup(-sol), cor=rgb(L[4]), w=L[5], suave=2.5, caixa=[[-7, -.5, -8], [7, 8, 4]])]
        for tipo, pos, cor, w in ls.get("luzes", []): luzes.append(dict(tipo=tipo, pos=yup(pos), dir=[0, -1, 0], cor=rgb(cor), w=w * (1.0 if p["luz"] in ("lampiao", "noite") else .6), ang=1.2, mistura=.6))
        # luz de rosto: baixa, do lado da câmera, para a aba do chapéu não escurecer a cara
        luzes.append(dict(tipo="ponto", pos=yup((cam_x + .5, -dist * .8, zc + .1)), dir=[0, -1, 0], cor=rgb("#fff4e6"), w=5 * hq, ang=1.2, mistura=.6))
        extra = dict(ceu=rgb(ceu), horizonte=rgb(ls["ceu"] if dentro else L[1]), chao=rgb(L[2]), amb=L[3], luzes=luzes, pos=dict(brilho=.12, exposicao=1.3),
                     caixas=[dict(dir=yup((-.7, -.6, .5)), l=40, a=40, cor=[c * 2.2 for c in rgb(L[4])]), dict(dir=yup((.9, -.3, .35)), l=30, a=50, cor=[c * 1.1 for c in rgb(L[0] if not dentro else "#9fb8d8")])])
    n = [[i] + v for i, (o, r) in enumerate(zip(moveis, repouso)) for v in [trs(o)] if v != r]
    if NOVO(p["fundo"]) and (pl := placas_na_tela(c["coisas"], cam, caras)): extra = dict(extra, placa=pl)
    quadros.append(dict(n=n, cam=cam, corte=tl < 1 / FPS - 1e-6, **extra))
(SAIDA / "quadros.json").write_text(json.dumps(dict(w=LARG, h=ALT, fps=FPS, nos=[o.name for o in moveis], nomes=acabamentos(), quadros=quadros), separators=(",", ":")), encoding="utf-8")
print("QUADROS", N, flush=True)

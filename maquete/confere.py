"""Confere a cena montada ANTES de desenhar e de chamar o juiz: lê cena.glb + quadros.json + props.json e aponta, por plano,
o que já travou nota em vídeo nosso. Só geometria (numpy), uns segundos por vídeo.
uso: python maquete/confere.py <props.json> <pasta da cena> [amostras por plano]
  rosto    boca ou olhos tapados (mão, capacete, objeto) ou de costas para a câmera
  dentro   cabeça, mão ou braço enfiado num objeto
  cortado  objeto da cena com pedaço grande fora do quadro
  legenda  legenda por cima do rosto, de número ou do nome escrito em cena
  parado   quase nada se mexe nos primeiros 0,5 s do vídeo
  repete   mesma cara ou mesmo gesto do apresentador em planos demais
  passivo  apresentador de braços soltos, ou sem tocar em nada, sem ação e sem trocar de pose até 60% do plano
  pequeno  apresentador com cabeça menor que 6,5% da altura da tela
  contador mostrador do relógio que contradiz a fala ("start", "walk in" com a volta já andada)
  tarde    a mudança do plano (porta que abre, X no palpite) só vem depois de 60% dele: a imagem passa a maior parte do tempo negando a fala
  placas   mais de um letreiro no mesmo quadro (os relógios iguais em fila contam como um)
  solto    o que está na mão (mao_dir, mao_esq) ou que as mãos seguram ('toca' segura, agarra...) longe da palma mais de um palmo
  surge    coisa grande que aparece ou some no MEIO do plano, de um quadro para o outro, sem movimento que explique
  sem_rosto  rosto do ator principal fora do quadro por mais de 0,15 s, num plano em que ele aparece
  no_ar    os dois pés longe do chão por mais de 0,15 s, sem pulo, corrida, voo ou apoio
  sem_chao gente ou bicho parado sem nada encostado debaixo dos pés, sem sombra de contato, ou com os pés mais altos na tela que o telhado
           vizinho (lê como voando). Vale também para ator deslocado com 'dy' e para bicho que é objeto (corvo, bando), que no_ar não olha
  braco    braço que atravessa o peito: o cotovelo passa para o outro lado do tronco, ou o ombro sai da lateral dele (de perfil o braço parece nascer no meio do peito)
--so-novas roda só as cinco últimas (poucos segundos)"""
import collections, json, math, pathlib, re, struct, sys
import numpy as np

RAIZ = pathlib.Path(__file__).parent.parent
SUSTOS, MAX_SUSTO = {"grito", "susto", "medo"}, 3  # a mesma família de cara (boca e olhos arregalados)
MAO_CABECA, MAX_CABECA = {"mao_testa", "coca_cabeca", "esconde_rosto"}, 2
SEM_CORTE = {"porta", "piramide", "gelo", "pegada", "estouro", "floco", "relogio_vida", "cabo", "plateia_viva", "bando", "rede", "cadeia", "trilha", "penas", "sombra_corvo", "folha_dia", "ano", "bloco"}  # cenário ou efeito: pode sair do quadro
PASSIVAS = {"senta", "sentado", "conversa", "mexe", "ajoelha", "agachado"}  # ação em que o corpo só muda de altura: não conta como fazer alguma coisa
COMECA, JA_ANDOU = re.compile(r"\b(start|starts|begin|begins|walk in|walks in|enter|enters|set it|wind|come[cç]a|entra|d[aá] corda)\b", re.I), re.compile(r"\b(left|already|still|later|passed|sobra|falta|j[aá]|ainda)\b", re.I)
JULGADO = .6  # a porta da prancheta desenha um quadro só por plano, a 60% dele
base = lambda n: n.rsplit(".", 1)[0] if n[-3:].isdigit() and "." in n else n


def _mat(t):
    x, y, z, w = t[3:7]; m = np.eye(4)
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(t[7:10]); m[:3, 3] = t[:3]; return m


class Cena:
    def __init__(s, pasta):
        b = (pathlib.Path(pasta) / "cena.glb").read_bytes(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); bin_ = b[28 + n:]
        s.q = json.loads((pathlib.Path(pasta) / "quadros.json").read_text(encoding="utf-8")); N = j["nodes"]; s.nome = [x["name"] for x in N]; s.no = {x["name"]: i for i, x in enumerate(N)}
        s.filhos = [x.get("children", []) for x in N]; pais = {c for f in s.filhos for c in f}; s.raizes = {N[i]["name"]: i for i in range(len(N)) if i not in pais}
        s.rep = [_mat([*x.get("translation", (0, 0, 0)), *x.get("rotation", (0, 0, 0, 1)), *x.get("scale", (1, 1, 1))]) for x in N]
        def ac(k, dt, c): a = j["accessors"][k]; v = j["bufferViews"][a["bufferView"]]; return np.frombuffer(bin_, dt, a["count"] * c, v.get("byteOffset", 0)).reshape(-1, c)
        s.mal = {}
        for i, x in enumerate(N):
            if "mesh" in x:
                P, I, k = [], [], 0
                for p in j["meshes"][x["mesh"]]["primitives"]: v = ac(p["attributes"]["POSITION"], "<f4", 3); P.append(v); I.append(ac(p["indices"], "<u4", 1).reshape(-1, 3) + k); k += len(v)
                s.mal[i] = (np.concatenate(P).astype(float), np.concatenate(I))
        s.ids = [s.no[n] for n in s.q["nos"]]

    def quadro(s, f, quais):
        """{raiz: {nome do nó: (vértices no mundo, triângulos)}} só do que aparece no quadro f"""
        loc = {s.ids[v[0]]: _mat(v[1:]) for v in s.q["quadros"][f]["n"]}; r = {}
        for nome, i0 in s.raizes.items():
            if not quais(nome): continue
            pilha, d = [(i0, np.eye(4))], {}
            while pilha:
                i, m = pilha.pop(); m = m @ loc.get(i, s.rep[i])
                if abs(np.linalg.det(m[:3, :3])) < 1e-13: continue
                if i in s.mal and not s.nome[i].startswith(("luz_", "monte_neve")): v, t = s.mal[i]; d[s.nome[i]] = (v @ m[:3, :3].T + m[:3, 3], t)
                pilha += [(c, m) for c in s.filhos[i]]
            if d: r[nome] = d
        return r


def _dist(p, V, T):
    """distância do ponto à superfície (não só aos vértices: um cabo comprido só tem vértice nas pontas)"""
    if not len(T): return 9.0
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; n = np.cross(B - A, C - A); l = np.maximum(np.linalg.norm(n, axis=1), 1e-12); n = n / l[:, None]; h = ((p - A) * n).sum(1); q = p - h[:, None] * n
    den = np.all([(np.cross(b - a, q - a) * n).sum(1) >= 0 for a, b in ((A, B), (B, C), (C, A))], axis=0); d = np.where(den, abs(h), 9.0)
    for a, b in ((A, B), (B, C), (C, A)): e = b - a; u = np.clip(((p - a) * e).sum(1) / np.maximum((e * e).sum(1), 1e-12), 0, 1); d = np.minimum(d, np.linalg.norm(p - a - u[:, None] * e, axis=1))
    return float(d.min())


def _junta(ds):
    V, T, k = [], [], 0
    for v, t in ds: V.append(v); T.append(t + k); k += len(v)
    return (np.concatenate(V), np.concatenate(T)) if V else (np.zeros((0, 3)), np.zeros((0, 3), int))


def _tapados(o, pts, V, T, folga):
    """para cada ponto, algum triângulo corta a linha câmera-ponto antes dele?"""
    if not len(T): return np.zeros(len(pts), bool)
    A, E1, E2 = V[T[:, 0]], V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]; s = o - A; q = np.cross(s, E1); tq = (E2 * q).sum(1); r = []
    for p in pts:
        d = p - o; L = np.linalg.norm(d); d = d / L; h = np.cross(d, E2); a = (E1 * h).sum(1); a = np.where(abs(a) < 1e-12, 1e-12, a)
        u = (s * h).sum(1) / a; v = (q @ d) / a; t = tq / a; r.append(bool(((u >= 0) & (v >= 0) & (u + v <= 1) & (t > .05) & (t < L - folga)).any()))
    return np.array(r)


def _dentro(pts, V, T):
    """fração dos pontos dentro do sólido (número de voltas: aguenta peças sobrepostas e abertas)"""
    if not len(T) or not len(pts): return 0.0
    lo, hi = V.min(0), V.max(0); pts = pts[((pts > lo) & (pts < hi)).all(1)] if len(pts) else pts
    if not len(pts): return 0.0
    n = 0
    for p in pts:
        a, b, c = (V[T[:, k]] - p for k in range(3)); la, lb, lc = (np.linalg.norm(x, axis=1) for x in (a, b, c))
        w = 2 * np.arctan2((a * np.cross(b, c)).sum(1), la * lb * lc + (a * b).sum(1) * lc + (b * c).sum(1) * la + (c * a).sum(1) * lb).sum() / (4 * math.pi); n += abs(w) > .6
    return float(n)


def _tela(cam, V, larg):
    """pontos do mundo em 0 a 1 da tela (x para a direita, y para baixo) e a distância"""
    o = np.array(cam["pos"]); f = np.array(cam["alvo"]) - o; f = f / np.linalg.norm(f); d = np.cross(f, (0, 1, 0)); d /= np.linalg.norm(d); c = np.cross(d, f); k = math.tan(math.radians(cam["fov"]) / 2)
    g = cam.get("giro") or 0; w = V - o; z = np.maximum(w @ f, 1e-3); x, y = (w @ d) / (z * k), (w @ c) / (z * k); x, y = x * math.cos(g) + y * math.sin(g), y * math.cos(g) - x * math.sin(g)
    return np.stack([.5 + x / larg / 2, .5 - y / 2], 1), z


def _legendas(props, quadros):
    sys.path.insert(0, str(RAIZ))
    from fabrica import maquete as m
    from PIL import ImageFont
    E = m._estilo(props); fo = ImageFont.truetype(str(RAIZ / "maquete/fontes" / E.get("fonte", "Poppins-Black.ttf")), int(E.get("tam", 128))); ys = m.alturas_legenda(props, quadros); legs = props.get("legendas", [])
    def em(t, plano):
        for n, l in enumerate(legs):
            a, z = (0 if n == 0 else l[0]), min(l[1], legs[n + 1][0]) if n + 1 < len(legs) else l[1]
            if a <= t < z: tx = m.VAO.join(l[2].upper().split()); w = fo.getlength(tx) * .72 * min(100, int(1900 / max(1, len(tx)))) / 100 if not E else min(1000, fo.getlength(l[2].lower() if E.get("caixa") == "baixa" else l[2].upper() if E.get("caixa") == "alta" else l[2]) + 2 * (E.get("tarja") or {}).get("folga", 0)); return (.5 - w / 2160, (ys[plano] - 55) / 1920, .5 + w / 2160, (ys[plano] + 55) / 1920), l[2]
        return None, ""
    return em


def regras(props):
    """o que se vê só pela prancheta (sem geometria): contador que contradiz a fala, mudança tarde demais e letreiro empilhado"""
    r = []; legs = props.get("legendas", []); marca = lambda ip, tipo, quem, det: r.append(dict(plano=ip + 1, tipo=tipo, quem=quem, com="", de=round(props["planos"][ip]["t"], 2), ate=round(props["planos"][ip]["t"] + props["planos"][ip]["d"], 2), amostras="", detalhe=det))
    for ip, p in enumerate(props["planos"]):
        fala = " ".join(l[2] for l in legs if p["t"] - .05 <= (l[0] + l[1]) / 2 < p["t"] + p["d"]); co, n = p.get("coisas", []), p.get("numero")
        rel = [o for o in co if o["obj"] == "relogio" and (o.get("mov") == "volta" or (o.get("andou") or 0) > .05)]
        if rel and COMECA.search(fala) and not JA_ANDOU.search(fala): marca(ip, "contador", "relogio", f"a fala diz '{COMECA.search(fala).group(0)}' e o mostrador já andou: ponteiro no 12 e mostrador vazio (andou 0, sem 'volta')")
        for o in co:
            if o["obj"] == "porta" and o.get("mov") in ("abre", "fecha") and (o.get("q") or 0) > JULGADO - .1: marca(ip, "tarde", "porta", f"'{o['mov']}' só em {o['q']:.0%} do plano; antecipe, use 'abre_junto' ou corte o plano na palavra")
        if n and n.get("nega") and (n.get("q_nega") or .42) > JULGADO: marca(ip, "tarde", "numero", f"o X só vem em {n['q_nega']:.0%} do plano; ponha o 'não' num plano só dele")
        placas = ({"numero"} if n else set()) | {o["obj"] for o in co if o.get("rotulo") and o["obj"] not in ("estouro", "lua_mapa", "folha_mapa", "cabo", "plateia_viva", "corvo", "filhote", "mae_corvo", "bando", "rede")}
        if len(placas) > 1: marca(ip, "placas", " + ".join(sorted(placas)), "mais de um letreiro no quadro; deixe só o que a fala diz agora")
    return r


def _passivo(p, a, soltos, longe):
    """texto do problema ou None. soltos: fração das amostras com os dois braços pendurados; longe: nunca encostou em objeto"""
    acts = [k for k in a.get("acoes") or [] if k["nome"] not in PASSIVAS and k.get("q", 0) <= JULGADO]; poses = {k["corpo"] for k in a["chaves"] if k.get("q", 0) <= JULGADO}; anda = a.get("mov", "fica") not in ("fica", "flutua")
    if soltos >= .5: return f"braços soltos ao lado do corpo em {soltos:.0%} do plano"
    if longe and not acts and not anda and len(poses) < 2 and a.get("perde_chapeu") is None and p.get("coisas"): return "não toca em nada, não age e fica na mesma pose até 60% do plano"


BICHOS, PE_BICHO = {"corvo", "filhote", "mae_corvo", "bando"}, "cv_garra"
BICHO_VOA = {"foge", "rasante", "pousa", "abre", "decola", "cai", "vem", "voa_camera", "cruza_dir", "cruza_esq", "flutua", "sobe", "surge", "aula"}  # 'aula' dá um pulo ao virar a cabeça


def _encosta(p, V, T, r):
    """alguma superfície a menos de r do ponto? Só olha os triângulos por perto"""
    if not len(T): return False
    X = V[T]; perto = ((X.min(1) - r <= p) & (X.max(1) + r >= p)).all(1); return bool(perto.any()) and _dist(p, V, T[perto]) < r


def sem_chao(c, props):
    """gente ou bicho parado sem chão: olha 3 instantes por plano, contra o cenário e os objetos do quadro"""
    Q = c.q["quadros"]; fps = c.q["fps"]; larg = c.q["w"] / c.q["h"]; r = []; fora = ("b_", "luz", "caverna", "ceu", "numero", "po73")
    for ip, p in enumerate(props["planos"]):
        gente = [x for x in p.get("atores", []) if not (x.get("mov", "fica") in SEM_CHAO | {"vem", "vai"} or x.get("mov", "fica").startswith(("corre", "anda", "entra", "sai")) or x.get("dispara") or x.get("caido") or x.get("passo") in ("foge", "recua") or (x.get("toca") or "").split(":")[-1] in ("crista", "rolo", "puxa")
                 or {k["nome"] for k in x.get("acoes") or []} & ACAO_NO_AR or any(k.get("voa") for k in x.get("acoes") or []) or {k["corpo"] for k in x["chaves"]} & POSE_NO_AR)]
        bichos = {o["obj"] for o in p.get("coisas", []) if o["obj"] in BICHOS} - {o["obj"] for o in p.get("coisas", []) if o["obj"] in BICHOS and o.get("mov", "fica") in BICHO_VOA}
        if any(o["obj"] == "alasca_chao" for o in p.get("coisas", [])): gente = []  # de pé na rampa de neve do Alasca, vista do alto: o monte é do objeto e a medida não vale (mesma dispensa de no_ar)
        if not gente and not bichos: continue
        ruim = {}; fs = sorted({min(len(Q) - 1, round((p["t"] + p["d"] * u) * fps)) for u in (.15, .5, .85)})
        for f in fs:
            q = c.quadro(f, lambda n: not n.startswith(("luz", "ceu"))); cam = Q[f]["cam"]; V, T = _junta([v for n, d in q.items() if not n.startswith(fora + ("mancha",)) for k, v in d.items() if not base(k).startswith(("cv_", "fl_", "bd_r", "mae_"))]); V = V if len(T) else np.zeros((0, 3))
            sombras = [v.mean(0) for n, d in q.items() if n.startswith("mancha") for v, _ in d.values()]
            telhas = [_tela(cam, v, larg)[0] for n, d in q.items() for k, (v, _) in d.items() if base(k) == "telhado" and _tela(cam, v, larg)[1].min() > .5]
            VT, o_ = [], np.array(cam["pos"])
            def olha(nome, pe, esc, pessoa):
                b = pe[pe[:, 1] < pe[:, 1].min() + .02 * esc].mean(0); s_ = _tela(cam, b[None], larg)[0][0]
                if not ((s_ > 0) & (s_ < 1)).all(): return
                if not _encosta(b, V, T, .10 * esc):
                    if not VT: VT.append(_junta([v for n, d in q.items() if not n.startswith("mancha") for v in d.values()]))
                    if _tapados(o_, pe[:: max(1, len(pe) // 6)], *VT[0], .06 * esc).mean() > .8: return  # pés escondidos (moita, mesa, outro bicho): ninguém vê onde pisam
                    ruim.setdefault(nome, []).append((f, "nada encostado debaixo dos pés"))
                elif pessoa and not any(np.hypot(m[0] - b[0], m[2] - b[2]) < .55 * esc and abs(m[1] - b[1]) < .15 * esc for m in sombras): ruim.setdefault(nome, []).append((f, "sem sombra de contato nos pés"))
                elif pessoa and any(t[:, 1].min() > s_[1] and t[:, 0].min() - .25 < s_[0] < t[:, 0].max() + .25 for t in telhas): ruim.setdefault(nome, []).append((f, "pés mais altos na tela que o telhado vizinho: lê como voando"))
            for x in gente:
                d = q.get("b_" + x["fig"]) or {}; so = [v for k, (v, _) in d.items() if base(k) == f"b_{x['fig']}_sola"]
                if so: ps = np.concatenate(so); alt = max(v[:, 1].max() for v, _ in d.values()) - ps[:, 1].min(); olha(x["fig"], ps, max(.3, alt / 1.5), True)
            for n, d in q.items():
                if not n.startswith("o_") or base(n)[2:] not in bichos: continue
                P = [v for k, (v, _) in d.items() if base(k) == PE_BICHO]
                for i in range(0, len(P) - 7, 8): w = np.concatenate(P[i:i + 8]); olha(base(n)[2:], w, max(.3, float(np.ptp(w[:, 0])) * 3), False)  # oito garras = um bicho
        for nome, l in ruim.items():
            if len({f for f, _ in l}) >= min(2, len(fs)): r.append(dict(plano=ip + 1, tipo="sem_chao", quem=nome, com="", de=round(l[0][0] / fps, 2), ate=round(l[-1][0] / fps, 2), amostras=f"{len({f for f, _ in l})}/{len(fs)}", detalhe=l[len(l) // 2][1]))
    return r


PALMO = .11  # comprimento da mão aberta do boneco adulto, em metros da cena
SEGURA = {"segura", "agarra", "abraca", "empurra", "puxa", "corda", "volante"}  # as mãos têm de estar no objeto
EXPLICA = {"surge", "cai", "entra", "vem", "vai", "cresce", "sobe", "voa_camera", "chove", "cruza_dir", "cruza_esq", "ataca", "pancada", "encaixa", "escorrega", "dobra", "enche"}
SEM_CHAO = {"cai", "sobe", "voa", "flutua", "sai_cima"}; ACAO_NO_AR = {"cai", "rola", "pula", "aterrissa", "debate", "leva_no_peito", "leva_na_cabeca", "senta", "sentado"}; POSE_NO_AR = {"salto", "voa", "assusta"}


def _trechos(l, passo, fps, dura=.15):
    """trechos seguidos de True com mais de 'dura' segundos: [(primeiro, último índice)]"""
    r, i = [], 0
    while i < len(l):
        j = i
        while j < len(l) and l[j]: j += 1
        if (j - i) * passo / fps > dura: r.append((i, j - 1))
        i = max(j, i + 1)
    return r


def braco_torto(tronco, bracos):
    """tronco: matriz do tronco no mundo; bracos: (ombro, cotovelo) do esquerdo e do direito. Devolve o problema ou None"""
    I = np.linalg.inv(tronco)
    for lado, (om, co) in zip((-1, 1), bracos):
        o, q = ((I @ np.append(v, 1))[0] * lado for v in (om, co))
        if o < .09: return f"ombro a {o:.2f} do eixo do tronco (o lugar é .15)"
        if q < -.01: return f"cotovelo {-q:.2f} para o outro lado do peito: o tronco tem de virar para o objeto"
    return None


def cenas_soltas(c, props, passo=2):
    """as quatro conferências que faltavam (30/12): objeto fora da mão, coisa que surge no meio, plano sem o rosto e pé no ar"""
    Q = c.q["quadros"]; fps = c.q["fps"]; larg = c.q["w"] / c.q["h"]; r = []; pai = {f: i for i, l in enumerate(c.filhos) for f in l}
    loc = lambda f: {c.ids[v[0]]: v[1:] for v in Q[f]["n"]}
    def mundo(L, i):
        m = np.eye(4)
        while i is not None: m = (_mat(L[i]) if i in L else c.rep[i]) @ m; i = pai.get(i)
        return m
    escala = lambda L, i: float(max(abs(k) for k in L[i][7:10])) if i in L else float(np.linalg.norm(c.rep[i][:3, :3], axis=0).max())
    def pontos(L, raiz, filtro=lambda n: True):
        d, pilha = [], [(raiz, np.eye(4))]
        while pilha:
            i, m = pilha.pop(); m = m @ (_mat(L[i]) if i in L else c.rep[i])
            if abs(np.linalg.det(m[:3, :3])) < 1e-13: continue
            if i in c.mal and filtro(c.nome[i]): v, t = c.mal[i]; d.append((v @ m[:3, :3].T + m[:3, 3], t))
            pilha += [(k, m) for k in c.filhos[i]]
        return _junta(d)
    for ip, p in enumerate(props["planos"]):
        a, z = math.ceil(p["t"] * fps - 1e-4), min(len(Q) - 1, math.ceil((p["t"] + p["d"]) * fps - 1e-4) - 1)  # mesmo corte de cena.py: arredondar pegava um quadro do plano vizinho
        if z <= a: continue
        fs = list(range(a, z + 1, passo)); Ls = [loc(f) for f in fs]; atores, coisas = p.get("atores", []), p.get("coisas", [])
        marca = lambda tipo, quem, f0, f1, det, com="": r.append(dict(plano=ip + 1, tipo=tipo, quem=quem, com=com, de=round(f0 / fps, 2), ate=round(f1 / fps, 2), amostras="", detalhe=det))
        raiz_de = lambda obj: [i for n, i in c.raizes.items() if base(n) == "o_" + obj]
        # 1. fora da mão
        for x in atores:
            pre = "b_" + x["fig"]; e = c.raizes.get(pre); palmas = [i for i, n in enumerate(c.nome) if base(n) == pre + "_palma"]
            if e is None or len(palmas) < 2: continue
            casos = [(x[m], [k], .75) for k, m in enumerate(("mao_esq", "mao_dir")) if x.get(m)]; to = (x.get("toca") or "").split(":")
            if len(to) == 2 and to[1] in SEGURA and int(to[0]) < len(coisas): casos.append((coisas[int(to[0])]["obj"], [0, 1], 1.4))
            for obj, maos, folga in casos:
                fim = x.get("toca_ate", 1.01) if len(maos) > 1 else 1.01; ks = [k for k in sorted({round((len(fs) - 1) * u) for u in (.02, .2, .4, .6, .8, .98)}) if k / len(fs) < fim]; longe = []
                for k in ks:
                    L = Ls[k]; esc = escala(L, e)
                    if esc < 1e-3: continue
                    vivos = [i for i in raiz_de(obj) if escala(L, i) > 1e-3]
                    if not vivos: continue
                    pv = [pontos(L, i, lambda n: not n.startswith(("facho", "luz_", "linha"))) for i in vivos]
                    cam = Q[fs[k]]["cam"]; ol = np.array(cam["alvo"]) - np.array(cam["pos"]); ol = ol / np.linalg.norm(ol); chata = np.eye(3) - (1 - .35) * np.outer(ol, ol)  # a distância na profundidade quase não se vê: pesa 35%
                    centro = lambda q: chata @ (lambda m: m[:3, 3] + m[:3, :3] @ c.mal[q][0].mean(0))(mundo(L, q)); ds = [min(_dist(centro(palmas[m]), V_ @ chata, T_) for V_, T_ in pv) for m in maos]; d = max(ds) if len(maos) == 1 or to[1] == "agarra" else min(ds)
                    if d > folga * PALMO * esc: longe.append((k, d / (PALMO * esc)))
                if len(longe) >= max(2, .4 * len(ks)): marca("solto", x["fig"], fs[longe[0][0]], fs[longe[-1][0]], f"'{obj}' a {max(d for _, d in longe):.1f} palmo da mão que devia segurar", obj)
        # 1b. braço atravessando o peito
        for x in atores:
            pre = "b_" + x["fig"]; e = c.raizes.get(pre); tq = c.no.get(pre + "_quad"); bs = [[c.no.get(f"{pre}_bra{l}_{k}") for k in "ab"] for l in "ed"]
            if e is None or tq is None or any(q is None for b in bs for q in b): continue
            ks = sorted({round((len(fs) - 1) * u) for u in (.05, .2, .35, .5, .65, .8, .95)}); ruim = []
            for k in ks:
                L = Ls[k]
                if escala(L, e) < 1e-3: continue
                d = braco_torto(mundo(L, tq), [[mundo(L, q)[:3, 3] for q in b] for b in bs])
                if d: ruim.append((k, d))
            if len(ruim) >= max(2, .5 * len(ks)): marca("braco", x["fig"], fs[ruim[0][0]], fs[ruim[-1][0]], ruim[len(ruim) // 2][1])
        # 2. surge ou some no meio
        nomes = {o["obj"] for o in coisas}; todos = [(n, i) for n, i in c.raizes.items() if n.startswith("o_") and base(n)[2:] in nomes or n in {"b_" + x["fig"] for x in atores}]
        for n, i in todos:
            obj = base(n)[2:]; cs = [o for o in coisas if o["obj"] == obj]
            if n.startswith("o_") and (any(o.get("mov") in EXPLICA for o in cs) or obj in ("estouro", "floco", "pegada", "fumaca", "folha_cal", "cabo", "plateia_viva")): continue
            es = [escala(L, i) for L in Ls]; cheia = max(es)
            if cheia < 1e-3: continue
            for k in range(1, len(fs)):
                if min(es[k - 1], es[k]) > .05 * cheia or max(es[k - 1], es[k]) < .6 * cheia or fs[k] - a < 3: continue
                q = k if es[k] > es[k - 1] else k - 1; V_, T_ = pontos(Ls[q], i); s_, zc = _tela(Q[fs[q]]["cam"], V_, larg); s_ = np.clip(s_, 0, 1); lado = float(np.ptp(s_[:, 0])), float(np.ptp(s_[:, 1]))
                if lado[0] * lado[1] > .02: marca("surge", obj, fs[k], fs[k], f"{'aparece' if q == k else 'some'} de um quadro para o outro ({lado[0]:.0%} x {lado[1]:.0%} da tela); ponha desde o 1º quadro ou use 'surge', 'cai', 'vem'")
        # 3. rosto do ator principal fora do quadro (plano que nunca mostra o rosto é escolha: sapatos, mãos)
        pr = next((x for x in atores if not x.get("costas") and not x.get("sem_cabeca")), None); cb = c.no.get(f"b_{pr['fig']}_nariz") if pr else None
        if cb is not None:
            meio = c.mal[cb][0].mean(0); fora = []
            for f, L in zip(fs, Ls):
                m = mundo(L, cb); s_, _ = _tela(Q[f]["cam"], (m[:3, :3] @ meio + m[:3, 3])[None], larg); fora.append(bool(abs(np.linalg.det(m[:3, :3])) < 1e-13 or ((s_ < 0) | (s_ > 1)).any()))
            if sum(fora) < .75 * len(fora):
                for i0, i1 in _trechos(fora, passo, fps):
                    if pr.get("mov", "fica").startswith("sai_") and i1 == len(fs) - 1 or pr.get("aparece") is not None and i0 == 0: continue
                    marca("sem_rosto", pr["fig"], fs[i0], fs[i1], f"{(i1 - i0 + 1) * passo / fps:.2f} s sem o rosto no quadro")
        # 4. pés no ar
        for x in atores:
            to = (x.get("toca") or "").split(":")[-1]; mov = x.get("mov", "fica")
            if (x.get("dy") or 0) or any(o["obj"] == "alasca_chao" for o in coisas) or mov in SEM_CHAO or mov.startswith("corre") or x.get("dispara") or x.get("caido") or to in ("crista", "rolo", "puxa") or {k["nome"] for k in x.get("acoes") or []} & ACAO_NO_AR or any(k.get("voa") for k in x.get("acoes") or []) or {k["corpo"] for k in x["chaves"]} & POSE_NO_AR: continue
            so = [i for i, n in enumerate(c.nome) if base(n) == f"b_{x['fig']}_sola"]; e = c.raizes.get("b_" + x["fig"]); ar = []; alto = 0
            for f, L in zip(fs, Ls):
                pt = []
                for i in so: m = mundo(L, i); pt.append(c.mal[i][0] @ m[:3, :3].T + m[:3, 3])
                h = min(float(v[:, 1].min()) for v in pt) if pt else 0; s_ = _tela(Q[f]["cam"], np.concatenate(pt), larg)[0].mean(0) if pt else np.zeros(2); ruim = h > .10 * max(.3, escala(L, e)) and bool(((s_ > 0) & (s_ < 1)).all()); ar.append(ruim); alto = max(alto, h if ruim else 0)
            for i0, i1 in _trechos(ar, passo, fps)[:1]: marca("no_ar", x["fig"], fs[i0], fs[i1], f"solas a {alto:.2f} m do chão")
    return r


def confere(props, pasta, amostras=6):
    c = Cena(pasta); Q = c.q["quadros"]; fps = c.q["fps"]; larg = c.q["w"] / c.q["h"]; achados = []; leg = _legendas(props, Q); atores = {"b_" + f["id"] for f in props["elenco"]}
    quais = lambda n: n in atores or n.startswith(("o_", "numero"))
    for ip, p in enumerate(props["planos"]):
        a, z = round(p["t"] * fps), min(len(Q) - 1, round((p["t"] + p["d"]) * fps) - 1); fs = sorted({round(a + (z - a) * k / (amostras - 1)) for k in range(amostras)}); viu = collections.defaultdict(list)
        toca = {x["fig"] for x in p.get("atores", []) if x.get("toca")}; fundo_ = {o["obj"] for o in p.get("coisas", []) if (o.get("prof") or 0) >= .6 and not o.get("rotulo")}; passa = {o["obj"] for o in p.get("coisas", []) if o.get("mov") in ("cai", "vem", "ataca", "chove", "cruza_dir", "cruza_esq", "voa_camera", "surge")}
        solto, perto, cabecas = [], [], []
        for f in fs:
            q = c.quadro(f, quais); cam = Q[f]["cam"]; o = np.array(cam["pos"]); caixa, texto = leg(f / fps, ip); objs = {n: d for n, d in q.items() if n not in atores}
            tudo = {n: _junta(d.values()) for n, d in objs.items()}; gente = [n for n in q if n in atores]; rostos = []
            for g in gente:
                d = q[g]; pre = g + "_"; pega = lambda *ks: [v for n, v in d.items() if base(n)[len(pre):] in ks]
                cab, _ = _junta(pega("cabeca")); cen = cab.mean(0); nariz = pega("nariz")[0][0].mean(0); frente = nariz - cen; frente /= np.linalg.norm(frente); olha = float(frente @ ((o - cen) / np.linalg.norm(o - cen)))
                bocas = [v.mean(0) for v, _ in pega("boca", "oh")][:1]; olhos = [v.mean(0) + frente * .01 for v, _ in pega("pupila")]
                sobr = [v.mean(0) + frente * .01 for v, _ in pega("sobr")]
                r = np.linalg.norm(cab - cen, axis=1).mean(); lados = np.cross((0, 1, 0), frente); pb = [b + lados * k * r * .22 for b in bocas for k in (-1, 0, 1)] or [cen + frente * r * .95 - np.array((0, r * .5, 0))]; pts = np.array(olhos + pb)
                # o que pode tapar: mãos, braços, aba do capacete e todo objeto (a própria cabeça não conta)
                fora = [v for n, v in d.items() if base(n)[len(pre):] in ("palma", "dedo", "polegar", "punho", "brae_a", "brae_b", "brad_a", "brad_b", "casco", "pala", "lanterna", "lant_b", "lant_a", "sapato", "sola")]
                quem = [("o próprio corpo ou capacete", _junta(fora))] + [(n[2:] if n.startswith("o_") else n, t) for n, t in tudo.items()] + [(h[2:], _junta(q[h].values())) for h in gente if h != g]
                sc, zc = _tela(cam, pts, larg); alt = float(np.ptp(_tela(cam, cab, larg)[0][:, 1]))
                if alt > .035:  # rosto pequeno demais não se cobra
                    for nome, (V, T) in quem:
                        k = _tapados(o, pts, V, T, .004); 
                        if nome.startswith("o próprio") and sobr and _tapados(o, sobr, V, T, .004).all(): viu["rosto", g[2:], "capacete"].append((f, "aba do capacete tapa as sobrancelhas"))
                        if k[2:].mean() > .5 or k[:2].any(): viu["rosto", g[2:], base(nome)].append((f, ("boca" if k[2:].mean() > .5 else "") + (" e " if k[2:].mean() > .5 and k[:2].any() else "") + ("olho" if k[:2].any() else "")))
                    if olha < .35: viu["rosto", g[2:], "virado"].append((f, f"rosto {math.degrees(math.acos(max(-1, min(1, olha)))):.0f}° para fora da câmera"))
                    if ((sc < .01) | (sc > .99)).any(): viu["rosto", g[2:], "borda"].append((f, "rosto cortado pela borda"))
                    rostos.append(_tela(cam, pts, larg)[0])
                if g == "b_host":  # braço pendurado: as duas palmas abaixo do cinto e coladas no corpo, com ele em pé
                    palmas = [v.mean(0) for v, _ in pega("palma")]; pe = min(v[:, 1].min() for v, _ in pega("sola")); h = cen[1] - pe; cabecas.append(alt)
                    toca_ = any(np.linalg.norm(V[:, None] - np.array(palmas)[None], axis=2).min() < .11 * h for n, (V, T) in tudo.items() if len(V) and not n.startswith(("o_estouro", "o_floco", "numero"))); perto.append(toca_)
                    solto.append(not toca_ and h > .75 * max([h] + [s_[1] for s_ in solto]) and all(m[1] - pe < .50 * h and np.hypot(m[0] - cen[0], m[2] - cen[2]) < .42 * h for m in palmas)); solto[-1] = (solto[-1], h)
                partes = dict(cabeça=_junta(pega("cabeca", "casco", "pala"))[0][::29], braço=_junta(pega("brae_b", "brad_b", "brae_a", "brad_a"))[0][::23], mão=_junta(pega("palma"))[0][::31])
                for n, (V, T) in tudo.items():
                    if n.startswith(("o_pegada", "o_estouro", "o_floco", "numero", "o_cabo")): continue
                    for parte, P in partes.items():
                        k = _dentro(P, V, T) / max(1, len(P)); lim = dict(cabeça=.04, braço=.10, mão=.55 if g[2:] in toca else .3)[parte]
                        if k > lim: viu["dentro", g[2:], base(n)[2:] + " / " + parte].append((f, f"{parte} {k:.0%} dentro"))
            for n, (V, T) in tudo.items():
                nome = base(n)[2:] if n.startswith("o_") else "numero"
                if nome in SEM_CORTE or nome in fundo_ or not n.startswith(("o_", "numero")): continue
                s, zc = _tela(cam, V, larg); area = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); m = s[T].mean(1); fo = ((m < 0) | (m > 1)).any(1); k = float(area[fo].sum() / area.sum())
                if k > .12 and not (nome in passa and f < fs[-2]): viu["cortado", nome, ""].append((f, f"{k:.0%} fora do quadro"))
            if caixa:
                for r in rostos:
                    k = ((r[:, 0] > caixa[0]) & (r[:, 0] < caixa[2]) & (r[:, 1] > caixa[1]) & (r[:, 1] < caixa[3])).mean()
                    if k > .2: viu["legenda", "rosto", ""].append((f, f"'{texto}' cobre o rosto"))
                for n, d in objs.items():
                    letra = [v for k_, v in d.items() if base(k_) in ("et_t", "et_u", "num", "rot", "et_g")]; mostra = [v for k_, v in d.items() if base(k_) == "disco"][:1]
                    for tipo, L, lim in (("nome ou número", letra, .25), ("mostrador", mostra, .12)):
                        if not L or n.startswith("o_estouro"): continue
                        s = _tela(cam, _junta(L)[0], larg)[0]; s0, s1 = s.min(0), s.max(0); A = max(1e-9, float(np.prod(s1 - s0))); I = max(0, min(s1[0], caixa[2]) - max(s0[0], caixa[0])) * max(0, min(s1[1], caixa[3]) - max(s0[1], caixa[1]))
                        if I / A > lim: viu["legenda", tipo, base(n)[2:] if n.startswith("o_") else "placa"].append((f, f"'{texto}' cobre {I / A:.0%}"))
        hs = next((x for x in p.get("atores", []) if x["fig"] == "host"), None)
        if hs and solto:
            x = _passivo(p, hs, sum(k for k, _ in solto) / len(solto), not any(perto)); dd = dict(plano=ip + 1, quem="host", com="", de=round(p["t"], 2), ate=round(p["t"] + p["d"], 2), amostras="")
            if x: achados.append(dict(dd, tipo="passivo", detalhe=x))
            if max(cabecas) < .065: achados.append(dict(dd, tipo="pequeno", detalhe=f"cabeça com {max(cabecas):.1%} da altura da tela"))
        for (tipo, a_, b_), l in viu.items():
            l = list({f: (f, x) for f, x in l}.values())
            if len(l) < 2 and tipo not in ("dentro", "rosto"): continue  # um instante só, em movimento, o olho não pega
            achados.append(dict(plano=ip + 1, tipo=tipo, quem=a_, com=b_, de=round(l[0][0] / fps, 2), ate=round(l[-1][0] / fps, 2), amostras=f"{len(l)}/{len(fs)}", detalhe=l[len(l) // 2][1]))
    # quanto a tela anda nos primeiros 0,5 s: deslocamento médio na tela dos vértices de atores e objetos
    P0 = [c.quadro(f, quais) for f in range(0, min(len(Q), int(.5 * fps) + 1), 3)]; mv = []
    for (fa, A), (fb, B) in zip(zip(range(0, 99, 3), P0), zip(range(3, 99, 3), P0[1:])):
        for n in A.keys() & B.keys():
            for k in A[n].keys() & B[n].keys(): sa, sb = _tela(Q[fa]["cam"], A[n][k][0], larg)[0], _tela(Q[fb]["cam"], B[n][k][0], larg)[0]; mv.append((float(np.linalg.norm((sb - sa) * (larg, 1), axis=1).mean()) / 3 * fps, float(np.prod(np.ptp(sa, 0)))))
    vel = sum(v * w for v, w in mv) / max(1e-9, sum(w for _, w in mv)); achados.insert(0, dict(plano=1, tipo="movimento", quem="abertura", com="", de=0, ate=.5, amostras="", detalhe=f"{vel:.3f} alturas de tela por segundo" + (" (PARADO: abaixo de 0,06)" if vel < .06 else "")))
    achados += cenas_soltas(c, props) + sem_chao(c, props) + regras(props)
    ks = [(ip + 1, k) for ip, p in enumerate(props["planos"]) for x in p.get("atores", []) if x["fig"] == "host" for k in x["chaves"]]
    for nome, grupo, mx, campo in (("cara de susto", SUSTOS, MAX_SUSTO, "rosto"), ("mão na cabeça", MAO_CABECA, MAX_CABECA, "corpo")):
        l = sorted({i for i, k in ks if k[campo] in grupo})
        if len(l) > mx: achados.append(dict(plano=0, tipo="repete", quem=nome, com="", de=0, ate=0, amostras=f"{len(l)}/{len(props['planos'])}", detalhe=f"planos {l}; o máximo é {mx}"))
    return achados


def linhas(achados): return [f"- plano {a['plano']} [{a['tipo']}] {a['quem']}{' x ' + a['com'] if a['com'] else ''} {a['de']}-{a['ate']} s ({a['amostras']}): {a['detalhe']}" for a in achados]


if __name__ == "__main__":
    if "--so-novas" in sys.argv: c_, p_ = Cena(sys.argv[2]), json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")); print("\n".join(linhas(cenas_soltas(c_, p_) + sem_chao(c_, p_)))); sys.exit()
    print("\n".join(linhas(confere(json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 6))))

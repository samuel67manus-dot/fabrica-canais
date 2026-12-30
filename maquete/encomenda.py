"""Encomenda de objetos (30/12/2026): peça que a IA escreve quando o assunto do dia não existe no catálogo.
O código dela NUNCA roda na fábrica nem no cena.py. Ele roda uma vez na caixa fechada (este arquivo com --caixa: processo à parte, sem
segredo no ambiente, sem abrir arquivo nem rede, com teto de tempo e memória) e de lá só sai uma lista de passos em JSON
("cilindro de raio tal aqui"). O cena.py refaz a peça desses passos, conferidos um a um: é dado, não programa.
uso: --caixa (entrada: {"nome", "codigo"}; saída: passos) · --mede (entrada: peça; saída: medidas)"""
import ast, json, math, re, sys

RECUSA = "peça recusada: "
COR = re.compile(r"^#[0-9a-fA-F]{6}$")
TEX = ("vinil", "liso", "metal", "madeira", "pano", "trico", "papel", "pele", "reboco", "sal", "neve")
PARTES = ("caixa", "cil", "esfera", "torno", "tubo", "malha", "prisma", "texto", "vazio", "mexe")
LIMITES = dict(codigo=14000, passos=420, numeros=60000)
C_FALSA = "#0c0d0e"  # cor de mentira: mostra onde a peça usa a cor pedida na prancheta


class Recusa(Exception): pass


# ------------------------------------------------------------ 1) o que o código PODE ter (o resto é recusado)
NOS = {getattr(ast, n) for n in ("Module FunctionDef arguments arg Return Assign AugAssign For If Expr Pass Break Continue BoolOp NamedExpr BinOp UnaryOp Lambda IfExp Dict Set "
       "ListComp SetComp DictComp GeneratorExp Compare Call JoinedStr FormattedValue Constant Attribute Subscript Starred Name List Tuple Slice Load Store comprehension keyword "
       "Add Sub Mult Div FloorDiv Mod Pow And Or Not UAdd USub Eq NotEq Lt LtE Gt GtE In NotIn Is IsNot").split()}
INOFENSIVOS = {n: __builtins__[n] if isinstance(__builtins__, dict) else getattr(__builtins__, n) for n in
               "range len min max abs sum round enumerate zip sorted reversed list tuple dict set int float bool str any all map filter".split()}
AJUDAS = ("mat", "clareia", "acaso", "casca", "olhos", "roda", "math", "W2", "pi")
METODOS = {"append", "extend", "insert", "items", "keys", "values", "copy", "location", "rotation_euler", "scale"}
DE_MATH = {n for n in dir(math) if not n.startswith("_")}


def confere_codigo(codigo, nome):
    """lista do que está errado no código, sem rodar nada; vazia = pode ir para a caixa"""
    if len(codigo) > LIMITES["codigo"]: return [f"código com {len(codigo)} letras; o teto é {LIMITES['codigo']}"]
    try: arv = ast.parse(codigo)
    except (SyntaxError, ValueError, RecursionError, MemoryError) as e: return [f"o Python não lê o código: {e}"]
    f = arv.body[0] if len(arv.body) == 1 else None
    if not isinstance(f, ast.FunctionDef) or f.name != "_" + nome or [a.arg for a in f.args.args] != ["r", "c"] or f.args.vararg or f.args.kwarg or f.args.kwonlyargs or f.args.posonlyargs or f.args.defaults or f.decorator_list:
        return [f"a resposta tem que ser uma função só: def _{nome}(r, c): ... (nada antes, nada depois, sem import)"]
    erros, nos = [], list(ast.walk(arv)); meus = {n.id for n in nos if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)} | {n.arg for n in nos if isinstance(n, ast.arg)} | {n.name for n in nos if isinstance(n, ast.FunctionDef)} - {f.name}
    pode = meus | set(INOFENSIVOS) | set(AJUDAS) | set(PARTES)
    for n in nos:
        li = f"linha {getattr(n, 'lineno', '?')}: "
        if type(n) not in NOS: erros.append(li + f"'{type(n).__name__}' não é permitido (só contas, listas, for, if, def e lambda)")
        elif isinstance(n, ast.FunctionDef) and n.decorator_list: erros.append(li + "decorador não é permitido")
        elif isinstance(n, ast.Name) and ("__" in n.id or (isinstance(n.ctx, ast.Load) and n.id not in pode)): erros.append(li + f"o nome '{n.id}' não existe aqui")
        elif isinstance(n, ast.Attribute):
            conta = isinstance(n.value, ast.Name) and n.value.id == "math" and "math" not in meus
            if n.attr.startswith("_") or n.attr not in (DE_MATH if conta else METODOS): erros.append(li + f"'.{n.attr}' não é permitido")
        elif isinstance(n, (ast.arg, ast.keyword)) and "__" in (n.arg or ""): erros.append(li + f"o nome '{n.arg}' não é permitido")
        elif isinstance(n, ast.Constant) and not isinstance(n.value, (int, float, str, bool, type(None))): erros.append(li + "constante de tipo estranho")
    return list(dict.fromkeys(erros))[:12]


# ------------------------------------------------------------ 2) os passos: cada parâmetro com o seu tipo e a sua faixa
def _n(v, a, b, quem):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v): raise Recusa(f"{quem} tem que ser número (veio {str(v)[:40]!r})")
    if not a <= v <= b: raise Recusa(f"{quem} = {v:g} fora da faixa de {a:g} a {b:g}")
    return v if isinstance(v, int) else round(v, 5)


def _v(v, k, a, b, quem):
    if not isinstance(v, (list, tuple)) or len(v) != k: raise Recusa(f"{quem} tem que ter {k} números (veio {str(v)[:60]!r})")
    return [_n(x, a, b, quem) for x in v]


def _pts(v, k, mi, ma, quem, a=-1.5, b=1.5):
    if not isinstance(v, (list, tuple)) or not mi <= len(v) <= ma: raise Recusa(f"{quem} tem que ser uma lista de {mi} a {ma} pontos")
    return [_v(p, k, a, b, quem) for p in v]


def _um(v, l, quem):
    if v not in l: raise Recusa(f"{quem} = {str(v)[:40]!r}; use {', '.join(map(str, l))}")
    return v


def _faces(v, quem):
    if not isinstance(v, (list, tuple)) or not 1 <= len(v) <= 4000: raise Recusa(f"{quem} tem que ser uma lista de 1 a 4000 faces")
    for f in v:
        if not isinstance(f, (list, tuple)) or not 3 <= len(f) <= 64 or any(isinstance(i, bool) or not isinstance(i, int) or i < 0 for i in f): raise Recusa(f"{quem}: cada face é uma lista de 3 ou mais índices de vértice")
    return [list(f) for f in v] if len({len(f) for f in v}) == 1 else [[f[0], f[i], f[i + 1]] for f in v for i in range(1, len(f) - 1)]


def _txt(v, quem):
    if not isinstance(v, str) or not 1 <= len(v) <= 40 or any(ord(x) < 32 and x != "\n" for x in v): raise Recusa(f"{quem} tem que ser um texto de 1 a 40 letras")
    return v


G = 7  # ângulos em radianos: até pouco mais de uma volta
TIPO = {  # nome do parâmetro -> conferência; vale para todas as formas
    "nome": lambda v: re.sub(r"[^a-z0-9_]", "_", _txt(v, "nome").lower()), "dim": lambda v: _v(v, 3, .0005, 1.5, "dim"), "pos": lambda v: _v(v, 3, -1.5, 1.5, "pos"), "rot": lambda v: _v(v, 3, -G, G, "rot"),
    "esc": lambda v: _v(v if isinstance(v, (list, tuple)) else (v,) * 3, 3, .004, 12, "esc"), "r": lambda v: _n(v, 0, 1, "r"), "r2": lambda v: None if v is None else _n(v, 0, 1, "r2"), "h": lambda v: _n(v, .0005, 1.5, "h"), "bev": lambda v: _n(v, 0, .3, "bev"),
    "seg": lambda v: int(_n(v, 3, 64, "seg")), "lados": lambda v: int(_n(v, 3, 32, "lados")), "passos": lambda v: int(_n(v, 1, 12, "passos")), "fim": lambda v: _n(v, .02, 6, "fim"), "ciclo": lambda v: bool(v), "liso": lambda v: bool(v),
    "perfil": lambda v: [[_n(q[0], 0, 1.5, "raio do perfil"), q[1]] for q in _pts(v, 2, 2, 80, "perfil")], "pontos": lambda v: _pts(v, 3, 2, 120, "pontos"), "vs": lambda v: _pts(v, 3, 3, 4000, "vs"), "fs": lambda v: _faces(v, "fs"), "pl": lambda v: _pts(v, 2, 3, 120, "pl"),
    "y0": lambda v: _n(v, -1, 1, "y0"), "y1": lambda v: _n(v, -1, 1, "y1"), "s": lambda v: _txt(v, "s"), "tam": lambda v: _n(v, .005, .8, "tam"), "prof": lambda v: _n(v, .0005, .2, "prof"),
    "eixo": lambda v: _um(v, ("X", "Y", "Z"), "eixo"), "graus": lambda v: _n(v, -180, 180, "graus"), "modo": lambda v: _um(v, ("balanca", "abre", "gira"), "modo"), "ritmo": lambda v: _n(v, .1, 6, "ritmo"), "fase": lambda v: _n(v, 0, 1, "fase")}
O3 = (0, 0, 0); FALTA = object()
FORMAS = {  # os mesmos nomes e a mesma ordem do kit.py; `pos`, `rot` e `esc` valem em todas
    "caixa": dict(nome=FALTA, dim=FALTA, pos=O3, m=FALTA, bev=.015, pai=None, rot=O3), "cil": dict(nome=FALTA, r=FALTA, h=FALTA, pos=O3, m=FALTA, rot=O3, pai=None, seg=28, r2=None),
    "esfera": dict(nome=FALTA, r=FALTA, pos=O3, m=FALTA, esc=(1, 1, 1), pai=None, seg=24, rot=O3), "torno": dict(nome=FALTA, perfil=FALTA, m=FALTA, pos=O3, rot=O3, pai=None, seg=28),
    "tubo": dict(nome=FALTA, pontos=FALTA, r=FALTA, m=FALTA, pai=None, ciclo=False, lados=10, passos=6, fim=1.0, pos=O3, rot=O3), "malha": dict(nome=FALTA, vs=FALTA, fs=FALTA, m=FALTA, pai=None, liso=False, pos=O3, rot=O3),
    "prisma": dict(nome=FALTA, pl=FALTA, y0=FALTA, y1=FALTA, m=FALTA, pai=None, pos=O3, rot=O3), "texto": dict(nome=FALTA, s=FALTA, tam=FALTA, pos=FALTA, m=FALTA, rot=(math.pi / 2, 0, 0), prof=.006, pai=None),
    "vazio": dict(nome=FALTA, pos=O3, pai=None, rot=O3), "mexe": dict(nome=FALTA, pos=O3, pai=None, eixo="X", graus=15, modo="balanca", ritmo=1.0, fase=0, rot=O3)}
MAT = dict(cor=FALTA, rug=.6, metal=0, emite=0, alfa=1, tex=None, cor2=None, verniz=None)
_u = lambda q, b=1: lambda v: None if v is None else _n(v, 0, b, q)
TIPO_MAT = dict(rug=_u("rug"), metal=_u("metal"), emite=_u("emite", 1.5), alfa=lambda v: _n(v, .08, 1, "alfa"), tex=lambda v: None if v is None else _um(v, TEX, "tex"), verniz=_u("verniz"),
                cor2=lambda v: None if v is None else v if isinstance(v, str) and COR.match(v) else _um(v, ("#rrggbb",), "cor2"))


def _cor(v):
    """#rrggbb, ou ["c", clareza, "#padrão"]: a cor que a prancheta pedir"""
    if isinstance(v, str) and COR.match(v): return v
    if isinstance(v, list) and len(v) == 3 and v[0] == "c" and isinstance(v[2], str) and COR.match(v[2]): return ["c", _n(v[1], .1, 4, "clareza"), v[2]]
    raise Recusa(f"cor = {str(v)[:40]!r}; use '#rrggbb'")


def _completa(nome, tabela, args, kw):
    if len(args) > len(tabela): raise Recusa(f"{nome}: parâmetros demais")
    d = dict(zip(tabela, args))
    for k, v in kw.items():
        if k == "mats" and nome == "malha": k, v = "m", v[0] if isinstance(v, (list, tuple)) and v else v
        if k not in tabela and not (k in ("rot", "esc") and nome in PARTES): raise Recusa(f"{nome} não tem o parâmetro '{k}'; tem {', '.join(tabela)}")
        d[k] = v
    if falta := [k for k, p in tabela.items() if p is FALTA and k not in d]: raise Recusa(f"{nome}: faltou {', '.join(falta)}")
    return {**{k: p for k, p in tabela.items() if p is not FALTA}, **d}


def enxuga(p):
    """a mesma peça sem o que é padrão, para guardar pequena"""
    return {**p, "passos": [{k: v for k, v in q.items() if k in ("f", "nome") or v != (list(x) if isinstance(x := FORMAS[q["f"]].get(k, FALTA), tuple) else x)} for q in p["passos"]]}


def confere_peca(p):
    """a peça guardada (JSON) passada a limpo: só formas da lista, só números na faixa. É isto que o cena.py aceita montar."""
    if not isinstance(p, dict) or not isinstance(p.get("passos"), list) or not isinstance(p.get("mats"), list): raise Recusa("peça sem passos")
    if not 1 <= len(p["passos"]) <= LIMITES["passos"] or len(p["mats"]) > LIMITES["passos"] * 2: raise Recusa(f"{len(p['passos'])} passos; o teto é {LIMITES['passos']}")
    mats = [{"cor": _cor(m.get("cor")), **{k: TIPO_MAT[k](v) for k, v in m.items() if k != "cor"}} for m in p["mats"]]; passos = []
    for i, q in enumerate(p["passos"]):
        f = _um(q.get("f"), PARTES, "forma"); d = _completa(f, FORMAS[f], (), {k: v for k, v in q.items() if k != "f"}); r = {"f": f}
        for k, v in d.items():
            if k == "pai":
                if v is not None and not (isinstance(v, int) and 0 <= v < i and passos[v]["f"] in ("vazio", "mexe")): raise Recusa(f"{d['nome']}: o pai tem que ser r, um vazio ou um mexe")
                r[k] = v
            elif k == "m": r[k] = int(_n(v, 0, len(mats) - 1, "material"))
            else: r[k] = TIPO[k](v)
        if f == "malha" and max(map(max, r["fs"])) >= len(r["vs"]): raise Recusa(f"{r['nome']}: face com índice de vértice que não existe")
        passos.append(r)
    if sum(len(q.get("vs", ())) * 3 + len(q.get("fs", ())) * 4 + len(q.get("pontos", ())) * 3 for q in passos) > LIMITES["numeros"]: raise Recusa("malha grande demais")
    aj = p.get("ajuste") or [1, 0, 0, 0]
    return dict(mats=mats, passos=passos, ajuste=[_n(aj[0], .3, 3, "ajuste"), *_v(aj[1:], 3, -1.5, 1.5, "ajuste")])


# ------------------------------------------------------------ 3) a caixa: roda o código e anota os passos
class Coisa_:
    """o que uma forma devolve: dá para usar como pai (vazio e mexe) e acertar posição, giro e escala"""
    __slots__ = ("i", "d")
    def __init__(s, i, d): s.i, s.d = i, d
    location = property(lambda s: s.d["pos"], lambda s, v: s.d.__setitem__("pos", v))
    rotation_euler = property(lambda s: s.d["rot"], lambda s, v: s.d.__setitem__("rot", v))
    scale = property(lambda s: s.d.get("esc", (1, 1, 1)), lambda s, v: s.d.__setitem__("esc", v))


class Mat_:
    __slots__ = ("i",)
    def __init__(s, i): s.i = i


def _anota(f_, cor):
    """chama a função da peça com formas que só anotam; devolve {mats, passos}"""
    mats, passos, raiz, sorte = [], [], Coisa_(None, {}), [1]
    def mat(*a, **k):
        d = _completa("mat", MAT, a, k); q = d["cor"]
        if isinstance(q, str) and q.startswith(C_FALSA): d["cor"] = ["c", float(q[8:] or 1), "#000000"]
        else: _cor(q)
        mats.append({k: v for k, v in d.items() if k == "cor" or v != MAT[k]}); return Mat_(len(mats) - 1)
    def forma(nome):
        def faz(*a, **k):
            if len(passos) >= LIMITES["passos"]: raise Recusa(f"mais de {LIMITES['passos']} peças")
            d = _completa(nome, FORMAS[nome], a, k); p = d.get("pai"); m = d.get("m")
            if p is not None and not isinstance(p, Coisa_): raise Recusa(f"{nome}: 'pai' tem que ser r ou o que vazio/mexe devolveu")
            if p is not None: d["pai"] = p.i
            if "m" in d: d["m"] = (m if isinstance(m, Mat_) else mat(m) if isinstance(m, str) else (_ for _ in ()).throw(Recusa(f"{nome}: 'm' tem que ser um mat(...) ou '#rrggbb'"))).i
            for q, v in d.items():  # confere já, para o erro sair com a linha certa
                if q not in ("pai", "m"): d[q] = TIPO[q](v)
            passos.append({"f": nome, **d}); return Coisa_(len(passos) - 1, passos[-1])
        return faz
    def clareia(q, k):
        if isinstance(q, str) and q.startswith(C_FALSA): return f"{C_FALSA} {float(q[8:] or 1) * k}"
        return _clareia(_cor(q), k)
    def acaso(a=0.0, b=1.0): sorte[0] = (sorte[0] * 48271) % 2147483647; return a + (b - a) * sorte[0] / 2147483647
    def casca(centro, raios, lado=0, cima=0, fora=0):
        raios = raios if isinstance(raios, (list, tuple)) else (raios,) * 3; a, b = math.radians(lado), math.radians(cima); u = (math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))
        return tuple(centro[k] + u[k] * (raios[k] + fora) for k in range(3))
    def roda(n, raio, centro=(0, 0, 0), eixo="Z", ini=0, volta=360):
        s = []
        for k in range(int(n)): a = math.radians(ini + volta * k / n); u, v = raio * math.cos(a), raio * math.sin(a); s.append(tuple(centro[i] + q for i, q in enumerate({"X": (0, u, v), "Y": (u, 0, v), "Z": (u, v, 0)}[_um(eixo, ("X", "Y", "Z"), "eixo")])))
        return s
    F = {n: forma(n) for n in PARTES}
    def olhos(centro, abre, raio, pai=None, cor="#17100e", bravo=0):
        x, y, z = centro; B, P, L = mat("#ffffff", .15, verniz=1), mat(cor, .1, verniz=1), mat("#ffffff", .3, emite=1)
        for s in ((-1, 1) if abre else (0,)):
            q = (x + s * abre, y, z); dx = -s * raio * .10; F["esfera"]("olho", raio, q, B, (1, .55, 1.1), pai); F["esfera"]("pupila", raio * .58, (q[0] + dx, y - raio * .42, z - raio * .06), P, (1, .42, 1.1), pai); F["esfera"]("brilho", raio * .18, (q[0] + dx + raio * .2, y - raio * .64, z + raio * .2), L, (1, .5, 1), pai, 12)
            if bravo: F["caixa"]("sobrancelha", (raio * 2.1, raio * .5, raio * .42), (q[0], y - raio * .42, z + raio * 1.12), P, raio * .15, pai, (0, -s * .35 * bravo, 0))
    f_(dict(__builtins__={}, **INOFENSIVOS, **F, mat=mat, clareia=clareia, acaso=acaso, casca=casca, olhos=olhos, roda=roda, math=math, W2=math.pi * 2, pi=math.pi), raiz, cor)
    if raiz.d: raise Recusa("não mexa em r: posição e tamanho de r são do motor")
    return dict(mats=mats, passos=passos)


def _clareia(c, k): c = c.lstrip("#"); return "#" + "".join(f"{max(0, min(255, round(int(c[i:i + 2], 16) * k + (12 if k > 1 else 0)))):02x}" for i in (0, 2, 4))


def _caixa(entrada):
    nome, codigo = entrada["nome"], entrada["codigo"]; erros = confere_codigo(codigo, nome)
    if erros: return dict(erro=RECUSA + "; ".join(erros))
    prog = compile(codigo, "<peca>", "exec")
    def roda(amb, r, c): exec(prog, amb); amb["_" + nome](r, c)
    try:
        a = _anota(roda, None)
        try:  # 2ª passada com a cor de mentira: acha onde a cor da prancheta entra
            b = _anota(roda, C_FALSA)
            if len(a["mats"]) == len(b["mats"]) and len(a["passos"]) == len(b["passos"]):
                for x, y in zip(a["mats"], b["mats"]): x["cor"] = [*y["cor"][:2], x["cor"]] if isinstance(y["cor"], list) else x["cor"]
        except Exception: pass  # peça que não aceita cor: fica com a dela
        return dict(peca=enxuga(confere_peca(a)))
    except Exception as e:
        msg = str(e) if isinstance(e, Recusa) else "gastou memória demais" if isinstance(e, MemoryError) else "recursão sem fim" if isinstance(e, RecursionError) else f"{type(e).__name__}: {e}"; t, li = e.__traceback__, "?"
        while t: li = t.tb_lineno if t.tb_frame.f_code.co_filename == "<peca>" else li; t = t.tb_next
    return dict(erro=f"linha {li}: {msg[:300]}")


def _tranca():
    """tira do processo o que uma fuga precisaria: nenhum arquivo, conexão ou programa novo abre daqui em diante; tempo e memória com teto"""
    import resource as R
    for q, v in ((R.RLIMIT_CPU, 8), (R.RLIMIT_AS, 768 << 20), (R.RLIMIT_FSIZE, 0), (R.RLIMIT_CORE, 0), (R.RLIMIT_NPROC, 0), (R.RLIMIT_NOFILE, 3)): R.setrlimit(q, (v, v))


# ------------------------------------------------------------ 4) montar os passos com o kit (cena.py e a medida)
def montador(peca):
    """devolve a função (r, cor) que o objetos.faz chama, como a de qualquer objeto do catálogo"""
    p = confere_peca(peca)
    def faz(r, c):
        import kit as K
        e, *d = p["ajuste"]; base = K.vazio("en_base", d, r); base.scale = (e, e, e); feitos = []; r.partes = []
        mats = [K.mat(m["cor"] if isinstance(m["cor"], str) else (_clareia(c, m["cor"][1]) if m["cor"][1] != 1 else c) if c else m["cor"][2], **{k: v for k, v in m.items() if k != "cor"}) for m in p["mats"]]
        for q in p["passos"]:
            f, n = q["f"], "en_" + q["nome"]; pai = base if q.get("pai") is None else feitos[q["pai"]]; m = mats[q["m"]] if "m" in q else None
            if f == "caixa": o = K.caixa(n, q["dim"], m=m, bev=q["bev"], pai=pai)
            elif f == "cil": o = K.cil(n, q["r"], q["h"], m=m, pai=pai, seg=q["seg"], r2=q["r2"])
            elif f == "esfera": t = max(q["esc"]); o = K.esfera(n, max(q["r"] * t, .0005), m=m, pai=pai, seg=q["seg"]); q = {**q, "esc": [x / t for x in q["esc"]]}  # raio 1 esticado: a malha segue o tamanho final
            elif f == "torno": o = K.torno(n, q["perfil"], m, pai=pai, seg=q["seg"])
            elif f == "tubo": o = K.tubo(n, q["pontos"], q["r"], m, pai, q["ciclo"], q["lados"], q["passos"], q["fim"])
            elif f == "malha": o = K.malha(n, q["vs"], q["fs"], [m], pai, q["liso"])
            elif f == "prisma": o = _prisma(K, n, q["pl"], q["y0"], q["y1"], m, pai)
            elif f == "texto": o = K.texto(n, q["s"], q["tam"], q["pos"], m, prof=q["prof"], pai=pai)
            else: o = K.vazio(n, q["pos"], pai)
            o.location, o.rotation_euler = q["pos"], q["rot"]
            if "esc" in q: o.scale = q["esc"]
            if f == "mexe": r.partes.append((o, "XYZ".index(q["eixo"]), math.radians(q["graus"]), q["modo"], q["ritmo"], q["fase"], tuple(q["rot"])))
            feitos.append(o)
    return faz


def _prisma(K, nome, pl, y0, y1, m, pai):
    """contorno (x, z) em qualquer sentido, com reentrância ou não, e espessura de y0 a y1"""
    import numpy as np
    P = np.array(pl, float); P = P if K._area(P) > 0 else P[::-1]; k = len(P); y0, y1 = min(y0, y1), max(y0, y1); T = K._orelhas(P); vs = [(x, y, z) for y in (y0, y1) for x, z in P]
    g = [K._faces(vs, [(a, b, c) for a, b, c in T] + [(k + c, k + b, k + a) for a, b, c in T], False), K._faces(vs, [((i + 1) % k, i, k + i, k + (i + 1) % k) for i in range(k)], k > 14)]
    return K.Obj(nome, g, [m], pai)


def anima(r, mov, tl, dt, d):
    """partes que mexem: 'balanca' vive o tempo todo (e bate forte quando o objeto age), 'gira' não para, 'abre' só com mov abre, aberta ou fecha"""
    forte = 1 if mov in ("treme", "balanca", "bufa", "ataca", "vem", "grita", "corre", "cai", "surge") else .4; mola = lambda u: 1 - math.exp(-7 * u) * math.cos(13 * u) if u > 0 else 0
    for o, e, g, modo, ritmo, fase, rot in r.partes:
        a = g * forte * math.sin(2 * math.pi * (tl * ritmo + fase)) if modo == "balanca" else 2 * math.pi * tl * ritmo * (1 if g >= 0 else -1) if modo == "gira" else g * (1 if mov == "aberta" else mola(dt) if mov == "abre" else 1 - min(1, max(0, dt) / .3) if mov == "fecha" else 0)
        q = list(rot); q[e] += a; o.rotation_euler = q


# ------------------------------------------------------------ 5) medir a peça montada
def mede(peca):
    import numpy as np, kit as K
    r = K.vazio("o_peca"); montador(peca)(r, None); V = []
    def mundo(o):
        m = np.eye(4)
        while o is not None: m = np.array(o.matrix_basis.l, float) @ m; o = o.parent
        return m
    for o in K._objetos:
        if not o.malha: continue
        m = mundo(o); tri = np.concatenate([np.concatenate([C[:, [0, i, i + 1]] for i in range(1, C.shape[1] - 1)]) for C, *_ in o.malha]); w = tri @ m[:3, :3].T + m[:3, 3]
        V.append((o, m, w, tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)))
    if not V: return dict(pecas=0)
    X = np.concatenate([w.reshape(-1, 3) for _, _, w, _, _ in V]); a, b = X.min(0), X.max(0); tam = float((b - a).max()); n = len(V)
    # soltas: ninguém encosta (vértice de uma dentro da caixa da outra, no espaço da outra, com folga de 1,2% do tamanho)
    g = np.random.default_rng(1)
    def corpo(w):  # pontos na pele e por dentro da peça (o meio de dois pontos da pele)
        ar = np.linalg.norm(np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]), axis=1) + 1e-12; t = g.choice(len(w), 260, p=ar / ar.sum()); u = g.dirichlet((1, 1, 1), 260); q = (w[t] * u[..., None]).sum(1); return np.concatenate([q, (q[:130] + q[130:]) / 2])
    pai = list(range(n)); acha = lambda i: i if pai[i] == i else acha(pai[i]); f = .012 * tam
    cx = [(w.reshape(-1, 3).min(0) - f, w.reshape(-1, 3).max(0) + f) for _, _, w, _, _ in V]; am = [corpo(w) for _, _, w, _, _ in V]
    for i in range(n):
        for j in range(n):
            if i == j or acha(i) == acha(j) or (cx[i][0] > cx[j][1]).any() or (cx[j][0] > cx[i][1]).any(): continue
            _, m, _, lo, hi = V[j]; q = (am[i] - m[:3, 3]) @ np.linalg.inv(m[:3, :3]).T; e = f / np.maximum(np.linalg.norm(m[:3, :3], axis=0), 1e-6)
            if ((q > lo - e) & (q < hi + e)).all(1).any(): pai[acha(i)] = acha(j)
    vol = [float(np.prod(np.maximum(c[1] - c[0], .01))) for c in cx]; gr = {}
    for i in range(n): gr.setdefault(acha(i), []).append(i)
    maior = max(gr, key=lambda k: sum(vol[i] for i in gr[k])); nome = lambda i: re.sub(r"\.\d+$", "", V[i][0].name)[3:]
    # escondidas: nenhuma vista (frente, costas, lados, cima, três quartos) enxerga a peça
    P, dono = [], []
    for i, (_, _, w, _, _) in enumerate(V):
        ar = np.linalg.norm(np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0]), axis=1) / 2; s = ar.sum(); k = int(min(40000, max(60, s / (.011 * tam) ** 2 * 9)))
        if s <= 0: continue
        t = g.choice(len(w), k, p=ar / s); u, v = g.random((2, k)); q = u + v > 1; u, v = np.where(q, 1 - u, u), np.where(q, 1 - v, v); P.append(w[t, 0] + u[:, None] * (w[t, 1] - w[t, 0]) + v[:, None] * (w[t, 2] - w[t, 0])); dono.append(np.full(k, i))
    # vidro não esconde ninguém: só as opacas tapam
    P, dono = np.concatenate(P), np.concatenate(dono); cheio = np.array([not o.mats or o.mats[0]["alfa"] > .8 for o, *_ in V]); visto, frente = np.zeros(n), np.zeros(n); tot = np.bincount(dono, minlength=n)
    for k, dr in enumerate(((0, 1, 0), (.45, .8, -.35), (-.45, .8, -.35), (0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, .05, -1))):
        dr = np.array(dr, float); dr /= np.linalg.norm(dr); ux = np.cross(dr, (0, 0, 1.)); ux /= np.linalg.norm(ux); uy = np.cross(ux, dr); c = np.stack([P @ ux, P @ uy], 1); c = ((c - c.min(0)) / (.011 * tam)).astype(int); id_ = c[:, 0] * 4096 + c[:, 1]; z = P @ dr
        _, inv = np.unique(id_, return_inverse=True); zm = np.full(inv.max() + 1, 9.); np.minimum.at(zm, inv[cheio[dono]], z[cheio[dono]]); ok = z <= zm[inv] + .010 * tam; q = np.bincount(dono[ok], minlength=n) / np.maximum(tot, 1); visto = np.maximum(visto, q); frente = np.maximum(frente, q) if k < 3 else frente
    ch = X[X[:, 2] < a[2] + .035 * tam]; meio = P.mean(0)
    def beira(z, s):  # onde a mão encosta de lado, na altura z
        q = P[(abs(P[:, 2] - z) < .05 * tam) & (abs(P[:, 1] - meio[1]) < .3 * (b - a)[1] + .02)]; return float((q[:, 0] * s).max() * s) if len(q) else float(b[0] if s > 0 else a[0])
    mz = float((a[2] + b[2]) / 2); y = float(meio[1])
    return dict(pecas=n, tri=int(sum(len(w) for _, _, w, _, _ in V)), min=a.round(4).tolist(), max=b.round(4).tolist(), cores=len({str(o.mats[0]["cor"]) for o, *_ in V if o.mats}), soltas=sorted({nome(i) for k, l in gr.items() if k != maior for i in l}),
                escondidas=sorted({nome(i) for i in range(n) if visto[i] < .02} - {nome(i) for i in range(n) if visto[i] >= .02}), sem_frente=sorted({nome(i) for i in range(n) if nome(i).startswith(("olho", "pupila")) and frente[i] < .05}), n_esc=int((visto < .02).sum()),
                apoio=[*ch.min(0)[:2].round(4).tolist(), *ch.max(0)[:2].round(4).tolist()], meio=meio.round(4).tolist(), claras=int(sum(o.mats[0]["alfa"] < .5 for o, *_ in V if o.mats)),
                mao=[[round(beira(mz + h * tam, s), 4), round(y, 4), round(mz + h * tam, 4)] for s in (-1, 1) for h in (.08, -.06)])


if __name__ == "__main__":
    dado = sys.stdin.read()
    if sys.argv[1:] == ["--caixa"]:
        entrada = json.loads(dado); _tranca(); saida = _caixa(entrada)
    else: import pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); saida = mede(json.loads(dado))
    sys.stdout.write(json.dumps(saida, ensure_ascii=True))

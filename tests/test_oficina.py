"""Oficina de objetos: a caixa recusa código malicioso, a peça é medida, o erro volta para a IA e sem a chave nada muda."""
import json
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest

from fabrica import config, maquete, oficina, orbita_fatos as o
from fabrica.config import ErroFabrica
from maquete import encomenda as caixa

RAIZ = Path(__file__).resolve().parent.parent
PECAS = json.loads((RAIZ / "tests" / "dados" / "oficina-pecas.json").read_text(encoding="utf-8"))
SAPO, CODIGO = oficina.Encomenda(**PECAS[0]["encomenda"]), PECAS[0]["codigo"]


@pytest.fixture(autouse=True)
def _estante_de_teste(monkeypatch, tmp_path):
    monkeypatch.setattr(oficina, "ESTANTE", tmp_path / "objetos")
    monkeypatch.setattr(oficina, "_FALHOU", {})


MALVADOS = {
    "import": "import os",
    "import dentro de conta": "x = __import__('os').environ",
    "from": "from os import environ",
    "open": "open('/proc/self/environ').read()",
    "exec": "exec('import os')",
    "eval": "eval('1')",
    "compile": "compile('1', 'a', 'eval')",
    "getattr": "getattr(r, 'd')",
    "globals": "globals()",
    "vars": "vars(r)",
    "type": "type(r)",
    "print": "print(1)",
    "classe da tupla": "().__class__.__base__.__subclasses__()",
    "globals da função": "caixa.__globals__",
    "código da lambda": "(lambda: 0).__code__",
    "formatação que lê atributo": "'{0.__class__}'.format(r)",
    "f-string com atributo": "x = f'{r.__class__}'",
    "atributo interno": "r.d",
    "quadro do gerador": "(x for x in [1]).gi_frame",
    "nome com sublinhas": "__builtins__",
    "parâmetro com sublinhas": "f = lambda __class__: 1",
    "classe": "class A: pass",
    "try": "try:\n        pass\n    except Exception as e: pass",
    "with": "with r: pass",
    "while": "while True: pass",
    "global": "global x",
    "del": "del r",
    "async": "[await x for x in []]",
    "math trocado": "math = r; math.sin.__self__",
}


@pytest.mark.parametrize("nome", MALVADOS)
def test_codigo_malicioso_nem_roda(nome):
    codigo = f"def _sapo(r, c):\n    {MALVADOS[nome]}\n    esfera('a', .3, (0, 0, 0), '#ff0000', pai=r)\n"
    assert caixa.confere_codigo(codigo, "sapo")
    d = oficina._roda("--caixa", {"nome": "sapo", "codigo": codigo}, 20)
    assert "peca" not in d and d["erro"].startswith(caixa.RECUSA)


@pytest.mark.parametrize("codigo", ["import os\ndef _sapo(r, c): pass", "@len\ndef _sapo(r, c): pass", "def _sapo(r, c=open('x')): pass", "def _outro(r, c): pass", "def _sapo(r, c): pass\nx = 1", "x" * 20000, "(" * 5000])
def test_so_aceita_a_funcao_pedida(codigo):
    assert caixa.confere_codigo(codigo, "sapo")


@pytest.mark.parametrize("corpo,motivo", [
    ("x = 'a' * 10 ** 11", "memória"), ("x = [0] * (10 ** 10)", "memória"), ("x = 10 ** 10 ** 9", "tempo"), ("x = sum(1 for a in range(10 ** 12))", "tempo"),
    ("f = lambda: f()\n    f()", "recursão"), ("for k in range(9999): esfera('a', .1, (0, 0, 0), '#ff0000', pai=r)", "mais de"),
    ("esfera('a', .1, (0, 0, 9e9), '#ff0000', pai=r)", "fora da faixa"), ("esfera('a', .1, (0, 0, 0), mat('#fff', tex='ceu'), pai=r)", "#rrggbb"),
    ("esfera('a', .1, (0, 0, 0), mat('#ffffff', tex='ceu'), pai=r)", "use vinil"), ("cil('a', .1, .1, (0, 0, 0), '#ff0000', seg=10 ** 9)", "fora da faixa"),
    ("e = esfera('a', .1, (0, 0, 0), '#ff0000')\n    esfera('b', .1, (0, 0, 0), '#ff0000', pai=e)", "pai"), ("r.scale = (9, 9, 9)", "não mexa em r")])
def test_exagero_vira_recado_para_a_ia(corpo, motivo):
    d = oficina._roda("--caixa", {"nome": "sapo", "codigo": f"def _sapo(r, c):\n    {corpo}\n"}, 20)
    assert motivo in d["erro"], d


def test_a_caixa_nao_abre_arquivo_nem_rede_e_nao_ve_segredo(monkeypatch):
    """mesmo que o filtro falhasse: depois da tranca, nada abre; e o ambiente do processo não tem segredo nenhum"""
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "segredo"); monkeypatch.setenv("FABRICA_SEGREDO", "segredo"); monkeypatch.setenv("GH_TOKEN", "segredo")
    assert "segredo" not in str(oficina._amb())
    fuga = ("import sys, os, socket\nsys.path.insert(0, %r)\nimport encomenda\nencomenda._tranca()\nr = []\n"
            "for f in (lambda: open('/proc/self/environ'), lambda: open('/tmp/x', 'w'), lambda: socket.socket(), lambda: os.pipe()):\n"
            "    try: f(); r.append('abriu')\n    except OSError: r.append('fechado')\nprint(r, 'segredo' in str(dict(os.environ)))\n") % str(RAIZ / "maquete")
    r = subprocess.run([sys.executable, "-c", fuga], env=oficina._amb(), capture_output=True, text=True)
    assert r.stdout.strip() == "['fechado', 'fechado', 'fechado', 'fechado'] False", r.stdout + r.stderr


@pytest.mark.parametrize("d", PECAS, ids=lambda d: d["encomenda"]["nome"])
def test_cinco_pecas_escritas_so_com_o_pedido_passam(d):
    e = oficina.Encomenda(**d["encomenda"]); p = oficina.conferir(e, d["codigo"]); m = p["medidas"]
    assert abs(m["min"][2] + .3) < .002 and abs(max(b - a for a, b in zip(m["min"], m["max"])) - .6) < .005
    assert m["tri"] < 20000 and len(json.dumps(p)) < 60000


def test_exemplos_do_pedido_passam_na_conferencia():
    """o pedido ensina com código que a própria caixa aceita, e cita todas as formas e ajudas"""
    t = oficina.pedido(SAPO)
    for nome in ("berco", "tesoura", "coruja"):
        cod = next(x for x in oficina._exemplos().split("\n\n") if x.startswith(f"def _{nome}(")); assert not caixa.confere_codigo(cod, nome) and cod in t
    assert oficina.conferir(oficina.Encomenda(nome="coruja", descricao="coruja marrom de olhos grandes", tamanho_cm=[24, 20, 32]), oficina._BICHO)
    assert all(f"{n}(" in t for n in (*caixa.PARTES, "mat", "clareia", "acaso", "casca", "olhos", "roda"))
    assert "ELA FOI RECUSADA" not in t and "solta no ar" in oficina.pedido(SAPO, "perna solta no ar", CODIGO)


@pytest.mark.parametrize("troca,motivo", [
    (("(x * .115, -.10, .10), Vd", "(x * .115, -.10, .50), Vd"), "soltas"), (("olhos((0, -.165, .105)", "olhos((0, .0, .0)"), "olhos"),
    (("esfera(\"corpo\", 1, corpo, Vd, cr, r)", "esfera(\"corpo\", 1, corpo, Vd, (.2, .2, .9), r)"), "maior lado")])
def test_medida_pega_peca_solta_enterrada_e_fora_do_tamanho(troca, motivo):
    assert troca[0] in CODIGO
    with pytest.raises(ErroFabrica, match=motivo): oficina.conferir(SAPO, CODIGO.replace(*troca))


def test_cor_da_prancheta_entra_na_cor_principal():
    p = oficina.conferir(SAPO, CODIGO)["peca"]; cores = [m["cor"] for m in p["mats"]]
    assert ["c", 1.0, "#4fb342"] in cores and any(isinstance(c, list) and c[1] == .6 for c in cores)


def test_erro_volta_para_a_ia_e_a_terceira_vale():
    vistos, respostas = [], ["def _sapo(r, c):\n    import os\n", "```python\ndef _sapo(r, c):\n    esfera('a', .3, (0, 0, 0), '#ff0000')\n```", CODIGO]
    d = oficina.fazer(SAPO, lambda t: vistos.append(t) or respostas[len(vistos) - 1])
    assert len(vistos) == 3 and "RECUSADA" not in vistos[0] and "não é permitido" in vistos[1] and "o mínimo é" in vistos[2]
    assert json.loads((oficina.ESTANTE / "sapo.json").read_text(encoding="utf-8"))["medidas"] == d["medidas"] and "sapo" in oficina.estante()


def _canal(liga=True):
    c = config.carregar_canal("scale-shock"); c["motor_25d"] = {**c["motor_25d"], **({"encomendas": True} if liga else {})}; return c


def test_sem_a_chave_nada_muda():
    c = _canal(False); assert not oficina.ligada(c) and maquete.catalogo(c) == maquete.OBJETOS_3D
    oficina.fazer(SAPO, lambda t: CODIGO); assert maquete.catalogo(c) == maquete.OBJETOS_3D and "sapo" in maquete.catalogo(_canal())
    assert "encomendas" not in str(o.PranchetaFato.model_json_schema()) + str(o.Prancheta25D.model_json_schema())
    rot = {"titulo": "t"}; cenas = [{"fala": "a frog"}]
    assert "ENCOMENDA" not in o._pedido(c, rot, cenas, None) and "'sapo' (sapo verde" in o._pedido(_canal(), rot, cenas, None)
    velho = config.carregar_canal("tiny-big-facts"); velho["motor_25d"] = {**(velho.get("motor_25d") or {}), "motor": None, "encomendas": True}
    assert not oficina.ligada(velho)  # canal 2.5D ignora a chave


def _prancheta(troca="relogio", n=99, enc=True):
    """a prancheta de teste do canal com o objeto trocado pela encomenda nos n primeiros planos em que ele aparece"""
    d = json.loads((RAIZ / "tests" / "dados" / "prancheta-25d-scale-shock.json").read_text(encoding="utf-8"))
    for p in d["planos"]:
        for q in p.get("coisas", []):
            if q["obj"] == troca and n > 0: q["obj"] = "sapo"; [q.pop(k, None) for k in ("rotulo", "estrago", "andou")]; n -= 1
        for a in p.get("atores", []):
            if a.get("toca") and any(q["obj"] == "sapo" for q in p.get("coisas", [])): a["toca"] = a["toca"][:2] + "segura"
    if enc: d["encomendas"] = [SAPO.model_dump()]
    return o.PranchetaEncomenda.model_validate(d)


def test_validar_aceita_a_encomenda_e_cobra_o_uso():
    c = _canal(); cat = maquete.OBJETOS_3D; pr = _prancheta()
    assert any(q.obj == "sapo" for p in pr.planos for q in p.coisas)
    falta = lambda x, k: [e for e in o.validar(x, k, []) if "sapo" in e]
    assert not falta(pr, c) and any("não existe no 3D" in e for e in falta(pr, _canal(False)))
    assert any("não aparece" in e for e in o._encomendas(_prancheta(n=0), {"sapo"}, cat))
    q = next(q for p in pr.planos for q in p.coisas if q.obj == "sapo"); q.rotulo = "FROG"
    assert any("não leva 'rotulo'" in e for e in o._encomendas(pr, {"sapo"}, cat))
    pr.encomendas[0].nome = "relogio"; assert any("já existe" in e for e in o._encomendas(pr, {"relogio"}, cat))


def test_montar_faz_a_peca_ou_refaz_a_prancheta_sem_ela(monkeypatch):
    c, dada, feed = _canal(), [], []
    monkeypatch.setattr(o, "validar", lambda pr, *a: o._encomendas(pr, {e.nome for e in pr.encomendas}, maquete.catalogo(c)))
    fora = _prancheta(n=0, enc=False); com = _prancheta()
    com.planos[0].coisas = [q for q in com.planos[0].coisas if q.obj != "sapo"]; com.planos[1].coisas.append(o.CoisaFato(obj="sapo", x=540, y=1500, prof=.1))
    monkeypatch.setattr(o, "dirigir", lambda *a, **k: feed.append(a[3]) or dada.pop(0))
    monkeypatch.setattr(oficina, "_chama", lambda t: "def _sapo(r, c): pass")  # a IA não consegue
    dada[:] = [com, fora]; assert o.montar(c, {}, [], tentativas=1) is fora
    assert "refaça a prancheta sem 'sapo'" in feed[1] and not oficina.estante()
    com.planos[0].coisas.append(o.CoisaFato(obj="sapo", x=540, y=1500, prof=.1)); oficina._FALHOU.clear(); dada[:] = [com]
    with pytest.raises(oficina.PecaPrincipal, match="objeto principal"): o.montar(c, {}, [])
    oficina._FALHOU.clear(); monkeypatch.setattr(oficina, "_chama", lambda t: CODIGO); dada[:] = [com]
    assert o.montar(c, {}, []) is com and "sapo" in oficina.estante()
    monkeypatch.setattr(oficina, "_chama", lambda t: pytest.fail("peça pronta não se pede de novo")); dada[:] = [com]; assert o.montar(c, {}, []) is com


def test_cena_monta_a_peca_guardada_sem_rodar_o_codigo_dela(tmp_path):
    d = oficina.conferir(SAPO, CODIGO); fig = config.carregar_canal("scale-shock")["motor_25d"]["apresentador"] | {"id": "host"}
    ator = {"fig": "host", "x": 300, "mov": "fica", "mao_dir": "sapo", "toca": "0:segura", "chaves": [{"q": 0, "corpo": "neutro", "rosto": "fala"}]}
    base = {"d": .2, "fundo": "ss_laboratorio", "quadro": "corpo", "luz": "dia", "camera": "parada", "efeitos": []}
    props = {"duracao": .4, "direcao": {"paleta": "scale"}, "elenco": [fig], "boca": [0] * 14, "legendas": [], "encomendas": {"sapo": {"peca": d["peca"], "mao": d["mao"]}},
             "planos": [{**base, "t": 0, "atores": [ator], "coisas": [{"obj": "sapo", "x": 700, "y": 1500, "prof": .1, "mov": "treme"}]}, {**base, "t": .2, "atores": [], "coisas": [{"obj": "sapo", "x": 500, "y": 1500, "prof": .1, "cor": "#ff0000", "mov": "surge"}]}]}
    maquete._exportar(props, tmp_path / "s"); b = (tmp_path / "s" / "cena.glb").read_bytes(); j = json.loads(b[20:20 + int.from_bytes(b[12:16], "little")]); nomes = [n["name"] for n in j["nodes"]]
    assert "o_sapo" in nomes and "en_corpo" in nomes and "en_corpo.001" in nomes and any(m["name"] == "mff0000" for m in j["materials"])
    q = json.loads((tmp_path / "s" / "quadros.json").read_text(encoding="utf-8")); assert "en_papo" in q["nos"]  # o papo mexe
    props["encomendas"]["sapo"]["peca"]["passos"][0]["f"] = "exec"
    with pytest.raises(ErroFabrica, match="forma"): maquete._exportar(props, tmp_path / "s2")


def test_estante_ignora_arquivo_adulterado_e_o_workflow_grava(monkeypatch, tmp_path):
    from fabrica import mesclar
    oficina.fazer(SAPO, lambda t: CODIGO); arq = oficina.ESTANTE / "sapo.json"
    copia, main = tmp_path / "copia", tmp_path / "main"; (copia / "estado" / "objetos").mkdir(parents=True); (copia / "estado" / "objetos" / "sapo.json").write_bytes(arq.read_bytes())
    monkeypatch.setattr(mesclar, "RAIZ", main); assert mesclar.mesclar(copia) == [os.path.join("estado", "objetos", "sapo.json")]
    monkeypatch.setattr(oficina, "ESTANTE", main / "estado" / "objetos"); assert list(oficina.estante()) == ["sapo"]
    d = json.loads(arq.read_text(encoding="utf-8")); d["peca"]["passos"][0]["f"] = "__import__"; (oficina.ESTANTE / "sapo.json").write_text(json.dumps(d)); assert oficina.estante() == {}
    assert "git add estado" in (RAIZ / ".github" / "workflows" / "fabrica.yml").read_text(encoding="utf-8")

"""Motor massinha (stop motion em three.js): catálogo, liga pelo yaml, peneira da peça encomendada e, com node e WebGL, a cena de verdade."""
import copy
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from fabrica import config, maquete, massinha, oficina, orbita_fatos
from fabrica.config import ErroFabrica

RAIZ = Path(__file__).resolve().parent.parent
PRONTO = bool(shutil.which("node")) and (massinha.PASTA / "node_modules/gl/build/Release/webgl.node").exists()
com_motor = pytest.mark.skipif(not PRONTO, reason="sem node ou sem massinha/prepara.sh")

HOST = {"id": "host", "porte": "crianca", "jeito": "nervoso", "pele": "#B97A56", "cabelo": "gorro", "cor_cabelo": "#2A1A3A", "cor_cabeca": "#FFD23F", "barba": "nenhuma",
        "roupa": "colete", "cor_roupa": "#3BCEAC", "cor_detalhe": "#1B1464"}
PECA = "(kit) => { const { THREE, sd, op, piece } = kit, g = new THREE.Group(); g.add(piece(op.blend(.05, sd.sphere(0, .3, 0, .3), sd.sphere(0, .7, 0, .22)), [-.36, -.05, -.36, .36, 1, .36], 0xf07fa8, { seed: 1, detail: 30, floor: 0 })); return g; }"


def ator(**k):
    return {"fig": "host", "x": 300, "prof": 0, "tam": 1, "mov": "fica", "chaves": [{"q": 0, "corpo": "parado", "rosto": "riso", "vira": .3}]} | k


def coisa(obj="cachorro", **k):
    return {"obj": obj, "x": 760, "y": 1400, "tam": 1.5, "q": 0, "ate": 1, "mov": "fica", "prof": .03} | k


def filme(*planos, **k):
    pl = [{"trecho": "x", "fundo": "tbf_cozinha", "luz": "dia", "quadro": "corpo", "camera": "parada", "atores": [ator()], "coisas": [coisa()], "numero": None} | p | {"t": i * .4, "d": .4} for i, p in enumerate(planos)]
    return {"duracao": .4 * len(pl), "elenco": [HOST], "boca": [0, .8] * 40, "legendas": [], "direcao": {"paleta": "tiny"}, "planos": pl} | k


def test_liga_pelo_yaml_e_sem_a_chave_nada_muda():
    c = {"slug": "x", "motor_25d": {"ligado": True, "motor": "massinha"}}
    assert orbita_fatos.em_3d(c) and orbita_fatos.motor_3d(c) is massinha
    assert orbita_fatos.motor_3d({"motor_25d": {"motor": "maquete"}}) is maquete
    assert not orbita_fatos.em_3d({"motor_25d": {"ligado": True}}) and not orbita_fatos.em_3d({})
    ligados = {a.stem for a in (RAIZ / "canais").glob("*.yaml") if "motor: massinha" in a.read_text(encoding="utf-8").split("motor_25d:")[-1]}
    assert ligados <= {"tiny-big-facts"}, "massinha só no Tiny, e só depois do teste de 02/01 (dono, 30/12/2026)"


def test_catalogo_e_nota():
    for n in ("cachorro", "gato", "sapo", "aranha", "peixe", "vaca", "copo", "tigela", "lupa", "relogio", "bando", "mourao", "moita", "teia"):
        assert n in massinha.OBJETOS_3D and n in massinha.NOTA_PRANCHETA
    assert {"tbf_quintal", "tbf_rua", "tbf_campus", "tbf_bairro", "tbf_ninho", "tbf_quarto", "tbf_cozinha", "tbf_bancada", "tbf_ceu"} == set(massinha.CENARIOS)
    assert not {"bicho", "x", "const", "topo", "poe"} & set(massinha.OBJETOS_3D)


def test_esquema_aceita_bebe_so_na_massinha():
    c = {"obj": "cachorro", "x": 500, "y": 1400, "mov": "bebe"}
    assert massinha.CoisaMassa(**c).mov == "bebe"
    with pytest.raises(ValueError):
        orbita_fatos.CoisaFato(**c)
    assert issubclass(massinha.ESQUEMA, orbita_fatos.PranchetaFato)


@pytest.mark.parametrize("ruim", ["(kit) => { while (true) {} }", "(kit) => kit.constructor.constructor(0)", "(kit) => { process.exit(0); }", "(kit) => kit['THREE']", "(kit) => { fetch(1); }",
                                  "(kit) => { const a = ![] + []; return a; }", "() => { return import(1); }", "(kit) => { const { sd } = kit; return globalThis; }", "function f(kit) { return 1; }"])
def test_peneira_recusa(ruim):
    assert massinha.peneira(ruim)


def test_peneira_aceita_a_peca_e_o_exemplo_do_pedido():
    md = (massinha.PASTA / "PEDIDO-PECA.md").read_text(encoding="utf-8")
    assert massinha.peneira(PECA) == [] and massinha.peneira(md[md.index("(kit) => { const {"):]) == []


def test_sem_motor_e_erro_da_fabrica(monkeypatch, tmp_path):
    monkeypatch.setattr(massinha, "PASTA", tmp_path)
    with pytest.raises(ErroFabrica, match="prepara.sh|Node"):
        massinha.conferir(filme({}), tmp_path / "s")


def test_reaproveita_as_poses_so_do_plano_que_nao_mudou():
    a = filme({}, {"quadro": "medio"}); b = copy.deepcopy(a); b["planos"][1]["quadro"] = "close"; b["planos"][0]["legenda_y"] = 1200
    assert massinha._marca(a, 0) == massinha._marca(b, 0) and massinha._marca(a, 1) != massinha._marca(b, 1)


@com_motor
def test_plano_bom_passa_na_conferencia(tmp_path):
    p = filme({"coisas": [coisa(mov="bebe"), coisa("tigela", x=560, tam=1)]}, {"fundo": "tbf_quintal", "atores": [ator(toca="0:lado")], "coisas": [coisa("caixa", x=700)]},
              {"fundo": "tbf_rua", "numero": {"texto": "12%", "rotulo": "of dogs"}, "atores": [ator(mao_dir="lupa")]}, {"fundo": "tbf_quarto", "luz": "noite", "coisas": [coisa("corvo", y=700)]},
              {"fundo": "tbf_rua", "quadro": "geral", "atores": [ator(mov="vem", prof=.9)], "coisas": []}, {"atores": [ator(mov="vem", dispara=3350)]})
    assert massinha.conferir(p, tmp_path) == []


@com_motor
def test_conferencia_acha_mao_no_vazio_e_rosto_tapado(tmp_path):
    p = filme({"atores": [ator(toca="3:lado")]}, {"atores": [ator(x=540, prof=.3), ator(x=540, tam=1.5, mov="vem", dispara=3350)], "coisas": []}, {"atores": [ator(x=540, prof=.3), ator(x=540, tam=1.5)], "coisas": []})
    tipos = {(q["plano"], q["tipo"]) for q in massinha.conferir(p, tmp_path)}
    assert (1, "nao_toca") in tipos and (2, "rosto_tapado") in tipos
    assert (3, "rosto_tapado") not in tipos  # quem está parado abre em leque sozinho


@com_motor
def test_todas_as_poses_e_todo_o_catalogo_montam(tmp_path):
    ts = massinha.POSES.read_text(encoding="utf-8"); import re
    corpos = re.findall(r"^  (\w+): \{", ts[ts.index("const CORPOS"):ts.index("const ROSTOS")], re.M); rostos = re.findall(r"^  (\w+): \{", ts[ts.index("const ROSTOS"):ts.index("NO_AR")], re.M)
    assert len(corpos) >= 45 and len(rostos) >= 15
    pl = [{"fundo": "tbf_bancada", "coisas": [], "atores": [ator(chaves=[{"q": 0, "corpo": corpos[k], "rosto": rostos[k % len(rostos)]}, {"q": .5, "corpo": corpos[(k + 1) % len(corpos)], "rosto": "fala"}])]} for k in range(0, len(corpos), 2)]
    soltos = [n for n in massinha.OBJETOS_3D if n not in ("trilha", "bando", "cadeia")]
    pl += [{"fundo": massinha.CENARIOS[k // 3 % len(massinha.CENARIOS)], "atores": [], "coisas": [coisa(n, x=250 + 290 * j, tam=.8) for j, n in enumerate(soltos[k:k + 3])]} for k in range(0, len(soltos), 3)]
    pl += [{"fundo": "tbf_bairro", "atores": [], "coisas": [coisa("trilha"), coisa("bando", rotulo="telhados", mov="acende")]}]
    pes = [q for q in massinha.conferir(filme(*pl), tmp_path) if q["tipo"] in ("flutua", "pe_no_ar")]
    assert pes == []


NOVOS = ("cavalo", "ovelha", "porco", "rato", "esquilo", "pato", "pombo")


def test_bichos_novos_estao_no_catalogo_e_na_nota():
    for n in NOVOS:
        assert n in massinha.OBJETOS_3D and n in massinha.BICHOS.split(", ") and n in massinha.NOTA_PRANCHETA


@com_motor
def test_bichos_novos_montam_sem_problema(tmp_path):
    """de frente, de lado, comendo, sozinhos e com o apresentador encostando a mão; 'abraca' na raça nova vai com uma mão só"""
    so = lambda n, **k: {"fundo": "tbf_quintal", "atores": [], "coisas": [coisa(n, x=540) | k]}
    pl = [q for n in NOVOS for q in (so(n), so(n, mov="come"), so(n, mov="espia", rumo=90, rotulo="desconfia"), {"fundo": "tbf_quintal", "atores": [ator(toca="0:lado")], "coisas": [coisa(n)]})]
    pl += [{"fundo": "tbf_quintal", "atores": [ator(toca="0:abraca")], "coisas": [coisa("cavalo", tam=t)]} for t in (1, 1.5, 2)] + [{"coisas": [coisa("cavalo", mov="bebe"), coisa("tigela", x=560, tam=1)]}]
    assert massinha.conferir(filme(*pl), tmp_path) == []


@com_motor
def test_objeto_desconhecido_e_erro_claro(tmp_path):
    with pytest.raises(ErroFabrica, match="submarino"):
        massinha.conferir(filme({"coisas": [coisa("submarino")]}), tmp_path)


@com_motor
def test_parados_e_video_curto(tmp_path):
    p = filme({"numero": {"texto": "4x", "rotulo": " "}}); import wave
    info = massinha.parados(p, tmp_path)
    assert [q["arquivo"] for q in info] == ["p01-000.0s.jpg"] and info[0]["numero"] == "4x" and (tmp_path / "juiz-prancheta" / info[0]["arquivo"]).stat().st_size > 9000
    with wave.open(str(tmp_path / "v.wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(b"\0\0" * 9600)
    v = massinha.renderizar(p | {"duracao": .2, "planos": [p["planos"][0] | {"d": .2}]}, tmp_path / "v.wav", tmp_path / "v.mp4")
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", str(v)], capture_output=True, text=True)
    assert r.stdout.strip() == "1080,1920,30/1"


com_caixa = pytest.mark.skipif(not PRONTO or not massinha._fecha(), reason="sem motor ou sem caixa fechada")
PECAS = json.loads((RAIZ / "tests" / "dados" / "massinha-pecas.json").read_text(encoding="utf-8"))
CAMALEAO, CODIGO = oficina.Encomenda(**PECAS[1]["encomenda"]), PECAS[1]["codigo"]


@pytest.fixture()
def estante(monkeypatch, tmp_path):
    monkeypatch.setattr(oficina, "ESTANTE", tmp_path / "objetos"); monkeypatch.setattr(oficina, "_FALHOU", {}); return tmp_path / "objetos"


def _canal(liga=True):
    c = config.carregar_canal("tiny-big-facts"); c["motor_25d"] = {**(c.get("motor_25d") or {}), "motor": "massinha", "encomendas": liga}; return c


@com_caixa
@pytest.mark.parametrize("d", PECAS, ids=lambda d: d["encomenda"]["nome"])
def test_tres_pecas_escritas_so_com_o_pedido_passam(d):
    m = massinha.conferir_encomenda(oficina.Encomenda(**d["encomenda"]), d["codigo"]); assert m["motor"] == "massinha" and m["medidas"]["tri"] < 60000


def test_pedido_sai_do_arquivo_mais_a_descricao():
    t = massinha.pedido_peca(CAMALEAO); assert t.startswith("# Peça nova em massinha") and CAMALEAO.descricao in t and "x de -0.50 a 0.50, y de 0 a 0.67" in t and "RECUSADA" not in t
    assert "ELA FOI RECUSADA" in massinha.pedido_peca(CAMALEAO, "peça 3 cortada", CODIGO) and "peça 3 cortada" in massinha.pedido_peca(CAMALEAO, "peça 3 cortada", CODIGO)


def test_medida_errada_volta_com_o_motivo():
    m = {"ok": True, "erros": [], "pecas": 9, "triangulos": 9000, "largura": 1.0, "altura": .67, "fundo": .3, "cores": 3}
    assert massinha.confere_medidas(m, CAMALEAO) == []
    assert "largura (x)" in "; ".join(massinha.confere_medidas(m | {"altura": 2.4}, CAMALEAO)) and "uma cor" in massinha.confere_medidas(m | {"cores": 1}, CAMALEAO)[0]


@com_caixa
def test_encomenda_faz_o_fluxo_todo_na_massinha(estante, tmp_path):
    vistos, respostas = [], ["(kit) => kit.constructor", "```js\n(kit) => { const { THREE, sd, piece } = kit, g = new THREE.Group(); g.add(piece(sd.sphere(0, .5, 0, .5), [-.55, -.05, -.55, .55, 1.05, .55], 0x55aa44, { seed: 1, detail: 30, floor: 0 })); return g; }\n```", CODIGO]
    d = oficina.fazer(CAMALEAO, lambda t: vistos.append(t) or respostas[len(vistos) - 1], motor="massinha")
    assert len(vistos) == 3 and "construção proibida" in vistos[1] and "o mínimo é 3" in vistos[2] and "olho" in vistos[0]
    assert (estante / "massinha" / "camaleao.json").exists() and oficina.estante() == {} and list(oficina.estante("massinha")) == ["camaleao"]  # a maquete não vê a peça da massinha
    assert "'camaleao' (" in oficina.nota("massinha") and "camaleao" not in oficina.nota()
    assert "camaleao" in massinha.catalogo(_canal()) and "camaleao" not in massinha.catalogo(_canal(False)) and "camaleao" not in maquete.catalogo({"motor_25d": {"motor": "maquete", "encomendas": True}})
    pecas = oficina.para_o_video({"camaleao", "cachorro"}, "massinha"); assert pecas == {"camaleao": {"massinha": d["codigo"]}}
    p = filme({"atores": [ator(toca="0:lado")], "coisas": [coisa("camaleao", x=720)]}, {"coisas": [coisa("camaleao", x=720, mov="surge")]}, encomendas=pecas)
    assert massinha.conferir(p, tmp_path / "c") == []
    info = massinha.parados(p, tmp_path / "p"); assert len(info) == 2 and not list((tmp_path / "p" / "massinha").glob("caixa*"))  # dois processos, cada um na sua caixa; as pastas somem no fim
    assert oficina.atender([CAMALEAO], {"camaleao"}, chama=lambda t: pytest.fail("peça pronta não se pede de novo"), motor="massinha") == []


def test_objeto_principal_sem_peca_reprova_a_volta(estante, monkeypatch):
    monkeypatch.setattr(massinha, "pode_encomendar", lambda: None); n = []
    with pytest.raises(oficina.PecaPrincipal, match="objeto principal"):
        oficina.atender([CAMALEAO], {"camaleao"}, chama=lambda t: n.append(t) or "(kit) => fetch(1)", motor="massinha")
    assert len(n) == 3 and oficina.falhou("camaleao", "massinha") and not oficina.falhou("camaleao")
    assert "refaça a prancheta sem 'camaleao'" in oficina.atender([CAMALEAO], set(), chama=lambda t: pytest.fail("não tenta de novo"), motor="massinha")[0]


def test_sem_caixa_fechada_nada_roda_e_a_ia_nem_e_chamada(estante, monkeypatch, tmp_path):
    monkeypatch.setattr(massinha, "_fecha", lambda: False); monkeypatch.setattr(massinha, "_pronto", lambda: None)
    with pytest.raises(ErroFabrica, match="caixa fechada"): massinha.conferir_peca(PECA)
    with pytest.raises(ErroFabrica, match="caixa fechada"): oficina.fazer(CAMALEAO, lambda t: pytest.fail("não gasta a IA"), motor="massinha")
    with pytest.raises(ErroFabrica, match="caixa fechada"): massinha.conferir(filme({"coisas": [coisa("bola2")]}, encomendas={"bola2": {"massinha": PECA}}), tmp_path)


def test_estante_da_massinha_ignora_codigo_adulterado(estante):
    d = CAMALEAO.model_dump() | {"motor": "massinha", "codigo": CODIGO}; p = estante / "massinha"; p.mkdir(parents=True)
    (p / "camaleao.json").write_text(json.dumps(d)); assert list(oficina.estante("massinha")) == ["camaleao"]
    (p / "camaleao.json").write_text(json.dumps(d | {"codigo": "(kit) => { fetch(1); }"})); assert oficina.estante("massinha") == {}


def test_prancheta_da_massinha_junta_os_movimentos_e_as_encomendas(monkeypatch):
    s = massinha.ESQUEMA_ENCOMENDA.model_json_schema(); assert "encomendas" in s["properties"] and "bebe" in json.dumps(s) and "encomendas" not in massinha.ESQUEMA.model_json_schema()["properties"]
    pedidos = []; monkeypatch.setattr(orbita_fatos.subprocess, "run", lambda cmd, **k: pedidos.append((cmd, k["input"])) or subprocess.CompletedProcess(cmd, 0, "{}", ""))
    for liga in (True, False):
        with pytest.raises(ErroFabrica): orbita_fatos.dirigir(_canal(liga), {"titulo": "t"}, [{"fala": "a chameleon"}])
    esq = [json.loads(c[c.index("--json-schema") + 1]) for c, _ in pedidos]; assert ["encomendas" in e["properties"] for e in esq] == [True, False]
    assert "ENCOMENDA DE OBJETO" in pedidos[0][1] and "pisca, olha e respira" in pedidos[0][1] and "ENCOMENDA" not in pedidos[1][1]
    pr = type("P", (), {"encomendas": [CAMALEAO], "planos": []})(); assert any("não aparece" in e for e in orbita_fatos._encomendas(pr, {"camaleao"}, massinha.OBJETOS_3D, "massinha"))
    assert any("já existe" in e for e in orbita_fatos._encomendas(type("P", (), {"encomendas": [], "planos": []})(), {"cachorro"}, massinha.OBJETOS_3D, "massinha"))


@com_motor
def test_o_conjunto_enche_o_quadro(tmp_path):
    p = filme({"atores": [ator()], "coisas": [coisa("corvo", x=760, tam=1.3)]}, {"fundo": "tbf_rua", "quadro": "geral", "atores": [ator(x=250)], "coisas": [coisa("corvo", x=600, y=600, prof=.5, tam=1.2)]}, {"atores": [ator(x=540)], "coisas": []}, {"quadro": "geral", "atores": [ator(x=200)], "coisas": [coisa("cachorro", x=880, mov="late")]})
    for r in massinha._desenha(p, tmp_path, [{"plano": i, "tempos": [], "saida": None} for i in range(4)], 270, 480, confere=True):
        o = r["ocupa"]; assert .5 <= o["alt"] <= (.93 if r["plano"] == 1 else .82) and .7 < o["y1"] <= .96, (r["plano"] + 1, o)


@com_motor
def test_nenhum_rosto_fica_tapado_e_quem_pousa_encosta(tmp_path):
    ninho = lambda n, x, **k: coisa(n, x=x, tam=1.05) | k
    p = filme({"fundo": "tbf_ninho", "atores": [], "coisas": [ninho("mae_corvo", 560, tam=1.25, prof=.15, mov="ergue", estrago=2), ninho("filhote", 330), ninho("filhote", 560, prof=.07), ninho("filhote", 790)]},
              {"fundo": "tbf_rua", "quadro": "geral", "coisas": [coisa("corvo", x=x, y=615, tam=1.28, prof=.52, mov="cochicha", rumo=r, andou=a) for x, r, a in ((545, 52, 1), (745, -6, 0))]},
              {"fundo": "tbf_quintal", "atores": [ator(x=540, dy=80, tam=1.25, prof=.08, chaves=[{"q": 0, "corpo": "encolhe", "rosto": "medo"}])], "coisas": [coisa("arbusto", x=540, tam=.86, prof=.02), coisa("bando", prof=.5, rotulo="cerca", mov="vira")]},
              {"fundo": "tbf_campus", "quadro": "geral", "atores": [ator(x=850)], "coisas": [coisa("bloco", x=850, y=257, rotulo="7", tam=1)]},
              {"fundo": "tbf_rua", "quadro": "corpo", "atores": [ator(x=540)], "coisas": [coisa("bando", prof=.5, rotulo="fio", mov="acende", andou=.25)], "numero": {"texto": "1 in 4", "rotulo": " "}})
    assert massinha.conferir(p, tmp_path) == []


@com_motor
def test_da_para_contar_o_bando_e_ler_o_cartaz(tmp_path):
    """1 em 4 e 2 em 3: cada corvo com 10,5% da largura ou mais e sem encostar no vizinho; cartaz entre a ave e o acusado, livre até na corrida final"""
    n = {"rotulo": "screamed"}; mostra = coisa("corvo", x=905, y=959, tam=1.72, mov="mostra", estrago=1); mourao = coisa("mourao", x=905, tam=1.19)
    p = filme({"fundo": "tbf_rua", "atores": [ator(x=560, gesto="cobre")], "coisas": [coisa("bando", prof=.5, rotulo="fio", mov="acende", andou=.25)], "numero": n | {"texto": "1 in 4"}},
              {"fundo": "tbf_rua", "atores": [ator(x=540, costas=True, gesto="cobre")], "coisas": [coisa("bando", prof=.5, rotulo="debrucados", mov="acende", andou=.67)], "numero": n | {"texto": "2 in 3"}},
              {"fundo": "tbf_quintal", "atores": [ator(x=75, passo="recua", gesto="si")], "coisas": [mostra, mourao]}, {"fundo": "tbf_quintal", "atores": [ator(x=930)], "coisas": [mostra | {"x": 200}, mourao | {"x": 200}]},
              {"fundo": "tbf_quintal", "atores": [ator(x=288, mov="vem", prof=.1, dispara=3350, rumo=62)], "coisas": [mostra | {"x": 960, "estrago": 2}, mourao | {"x": 960}, coisa("bando", prof=.5, mov="decola", rotulo="revoada", andou=1)]},
              {"fundo": "tbf_quintal", "quadro": "close", "atores": [ator(x=540, gesto="bochechas")], "coisas": [coisa("bando", prof=.5, mov="vira", rotulo="atras")]})
    assert massinha.conferir(p, tmp_path) == []


@com_motor
def test_o_que_esta_na_mao_nao_encosta_na_cara_do_bicho(tmp_path):
    p = filme({"fundo": "tbf_bancada", "atores": [ator(x=330, mao_dir="lupa", chaves=[{"q": 0, "corpo": "segura_frente", "rosto": "fala", "vira": .3}])], "coisas": [coisa("cachorro", x=780, tam=1.6, mov="lingua")]})
    assert massinha.conferir(p, tmp_path) == []


@com_motor
@pytest.mark.skipif(shutil.which("unshare") is None or subprocess.run(["bash", "-c", "[ $(id -u) = 0 ] || sudo -n true"], capture_output=True).returncode != 0, reason="sem caixa fechada")
def test_peca_encomendada_roda_em_caixa_fechada(tmp_path):
    r = massinha.conferir_peca(PECA)
    assert r["ok"], r
    assert not massinha.conferir_peca(PECA.replace("[-.36, -.05, -.36, .36, 1, .36]", "[-.1, -.05, -.36, .1, .5, .36]"))["ok"], "peça cortada pelos limites tem de reprovar"
    # de dentro da caixa não se vê a fábrica nem o ambiente, e não há rede
    espia = tmp_path / "e"; espia.mkdir(); (espia / "e.json").write_text(json.dumps({"codigo": "(kit) => { throw new Error([process.env.FABRICA_SEGREDO, process.getuid(), Object.keys(process.env).length].join()); }"}))
    import os
    s = subprocess.run(["bash", str(massinha.PASTA / "isolado.sh"), str(espia), "peca.mjs", "e.json"], capture_output=True, text=True, env=dict(os.environ, FABRICA_SEGREDO="xyz"))
    assert "xyz" not in s.stdout and ",65534," in s.stdout, s.stdout + s.stderr
    p = filme({"coisas": [coisa("bolinha")]}, encomendas={"bolinha": {"massinha": PECA}})
    assert massinha.conferir(p, tmp_path / "c") == []


def _pr(coisas, encs=()):
    from types import SimpleNamespace as N
    return N(planos=[N(coisas=[N(obj=o, tam=t, mov=v) for o, t, v in l], atores=[]) for l in coisas], encomendas=[N(nome=n, descricao=d) for n, d in encs])


def test_regras_do_primeiro_ensaio():
    c = {"motor_25d": {"ligado": True, "motor": "massinha", "encomendas": True}}
    assert "use 'cavalo'" in massinha.regras(_pr([[("cavalo_sonda", 1, "fica")]], [("cavalo_sonda", "um cavalo com sonda no nariz")]), c)[0]
    r = massinha.regras(_pr([[("balde", 1, "fica")], [("esguicho", 1, "fica")]], [("esguicho", "esguicho verde que cai num balde cinza")]), c)
    assert len(r) == 1 and "'balde' também aparece solto" in r[0]
    igual, muda = [[("estomago", 1.7, "fica")]] * 3, [[("estomago", 1.2, "fica")], [("estomago", 1.5, "treme")], [("estomago", 1.9, "fica")]]
    e = [("estomago", "bolsa rosa com cara triste e tampa vermelha")]
    assert "3 vezes do mesmo jeito" in massinha.regras(_pr(igual, e), c)[0] and massinha.regras(_pr(muda, e), c) == []


def test_assunto_pequeno_e_legenda_na_cara():
    p = {"quadro": "corpo", "coisas": [coisa("cavalo")]}
    cx = lambda n, y0, y1: {"n": n, "x0": .3, "x1": .5, "y0": y0, "y1": y1}
    o = {"coisas": [cx("cavalo", .6, .8)], "cabecas": [cx("host", .3, .8)], "rostos": [cx("cavalo", .76, .8)]}
    assert [q["tipo"] for q in massinha._tamanhos(p, 1, o, {})] == ["assunto_pequeno", "legenda_no_rosto"]
    o = {"coisas": [cx("cavalo", .3, .8)], "cabecas": [cx("host", .3, .8)], "rostos": [cx("cavalo", .35, .45)]}
    assert massinha._tamanhos(p, 1, o, {}) == [] and massinha._tamanhos(p, 1, None, {}) == []


def test_contato_preso_e_liga():
    from types import SimpleNamespace as N
    co = lambda obj, **k: N(obj=obj, tam=1, mov="fica", preso=k.get("preso", ""), liga=k.get("liga", ""))
    p = lambda *c, a=0: N(coisas=list(c), atores=[N(mao_esq=None, mao_dir=None)] * a)
    ok = [p(co("cavalo"), co("balde", preso="0:patas")), p(co("cavalo"), co("balde"), co("mangueira", liga="0:nariz>1")), p(co("cavalo"), co("balde"), co("mangueira", liga="0:nariz>a0>1"), a=1)]
    assert all(massinha._ligacoes(1, x) == [] for x in ok)
    ruim = [p(co("balde"), co("ovo", preso="0:boca")), p(co("cavalo"), co("ovo", preso="0:pe")), p(co("cavalo"), co("mangueira")), p(co("cavalo"), co("mangueira", liga="0:nariz>a0")), p(co("cavalo"), co("balde", liga="0>1"))]
    assert all(len(massinha._ligacoes(1, x)) == 1 for x in ruim)
    na_mao = N(coisas=[co("cavalo")], atores=[N(mao_esq=None, mao_dir="mangueira")])
    assert "não vai na mão" in massinha._ligacoes(1, na_mao)[0]
    assert {"mangueira", "corda", "canudo"} <= set(massinha.OBJETOS_3D)


def test_dispensa_regras_da_maquete_que_tiram_o_bicho_da_tela():
    d = lambda e: massinha.dispensa(e, None)
    assert d("falta alguém andando pelo cenário em direção à câmera") and d("o apresentador some em 16 de 26 planos; ele é") and d("o apresentador usa a pose 'oferece' em 5 planos; o máximo é 3")
    assert not d("o apresentador some em 24 de 26 planos; ele é") and not d("plano 3: trecho vazio") and not d("o apresentador usa a pose 'oferece' em 7 planos; o máximo é 3")


def test_quem_monta_a_prancheta_recebe_os_quadros_em_folhas(tmp_path):
    import subprocess
    d = tmp_path / "juiz-prancheta"; d.mkdir()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=red:s=54x96", "-frames:v", "14", str(d / "p%02d.jpg")], check=True)
    pasta, nomes, _ = massinha.folhas([{"arquivo": f"p{i:02d}.jpg", "plano": i} for i in range(1, 15)], d)
    assert nomes == ["folha-01-a-12.jpg", "folha-13-a-14.jpg"] and all((pasta / n).exists() for n in nomes)
    assert massinha.folhas([{"arquivo": "sumiu.jpg", "plano": 1}], d) is None


def test_bicho_segura_e_mangueira_ligam_sem_defeito(tmp_path):
    f = filme({"atores": [], "coisas": [coisa("esquilo", x=540, mov="segura"), coisa("ovo", tam=.4, preso="0:patas")]},
              {"atores": [], "coisas": [coisa("cavalo", x=420), coisa("balde", x=850, tam=.8, mov="enche"), coisa("mangueira", mov="enche", liga="0:nariz>1")]})
    assert massinha.conferir(f, tmp_path) == []

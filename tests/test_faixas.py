"""30/12/2026: o canal na massinha ganha a própria máquina; sem canal na massinha, a rodada é a mesma de sempre."""
import copy
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from fabrica import config, estado, faixas, mesclar  # noqa: E402

DIA = date(2099, 1, 5)


@pytest.fixture()
def visual(monkeypatch, tmp_path):
    """visual(True) = o Tiny na massinha; visual(False) = no visual de hoje, qualquer que seja o yaml"""
    monkeypatch.setattr(estado, "ARQ", tmp_path / "p.json")
    ler = config.carregar_canal

    def liga(sim):
        def carregar(slug):
            c = copy.deepcopy(ler(slug))
            if slug == "tiny-big-facts":
                c["motor_25d"].pop("motor", None)
                if sim:
                    c["motor_25d"]["motor"] = "massinha"
            return c
        monkeypatch.setattr(faixas, "carregar_canal", carregar)
    return liga


@pytest.mark.parametrize("cmd,canal,grupo,prefixo", [("ciclo", "todos", "principal", "videos"), ("conferir", "todos", "principal", "videos"), ("ciclo", "novos", "novos", "videos-novos"),
                                                     ("ciclo", "tiny-big-facts", "principal", "videos"), ("lote", "todos", "principal", "videos")])
def test_sem_massinha_uma_faixa_igual_a_de_sempre(visual, cmd, canal, grupo, prefixo):
    visual(False)
    assert faixas.dividir(cmd, canal, DIA, True) == [{"canal": canal, "grupo": grupo, "prefixo": prefixo, "varias": False, "propria": False}]


def test_com_massinha_o_tiny_sai_da_fila(visual):
    visual(True)
    a, b = faixas.dividir("ciclo", "todos", DIA)
    assert a["canal"].split(",") == [s for s in config.todos_canais() if s != "tiny-big-facts"] and (a["grupo"], a["prefixo"]) == ("principal", "videos")
    assert b == {"canal": "tiny-big-facts", "grupo": "tiny-big-facts", "prefixo": "videos-tiny-big-facts", "varias": True, "propria": True} and a["varias"]
    assert [f["grupo"] for f in faixas.dividir("ciclo", "tiny-big-facts", DIA)] == ["tiny-big-facts"]
    assert len(faixas.dividir("youtube", "todos", DIA)) == 1 and len(faixas.dividir("ciclo", "nao-existe", DIA)) == 1


def test_agendada_so_abre_a_faixa_com_trabalho(visual):
    visual(True)
    estado.atualizar("tiny-big-facts", DIA.isoformat(), youtube={"ok": True, "id": "x"})
    assert [f["grupo"] for f in faixas.dividir("ciclo", "todos", DIA, True)] == ["principal"]
    for s in config.todos_canais():
        estado.atualizar(s, DIA.isoformat(), youtube={"ok": True, "id": "x"})
    assert len(faixas.dividir("ciclo", "todos", DIA, True)) == 1  # nunca vazio: matriz vazia derruba a rodada


def test_workflow_usa_a_faixa():
    wf = yaml.safe_load((RAIZ / ".github/workflows/fabrica.yml").read_text(encoding="utf-8")); p = wf["jobs"]["produzir"]
    assert p["concurrency"]["group"] == "fabrica-${{ matrix.faixa.grupo }}" and p["env"]["PREFIXO"] == "${{ matrix.faixa.prefixo }}" and p["strategy"]["fail-fast"] is False
    roda = next(s for s in p["steps"] if s.get("name") == "Rodar a fábrica"); grava = next(s for s in p["steps"] if s.get("name", "").startswith("Gravar estado"))
    assert roda["env"]["CANAL"] == "${{ matrix.faixa.canal }}" and "$INICIO" in grava["run"] and "needs.plano.outputs.canal" not in json.dumps(p)


def _grava(p: Path, **arqs):
    for n, d in arqs.items():
        (p / "estado").mkdir(parents=True, exist_ok=True); (p / "estado" / f"{n}.json").write_text(json.dumps(d), encoding="utf-8")


def test_duas_faixas_nao_desfazem_uma_a_outra(tmp_path, monkeypatch):
    ini = {"tiny": {"d": {"status": "falhou", "ciclo_tentativas": 1}}, "corte": {"d": {"ciclo_tentativas": 1}}}
    main, inicio, a, b = (tmp_path / n for n in ("main", "inicio", "a", "b"))
    _grava(main, publicados=ini, medicao={"n": 1}); _grava(inicio, publicados=ini, medicao={"n": 1})
    na, nb = copy.deepcopy(ini), copy.deepcopy(ini)
    na["corte"]["d"] = {"status": "pronto", "youtube": {"ok": True, "id": "C"}, "ciclo_tentativas": 1}
    nb["tiny"]["d"] = {"status": "pronto", "youtube": {"ok": True, "id": "T"}, "ciclo_tentativas": 2}; nb["tiny"]["e"] = {"status": "pronto"}
    _grava(a, publicados=na, medicao={"n": 2}); _grava(b, publicados=nb, medicao={"n": 1})
    monkeypatch.setattr(mesclar, "RAIZ", main)
    mesclar.mesclar(b, inicio); mesclar.mesclar(a, inicio)   # a lenta grava por último, com a cópia velha do Tiny
    r = json.loads((main / "estado/publicados.json").read_text(encoding="utf-8"))
    assert r["tiny"] == nb["tiny"] and r["corte"] == na["corte"] and json.loads((main / "estado/medicao.json").read_text())["n"] == 2


def test_uma_faixa_grava_como_antes(tmp_path, monkeypatch):
    main, a = tmp_path / "main", tmp_path / "a"
    _grava(main, publicados={"x": {"d": {"status": "a", "k": 1}}}); _grava(a, publicados={"x": {"d": {"status": "b"}}})
    monkeypatch.setattr(mesclar, "RAIZ", main); mesclar.mesclar(a)
    assert json.loads((main / "estado/publicados.json").read_text(encoding="utf-8")) == {"x": {"d": {"status": "b", "k": 1}}}


def test_divisao_do_plano_na_linha_de_comando(tmp_path):
    saida = tmp_path / "o"
    subprocess.run([sys.executable, "-m", "fabrica.faixas", "ciclo", "todos", "2099-01-05", "workflow_dispatch"], cwd=RAIZ, check=True, env={"PATH": "/usr/bin:/bin", "GITHUB_OUTPUT": str(saida)})
    assert json.loads(saida.read_text().split("=", 1)[1])


def test_troca_e_volta_em_um_passo_sem_deixar_marca():
    from fabrica import massinha, oficina, orbita_fatos
    from ferramentas.trocar_visual import trocar
    hoje = trocar((RAIZ / "canais/tiny-big-facts.yaml").read_text(encoding="utf-8"), "atual")
    nova = trocar(hoje, "massinha"); a, b = yaml.safe_load(hoje), yaml.safe_load(nova)
    assert orbita_fatos.motor_3d(b) is massinha and oficina.ligada(b) and not orbita_fatos.em_3d(a) and not oficina.ligada(a)
    b["motor_25d"].pop("motor"); b["motor_25d"].pop("encomendas")
    assert a == b and trocar(nova, "atual") == hoje and trocar(nova, "massinha") == nova


def test_defeito_medido_volta_para_a_prancheta_antes_do_render(tmp_path):
    from types import SimpleNamespace as N
    from fabrica import __main__ as m
    q = lambda n: [{"plano": k + 1, "o": "a mão não toca o copo"} for k in range(n)]
    def roda(defeitos, refaz=None):
        seq, pedidos = iter(defeitos), []
        def outra(fb, pr): pedidos.append(fb); return pr + 1, {"v": pr + 1}
        return m.sem_defeito(N(conferir=lambda p, pasta: next(seq)), 0, {"v": 0}, tmp_path, refaz or outra), pedidos
    assert roda([q(0)]) == ((0, {"v": 0}), [])
    r, pedidos = roda([q(3), q(0)]); assert r == (1, {"v": 1}) and len(pedidos) == 1 and "plano 3: a mão não toca o copo" in pedidos[0]
    assert roda([q(2), q(1), q(4)])[0] == (1, {"v": 1})          # não melhorou: fica a de menos defeitos, e para
    def quebra(fb, pr): raise config.ErroFabrica("sem IA")
    assert roda([q(2)], quebra)[0] == (0, {"v": 0})
    def sem_motor(p, pasta): raise config.ErroFabrica("sem node")
    assert m.sem_defeito(N(conferir=sem_motor), 0, {"v": 0}, tmp_path, None) == (0, {"v": 0})
    assert m.sem_defeito(N(), 0, {"v": 0}, tmp_path, None) == (0, {"v": 0})   # motor sem a medida: nada muda


def test_afinar_fica_com_a_prancheta_de_maior_nota(tmp_path):
    from types import SimpleNamespace as N
    from fabrica import __main__ as m
    def roda(notas, vezes=3, defeitos=0):
        seq, feitas = iter(notas), []
        def refaz(fb, pr): feitas.append((pr.k, fb)); n = N(k=len(feitas), planos=[N(trecho="t")]); return n, {"v": n.k}
        motor = N(conferir=lambda p, pasta: [], parados=lambda p, pasta, maximo: [{"plano": 1}])
        def julga(info):
            assert info[0]["trecho"] == "t"; x = next(seq)
            if x is None: raise config.ErroFabrica("sem juiz")
            return N(nota=x, problemas=[f"p{x}"], correcoes="c")
        (pr, p), ns = m.afinar(motor, N(k=0, planos=[N(trecho="t")]), {"v": 0}, tmp_path, refaz, julga, vezes)
        return pr.k, [n["nota"] for n in ns], [k for k, _ in feitas]
    assert roda([7, 8, 7.5]) == (1, [7, 8, 7.5], [0, 1])     # a 3ª parte da melhor (1) e perde
    assert roda([8.6]) == (0, [8.6], [])                       # já passou: não gasta outra leitura
    assert roda([7, None]) == (0, [7], [0]) and roda([None]) == (0, [], [])


def test_plano_que_o_motor_nao_desenha_volta_para_a_prancheta(tmp_path):
    from types import SimpleNamespace as N
    from fabrica import __main__ as m
    pedidos = []
    def conferir(p, pasta):
        if p["v"] == 0: raise config.ErroFabrica("motor massinha: plano 23: Cannot read properties")
        return []
    def refaz(fb, pr): pedidos.append(fb); return N(k=1), {"v": 1}
    pr, p = m.sem_defeito(N(conferir=conferir), N(k=0), {"v": 0}, tmp_path, refaz)
    assert p == {"v": 1} and "plano(s) 23" in pedidos[0]

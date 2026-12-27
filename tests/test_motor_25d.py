"""Motor 2.5D dos canais de fatos (fabrica/orbita_fatos.py): receita Órbita com apresentador e cenários pintados por canal."""
import json
import re
from datetime import date
from pathlib import Path

import pytest

from fabrica import config, orbita_fatos as o
from fabrica.voz import narrar

DADOS = Path(__file__).parent / "dados"
RENDER = config.RAIZ / "render"
MOTORES = [s for s in config.canais_cadastrados() if config.carregar_canal(s).get("motor_25d")]


def test_os_quatro_canais_novos_tem_motor_e_seguem_sem_publicar():
    assert {"scale-shock", "map-twist", "price-time-machine", "mind-bugs"} <= set(MOTORES)
    for slug in ("scale-shock", "map-twist", "price-time-machine", "mind-bugs"):
        assert config.carregar_canal(slug)["publicar"] is False, slug


@pytest.mark.parametrize("slug", MOTORES)
def test_motor_do_canal_tem_tudo_que_o_desenho_usa(slug):
    canal = config.carregar_canal(slug)
    m = o.perfil(canal)
    fichas = json.loads((RENDER / "src/orbita/cenarios.json").read_text(encoding="utf-8"))
    motor = (RENDER / "src/orbita/Orbita.tsx").read_text(encoding="utf-8")
    pinturas = (RENDER / "src/canais25d/todos.tsx").read_text(encoding="utf-8")
    assert len(m["cenarios"]) >= 4 and o.cenarios(canal).keys() == set(m["cenarios"])
    for n in m["cenarios"]:
        assert (RENDER / "public/fundos/orbita" / f"{n}.jpg").exists(), f"{n}: rode render/pintar_cenarios.py"
        assert n in fichas, f"{n}: sem ficha de horizonte e luz"
    assert re.search(rf"^  {m['paleta']}: ", motor, re.M), m["paleta"]
    assert m["numero"] in o.orbita.NUMEROS
    o.apresentador(canal)  # a figura do yaml passa no esquema do boneco
    assert "SCALE" in pinturas and "MIND" in pinturas


def test_objetos_novos_existem_no_desenho_e_nao_repetem_os_da_lenda():
    objs = (RENDER / "src/orbita/objetos25d.tsx").read_text(encoding="utf-8")
    for nome in o.OBJETOS_25D:
        assert re.search(rf"^  {nome}: \(", objs, re.M), nome
    assert not set(o.OBJETOS_25D) & set(o.orbita.OBJETOS)


@pytest.fixture
def piloto(monkeypatch, tmp_path):
    monkeypatch.setenv("FABRICA_VOZ", "teste")
    canal = config.carregar_canal("scale-shock")
    rot = json.loads((config.RAIZ / "pilotos/scale-shock.json").read_text(encoding="utf-8"))["roteiro"]
    cenas, palavras, total = narrar(rot["cenas"], canal, tmp_path / "narracao.wav")
    d = json.loads((DADOS / "prancheta-25d-scale-shock.json").read_text(encoding="utf-8"))
    return canal, rot, cenas, palavras, total, tmp_path / "narracao.wav", d


def test_prancheta_boa_passa_e_cada_plano_comeca_na_sua_palavra(piloto):
    canal, rot, cenas, palavras, total, wav, d = piloto
    dr = o.direcao(date(2026, 12, 24))
    pr = o.PranchetaFato.model_validate(d)
    assert o.validar(pr, canal, cenas, dr) == []
    p = o.props(pr, canal, rot, cenas, palavras, total, wav, dr)
    P = p["planos"]
    assert P[0]["t"] == 0 and abs(P[-1]["t"] + P[-1]["d"] - total) < 0.01
    assert all(a["t"] < b["t"] for a, b in zip(P, P[1:]))
    # o 1º plano de cada cena começa no início da fala dela
    k = 0
    for i, c in enumerate(cenas, 1):
        if i > 1:
            assert abs(P[k]["t"] - c["inicio"]) < 0.06, i
        k += sum(1 for x in pr.planos if x.cena == i)
    assert sum(len(l[3]) for l in p["legendas"]) == sum(len(c["fala"].split()) for c in cenas)
    assert p["elenco"][0]["id"] == "host" and p["direcao"]["paleta"] == "scale" and p["gancho"]
    assert len(p["boca"]) >= int(total * 30)


def test_prancheta_ruim_diz_o_que_corrigir(piloto):
    canal, rot, cenas, palavras, total, wav, d = piloto
    d["planos"][0]["camera"] = "chicote"
    d["planos"][0]["coisas"] = []
    d["planos"][2]["fundo"] = "mt_vila"
    d["planos"][3]["coisas"][0]["obj"] = "nave"
    d["planos"][4]["trecho"] = "outra coisa"
    d["planos"][-1]["fundo"] = "ss_cidade"
    d["planos"][10]["coisas"][0] |= {"x": 300, "y": 900, "tam": 2, "prof": None}   # objeto grande na frente do host
    erros = " | ".join(o.validar(o.PranchetaFato.model_validate(d), canal, cenas, o.direcao(date(2026, 12, 24))))
    for trecho in ("plano 1: câmera", "O OBJETO do assunto", "não é do canal", "objeto 'nave'", "cena 2: os trechos", "emenda no começo", "na frente do apresentador"):
        assert trecho in erros, trecho


def test_palavras_sem_tempo_da_voz_sao_repartidas_na_fala_da_cena():
    cenas = [{"fala": "So relax — not you.", "inicio": 1.0, "duracao": 2.0}]
    pal = o.palavras_por_cena(cenas, [{"t": 1.1, "d": 0.3, "w": "So"}])  # contagem não bate: reparte
    ws = pal[0]
    assert [w for *_, w in ws] == ["So", "relax", "—", "not", "you."] and ws[0][0] == 1.1 and ws[-1][0] < 3.0
    toks = [{"t": 1.0 + i * 0.4, "d": 0.3, "w": w} for i, w in enumerate(["So", "relax", "not", "you"])]
    ws = o.palavras_por_cena(cenas, toks)[0]
    assert [w for *_, w in ws] == ["So", "relax —", "not", "you."] and ws[2][0] == 1.8


def test_quadro_0_mostra_o_objeto_inteiro_e_sem_tapar(piloto):
    canal, rot, cenas, palavras, total, wav, d = piloto
    c0 = d["planos"][0]["coisas"][0]
    host = next(a for a in d["planos"][0]["atores"] if a["fig"] == "host")
    c0 |= {"atras": True, "x": host.get("x", 540)}
    d["planos"][0]["coisas"].append({"obj": "lupa", "x": c0["x"], "y": 900, "tam": 0.5})
    erros = " | ".join(o.validar(o.PranchetaFato.model_validate(d), canal, cenas, o.direcao(date(2026, 12, 24))))
    for trecho in ("inteiro na tela desde o quadro 0", "se tapam no quadro 0", "pequeno ou escondido"):
        assert trecho in erros, trecho


def test_numeros_falados_contam_grupos():
    from fabrica import roteiro

    assert roteiro._numeros("Divide seventy two by 2.6 percent and you get twenty eight years") == ["seventy two", "2.6 percent", "twenty eight"]


def test_regras_25d_pegam_resposta_tarde_e_numeros_demais():
    from fabrica import roteiro
    from fabrica.__main__ import carregar_piloto

    rot = roteiro.Roteiro.model_validate(carregar_piloto("price-time-machine")["roteiro"])
    erros = roteiro._regras_25d(rot)
    assert any(e.startswith("números demais na fala") for e in erros)
    assert all(roteiro.erro_leve(e) for e in erros)


def test_pais_de_verdade_e_validado():
    import yaml
    from datetime import date
    from pathlib import Path

    from fabrica import orbita_fatos as o

    canal = yaml.safe_load(open("canais/scale-shock.yaml"))
    pr = o.PranchetaFato.model_validate_json(Path("tests/dados/prancheta-25d-scale-shock.json").read_text())
    pr.planos[3].coisas[0].obj = "pais:Chile"
    assert not any("pais" in e or "país" in e for e in o.validar(pr, canal, [], None) if "Chile" in e)
    pr.planos[3].coisas[0].obj = "pais:Narnia"
    assert any("país 'Narnia'" in e for e in o.validar(pr, canal, [], None))

"""01/01/2027: os canais novos têm dias fixos na semana, para caber no uso do Claude sem tirar dos canais no ar."""
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fabrica import __main__ as m, config, estado, plano  # noqa: E402
from test_fabrica import rot  # noqa: E402,F401

SEG = date(2027, 1, 4)


def test_dias_da_semana(monkeypatch, tmp_path):
    monkeypatch.setattr(estado, "ARQ", tmp_path / "p.json")
    c = config.carregar_canal
    monkeypatch.setattr(plano, "carregar_canal", lambda s: c(s) | {"dias_semana": [1, 4]})
    assert [plano.precisa_rodar("map-twist", SEG + timedelta(days=i)) for i in range(7)] == [True, False, False, True, False, False, False]
    estado.atualizar("map-twist", "2027-01-05", status="aguardando_juiz")     # vídeo pronto sem nota não fica para trás
    assert plano.precisa_rodar("map-twist", date(2027, 1, 5))


def test_ciclo_pula_o_dia_sem_video_do_canal(monkeypatch, tmp_path):
    monkeypatch.setattr(estado, "ARQ", tmp_path / "p.json"); feitos = []
    c = config.carregar_canal
    for mod in (plano, m): monkeypatch.setattr(mod, "carregar_canal", lambda s: c(s) | {"dias_semana": [1]})
    monkeypatch.setattr(m, "produzir_dia", lambda slug, dia, **k: feitos.append(dia) or {"status": "abaixo_da_nota"})
    monkeypatch.setattr(m.limite, "motivo", lambda *a, **k: "")
    for d in ("2027-01-04", "2027-01-05"): m.main(["ciclo", "--canal", "map-twist", "--data", d])
    assert feitos == [SEG]


def test_canal_no_ar_segue_todo_dia():
    for s in config.todos_canais(): assert not config.carregar_canal(s).get("dias_semana")


def test_canal_novo_sem_motor_para_antes_de_gastar(monkeypatch, tmp_path):
    import pytest
    from fabrica import gancho, roteiro
    monkeypatch.setattr(estado, "ARQ", tmp_path / "p.json"); monkeypatch.setattr(m, "pasta_video", lambda s, d: tmp_path)
    monkeypatch.setattr(roteiro, "regras_novas", lambda c: True); gastos = []
    monkeypatch.setattr(gancho, "escolher", lambda *a, **k: gastos.append(1))
    monkeypatch.setattr(m.maquete, "_ffmaquete", lambda: (_ for _ in ()).throw(config.ErroFabrica("motor maquete: falta compilar")))
    with pytest.raises(config.ErroFabrica, match="falta compilar"): m.produzir("map-twist", date(2099, 1, 5))
    assert not gastos


def test_texto_do_gancho_aprovado_nao_e_trocado(rot):  # noqa: F811
    """01/01: 'STRAIGHT BORDER, WRONG SIDE' virava 'WALK DEAD STRAIGHT ALONG' e o roteiro parava em 7,9 nas 6 voltas."""
    from fabrica import roteiro
    c0 = rot.cenas[0]; rot.palavra_chave = "straight border"; c0.fala = "Walk dead straight along the USA-Canada border and you'll switch countries."
    c0.texto = "STRAIGHT BORDER, WRONG SIDE"; outro = rot.model_copy(deep=True)
    assert not roteiro.consertar_gancho(rot, "STRAIGHT BORDER, WRONG SIDE") and c0.texto == "STRAIGHT BORDER, WRONG SIDE"
    outro.cenas[0].texto = "TOTALLY OTHER THING HERE"; assert roteiro.consertar_gancho(outro, "STRAIGHT BORDER, WRONG SIDE") and outro.cenas[0].texto == "STRAIGHT BORDER, WRONG SIDE"
    diz = "texto do gancho diz outra coisa"; canal = config.carregar_canal("map-twist")
    assert any(diz in e for e in roteiro.validar_roteiro(rot, canal)) and not any(diz in e for e in roteiro.validar_roteiro(rot, canal, texto_ok=c0.texto))


def test_regra_de_forma_vira_conselho_so_no_canal_novo():
    from fabrica import orbita_fatos as o
    novo, tiny = config.carregar_canal("map-twist"), config.carregar_canal("tiny-big-facts")
    for e in ("planos 9 e 10: mesmo fundo e mesmo quadro; troque um dos dois", "menos de 4 cenários diferentes", "plano 20: número e rosto no mesmo lugar; tire o ator"):
        assert o._so_conselho(novo, e) and not o._so_conselho(tiny, e)
    for e in ("plano 8: objeto 'prova' não existe no 3D; use um destes: agua", "cena 2: os trechos juntos dão \"a\", mas a fala é \"b\"", "plano 3: trecho vazio"):
        assert not o._so_conselho(novo, e)


def test_exemplo_aprovado_entra_so_com_o_pacote(monkeypatch, tmp_path):
    import json
    from fabrica import orbita_fatos as o, roteiro
    c = config.carregar_canal("scale-shock"); monkeypatch.delenv("FABRICA_EXEMPLOS", raising=False)
    assert o._modelo(c) == roteiro._modelo(c) == ""
    (tmp_path / "map-twist.json").write_text(json.dumps({"canal": "Map Twist", "nota": 8.4, "roteiro": {"titulo": "T", "cenas": [{"tipo": "gancho", "fala": "F", "texto": "X"}]}, "prancheta": {"planos": []}}), encoding="utf-8")
    monkeypatch.setenv("FABRICA_EXEMPLOS", str(tmp_path))
    assert "nota 8.4" in o._modelo(c) and "[gancho] F" in roteiro._modelo(c)      # sem exemplo do próprio canal, vale o do Map Twist
    assert o._modelo(config.carregar_canal("corte-das-coisas")) == ""

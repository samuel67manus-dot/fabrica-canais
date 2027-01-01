"""01/01/2027: os canais novos têm dias fixos na semana, para caber no uso do Claude sem tirar dos canais no ar."""
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fabrica import __main__ as m, config, estado, plano  # noqa: E402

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

"""Segundo vídeo do dia da Lenda Viva e pausa de 4 dias do Corte (01/01/2027): config, plano, estado e publicação."""
import json
from datetime import date, datetime

import pytest

from fabrica import __main__ as m
from fabrica import config, estado, lenda, pauta, plano

SEG, DONO, D5 = "segundo-lenda-viva", "lenda-viva", date(2027, 1, 5)


def test_herda_o_canal_e_troca_so_a_fila():
    c, d = config.carregar_canal(SEG), config.carregar_canal(DONO)
    assert c["youtube"]["channel_id"] == d["youtube"]["channel_id"] and c["youtube"]["horario"] != d["youtube"]["horario"]
    assert c["slug"] == SEG and c["voz_edge"] == d["voz_edge"] and c["publicar"] is d["publicar"] and c["aprovacao_humana"] is d["aprovacao_humana"]
    assert lenda.formato_do_dia(c, D5) == ("primeira", 0)   # não gasta vídeo do teste 'casa'
    assert config.irmaos(SEG) == config.irmaos(DONO) == [DONO, SEG] and config.irmaos("corte-das-coisas") == ["corte-das-coisas"]
    assert SEG in config.todos_canais() and SEG not in config.canais_ativos()   # roda no ciclo; análise e temas seguem por canal


def test_dias_do_segundo_e_do_corte(monkeypatch):
    monkeypatch.setattr(estado, "ler", lambda: {})
    for dia in range(3, 11):
        d, teste = date(2027, 1, dia), 5 <= dia <= 8
        for cmd in ("ciclo", "conferir"):
            assert plano.precisa_rodar(SEG, d, cmd) is teste and plano.precisa_rodar("corte-das-coisas", d, cmd) is not teste
            assert plano.precisa_rodar(DONO, d, cmd)
    monkeypatch.setattr(m, "produzir_dia", lambda *a, **k: pytest.fail("a conferência não pode refazer o dia pausado"))
    assert "não é dia" in m.conferir("corte-das-coisas", D5, True) and "não é dia" in m.conferir(SEG, date(2027, 1, 9), True)


def test_tema_de_uma_fila_conta_na_outra(monkeypatch):
    linhas = pauta._banco(SEG)
    monkeypatch.setattr(estado, "ler", lambda: {DONO: {"2027-01-02": {"pauta": linhas[0]}}, SEG: {"2027-01-05": {"pauta": linhas[1]}}})
    assert estado.pautas_usadas(DONO) == estado.pautas_usadas(SEG) == {linhas[0].lower(), linhas[1].lower()}
    monkeypatch.setattr(pauta, "_temas_dos_outros", lambda s: set())
    monkeypatch.setattr(pauta, "palavras_dos_outros", lambda s: set())
    assert pauta.escolher({**config.carregar_canal(SEG), "slug": SEG}) == linhas[2]
    casa = {l.split(":")[0].split(",")[0].lower() for l in pauta._banco("lenda-viva-casa")}
    assert not casa & {l.split(":")[0].lower() for l in linhas}


def test_publica_os_dois_no_mesmo_dia_sem_repetir_nem_encostar(monkeypatch, tmp_path):
    enviados, regs = [], {DONO: {"2027-01-05": {"pauta": "Corpo-seco", "youtube": {"ok": True, "agendado_para": "2027-01-05T22:00:00Z"}}},
                          SEG: {"2027-01-05": {"pauta": "Rei Midas", "status": "pronto"}}}
    (tmp_path / "video.mp4").write_bytes(b"x")
    (tmp_path / "meta.json").write_text(json.dumps({"titulo": "t", "nota_juiz": 8.0}), encoding="utf-8")
    monkeypatch.setattr(estado, "ler", lambda: regs)
    monkeypatch.setattr(estado, "atualizar", lambda s, d, **k: k)
    monkeypatch.setattr(m, "pasta_video", lambda s, d: tmp_path)
    monkeypatch.setattr(m, "pode_publicar", lambda c, r: (True, ""))
    from fabrica import publicar_youtube
    monkeypatch.setattr(publicar_youtube, "enviar", lambda c, v, me, q: enviados.append(q) or {"ficou_sem_agendamento": False})
    assert m.publicar(SEG, D5, "youtube", True)["youtube"]["ok"]
    assert enviados[0].astimezone(config.SP).hour in (11, 12)
    regs[DONO]["2027-01-05"]["youtube"]["agendado_para"] = "2027-01-05T16:00:00Z"
    with pytest.raises(config.ErroFabrica, match="já há Short agendado"):
        m.publicar(SEG, D5, "youtube", True)
    regs[DONO]["2027-01-05"] |= {"pauta": "Rei Midas"}
    with pytest.raises(config.ErroFabrica, match="pauta repetida"):
        m.publicar(SEG, D5, "youtube", True)


def test_token_sai_no_nome_do_canal_de_verdade(monkeypatch, tmp_path):
    from fabrica import publicar_youtube as y
    pedidos = []
    monkeypatch.setattr(y.central, "token", lambda p, s: pedidos.append(s) or {"access_token": "t"})
    monkeypatch.setattr(y, "_canal_do_token", lambda t: "outro")
    with pytest.raises(config.ErroFabrica, match="nada foi enviado"):
        y.enviar(config.carregar_canal(SEG), tmp_path / "v.mp4", {}, datetime.now(config.SP))
    assert pedidos == [DONO]


def test_sem_o_arquivo_tudo_volta(monkeypatch, tmp_path):
    (tmp_path / "canais").mkdir()
    for a in (config.RAIZ / "canais").glob("*.yaml"):
        if a.stem != SEG:
            (tmp_path / "canais" / a.name).write_bytes(a.read_bytes())
    monkeypatch.setattr(config, "RAIZ", tmp_path)
    assert config.irmaos(DONO) == [DONO] and SEG not in config.todos_canais()


def test_living_legend_conta_gigantes_so_no_periodo_e_o_segundo_usa_o_mesmo_roteiro(monkeypatch):
    c = config.carregar_canal("living-legend-tales")
    for dia in range(3, 10):
        v = config.no_dia(c, date(2027, 1, dia))
        dentro = 4 <= dia <= 8
        assert (v["par"] is None) is dentro and (v["pautas"] == "living-legend-gigantes") is dentro
        assert not dentro or lenda.formato_do_dia(v, date(2027, 1, dia)) == ("primeira", 0)
    assert config.no_dia(config.carregar_canal(DONO), D5) == config.carregar_canal(DONO)
    linhas = pauta._banco("living-legend-gigantes")
    monkeypatch.setattr(estado, "ler", lambda: {"living-legend-tales": {"2027-01-04": {"pauta": linhas[0]}}})
    assert pauta.proxima("living-legend-gigantes", "living-legend-tales") == linhas[1]
    assert len(linhas) >= 5 and not [p for l in linhas for p in lenda.RELIGIAO_VIVA if f" {p} " in f" {lenda._sem_acento(l)} "]
    ordem = config.todos_canais()
    assert config.carregar_canal(SEG)["par"] == "living-legend-tales" and ordem.index("living-legend-tales") < ordem.index(SEG)

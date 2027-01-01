"""01/01/2027: as portas de roteiro e de quadros parados miram alto e, no fim, deixam passar o que os vídeos aprovados tiraram nelas.
A nota que põe no ar continua sendo a do vídeo pronto."""
import sys
from datetime import date
from pathlib import Path
from types import SimpleNamespace as N

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fabrica import __main__ as m, config, estado, gancho, juiz, orbita_fatos, roteiro  # noqa: E402
from test_fabrica import _ciclo_falso, rot  # noqa: E402,F401

DIA = date(2030, 1, 7)


class _Pr:
    planos = [N(trecho="a", fundo="mt_sala_mapas")]
    model_dump_json = staticmethod(lambda **k: "{}")


@pytest.fixture()
def mundo(monkeypatch, tmp_path, rot):  # noqa: F811
    w = {"textos": [], "quadros": [], "video": 8.1, "render": 0, "montadas": []}
    _, w["feedbacks"] = _ciclo_falso(monkeypatch, tmp_path, rot, [])
    n = [0]
    monkeypatch.setattr(roteiro, "gerar_roteiro", lambda c, p, ctx, fb, pr: (w["feedbacks"].append(fb), rot.model_copy(update={"titulo": f"T{len(w['feedbacks'])}"}))[1:] + ("claude-code",))
    monkeypatch.setattr(m, "narrar", lambda cenas, canal, dest: (n.__setitem__(0, n[0] + 1), Path(dest).write_text(f"voz{n[0]}"), ([{**x, "inicio": i * 5.0, "duracao": 5.0} for i, x in enumerate(cenas)], [], 36.0))[2])
    monkeypatch.setattr(roteiro, "regras_novas", lambda c: True); monkeypatch.setattr(roteiro, "validar_roteiro", lambda *a, **k: [])
    monkeypatch.setattr(roteiro, "consertar_gancho", lambda *a: False); monkeypatch.setattr(gancho, "escolher", lambda *a, **k: None)
    monkeypatch.setattr(m.maquete, "_ffmaquete", lambda: "x"); monkeypatch.setattr(m.maquete, "parados", lambda p, pasta: [{"plano": 1}])
    monkeypatch.setattr(orbita_fatos, "montar", lambda *a, **k: (w["montadas"].append(a[3]), _Pr())[1])
    monkeypatch.setattr(orbita_fatos, "props", lambda *a, **k: {"planos": [], "wav": Path(a[6]).read_text()}); monkeypatch.setattr(orbita_fatos, "ritmo", lambda p: "")
    monkeypatch.setattr(orbita_fatos, "cenas_juiz", lambda *a: [])
    monkeypatch.setattr(m.maquete, "renderizar", lambda p, wav, v, rascunho=False: (w.update(render=w["render"] + 1, wav=p["wav"]), Path(v).write_bytes(b"v")))
    et = lambda x: juiz.VereditoEtapa(nota=x[0] if isinstance(x, tuple) else x, problemas=["p"], correcoes="c", erro_de_fato=isinstance(x, tuple))
    monkeypatch.setattr(juiz, "julgar_roteiro", lambda *a, **k: et(w["textos"].pop(0))); monkeypatch.setattr(juiz, "julgar_prancheta", lambda *a, **k: et(w["quadros"].pop(0)))
    monkeypatch.setattr(juiz, "julgar", lambda *a, **k: (juiz.Veredito(nota=w["video"], problemas=["p"], correcoes="c", erro_de_fato=False), []))
    monkeypatch.setattr(m, "ITERACOES", 2); monkeypatch.setattr(m, "alertar", lambda t: None); monkeypatch.setattr(m.limite, "motivo", lambda *a, **k: "")
    return w


def test_segue_com_o_melhor_roteiro_e_a_narracao_dele(mundo):
    mundo |= {"textos": [7.9, 7.3], "quadros": [7.4, 7.1, 7.0]}
    r = m.produzir("map-twist", DIA)
    assert r["titulo"] == "T1" and mundo["wav"] == "voz1" and mundo["render"] == 1 and r["status"] == "pronto" and r["nota_juiz"] == 8.1


def test_roteiro_fraco_ou_com_erro_de_fato_nao_passa(mundo):
    mundo |= {"textos": [7.4, (7.9,)], "quadros": []}
    with pytest.raises(config.ErroFabrica, match="etapa roteiro"): m.produzir("map-twist", DIA)
    assert mundo["render"] == 0


def test_quadros_abaixo_do_piso_nao_sao_renderizados(mundo):
    mundo |= {"textos": [8.1], "quadros": [5.0, 7.2, 6.0, 5.0, 5.0, 6.0, 5.5, 5.5]}
    with pytest.raises(config.ErroFabrica, match="etapa prancheta"): m.produzir("map-twist", DIA)
    assert mundo["render"] == 0 and "7.2/10" in mundo["montadas"][2]


def test_porta_aberta_nao_poe_no_ar_video_abaixo_de_8(mundo):
    mundo |= {"textos": [8.1, 8.1], "quadros": [7.8] * 2, "video": 7.9}
    assert m.produzir("map-twist", DIA)["status"] == "abaixo_da_nota"


def test_canal_novo_para_no_meio_quando_gasta_a_parte_dele(mundo, monkeypatch):
    """01/01: dois ensaios sem vídeo levaram a janela de 5 h de 47% a 100%; agora a conta é refeita a cada tentativa, e a do dia conta."""
    mundo |= {"textos": [8.1], "quadros": [6.0, 6.0]}
    lidas = iter(["", "55% da janela de 5 h já usada"]); monkeypatch.setattr(m.limite, "motivo", lambda *a, **k: next(lidas))
    with pytest.raises(config.ErroFabrica, match="55%") as e: m.produzir("map-twist", DIA)
    assert not isinstance(e.value, m.limite.LimiteClaude) and mundo["render"] == 0 and len(mundo["montadas"]) == 2


def test_canal_novo_sem_video_para_em_3_voltas(mundo, monkeypatch):
    monkeypatch.setattr(m, "ITERACOES", 6); mundo |= {"textos": [8.1], "quadros": [6.0] * 9}
    with pytest.raises(config.ErroFabrica, match="3 voltas sem fechar"): m.produzir("map-twist", DIA)
    assert mundo["quadros"] == []


def test_para_de_gastar_depois_de_2_retoques_sem_subir(mundo, monkeypatch):
    monkeypatch.setattr(m, "ITERACOES", 1); mundo |= {"textos": [8.1], "quadros": [6.0, 7.0, 7.0, 6.5, 9.0]}
    with pytest.raises(config.ErroFabrica, match="7.0/10"): m.produzir("map-twist", DIA)
    assert mundo["quadros"] == [9.0] and mundo["render"] == 0


def _plano(n, **k):
    return orbita_fatos.PlanoFato(cena=n, trecho=f"fala {n}", piada="x", fundo="mt_sala_mapas", luz="dia", quadro="corpo", **k)


def test_retoque_ve_os_quadros_e_troca_so_o_plano_ruim(monkeypatch, tmp_path):
    pasta = tmp_path / "melhor"; pasta.mkdir(); (pasta / "p03-004.0s.jpg").write_bytes(b"j")
    pr = orbita_fatos.PranchetaFato(planos=[_plano(i) for i in range(1, 13)]); pedidos = []
    monkeypatch.setattr(orbita_fatos, "_pedido", lambda *a, **k: "PEDIDO"); monkeypatch.setattr(orbita_fatos.skills, "carregar", lambda *a, **k: N(texto="", origem=""))
    recusas = iter([["sai do quadro"], []]); monkeypatch.setattr(orbita_fatos, "validar", lambda *a, **k: next(recusas))

    def chama(pedido, sistema, esquema, pasta_, **k):
        pedidos.append(pedido)
        novo = _plano(9, zoom=1.5); novo.trecho = "outra fala"  # fala e cena não mudam no retoque
        return esquema(trocas=[{"n": 3, "motivo": "a mão tapa o rosto", "plano": novo.model_dump()}])
    r = orbita_fatos.retocar({"slug": "map-twist"}, {}, [], pr, "Mb 4 s (p03): a mão tapa o rosto", pasta, chama=chama)
    assert r.planos[2].zoom == 1.5 and (r.planos[2].cena, r.planos[2].trecho) == (3, "fala 3") and pr.planos[2].zoom == 1
    assert [p for i, p in enumerate(r.planos) if i != 2] == [p for i, p in enumerate(pr.planos) if i != 2]
    assert "p03-004.0s.jpg" in pedidos[0] and "sai do quadro" in pedidos[1]


def test_segunda_prancheta_e_retoque_dos_quadros_da_melhor(mundo, monkeypatch):
    monkeypatch.setattr(m, "ITERACOES", 1); mundo |= {"textos": [8.1], "quadros": [7.0, 7.9]}; visto = []

    def parados(p, pasta):
        d = Path(pasta) / "juiz-prancheta"; d.mkdir(parents=True, exist_ok=True); (d / "p01.jpg").write_bytes(b"q"); return [{"plano": 1}]
    monkeypatch.setattr(m.maquete, "parados", parados)
    monkeypatch.setattr(orbita_fatos, "retocar", lambda canal, rot, cenas, pr, fb, pasta, dr: (visto.append((fb, sorted(x.name for x in Path(pasta).iterdir()))), _Pr())[1])
    assert m.produzir("map-twist", DIA)["status"] == "pronto"
    assert len(mundo["montadas"]) == 1 and len(visto) == 1 and "7.0/10" in visto[0][0] and visto[0][1] == ["p01.jpg"]

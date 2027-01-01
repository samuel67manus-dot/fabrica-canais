import json

from fabrica import serie

SLUG = "os-sem-manual"


def _ep():
    return json.loads(serie.episodios(SLUG)[14].read_text(encoding="utf-8"))


def test_faixa_do_teste():
    assert not serie.em_teste(SLUG, 14) and serie.em_teste(SLUG, 15) and serie.em_teste(SLUG, 20) and not serie.em_teste(SLUG, 21)


def test_pedido_so_muda_na_faixa():
    assert serie.PREMISSA not in serie._pedido(SLUG, 14, "") and serie.PREMISSA in serie._pedido(SLUG, 15, "")


def test_episodio_antigo_reprova_na_faixa_e_passa_fora():
    ep = _ep()
    assert serie.validar_episodio(ep, SLUG, 14) == serie.validar_episodio(ep, SLUG) == []
    assert any("premissa" in e for e in serie.validar_episodio(ep, SLUG, 15))


def test_episodio_com_premissa_passa():
    ep = _ep()
    ep["titulo"] = "Você pode voltar 3 segundos, mas só 3 | Os Sem-Manual"
    n = len(ep["falas"][0].split())
    ep["falas"][0] = " ".join((["Você", "volta,", "mas"] + ["pouco"] * n)[:max(n, 3)])
    assert not [e for e in serie.validar_episodio(ep, SLUG, 15) if "premissa" in e or "título" in e]

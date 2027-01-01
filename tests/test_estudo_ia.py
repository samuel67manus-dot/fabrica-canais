"""Mudanças de 01/01/2027 tiradas do estudo de vídeos com IA: quadro 0 cheio, abertura que varia, sinal de molde e medição nova."""
import json
from datetime import date, timedelta

import pytest

from fabrica import analise, estado, medir, molde, orbita, orbita_fatos, pauta, publicar_youtube
from fabrica.config import SP
from test_fabrica import _prancheta_ok


@pytest.mark.parametrize("mov", orbita.CHEGA_DEPOIS)
def test_lenda_nao_abre_com_o_heroi_fora_da_tela(mov):
    _, rot, d = _prancheta_ok()
    d["planos"][0]["atores"][0]["mov"] = mov
    erros = orbita.validar(orbita.Prancheta.model_validate(d), rot)
    assert len(erros) == 1 and "quadro 0" in erros[0]
    d["planos"][0]["atores"][0]["mov"], d["planos"][1]["atores"][0]["mov"] = "fica", mov  # no plano 2 a chegada é livre
    assert orbita.validar(orbita.Prancheta.model_validate(d), rot) == []


def test_nenhuma_abertura_do_dia_pede_o_que_a_regra_reprova():
    for nome, txt in orbita.ABERTURAS.items():
        antes_do_plano_2 = txt.split("plano 2")[0]
        assert "vazio" not in txt and not any(f"`{m}`" in antes_do_plano_2 or f"`mov: {m}`" in antes_do_plano_2
                                              for m in ("entra_esq", "entra_dir", "sobe")), nome


def test_fatos_troca_de_cenario_e_de_lado(monkeypatch):
    lados = [orbita_fatos.direcao(date(2027, 1, 2) + timedelta(k))["lado"] for k in range(4)]
    assert lados == [lados[0], lados[1]] * 2 and lados[0] != lados[1]
    monkeypatch.setattr(estado, "ler", lambda: {"x": {
        "2026-12-30": {"status": "pronto", "abre_em": "a"}, "2026-12-31": {"status": "pronto", "abre_em": "b"},
        "2027-01-01": {"status": "pronto", "abre_em": "c"}, "2027-01-02": {"status": "pronto", "abre_em": "d"}, "2027-01-03": {"status": "pronto"}}})
    assert pauta.cenarios_de_abertura("x", "2027-01-02") == ["c", "b"]
    txt = orbita_fatos._texto_direcao(orbita_fatos.direcao(date(2027, 1, 2)) | {"evita": ["cdc_oficina"]})
    assert "Não abra em cdc_oficina" in txt and "Quadro 0" in txt
    assert "Não abra" not in orbita_fatos._texto_direcao(orbita_fatos.direcao(date(2027, 1, 2)) | {"evita": []})


def test_passou_usa_as_duas_contas_do_mesmo_relatorio():
    assert medir.passou({"views": 900, "views_medidas": 800, "views_engajadas": 560}) == 70.0
    assert medir.passou({"views": 900, "views_medidas": 80, "views_engajadas": 60}) is None  # amostra pequena
    assert medir.passou({"views": 900}) is None  # central antiga: nada muda


def test_acha_o_trecho_que_perde_gente():
    r = [1.1, .95, .9] + [.88] * 37 + [.6] * 30 + [.58] * 30   # 100 pontos em 40 s: cai aos 16 s
    s, pts = medir.onde_perde({"r": r}, 40)
    assert 13.5 <= s <= 16 and pts == 28
    assert medir.onde_perde({"r": []}, 40) is None and medir.onde_perde({"r": r}, 0) is None


def test_brief_ganha_a_abertura_que_segurou(monkeypatch):
    monkeypatch.setattr(estado, "ler", lambda: {})
    monkeypatch.setattr(analise, "_publicos", lambda p, slug: (p["videos"], p["videos"]))
    v = [dict(id=str(i), titulo=f"T{i}", views=900, publicado="2026-12-20T10:00:00Z", views_medidas=900, views_engajadas=300 + 100 * i) for i in range(5)]
    base = {"canais": [{"canal": "tiny-big-facts", "perfis": [{"plataforma": "youtube", "videos": v}]}]}
    linhas = analise.analisar_canal(base, "tiny-big-facts")["linhas"]
    assert any("ficam depois do 1º instante" in l and '"T4"' in l for l in linhas)
    for x in v:
        del x["views_medidas"]
    assert not any("1º instante" in l for l in analise.analisar_canal(base, "tiny-big-facts")["linhas"])


def test_sinais_de_molde(monkeypatch):
    cfg = {"a": {"nome": "A", "musica": {"arquivo": "m.mp3"}}, "b": {"nome": "B", "musica": {"arquivo": "m.mp3"}}, "c": {"nome": "C", "musica": None}}
    monkeypatch.setattr(molde, "carregar_canal", cfg.__getitem__)
    regs = {f"2027-01-0{i}": {"status": "pronto", "titulo": f"Você nasceu como X{i}", "abre_em": "oficina"} for i in range(1, 7)}
    monkeypatch.setattr(estado, "ler", lambda: {"c": regs})
    s = molde.sinais(["a", "b", "c"])
    assert len(s) == 3 and "A, B" in s[0] and "você nasceu" in s[1] and "oficina" in s[2]
    assert not any(ch.isdigit() and "views" in l for l in s for ch in l)


def test_fontes_no_idioma_do_canal():
    from datetime import datetime
    meta = {"titulo": "t", "descricao": "d", "fontes": ["https://x.org"]}
    for idioma, rotulo in (("pt-BR", "Fontes:"), ("en", "Sources:")):
        assert rotulo in publicar_youtube.corpo({"idioma": idioma, "youtube": {}}, meta, datetime.now(SP))["snippet"]["description"]

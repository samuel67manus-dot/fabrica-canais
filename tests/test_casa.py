"""Formato "casa" (teste de 01/01/2027): fabrica/lenda.py, fabrica/orbita.py e fabrica/pauta.py."""
import json
from datetime import date

import numpy as np

from fabrica import config, lenda, orbita, pauta
from test_fabrica import _lenda_ok, _prancheta_ok


def _casa_ok():
    d = _lenda_ok()
    quem = ["crianca", "adulto", "narrador", "adulto", "crianca", "criatura", "adulto", "crianca"]
    for b, q in zip(d["batidas"], quem):
        b["quem"] = q
    d["batidas"][0] |= dict(plano="dois", fala_pt="Pai, se as pegadas saem, quem entrou?", fala_en="Dad, if the tracks go out, who came in?")
    d["batidas"][1] |= dict(fala_pt="Ninguém abre essa porta e fica todo mundo longe da janela", fala_en="Nobody opens that door and everyone stays away from the window")
    d["outro"] = "viajante"
    pac = lambda t: dict(titulo=t, descricao="d", tags=["a"], hashtags=["Curupira", "b"])
    return d | dict(formato="casa", gancho_pt="Ninguém entrou aqui", gancho_en="Nobody came in",
                    pt=pac("Pai, se as pegadas saem, quem entrou?"), en=pac("Dad, if the tracks go out, who came in?"))


def test_casa_valida_pergunta_gancho_titulo_e_dialogo():
    rot = lenda.RoteiroLenda.model_validate(_casa_ok())
    assert lenda.validar(rot) == []
    assert lenda.titulo_casa(rot.pt) == '"Pai, se as pegadas saem, quem entrou?" #curupira'
    rot.pt.titulo = lenda.titulo_casa(rot.pt)  # a volta seguinte valida o título já montado e não duplica nada
    assert lenda.validar(rot) == [] and lenda.titulo_casa(rot.pt).count("#") == 1
    d = _casa_ok()
    d["batidas"][0] |= dict(quem="narrador", fala_pt="Era uma vez um bicho que morava na mata")
    d["gancho_pt"], d["pt"]["titulo"] = "", "A lenda do Curupira"
    for b in d["batidas"][1:]:
        b["quem"] = "narrador"
    erros = " | ".join(lenda.validar(lenda.RoteiroLenda.model_validate(d)))
    for t in ("pergunta da criança", "gancho_pt", "título PT", "diálogo"):
        assert t in erros, t


def test_casa_vale_6_videos_e_volta_ao_formato_antigo(monkeypatch):
    dono, par = {"slug": "lenda-viva", "formato_teste": {"nome": "casa", "videos": 6}}, {"slug": "living-legend-tales", "par": "lenda-viva"}
    regs = {"lenda-viva": {f"2026-12-2{k}": {"formato": "nasceu", "status": "pronto"} for k in range(6)}, "living-legend-tales": {}}
    monkeypatch.setattr(lenda.estado, "ler", lambda: regs)
    monkeypatch.setattr(lenda, "carregar_canal", lambda s: dono)
    assert lenda.formato_do_dia(dono, date(2027, 1, 3)) == ("casa", 1)  # os 6 do teste antigo não contam
    for k in range(3, 9):
        regs["lenda-viva"][f"2027-01-0{k}"] = {"formato": "casa", "status": "pronto"}
    assert lenda.formato_do_dia(dono, date(2027, 1, 8)) == ("casa", 6) and lenda.formato_do_dia(par, date(2027, 1, 8)) == ("casa", 1)
    assert lenda.formato_do_dia(dono, date(2027, 1, 9)) == ("primeira", 0)


def test_casa_banco_proprio_nao_repete_e_respeita_a_regra_do_dono(monkeypatch):
    linhas = [l for l in (config.RAIZ / "pautas" / "lenda-viva-casa.txt").read_text(encoding="utf-8").splitlines() if l and l[0] != "#"]
    assert len(linhas) >= 6 and all(":" in l for l in linhas)
    for l in linhas:
        limpo = " " + lenda.re.sub(r"[^a-z0-9 ]", " ", lenda._sem_acento(l)) + " "
        assert not [p for p in lenda.RELIGIAO_VIVA if f" {p} " in limpo], l
    monkeypatch.setattr(pauta.estado, "pautas_usadas", lambda s: {linhas[0].lower()})
    assert pauta.proxima("lenda-viva-casa", "lenda-viva") == linhas[1]
    assert pauta.proxima("lenda-viva-casa", "lenda-viva", linhas[0]) == linhas[0]  # 2ª tentativa do mesmo dia fica na mesma
    assert pauta.proxima("nao-existe", "lenda-viva") is None


def test_casa_cada_um_fala_com_a_sua_voz_no_mesmo_volume(monkeypatch):
    pedidos = []

    async def uma(texto, voz, taxa, tom="+0Hz"):
        pedidos.append((voz, tom))
        return texto.encode(), [(0.1, 0.5, texto)]

    monkeypatch.setattr(lenda, "_edge_uma", uma)
    monkeypatch.setattr(lenda, "_decodificar", lambda b: np.full(2400, 0.05 if b == b"baixo" else 0.4, np.float32))
    a, b = lenda._edge(["baixo", "alto"], "canal", "-4%", [("v1", "+28Hz"), None])
    assert pedidos == [("v1", "+28Hz"), ("canal", "+0Hz")] and abs(float(a[0][0]) - float(b[0][0])) < 0.01
    pedidos.clear()
    assert float(lenda._edge(["baixo"], "canal", "-4%")[0][0][0]) == np.float32(0.05) and pedidos == [("canal", "+0Hz")]


def test_casa_prancheta_pede_crianca_e_detalhe_no_quadro_0():
    _, rot, d = _prancheta_ok()
    rot = rot.model_copy(update={"formato": "casa"})
    next(f for f in d["elenco"] if f["id"] == "heroi")["porte"] = "adulto"
    d["planos"][0]["coisas"] = []
    d["planos"][0]["atores"] = d["planos"][0]["atores"][:1]
    erros = " | ".join(orbita.validar(orbita.Prancheta.model_validate(d), rot))
    assert "detalhe impossível aparecem juntos" in erros and "porte 'crianca'" in erros
    next(f for f in d["elenco"] if f["id"] == "heroi")["porte"] = "crianca"
    d["planos"][0]["quadro"] = "corpo"
    d["planos"][0]["coisas"] = [dict(obj="osso", x=720, y=1500, tam=2, prof=0.2)]
    erros = " | ".join(orbita.validar(orbita.Prancheta.model_validate(d), rot))
    assert "detalhe impossível" not in erros and "porte 'crianca'" not in erros
    assert "Abertura: a do formato 'casa'" in orbita._texto_direcao(orbita.direcao(date(2027, 1, 3)), "casa")


def test_casa_ninguem_sorri_no_susto_e_o_curupira_tem_pe_virado():
    _, rot, d = _prancheta_ok()
    rot = rot.model_copy(update={"formato": "casa", "lenda": "Curupira"})
    d["elenco"] += [dict(d["elenco"][0], id="adulto", porte="adulto"), dict(d["elenco"][0], id="criatura", porte="adulto")]
    d["planos"][0] |= dict(atores=[dict(fig="heroi", x=800, chaves=[dict(q=0, corpo="aponta_esq", rosto="fala_malandro"), dict(q=0.5, corpo="cintura", rosto="riso")])],
                           coisas=[dict(obj="osso", x=250, y=900, tam=2)])
    d["planos"][1]["atores"] = [dict(fig=f, x=400, chaves=[dict(q=0, corpo="cintura", rosto="maroto")]) for f in ("adulto", "criatura")]
    pr = orbita.Prancheta.model_validate(d)
    pal = [(k * 0.4, 0.3, w) for k, w in enumerate(" ".join(b.fala_pt for b in rot.batidas).split())]
    p = orbita.props(pr, rot, "pt", pal, len(pal) * 0.4)
    k0 = p["planos"][0]["atores"][0]["chaves"]
    assert [k["rosto"] for k in k0] == ["fala_medo", "susto"] and k0[0]["olha_x"] < 0 and k0[0]["vira"] < 0
    assert [a["chaves"][0]["rosto"] for a in p["planos"][1]["atores"]] == ["firme", "maroto"]
    assert {f["id"]: f["pes_virados"] for f in p["elenco"]} == {"heroi": False, "adulto": False, "criatura": True}
    outro = orbita.props(pr, rot.model_copy(update={"formato": "primeira", "lenda": "Saci"}), "pt", pal, len(pal) * 0.4)
    assert outro["planos"][0]["atores"][0]["chaves"][0]["rosto"] == "fala_malandro" and not any(f["pes_virados"] for f in outro["elenco"])


def test_casa_detalhe_do_quadro_0_grande_inteiro_e_fora_da_legenda():
    _, rot, d = _prancheta_ok()
    rot = rot.model_copy(update={"formato": "casa"})
    d["desenhos"] = [dict(id="pegada", pecas=[dict(d="M-60 60 L60 60 L60 -90 L-60 -90 Z", cor="#7BE08A")])]
    d["planos"][0]["quadro"] = "corpo"
    for coisa, passa in ((dict(x=800, y=900, tam=3), True), (dict(x=800, y=900, tam=1.5), False), (dict(x=1000, y=900, tam=3), False),
                         (dict(x=780, y=0, tam=4, prof=0.2), True), (dict(x=800, y=1640, tam=3), False)):
        d["planos"][0]["coisas"] = [dict(obj="pegada", **coisa)]
        erros = " | ".join(orbita.validar(orbita.Prancheta.model_validate(d), rot))
        assert ("está pequeno, cortado ou embaixo da legenda" not in erros) is passa, coisa

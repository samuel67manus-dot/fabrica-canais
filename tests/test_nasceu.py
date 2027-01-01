"""Formato "Você nasceu como X" / "You Were Born as X" (teste de 24/12/2026): fabrica/lenda.py e fabrica/orbita.py."""
import json
from datetime import date

from fabrica import config, estado, lenda, orbita
from test_fabrica import _lenda_ok, _prancheta_ok


def _nasceu_ok():
    d = _lenda_ok()
    b = lambda pt, en, p: dict(fala_pt=pt, fala_en=en, gesto="conta", plano=p, outro="nenhum")
    d["batidas"] = [b("Você acorda na mata com os pés para trás", "You wake up in the forest with backwards feet", p)
                    for p in ["close", "corpo", "geral", "baixo"] * 5]
    d["batidas"][0] |= dict(fala_pt="Você nasceu como o Curupira, com os pés virados para trás",
                            fala_en="You were born as the Curupira, with both feet pointing backwards")
    return d | dict(formato="nasceu", nasceu_pt="o Curupira", nasceu_en="the Curupira")


def test_nasceu_valida_segunda_pessoa_tamanho_e_titulo_fixo():
    rot = lenda.RoteiroLenda.model_validate(_nasceu_ok())
    assert lenda.validar(rot) == []
    assert lenda.titulo_serie(rot, "en", 3) == "You Were Born as the Curupira | Part 3"
    assert lenda.titulo_serie(rot, "pt", 3) == "Você nasceu como o Curupira | Parte 3"
    d = _nasceu_ok()
    d["batidas"][0]["fala_pt"] = "Eu sou o Curupira e os meus pés são virados para trás"
    d["batidas"] = d["batidas"][:9]
    d["nasceu_en"] = ""
    erros = " | ".join(lenda.validar(lenda.RoteiroLenda.model_validate(d)))
    longa = _nasceu_ok()
    longa["batidas"][0]["fala_en"] += " and nobody can ever follow your tracks"
    assert any("passa de 11 palavras" in e for e in lenda.validar(lenda.RoteiroLenda.model_validate(longa)))
    for trecho in ("Você nasceu como X", "9 batidas; este formato pede de 16 a 26", "o alvo é 160 a 184", "nasceu_pt"):
        assert trecho in erros, trecho
    antigo = lenda.RoteiroLenda.model_validate(_nasceu_ok() | dict(formato="primeira"))   # o formato antigo continua curto
    assert any("este formato pede de 8 a 14" in e for e in lenda.validar(antigo))


def test_nasceu_vale_6_videos_enviados_e_volta_sozinho(monkeypatch):
    dono = {"slug": "lenda-viva", "formato_teste": {"nome": "nasceu", "videos": 6}}
    par = {"slug": "living-legend-tales", "par": "lenda-viva"}
    regs = {"lenda-viva": {}, "living-legend-tales": {}}
    dia = date(2027, 1, 10)
    with monkeypatch.context() as m:
        m.setattr(lenda.estado, "ler", lambda: regs)
        m.setattr(lenda, "carregar_canal", lambda s: dono)
        assert lenda.formato_do_dia(dono, dia) == ("nasceu", 1)
        regs["lenda-viva"]["2027-06-01"] = {"formato": "nasceu", "status": "pronto"}   # prova sem publicar, em data futura
        regs["lenda-viva"]["2027-01-09"] = {"formato": "nasceu", "status": "substituido"}   # refeito: não gasta número
        regs["lenda-viva"]["2027-01-08"] = {"youtube": {"ok": True}}                   # enviado, formato antigo
        assert lenda.formato_do_dia(dono, dia) == ("nasceu", 1)
        for k in range(1, 6):
            # na fila (a prova aprovada, ainda sem publicar) ou já enviado: os dois contam
            regs["lenda-viva"][f"2027-01-0{k}"] = {"formato": "nasceu"} | ({"status": "pronto"} if k > 3 else {"youtube": {"ok": True}})
        assert lenda.formato_do_dia(dono, dia) == ("nasceu", 6)
        assert lenda.formato_do_dia(par, dia) == ("nasceu", 1)      # o par segue o dono; o número da série é o do canal
        regs["lenda-viva"]["2027-01-09"]["status"] = "pronto"       # 6º feito: o teste acabou
        assert lenda.formato_do_dia(dono, dia) == ("primeira", 0) and lenda.formato_do_dia(par, dia) == ("primeira", 0)
        dono["formato"] = "nasceu"                                  # a chave simples do yaml: fica no formato novo
        assert lenda.formato_do_dia(dono, dia) == ("nasceu", 7)
        assert lenda.formato_do_dia({"slug": "sem-chave"}, dia) == ("primeira", 0)
    for slug in ("lenda-viva", "living-legend-tales"):              # os yamls de verdade carregam e respondem
        assert lenda.formato_do_dia(config.carregar_canal(slug), date(2020, 1, 1))[0] in ("nasceu", "casa", "primeira")


def test_nasceu_produz_60_a_75_s_com_titulo_da_serie_e_marca_o_estado(monkeypatch, tmp_path):
    monkeypatch.setattr(estado, "ARQ", tmp_path / "p.json")
    monkeypatch.setattr(lenda, "carregar_canal", lambda s: config.carregar_canal(s) | (
        {"formato_teste": {"nome": "nasceu", "videos": 6}} if s == "lenda-viva" else {}))
    visto, pedidos = {}, []

    def gerar(canal, tema, feedback="", anterior=None, formato="primeira"):
        pedidos.append(formato)
        return lenda.RoteiroLenda.model_validate(_nasceu_ok())

    def volta(rot, lang, canal, pasta, rascunho, contexto, pr=None, dr=None):
        visto[lang] = dict(alvo=canal["duracao_alvo"], minimo=canal["duracao_minima"], taxa=canal["taxa_edge"],
                           titulo=getattr(rot, lang).titulo, contexto=contexto)
        (pasta / "video.mp4").write_bytes(b"v")
        (pasta / "narracao.wav").write_bytes(b"a")
        return {"duracao": 66.0, "motor_voz": "edge", "juiz": None, "reprovacao": None, "visual": "orbita-2d"}

    def sem_prancheta(*a, **k):
        raise lenda.ErroFabrica("sem prancheta no teste")

    monkeypatch.setattr(lenda, "gerar", gerar)
    monkeypatch.setattr(lenda, "_uma_volta", volta)
    monkeypatch.setattr(lenda, "capa", lambda *a: None)
    monkeypatch.setattr(lenda.orbita, "montar", sem_prancheta)
    for d in ("2027-01-01", "2027-01-02"):
        estado.atualizar("lenda-viva", d, formato="nasceu", youtube={"ok": True})
    dia = date(2027, 1, 3)
    reg = lenda.produzir("lenda-viva", dia, pauta_forcada="Curupira")
    assert (reg["formato"], reg["serie_parte"], reg["titulo"]) == ("nasceu", 3, "Você nasceu como o Curupira | Parte 3")
    assert pedidos == ["nasceu"] and visto["pt"]["alvo"] == [60, 75] and visto["pt"]["minimo"] == 51
    assert "2ª pessoa" in visto["pt"]["contexto"] and "1ª pessoa" not in visto["pt"]["contexto"].split("Formato deste")[1]
    pasta = tmp_path / "lenda-viva" / "2027-01-03"
    meta = json.loads((pasta / "meta.json").read_text(encoding="utf-8"))
    assert meta["formato"] == "nasceu" and 'Série "Você nasceu como..."' in meta["descricao"]
    assert json.loads((pasta / "roteiro_lenda.json").read_text(encoding="utf-8"))["formato"] == "nasceu"
    par = lenda.produzir("living-legend-tales", dia)            # reaproveita o roteiro; o número é o do canal dele
    assert pedidos == ["nasceu"] and (par["formato"], par["titulo"]) == ("nasceu", "You Were Born as the Curupira | Part 1")
    assert visto["en"]["alvo"] == [60, 75] and visto["en"]["taxa"] == "-10%"


def test_formato_antigo_nao_muda_sem_a_chave(monkeypatch, tmp_path):
    monkeypatch.setattr(estado, "ARQ", tmp_path / "p.json")
    monkeypatch.setattr(lenda, "carregar_canal", lambda s: {k: v for k, v in config.carregar_canal(s).items()
                                                            if k not in ("formato", "formato_teste")})
    visto = {}

    def volta(rot, lang, canal, pasta, rascunho, contexto, pr=None, dr=None):
        visto.update(alvo=canal["duracao_alvo"], taxa=canal["taxa_edge"], contexto=contexto)
        (pasta / "video.mp4").write_bytes(b"v")
        (pasta / "narracao.wav").write_bytes(b"a")
        return {"duracao": 35.0, "motor_voz": "edge", "juiz": None, "reprovacao": None, "visual": "orbita-2d"}

    def sem_prancheta(*a, **k):
        raise lenda.ErroFabrica("sem prancheta no teste")

    monkeypatch.setattr(lenda, "gerar", lambda *a: lenda.RoteiroLenda.model_validate(_lenda_ok()))
    monkeypatch.setattr(lenda, "_uma_volta", volta)
    monkeypatch.setattr(lenda, "capa", lambda *a: None)
    monkeypatch.setattr(lenda.orbita, "montar", sem_prancheta)
    reg = lenda.produzir("lenda-viva", date(2027, 1, 3), pauta_forcada="Saci")
    assert "formato" not in reg and reg["titulo"] == "t" and visto["alvo"] == [28, 45] and visto["taxa"] == "-4%"
    assert "1ª pessoa" in visto["contexto"]


def test_nasceu_prancheta_pede_o_dobro_de_planos():
    _, rot, d = _prancheta_ok()
    pr = orbita.Prancheta.model_validate(d)
    assert orbita.validar(pr, rot.model_copy(update={"formato": "nasceu"})) == ["24 planos; o alvo é 36 a 54"]
    torto = json.loads(json.dumps(d))
    next(a for a in torto["planos"][0]["atores"] if a["fig"] == "heroi")["x"] = 300   # herói cortado na borda no quadro do feed
    assert any("plano 1: o herói fica inteiro e no centro" in e
               for e in orbita.validar(orbita.Prancheta.model_validate(torto), rot.model_copy(update={"formato": "nasceu"})))
    longa = orbita.Prancheta.model_validate(dict(d, planos=(d["planos"] * 2)[:45]))   # 45 planos cabem no esquema
    dr = orbita.direcao(date(2026, 12, 26))
    assert any("pose 'cintura' em 45 planos; o máximo é 5" in e for e in orbita.variedade(longa, dr))   # teto sobe com o tamanho
    assert any("pose 'cintura' em 24 planos; o máximo é 3" in e for e in orbita.variedade(pr, dr))

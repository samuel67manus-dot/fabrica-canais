"""Canais de colagem (01/01/2027): nada com menos de 8,5 é agendado, o pedido torto do Claude volta com o motivo e a semana continua de onde parou."""
import json
import re
from datetime import date

import pytest

from fabrica import colagem as c, config, estado, juiz

ARQ = c.MOTOR / "exemplos.json"   # cifrado no repositório (exemplos.bin) até os pilotos estrearem
EX = json.loads(ARQ.read_text(encoding="utf-8")) if ARQ.exists() else {}
com_exemplos = pytest.mark.skipif(not EX, reason="exemplos cifrados")
FOTOS = set(re.findall(r'"([rf]_[a-z0-9_]+)"', json.dumps(EX)))
DOIS = ("quem-mandou-proibir", "uncle-sam-said-no")


@pytest.fixture(autouse=True)
def _icones(monkeypatch):
    nomes = set()
    for ps in EX.values():
        for e in re.findall(r'\["ic", ?"([a-z0-9-]+)"', json.dumps(ps)):
            nomes.add(e)
        for lista in re.findall(r'"(?:ids|fichas)": ?(\[.*?\]\]?)', json.dumps(ps)):
            nomes |= set(re.findall(r'"([a-z0-9-]+)"', lista))
    monkeypatch.setattr(c, "_ICONES", nomes)


def _planos(nome):
    return [c.Plano.model_validate(p) for p in EX[nome]], [p["f"] for p in EX[nome]]


@com_exemplos
def test_pranchetas_aprovadas_passam_na_conferencia():
    for nome in [n for n in EX if "_s" in n]:
        assert len(c.validar_planos(*_planos(nome), FOTOS, True)) <= 3, nome
    assert len(c.validar_planos(*_planos("br"), FOTOS, False)) <= 6 and len(c.validar_planos(*_planos("us"), FOTOS, False)) <= 6


@com_exemplos
@pytest.mark.parametrize("estraga, aviso", [
    (lambda p: p[1].el.append(["ic", "unicornio-que-nao-existe", 50, 50, 500, {}]), "não existe"),
    (lambda p: p[1].el.append(["tx", "ALGO", 50, 81, 120, {}]), "em cima da legenda"),
    (lambda p: p[1].el.append(["tx", "ALGO", 50, 20, 120, {"at": "jabuticaba"}]), "não está na frase"),
    (lambda p: p[1].el.append(["tx", "ALGO", 50, 20]), "valores"),
    (lambda p: setattr(p[2], "bg", "roxo"), "bg"),
    (lambda p: p.pop(), "um plano por frase"),
    (lambda p: setattr(p[3], "f", "outra frase"), "diferente da frase"),
])
def test_prancheta_torta_volta_com_o_motivo(estraga, aviso):
    planos, frases = _planos("br_s1")
    estraga(planos)
    assert any(aviso in e for e in c.validar_planos(planos, frases, FOTOS, True))


def test_forma_curta_vira_a_do_motor():
    assert c._objeto(["tx", "OI", 50, 12, 130, {"fundo": "tomate", "at": 0}]) == {"y0": "tx", "fundo": "tomate", "at": 0, "txt": "OI", "x": 50, "y": 12, "s": 130}
    assert c._objeto(["nu", 0, 700, 50, 12, 240])["ate"] == 700 and c._objeto(["cp", "eua", 50, 50, 700, {"des": {}}])["nome"] == "eua"


def test_roteiro_fora_da_medida_e_recusado():
    r = c.Roteiro(titulo="x" * 80, palavra_chave="", descricao="", capa="a b", tags=[], capitulos=[c.Capitulo(nome="a", frases=["uma frase só"])], curtos=[],
                  fontes=[c.Fonte(url="https://a.gov.br/x", prova="")], fotos=[])
    txt = " ".join(c.validar_roteiro(r))
    assert all(p in txt for p in ("palavras", "capítulos", "Shorts", "título", "fontes"))


def test_semana_dos_dois_canais():
    for slug in DOIS:
        canal = config.carregar_canal(slug)
        assert canal["publicar"] is True and canal["so_com_nota"] and slug not in config.todos_canais() + config.todos_canais("novos")   # fora da rodada diária
        assert len(c.banco(slug)) >= 8
        q = c.agenda(canal, c.proxima_data(canal, date(2027, 1, 4)))
        dias = [x.astimezone(config.SP).date() for x in q.values()]
        assert len(set(dias)) == 4 and dias == sorted(dias)   # um vídeo por dia, o longo primeiro
    br, eua = (c.proxima_data(config.carregar_canal(s), date(2027, 1, 4)) for s in DOIS)
    assert (br, eua) == (date(2027, 1, 10), date(2027, 1, 13))
    assert c.completo(DOIS[1], date(2027, 1, 6)) and not c.completo(DOIS[1], date(2029, 1, 3))   # a semana do piloto não é refeita


def _semana(monkeypatch, tmp_path, publicar):
    monkeypatch.setattr(config, "SAIDA", tmp_path)
    monkeypatch.setattr(estado, "ARQ", tmp_path / "publicados.json")
    monkeypatch.setenv("PUBLICAR", "sim")
    canal = config.carregar_canal(DOIS[0]) | {"publicar": publicar}
    monkeypatch.setattr(c, "carregar_canal", lambda s: canal)
    enviados = []
    from fabrica import publicar_youtube as py
    monkeypatch.setattr(py, "enviar", lambda k, v, m, q: enviados.append((m["titulo"], q)) or {"id": "x", "ficou_sem_agendamento": False})
    dia = date(2030, 1, 6)
    pasta = tmp_path / "colagem" / DOIS[0] / dia.isoformat()
    pasta.mkdir(parents=True)
    feitos = {}
    for v, n in (("longo", 8.6), ("s1", 8.5), ("s2", 8.4), ("s3", 9.0)):
        feitos[v] = {"nota": n, "titulo": v, "status": "pronto" if n >= juiz.NOTA_APROVA else "abaixo_da_nota", "arquivo": "x.mp4"}
        (pasta / f"meta-{v}.json").write_text(json.dumps({"titulo": v, "tema": "t", "nota": n, "duracao": 30}))
    return dia, feitos, enviados


def test_so_sobe_com_nota_e_uma_vez(monkeypatch, tmp_path):
    dia, feitos, enviados = _semana(monkeypatch, tmp_path, True)
    c.publicar(DOIS[0], dia, feitos, True)
    c.publicar(DOIS[0], dia, feitos, True)
    assert [t for t, _ in enviados] == ["longo", "s1", "s3"] and estado.registro(DOIS[0], "2030-01-10")["status"] == "abaixo_da_nota"
    assert c.completo(DOIS[0], dia)
    assert not c.refazer(DOIS[0], dia)


def test_semana_abaixo_da_nota_ganha_uma_segunda_volta(monkeypatch, tmp_path):
    dia, feitos, _ = _semana(monkeypatch, tmp_path, True)
    ruim = {v: {**f, "status": "abaixo_da_nota", "nota": 7.0} for v, f in feitos.items()}
    c.publicar(DOIS[0], dia, ruim, True)
    assert c.refazer(DOIS[0], dia) and not c.completo(DOIS[0], dia)
    for d in ("06", "08", "10", "12"):
        if estado.registro(DOIS[0], f"2030-01-{d}"):
            estado.atualizar(DOIS[0], f"2030-01-{d}", status="refazendo")
    assert not c.refazer(DOIS[0], dia) and not c.completo(DOIS[0], dia)   # parou no meio: continua, não recomeça
    c.publicar(DOIS[0], dia, ruim, True)
    assert c.completo(DOIS[0], dia)
    monkeypatch.setenv("FABRICA_DO_ZERO", "sim")
    assert c.refazer(DOIS[0], dia)


def test_publicar_desligado_nao_envia(monkeypatch, tmp_path):
    dia, feitos, enviados = _semana(monkeypatch, tmp_path, False)
    c.publicar(DOIS[0], dia, feitos, True)
    assert not enviados and not c.completo(DOIS[0], dia) and "publicar: false" in estado.registro(DOIS[0], "2030-01-06")["ensaio"]


def test_descricao_leva_credito_e_capitulos():
    t = c.descricao({"idioma": "en"}, "Texto.", [{"url": "https://x.gov"}], [{"titulo": "Foto", "autor": "Ana", "licenca": "CC BY 4.0", "pagina": "https://commons"}], [(0, "Intro"), (65, "Two")], False)
    assert all(p in t for p in ("00:00 Intro", "01:05 Two", "CC BY 4.0", "https://x.gov", "not legal advice"))


def test_licoes_do_juiz_entram_no_proximo_pedido(monkeypatch, tmp_path):
    monkeypatch.setattr(c, "LICOES", tmp_path / "l.json")
    assert c.licoes("a") == ""
    c.aprender("a", date(2030, 1, 6), {"s1": {"nota": 8.0, "problemas": ["parede de recortes repetida"]}})
    c.aprender("a", date(2030, 1, 6), {"s1": {"nota": 8.6, "problemas": ["final fraco"]}})   # a mesma semana refeita substitui
    assert "final fraco" in c.licoes("a") and "parede" not in c.licoes("a")


def test_desenho_do_video_so_entra_limpo():
    bom = c.Desenho(id="d_monge", mostra="monge", svg='<path d="M40 380 L200 60 L360 380Z" fill="#8A5A3C"/><circle cx="200" cy="120" r="60" fill="#F0B7A4"/><circle cx="180" cy="115" r="8" fill="#1E1B22"/>')
    assert c.erros_desenho(bom) == []
    for ruim in ('<script>1</script>', '<image href="x"/>', '<path d="M0 0" onload="x"/>', '<path d="M0 0" fill="url(#a)"/>', '<path d="M0'):
        assert c.erros_desenho(bom.model_copy(update={"svg": bom.svg + ruim}))
    assert c.erros_desenho(bom.model_copy(update={"id": "k_monge"}))


def test_short_corta_a_cada_dois_segundos():
    f = "Em 2022 uma rede de postos conseguiu liberar na Justiça"
    p = c.Plano(f=f, bg="azul", el=[["ic", "k_bomba", 50, 50, 900, {"at": 0}]])
    assert any("pede 2 cenas" in e for e in c.validar_planos([p], [f], set(), True, 3))
    dois = c.Plano(f=f, bg="azul", sub=[{"el": p.el}, {"em": "conseguiu", "el": [["ic", "k_carro", 50, 50, 900, {"at": 0}]]}])
    assert c.validar_planos([dois], [f], set(), True, 3) == []


def test_pecas_prontas():
    """toda peça p_ do guia tem arquivo, e a faixa de jornal sozinha não conta como objeto da cena"""
    prontas = {p.stem for p in (c.MOTOR / "prontas").glob("p_*.webp")}
    assert prontas == {p for p in c.PROPRIOS if p.startswith("p_")}
    faixa = ["ic", "p_jornal", 6, 48, 1200, {"at": 0, "mudo": 1}]
    assert "cena só com texto: ponha um objeto" in c.erros_cena(c.Cena(el=[faixa, ["tx", "MULTA", 50, 40, 120, {"at": 0}]]), "a multa", set(), False, False)
    assert c.erros_cena(c.Cena(el=[faixa, ["ic", "p_cadeado", 50, 46, 600, {"at": 0}]]), "fechou", set(), False, False) == []

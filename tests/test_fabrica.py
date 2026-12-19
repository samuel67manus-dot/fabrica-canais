import json
import math
from datetime import date
from pathlib import Path

import pytest

from fabrica import analise, config, estado, publicar_tiktok, publicar_youtube, roteiro
from fabrica.qualidade import nota_retencao
from fabrica.voz import narrar

DADOS = Path(__file__).parent / "dados"


@pytest.fixture
def canal():
    return config.carregar_canal("tiny-big-facts")


@pytest.fixture
def rot():
    return roteiro.Roteiro.model_validate_json((DADOS / "roteiro-tiny-big-facts.json").read_text())


def test_todos_os_canais_carregam():
    for slug in config.todos_canais():
        c = config.carregar_canal(slug)
        assert c["youtube"]["channel_id"].startswith("UC")
        assert c["publicar"] is False  # nada liga sozinho


def test_roteiro_exemplo_passa(canal, rot):
    assert roteiro.validar_roteiro(rot, canal) == []


def test_roteiro_ruim_reprovado(canal, rot):
    ruim = rot.model_copy(deep=True)
    ruim.cenas = ruim.cenas[1:]          # sem gancho
    ruim.cenas[0].texto = "uma frase longa demais para caber na tela do celular"
    ruim.cenas[1].numero = None          # cena numero sem número
    ruim.fontes = []
    ruim.cenas[2].fala += " Subscribe now!"
    erros = " | ".join(roteiro.validar_roteiro(ruim, canal))
    for trecho in ("gancho", "7 palavras", "sem o campo numero", "sem fontes", "subscribe"):
        assert trecho in erros


def test_voz_e_nota(canal, rot, tmp_path, monkeypatch):
    monkeypatch.setenv("FABRICA_VOZ", "teste")
    cenas, palavras, dur = narrar([c.model_dump() for c in rot.cenas], canal, tmp_path / "n.wav")
    assert (tmp_path / "n.wav").exists()
    inicios = [c["inicio"] for c in cenas]
    assert inicios == sorted(inicios) and cenas[0]["inicio"] < 0.5
    assert abs(cenas[-1]["inicio"] + cenas[-1]["duracao"] - dur) < 0.01
    assert [p["t"] for p in palavras] == sorted(p["t"] for p in palavras)
    nota, motivos = nota_retencao(rot.model_dump(), cenas, dur)
    assert 0 <= nota <= 10
    lento = [{**c, "duracao": 12} for c in cenas]
    nota2, motivos2 = nota_retencao(rot.model_dump(), lento, 100)
    assert nota2 < nota and any("gancho" in m for m in motivos2)


def test_analise():
    dados = json.loads((DADOS / "resumo.json").read_text())
    a = analise.analisar_canal(dados, "corte-das-coisas")
    assert a["tem_dados"] and a["plataformas"]["youtube"]["mediana_views"] == 248
    assert a["plataformas"]["youtube"]["retencao_media"] == pytest.approx(30.2, 0.01)
    assert a["avisos"] == ["teste de aviso"]
    assert analise.analisar_canal(dados, "clean-gateway")["tem_dados"] is False


def test_tres_travas(canal, monkeypatch):
    monkeypatch.delenv("PUBLICAR", raising=False)
    assert config.pode_publicar(canal, real=True)[0] is False
    liberado = {**canal, "publicar": True}
    assert config.pode_publicar(liberado, real=False)[0] is False
    assert config.pode_publicar(liberado, real=True)[0] is False
    monkeypatch.setenv("PUBLICAR", "sim")
    assert config.pode_publicar(liberado, real=True)[0] is True


def test_horario_sp():
    q = config.horario_publicacao(date(2026, 12, 18), "19:00")
    assert q.isoformat() == "2026-12-18T22:00:00+00:00"


class Resp:
    def __init__(self, status, dados=None, headers=None):
        self.status_code, self._d = status, dados or {}
        self.headers = {"content-type": "application/json", **(headers or {})}
        self.text = json.dumps(self._d)

    def json(self):
        return self._d


def test_youtube_recusa_canal_errado(canal, tmp_path, monkeypatch):
    v = tmp_path / "v.mp4"
    v.write_bytes(b"x" * 100)
    monkeypatch.setattr(publicar_youtube.central, "token", lambda p, c: {"access_token": "t"})
    monkeypatch.setattr(publicar_youtube.requests, "get", lambda *a, **k: Resp(200, {"items": [{"id": "UCoutro"}]}))
    chamadas = []
    monkeypatch.setattr(publicar_youtube.requests, "post", lambda *a, **k: chamadas.append(a))
    with pytest.raises(config.ErroFabrica, match="nada foi enviado"):
        publicar_youtube.enviar(canal, v, {"titulo": "t", "descricao": "d"}, config.horario_publicacao(date(2026, 12, 18), "19:00"))
    assert chamadas == []


def test_youtube_upload_agendado(canal, tmp_path, monkeypatch):
    v = tmp_path / "v.mp4"
    v.write_bytes(b"x" * (9 * 1024 * 1024))  # 2 pedaços
    monkeypatch.setattr(publicar_youtube.central, "token", lambda p, c: {"access_token": "t"})
    monkeypatch.setattr(publicar_youtube.requests, "get", lambda *a, **k: Resp(200, {"items": [{"id": canal["youtube"]["channel_id"]}]}))
    enviado = {}

    def post(url, params=None, headers=None, data=None, timeout=None):
        enviado["corpo"] = json.loads(data)
        return Resp(200, headers={"location": "https://upload/sessao"})

    puts = []

    def put(url, data=None, timeout=None, headers=None):
        puts.append(headers["content-range"])
        if len(puts) == 1:
            return Resp(308, headers={"range": f"bytes=0-{len(data) - 1}"})
        return Resp(200, {"id": "abc", "status": {"privacyStatus": "private", "publishAt": "2026-12-18T22:00:00Z"}})

    monkeypatch.setattr(publicar_youtube.requests, "post", post)
    monkeypatch.setattr(publicar_youtube.requests, "put", put)
    meta = {"titulo": "Why an octopus needs THREE hearts", "descricao": "d", "tags": ["a"], "fontes": ["https://x"]}
    r = publicar_youtube.enviar(canal, v, meta, config.horario_publicacao(date(2026, 12, 18), "19:00"))
    st = enviado["corpo"]["status"]
    assert st["privacyStatus"] == "private" and st["publishAt"] == "2026-12-18T22:00:00.000Z"
    assert st["selfDeclaredMadeForKids"] is False and "containsSyntheticMedia" in st
    assert "Synthetic voice" in enviado["corpo"]["snippet"]["description"]
    assert len(puts) == 2 and r["agendado_para"] and not r["ficou_sem_agendamento"]


@pytest.mark.parametrize("tam", [3_000_000, 10 * 1024 * 1024, 57_000_000])
def test_tiktok_pedacos(tam):
    info = publicar_tiktok._info_fonte(tam)
    assert info["total_chunk_count"] == max(1, math.floor(tam / info["chunk_size"]))
    if tam < 5 * 1024 * 1024:
        assert info["chunk_size"] == tam


def test_estado(tmp_path, monkeypatch):
    monkeypatch.setattr(estado, "ARQ", tmp_path / "p.json")
    estado.atualizar("tiny-big-facts", "2026-12-18", pauta="Octopus", status="pronto")
    assert estado.pautas_usadas("tiny-big-facts") == {"octopus"}
    assert estado.registro("tiny-big-facts", "2026-12-18")["status"] == "pronto"


def test_slug_invalido():
    for ruim in ("../segredo", "a/b", "", "X" * 50):
        with pytest.raises(config.ErroFabrica):
            config.carregar_canal(ruim)


def test_fontes_padrao_sem_api(monkeypatch):
    monkeypatch.delenv("FABRICA_ROTEIRO", raising=False)
    assert roteiro.fontes_configuradas() == ["central", "claude-code"]


def test_roteiro_da_central_primeiro(canal, rot, monkeypatch, tmp_path):
    monkeypatch.setattr(roteiro, "CACHE", tmp_path)
    monkeypatch.setenv("FABRICA_SEGREDO", "s" * 40)
    monkeypatch.delenv("FABRICA_VOZ", raising=False)
    chamou = []
    monkeypatch.setattr(roteiro, "_via_claude_code", lambda c, p: chamou.append(p) or rot)
    r, origem = roteiro.gerar_roteiro(canal, "Polvo", pronto=rot.model_dump())
    assert origem == "central" and chamou == []
    # reprovado: a reescrita vai para o Claude Code, levando o motivo
    r, origem = roteiro.gerar_roteiro(canal, "Polvo", feedback="gancho longo", pronto=rot.model_dump())
    assert origem == "claude-code" and "gancho longo" in chamou[0]


def test_sem_fonte_da_erro_claro(canal, monkeypatch, tmp_path):
    monkeypatch.setattr(roteiro, "CACHE", tmp_path)
    monkeypatch.setenv("FABRICA_SEGREDO", "s" * 40)
    monkeypatch.delenv("CLAUDE_CODE_OAUTH_TOKEN", raising=False)
    with pytest.raises(config.ErroFabrica, match="CLAUDE_CODE_OAUTH_TOKEN"):
        roteiro.gerar_roteiro(canal, "Polvo")


def test_claude_code_le_saida_json(canal, rot, monkeypatch):
    import subprocess

    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "x")
    visto = {}

    class R:
        returncode = 0
        stderr = ""
        stdout = json.dumps({"type": "result", "subtype": "success", "is_error": False,
                             "structured_output": rot.model_dump()})

    def run(cmd, **k):
        visto["cmd"] = cmd
        return R()

    monkeypatch.setattr(subprocess, "run", run)
    out = roteiro._via_claude_code(canal, "pedido")
    assert out.titulo == rot.titulo
    cmd = visto["cmd"]
    assert cmd[:2] == ["claude", "-p"] and "--json-schema" in cmd and "WebSearch,WebFetch" in cmd
    R.stdout = json.dumps({"type": "result", "subtype": "error_max_turns", "is_error": True, "result": "limite"})
    with pytest.raises(config.ErroFabrica, match="Claude Code falhou"):
        roteiro._via_claude_code(canal, "pedido")


# ---------- skills carregadas de fato e ciclo de até 7 voltas ----------

def test_skills_carrega_e_aponta_faltando(canal):
    from fabrica import skills

    c = {**canal, "skills": {"roteiro": ["humanizer", "nao-existe"], "julgamento": []}}
    pac = skills.carregar(c, "roteiro")
    assert pac.usadas == ["humanizer"] and pac.faltando == ["nao-existe"]
    assert '<skill nome="humanizer">' in pac.texto and "name: humanizer" not in pac.texto  # sem o cabeçalho YAML
    assert skills.carregar({**canal, "skills": {}}, "julgamento").texto == ""


def test_skill_vai_no_prompt_do_claude_code(canal, rot, monkeypatch):
    import subprocess

    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "x")
    visto = {}

    class R:
        returncode, stderr = 0, ""
        stdout = json.dumps({"subtype": "success", "is_error": False, "structured_output": rot.model_dump()})

    monkeypatch.setattr(subprocess, "run", lambda cmd, **k: visto.setdefault("cmd", cmd) and R())
    roteiro._via_claude_code({**canal, "skills": {"roteiro": ["humanizer"]}}, "pedido")
    sistema = visto["cmd"][visto["cmd"].index("--append-system-prompt") + 1]
    assert "Fórmula" in sistema and '<skill nome="humanizer">' in sistema


def _ciclo_falso(monkeypatch, tmp_path, rot, notas):
    """Troca render, checagem e juiz por versões falsas; devolve a lista de feedbacks recebidos."""
    from fabrica import __main__ as m
    from fabrica import central, juiz

    monkeypatch.setenv("FABRICA_VOZ", "teste")
    monkeypatch.setattr(config, "SAIDA", tmp_path)
    monkeypatch.setattr(estado, "ESTADO", tmp_path / "estado", raising=False)
    monkeypatch.setattr(m, "pasta_video", lambda s, d: (tmp_path / s / str(d)).mkdir(parents=True, exist_ok=True) or tmp_path / s / str(d))
    monkeypatch.setattr(estado, "registro", lambda s, d: {})
    monkeypatch.setattr(estado, "atualizar", lambda s, d, **k: k)
    monkeypatch.setattr(central, "roteiro_pronto", lambda s, d: None)
    monkeypatch.setattr(analise, "ESTADO", tmp_path / "estado")
    monkeypatch.setattr(analise, "atualizar_tendencias", lambda c, forcar=False: {})
    monkeypatch.setattr(central, "resumo", lambda: json.loads((DADOS / "resumo.json").read_text()))
    monkeypatch.setattr(central, "marcar_roteiro", lambda *a: None)
    feedbacks = []
    monkeypatch.setattr(m.roteiro, "gerar_roteiro", lambda c, p, ctx, fb, pr: (feedbacks.append(fb) or rot, "claude-code"))
    monkeypatch.setattr(m, "nota_retencao", lambda r, c, d: (9.0, []))
    monkeypatch.setattr(m, "narrar", lambda cenas, canal, dest: ([{**x, "inicio": i * 5.0, "duracao": 5.0} for i, x in enumerate(cenas)], [], 70.0))
    monkeypatch.setattr(m, "renderizar", lambda props, wav, video, rascunho=False: Path(video).write_bytes(b"v%d" % len(feedbacks)))
    monkeypatch.setattr(m, "checar_video", lambda v, d, a: [])
    monkeypatch.setattr(m, "capa", lambda v, s, d: d)
    fila = list(notas)

    def julgar(canal, r, cenas, video, dur, brief=""):
        n = fila.pop(0)
        if n is None:
            raise config.ErroFabrica("sem token")
        return juiz.Veredito(nota=n, problemas=[f"p{n}"], correcoes=f"c{n}"), []

    monkeypatch.setattr(juiz, "julgar", julgar)
    return m, feedbacks


def test_ciclo_para_quando_o_juiz_aprova(monkeypatch, tmp_path, rot):
    m, fbs = _ciclo_falso(monkeypatch, tmp_path, rot, [6.0, 7.5, 8.5])
    res = m.produzir("tiny-big-facts", date(2026, 12, 25))
    assert len(fbs) == 3 and fbs[0] == "" and "c6.0" in fbs[1] and "c7.5" in fbs[2]
    assert res["nota_juiz"] == 8.5 and res["voltas"] == 3


def test_ciclo_no_maximo_7_e_guarda_a_melhor(monkeypatch, tmp_path, rot):
    m, fbs = _ciclo_falso(monkeypatch, tmp_path, rot, [5.0, 7.0, 6.0, 6.5, 4.0, 5.5, 6.0])
    res = m.produzir("tiny-big-facts", date(2026, 12, 25))
    assert len(fbs) == 7 and res["nota_juiz"] == 7.0
    assert res["status"] == "pronto"  # nenhuma volta chegou à nota: segue o melhor, sem esperar ok
    assert (tmp_path / "tiny-big-facts" / "2026-12-25" / "video.mp4").read_bytes() == b"v2"  # vídeo da volta 2


def test_sem_juiz_segue_o_melhor(monkeypatch, tmp_path, rot):
    m, fbs = _ciclo_falso(monkeypatch, tmp_path, rot, [None])
    res = m.produzir("tiny-big-facts", date(2026, 12, 25))
    assert res["status"] == "pronto" and res["nota_juiz"] is None and len(fbs) == 1


def test_caso_real_ainda_espera_ok(monkeypatch, tmp_path, rot):
    m, fbs = _ciclo_falso(monkeypatch, tmp_path, rot, [9.0])
    monkeypatch.setattr(m, "carregar_canal", lambda s: {**config.carregar_canal("tiny-big-facts"), "aprovacao_humana": True})
    assert m.produzir("tiny-big-facts", date(2026, 12, 25))["status"] == "aguardando_aprovacao"


def test_fontes_minimas_e_skill_nao_vence_o_canal(canal, rot):
    from fabrica import skills

    c = {**canal, "fontes_minimas": 2}
    r = rot.model_copy(deep=True)
    r.fontes = ["https://a.example/x"]
    assert any("2 URLs" in e for e in roteiro.validar_roteiro(r, c))
    r.fontes = ["https://a.example/x", "https://b.example/y"]
    assert not any("URLs" in e for e in roteiro.validar_roteiro(r, c))
    pac = skills.carregar({**canal, "skills": {"roteiro": ["cartoon-3d-short"]}}, "roteiro")
    assert pac.usadas == ["cartoon-3d-short"] and "vencem quando houver conflito" in pac.texto


def test_analise_vira_brief_e_registra_evolucao(monkeypatch, tmp_path):
    monkeypatch.setattr(analise, "ESTADO", tmp_path)
    dados = json.loads((DADOS / "resumo.json").read_text())
    a = analise.analisar_canal(dados, "tiny-big-facts")
    assert a["plataformas"]["tiktok"].get("zerado")  # 0 de verdade, não dado faltando
    assert any("0 views de verdade" in l for l in a["linhas"])
    assert analise.salvar(a) == a["linhas"]          # 1ª vez: tudo é novo
    assert analise.salvar(a) == []                   # nada mudou: nada novo
    dados["canais"][0]["perfis"][0]["videos"][0]["views"] = 9000
    novas = analise.salvar(analise.analisar_canal(dados, "tiny-big-facts"))
    assert novas and any("9000" in l for l in novas)
    linhas = (tmp_path / "evolucao-tiny-big-facts.jsonl").read_text().splitlines()
    assert len(linhas) == 2 and json.loads(linhas[1])["saiu"]
    b = analise.brief("tiny-big-facts")
    assert b.startswith("Dados do canal") and "9000" in b and analise.recente("tiny-big-facts")
    assert analise.titulo_limpo("Why? Sources: x.org Synthetic voice #a #b") == "Why?"


def test_brief_chega_ao_roteiro_e_ao_juiz(monkeypatch, tmp_path, rot):
    m, fbs = _ciclo_falso(monkeypatch, tmp_path, rot, [9.0])
    from fabrica import juiz

    visto = {}
    orig = juiz.julgar
    monkeypatch.setattr(juiz, "julgar", lambda *a: visto.setdefault("brief", a[5]) and orig(*a))
    ctx = []
    monkeypatch.setattr(m.roteiro, "gerar_roteiro", lambda c, p, contexto, fb, pr: (ctx.append(contexto) or rot, "claude-code"))
    m.produzir("tiny-big-facts", date(2026, 12, 25))
    assert ctx[0].startswith("Dados do canal") and visto["brief"] == ctx[0]


def test_quadro_congelado_reprova(tmp_path, monkeypatch):
    import subprocess

    from fabrica import qualidade

    monkeypatch.setattr(qualidade, "ffprobe_json", lambda v: {
        "streams": [{"codec_type": "video", "width": 1080, "height": 1920}, {"codec_type": "audio"}],
        "format": {"duration": "70.0"}})

    class R:
        stderr = "[freezedetect @ 0x1] lavfi.freezedetect.freeze_duration: 3.4\n"

    monkeypatch.setattr(subprocess, "run", lambda *a, **k: R())
    erros = qualidade.checar_video(tmp_path / "v.mp4", 70.0, [62, 80])
    assert any("parada" in e for e in erros)

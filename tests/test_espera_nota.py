"""01/01/2027: o juiz cai (limite do Claude) e o vídeo não vai ao ar sem nota, não é refeito e não gasta tentativa do dia."""
import json
import subprocess
from datetime import date, datetime
from pathlib import Path

import pytest

from fabrica import __main__ as m
from fabrica import central, config, estado, juiz, lenda, limite, orbita, pendente, plano, serie
from test_fabrica import _ciclo_falso, _lenda_ok, rot  # noqa: F401 (rot é fixture)

LIMITE = "juiz falhou: You've hit your 5-hour limit · resets 9:10pm (America/Sao_Paulo)"
DIA = date(2030, 1, 5)


@pytest.fixture(autouse=True)
def _limpo(monkeypatch):
    monkeypatch.setattr(limite, "_acabou", False)
    monkeypatch.setattr(limite, "_lido", None)


def _fabrica(monkeypatch, tmp_path, rot, canal="tiny-big-facts"):
    """Fábrica com estado de verdade (em tmp) e Claude falso: `mundo['cai']` liga a queda; `mundo['nota']` é a nota do juiz."""
    julgar, reg, atu = juiz.julgar, estado.registro, estado.atualizar
    _, escritas = _ciclo_falso(monkeypatch, tmp_path, rot, [])
    for k, v in (("registro", reg), ("atualizar", atu)):
        monkeypatch.setattr(estado, k, v)
    monkeypatch.setattr(estado, "ARQ", tmp_path / "estado" / "publicados.json")
    monkeypatch.setattr(juiz, "julgar", julgar)
    monkeypatch.setattr(pendente, "pasta_video", m.pasta_video)
    monkeypatch.setattr(juiz, "quadros", lambda video, pasta, dur, n=12: pasta.mkdir(parents=True, exist_ok=True) or [pasta / "q00.jpg"])
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "falso")
    monkeypatch.setattr(limite, "usado", lambda agora=None: None)
    monkeypatch.setenv("GITHUB_RUN_ID", "77")
    monkeypatch.setenv("PREFIXO", "videos")
    monkeypatch.setenv("DIA", DIA.isoformat())
    monkeypatch.setattr(m, "orbita_fatos", m.orbita_fatos)
    monkeypatch.setattr(m, "carregar_canal", lambda s: config.carregar_canal(s) | {"motor_25d": None})
    monkeypatch.setattr(m, "cmd_analisar", lambda a: 0)
    monkeypatch.setattr(m, "todos_canais", lambda g="principal": [canal])
    alertas, enviados, perguntas = [], [], []
    monkeypatch.setattr(m, "alertar", alertas.append)
    mundo = {"cai": True, "nota": 7.6, "fato": False, "alertas": alertas, "enviados": enviados, "perguntas": perguntas, "escritas": escritas}

    def chamar(pedido, sistema, esquema, pasta, **k):
        perguntas.append(pedido)
        if mundo["cai"]:
            raise limite.erro(LIMITE)
        return esquema(nota=mundo["nota"], problemas=["p"], correcoes="c", erro_de_fato=mundo["fato"])

    monkeypatch.setattr(juiz, "chamar", chamar)
    monkeypatch.setattr(m, "pode_publicar", lambda c, r: (True, ""))
    from fabrica import publicar_youtube

    monkeypatch.setattr(publicar_youtube, "enviar", lambda c, v, meta, q: enviados.append((Path(v).read_bytes(), meta["nota_juiz"])) or
                        {"id": "x", "agendado_para": "2030-01-05T23:00:00Z", "ficou_sem_agendamento": False})
    return mundo


def _rodada(cmd="ciclo", canal="tiny-big-facts"):
    limite._acabou = False  # cada rodada do GitHub é um processo novo
    return m.main([cmd, "--canal", canal, "--data", DIA.isoformat(), "--real"])


def test_juiz_cai_e_o_video_espera_a_nota_sem_ser_refeito(monkeypatch, tmp_path, rot):  # noqa: F811
    w = _fabrica(monkeypatch, tmp_path, rot)
    assert _rodada() == 0
    reg = estado.registro("tiny-big-facts", "2030-01-05")
    assert reg["status"] == "aguardando_juiz" and reg["nota_juiz"] is None and not w["enviados"] and "ciclo_tentativas" not in reg
    assert reg["guardado"] == {"rodada": "77", "artefato": "videos-2030-01-05"} and "sem nota" in w["alertas"][-1]
    escritas, video = len(w["escritas"]), (tmp_path / "tiny-big-facts" / "2030-01-05" / "video.mp4").read_bytes()
    for _ in range(4):  # quatro rodadas com o juiz fora: nada é refeito e o dia segue vivo, mesmo passando de 3
        assert _rodada() == 0 and _rodada("conferir") == 0
    reg = estado.registro("tiny-big-facts", "2030-01-05")
    assert len(w["escritas"]) == escritas and "ciclo_tentativas" not in reg and "conferencia" not in reg and not w["enviados"]
    assert plano.precisa_rodar("tiny-big-facts", DIA) and plano.precisa_rodar("tiny-big-facts", DIA, "conferir")
    w["cai"] = False
    assert _rodada() == 0
    reg = estado.registro("tiny-big-facts", "2030-01-05")
    assert w["enviados"] == [(video, 7.6)] and len(w["escritas"]) == escritas and reg["youtube"]["ok"]
    assert reg["status"] == "pronto" and reg["nota_juiz"] == 7.6 and reg["guardado"] is None
    assert w["perguntas"][0] == w["perguntas"][-1]  # o juiz recebeu exatamente o pedido que tinha faltado
    assert not plano.precisa_rodar("tiny-big-facts", DIA)


def test_conferencia_do_dia_seguinte_tambem_espera(monkeypatch, tmp_path, rot):  # noqa: F811
    w = _fabrica(monkeypatch, tmp_path, rot)
    assert _rodada("conferir") == 0
    d = estado.ler()["tiny-big-facts"]
    assert {r["status"] for r in d.values() if "status" in r} == {"aguardando_juiz"} and not any("conferencia" in r for r in d.values()) and not w["enviados"]


def test_erro_de_fato_na_nota_atrasada_refaz_o_video(monkeypatch, tmp_path, rot):  # noqa: F811
    w = _fabrica(monkeypatch, tmp_path, rot)
    _rodada()
    n = len(w["escritas"])
    w |= {"cai": False, "fato": True}
    _rodada()
    assert len(w["escritas"]) > n and not w["enviados"] and estado.registro("tiny-big-facts", "2030-01-05")["status"] == "bloqueado_fato"


def test_video_guardado_que_sumiu_e_refeito(monkeypatch, tmp_path, rot):  # noqa: F811
    w = _fabrica(monkeypatch, tmp_path, rot)
    _rodada()
    (tmp_path / "tiny-big-facts" / "2030-01-05" / "video.mp4").unlink()
    w["cai"] = False
    n = len(w["escritas"])
    _rodada()
    assert len(w["escritas"]) > n and len(w["enviados"]) == 1


def test_canal_que_so_publica_com_nota_continua_barrado(monkeypatch, tmp_path, rot):  # noqa: F811
    w = _fabrica(monkeypatch, tmp_path, rot)
    c = lambda s: config.carregar_canal(s) | {"motor_25d": None, "so_com_nota": True}
    monkeypatch.setattr(m, "carregar_canal", c)
    monkeypatch.setattr(pendente, "carregar_canal", c)
    _rodada()
    assert estado.registro("tiny-big-facts", "2030-01-05")["status"] == "aguardando_juiz"
    w["cai"] = False
    _rodada()
    assert estado.registro("tiny-big-facts", "2030-01-05")["status"] == "abaixo_da_nota" and not w["enviados"]


def test_nota_publica_vale_so_no_canal_que_tem(monkeypatch, tmp_path, rot):  # noqa: F811
    assert juiz.minimo_para_ir_ao_ar({}) == juiz.NOTA_APROVA == 8.5 and juiz.minimo_para_ir_ao_ar({"nota_publica": 8.0}) == 8.0
    assert juiz.minimo_para_ir_ao_ar({"nota_publica": 9.9}) == 8.5      # o yaml só pode baixar o piso de envio, nunca mudar a meta
    w = _fabrica(monkeypatch, tmp_path, rot)
    c = lambda s: config.carregar_canal(s) | {"motor_25d": None, "so_com_nota": True, "nota_publica": 8.0}
    monkeypatch.setattr(m, "carregar_canal", c)
    w |= {"cai": False, "nota": 8.0}
    _rodada()
    assert len(w["enviados"]) == 1 and len(w["escritas"]) == 3   # chegou a 8,0, tentou 8,5 até parar de subir, e publicou
    for canal in config.canais_cadastrados():                       # só os 4 canais novos têm piso menor
        y = config.carregar_canal(canal)
        assert ("nota_publica" in y) == (canal in ("map-twist", "mind-bugs", "price-time-machine", "scale-shock")) and y.get("nota_publica", 8.0) == 8.0
        assert "nota_publica" not in y or y["so_com_nota"]


def test_limite_no_roteiro_nao_gasta_tentativa(monkeypatch, tmp_path, rot):  # noqa: F811
    w = _fabrica(monkeypatch, tmp_path, rot)

    def sem(*a):
        raise limite.erro("nenhuma fonte de roteiro funcionou: claude-code: Claude Code falhou: You've hit your weekly limit · resets Dec 31, 4pm")
    monkeypatch.setattr(m.roteiro, "gerar_roteiro", sem)
    assert _rodada() == 0 and "ciclo_tentativas" not in estado.registro("tiny-big-facts", "2030-01-05") and not w["enviados"]
    monkeypatch.setattr(limite, "_acabou", False)
    monkeypatch.setattr(m.roteiro, "gerar_roteiro", lambda *a: (_ for _ in ()).throw(config.ErroFabrica("roteiro torto")))
    assert _rodada() == 1 and estado.registro("tiny-big-facts", "2030-01-05")["ciclo_tentativas"] == 1  # falha de verdade continua contando


def test_janela_no_fim_guarda_o_uso_para_o_juiz(monkeypatch, tmp_path, rot):  # noqa: F811
    w = _fabrica(monkeypatch, tmp_path, rot)
    monkeypatch.setattr(limite, "usado", lambda agora=None: {"5h": .9, "semana": .2, "semana_fim": 0})
    w["cai"] = False
    assert _rodada() == 0 and not w["escritas"] and estado.registro("tiny-big-facts", "2030-01-05") == {}
    monkeypatch.setattr(limite, "usado", lambda agora=None: {"5h": .2, "semana": .2, "semana_fim": 0})
    w["cai"] = True
    _rodada()
    monkeypatch.setattr(limite, "_acabou", False)
    monkeypatch.setattr(limite, "usado", lambda agora=None: {"5h": .97, "semana": .2, "semana_fim": 0})
    w["cai"] = False
    _rodada()  # com a janela quase no fim a nota que faltava ainda sai
    assert len(w["enviados"]) == 1


def test_motivo_e_leitura_do_limite(monkeypatch):
    u = {"5h": .48, "semana": .17, "semana_fim": 1000 + 6 * 86400}
    monkeypatch.setattr(limite, "usado", lambda agora=None: u)
    assert limite.motivo(agora=1000) == "" and "17%" in limite.motivo(novos=True, agora=1000)     # 17% em 1/7 da semana: o canal novo espera
    u["semana"] = .1
    assert limite.motivo(novos=True, agora=1000) == ""
    u["5h"] = .6
    assert limite.motivo(agora=1000) == "" and "50%" in limite.motivo(novos=True, agora=1000)
    u["5h"] = .85
    assert "juiz" in limite.motivo(agora=1000)
    monkeypatch.undo()
    monkeypatch.setattr(limite, "_lido", None)
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "falso")
    ev = {"type": "rate_limit_event", "rate_limit_info": {"status": "allowed", "unifiedWindows": {"five_hour": {"utilization": 0.48}, "seven_day": {"utilization": 0.17, "resetsAt": 9}}}}
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(a, 0, '{"type":"system"}\n' + json.dumps(ev) + "\n", ""))
    assert limite.usado(5.0) == {"5h": .48, "semana": .17, "semana_fim": 9.0}
    for msg in (LIMITE, "You've hit your weekly limit · resets Dec 31, 4pm", "You've hit your Opus limit"):
        assert isinstance(limite.erro(msg), limite.LimiteClaude)
    assert type(limite.erro("juiz devolveu veredito fora do esquema")) is config.ErroFabrica


def test_resposta_torta_ganha_mais_uma_chance(monkeypatch, tmp_path):
    n = []

    def chamar(*a, **k):
        n.append(1)
        if len(n) == 1:
            raise config.ErroFabrica("juiz sem JSON")
        return "ok"
    monkeypatch.setattr(juiz, "chamar", chamar)
    assert juiz._insiste("p") == "ok" and len(n) == 2
    monkeypatch.setattr(juiz, "chamar", lambda *a, **k: n.append(1) or (_ for _ in ()).throw(limite.erro(LIMITE)))
    with pytest.raises(limite.LimiteClaude):
        juiz._insiste("p")
    assert len(n) == 3


def test_lenda_sem_uso_do_claude_nao_troca_de_visual(monkeypatch, tmp_path):
    monkeypatch.setattr(estado, "ARQ", tmp_path / "p.json")
    monkeypatch.setattr(lenda, "gerar", lambda *a: lenda.RoteiroLenda.model_validate(_lenda_ok()))
    monkeypatch.setattr(lenda, "capa", lambda *a: None)
    feitas = []

    def volta(rot, lang, canal, pasta, *a):
        feitas.append(1)
        for f in ("video.mp4", "narracao.wav"):
            (pasta / f).write_bytes(b"v")
        return {"duracao": 35.0, "motor_voz": "edge", "juiz": None, "reprovacao": None, "visual": "orbita-v6"}
    monkeypatch.setattr(lenda, "_uma_volta", volta)
    monkeypatch.setattr(orbita, "dirigir", lambda *a: (_ for _ in ()).throw(limite.erro("Claude Code falhou: You've hit your 5-hour limit")))
    with pytest.raises(limite.LimiteClaude):
        lenda.produzir("lenda-viva", DIA, pauta_forcada="Saci")
    assert not feitas
    monkeypatch.setattr(orbita, "montar", lambda *a, **k: None)   # com prancheta e sem juiz: vídeo guardado, não "pronto"
    reg = lenda.produzir("lenda-viva", DIA, pauta_forcada="Saci")
    assert reg["status"] == "aguardando_juiz" and len(feitas) == 1


def _serie(monkeypatch, tmp_path):
    monkeypatch.setattr(estado, "ARQ", tmp_path / "p.json")
    monkeypatch.setattr(serie, "montar", lambda ep, el, c, wav: {"motor_voz": "edge", "duracao": 40.0, "planos": [{"t": i * 1.5, "d": 1.5} for i in range(len(ep["planos"]))]})
    monkeypatch.setattr(serie, "renderizar", lambda p, w, v, **k: Path(v).write_bytes(b"ep"))
    monkeypatch.setattr(serie, "checar_video", lambda *a: [])
    monkeypatch.setattr(serie, "capa", lambda *a: None)
    monkeypatch.setattr(serie, "ESCRITAS_POR_RODADA", 0)
    monkeypatch.setattr(juiz, "quadros", lambda video, pasta, dur, n=12: pasta.mkdir(parents=True, exist_ok=True) or [pasta / "q00.jpg"])
    monkeypatch.setenv("CLAUDE_CODE_OAUTH_TOKEN", "falso")
    monkeypatch.setattr(serie, "hoje_sp", lambda: date(2030, 1, 5))


def test_episodio_recebe_nota_e_nota_baixa_nao_barra(monkeypatch, tmp_path):
    _serie(monkeypatch, tmp_path)
    visto = []
    monkeypatch.setattr(juiz, "chamar", lambda pedido, s, esq, p, **k: visto.append((pedido, s)) or esq(nota=4.0, problemas=[], correcoes="", erro_de_fato=True))
    reg = m.produzir_dia("os-sem-manual", DIA)
    assert reg["status"] == "pronto" and reg["nota_juiz"] == 4.0 and reg["episodio"] == min(serie.episodios("os-sem-manual"))
    fala = json.loads(serie.episodios("os-sem-manual")[reg["episodio"]].read_text(encoding="utf-8"))["planos"][0].get("tr")
    assert fala in visto[0][0] and "metodo-viral-animado" in visto[0][1]


def test_serie_sem_juiz_espera_e_nao_passa_episodio_na_frente(monkeypatch, tmp_path):
    _serie(monkeypatch, tmp_path)
    monkeypatch.setattr(juiz, "chamar", lambda *a, **k: (_ for _ in ()).throw(limite.erro(LIMITE)))
    with pytest.raises(limite.EsperaNota):
        m.produzir_dia("os-sem-manual", DIA)
    with pytest.raises(limite.EsperaNota, match="espera a nota"):
        m.produzir_dia("os-sem-manual", date(2030, 1, 6))
    monkeypatch.setattr(juiz, "chamar", lambda p, s, esq, pasta, **k: esq(nota=6.6, problemas=[], correcoes="", erro_de_fato=True))
    reg = m.produzir_dia("os-sem-manual", DIA)
    assert reg["status"] == "pronto" and reg["nota_juiz"] == 6.6 and reg["episodio"] == min(serie.episodios("os-sem-manual"))
    monkeypatch.setattr(serie, "hoje_sp", lambda: date(2030, 1, 6))   # o dia passou sem envio: o mesmo episódio sai no dia seguinte
    assert serie.escolher("os-sem-manual", "2030-01-06") == reg["episodio"]


def test_baixa_so_o_video_que_espera(monkeypatch, tmp_path):
    monkeypatch.setattr(estado, "ARQ", tmp_path / "p.json")
    monkeypatch.setattr(pendente, "pasta_video", lambda s, d: (tmp_path / "saida" / s / str(d)).mkdir(parents=True, exist_ok=True) or tmp_path / "saida" / s / str(d))
    estado.atualizar("tiny-big-facts", "2030-01-06", status="aguardando_juiz", nota_juiz=None, guardado={"rodada": "9", "artefato": "videos-2030-01-05"})
    estado.atualizar("lenda-viva", "2030-01-06", status="pronto", nota_juiz=8.0)
    pedidos = []

    def run(cmd, **k):
        pedidos.append(cmd)
        p = Path(cmd[-1]) / "tiny-big-facts" / "2030-01-06"
        p.mkdir(parents=True)
        (p / "meta.json").write_text("{}")
        (p / "video.mp4").write_bytes(b"guardado")
        return subprocess.CompletedProcess(cmd, 0, "", "")
    monkeypatch.setattr(subprocess, "run", run)
    assert pendente.baixar(["tiny-big-facts", "lenda-viva"], [date(2030, 1, 5), date(2030, 1, 6)]) == 1
    assert len(pedidos) == 1 and pedidos[0][3:6] == ["9", "-n", "videos-2030-01-05"]
    assert (tmp_path / "saida" / "tiny-big-facts" / "2030-01-06" / "video.mp4").read_bytes() == b"guardado"
    monkeypatch.setattr(subprocess, "run", lambda cmd, **k: subprocess.CompletedProcess(cmd, 1, "", "artifact expired"))
    assert pendente.baixar(["tiny-big-facts"], [date(2030, 1, 6)]) == 0


def test_de_hoje_em_diante_pronto_sem_nota_nao_e_enviado(monkeypatch, tmp_path, rot):  # noqa: F811
    w = _fabrica(monkeypatch, tmp_path, rot)
    p = m.pasta_video("tiny-big-facts", DIA)
    (p / "video.mp4").write_bytes(b"v")
    (p / "meta.json").write_text(json.dumps({"titulo": "t", "nota_juiz": None}))
    estado.atualizar("tiny-big-facts", "2030-01-05", status="pronto", nota_juiz=None, pauta="x")
    with pytest.raises(limite.EsperaNota):
        m.publicar("tiny-big-facts", DIA, "youtube", True)
    assert not w["enviados"]

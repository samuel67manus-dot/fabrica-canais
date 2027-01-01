"""30/12/2026: vídeo avulso aprovado pelo dono entra no lugar do vídeo do dia, com o texto aprovado, uma vez só."""
import copy
import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fabrica import config, estado, plano  # noqa: E402
from ferramentas import agendar_avulso as av  # noqa: E402

PEDIDO = {"canal": "tiny-big-facts", "dia": "2099-01-02", "quando": "2099-01-02T23:20:00Z", "duracao": 28.5, "titulo": "T", "descricao": "D. #crows", "tags": ["a"], "pauta": "P", "palavra_chave": "a"}


@pytest.fixture()
def mundo(monkeypatch, tmp_path):
    monkeypatch.setattr(estado, "ARQ", tmp_path / "publicados.json"); monkeypatch.setenv("PUBLICAR", "sim")
    v = tmp_path / "v.mp4"; v.write_bytes(b"video"); ped = {**PEDIDO, "sha256": hashlib.sha256(b"video").hexdigest()}
    arq = tmp_path / "p.json"; arq.write_text(json.dumps(ped), encoding="utf-8"); envios = []
    def enviar(canal, video, meta, quando):
        c = av.py.corpo(canal, meta, quando); envios.append(c)
        return {"id": "X", "url": "u", "agendado_para": c["status"]["publishAt"], "ficou_sem_agendamento": False}
    monkeypatch.setattr(av.py, "enviar", enviar); monkeypatch.setattr(av.ye, "_tok", lambda s: "t"); monkeypatch.setattr(av, "no_youtube", lambda *a: [])
    monkeypatch.setattr(av.ye, "ler", lambda t, ids: [{"id": "X", "snippet": copy.deepcopy(envios[-1]["snippet"]), "status": {**envios[-1]["status"], "publishAt": "2099-01-02T23:20:00Z", "uploadStatus": "processed"}, "processingDetails": {"processingStatus": "succeeded"}}])
    return arq, v, envios


def test_avulso_liberado_pela_nota_so_no_canal_novo_e_a_partir_de_8(mundo, monkeypatch):
    arq, v, envios = mundo; ped = json.loads(arq.read_text(encoding="utf-8")); arq.write_text(json.dumps({**ped, "nota_regua": 9.0}), encoding="utf-8")
    with pytest.raises(config.ErroFabrica, match="nota 9"): av.main(str(arq), str(v))             # canal no ar não entra por aqui
    for nota, sai in ((7.9, False), (8.0, True)):
        arq.write_text(json.dumps({**ped, "canal": "map-twist", "nota_regua": nota}), encoding="utf-8")
        if sai: assert av.main(str(arq), str(v)) == 0 and len(envios) == 1 and estado.registro("map-twist", "2099-01-02")["nota_regua"] == 8.0
        else:
            with pytest.raises(config.ErroFabrica, match="nota 7.9"): av.main(str(arq), str(v))


def test_agenda_com_o_texto_aprovado_e_ocupa_o_dia(mundo):
    from datetime import date
    arq, v, envios = mundo
    assert av.main(str(arq), str(v)) == 0 and len(envios) == 1
    assert envios[0]["snippet"]["title"] == "T" and envios[0]["snippet"]["description"] == "D. #crows"
    assert envios[0]["status"]["publishAt"] == "2099-01-02T23:20:00.000Z" and envios[0]["status"]["privacyStatus"] == "private"
    r = estado.registro("tiny-big-facts", "2099-01-02")
    assert r["youtube"]["ok"] and r["conferido_no_youtube"]["erros"] == [] and "p" in estado.pautas_usadas("tiny-big-facts") and not r.get("nota_juiz")
    assert not plano.precisa_rodar("tiny-big-facts", date(2099, 1, 2)) and not plano.precisa_rodar("tiny-big-facts", date(2099, 1, 2), "conferir")
    with pytest.raises(config.ErroFabrica, match="já tem registro"):
        av.main(str(arq), str(v))
    assert len(envios) == 1


def test_para_se_o_youtube_ja_tem_video_ou_o_arquivo_e_outro(mundo, monkeypatch):
    arq, v, envios = mundo
    monkeypatch.setattr(av, "no_youtube", lambda *a: ["Y (outro)"])
    with pytest.raises(config.ErroFabrica, match="YouTube já tem"):
        av.main(str(arq), str(v))
    v.write_bytes(b"outro")
    with pytest.raises(config.ErroFabrica, match="não é o aprovado"):
        av.main(str(arq), str(v))
    assert envios == []


def test_ensaio_nao_envia(mundo):
    arq, v, envios = mundo
    assert av.main(str(arq), str(v), True) == 0 and envios == [] and not estado.registro("tiny-big-facts", "2099-01-02")


def test_so_capa_exige_video_do_pedido(monkeypatch, tmp_path):
    ped = {"canal": "quem-mandou-proibir", "dia": "2027-01-03", "titulo": "T"}
    arq = tmp_path / "p.json"; arq.write_text(json.dumps(ped), encoding="utf-8")
    jpg = tmp_path / "c.jpg"; jpg.write_bytes(b"\xff\xd8\xff" + b"0" * 10)
    enviados = []
    monkeypatch.setattr(av.py, "enviar_capa", lambda c, v, j: enviados.append(v) or False)
    monkeypatch.setattr(av.estado, "ler", lambda: {})
    with pytest.raises(av.ErroFabrica):
        av.so_capa(str(arq), str(jpg))
    monkeypatch.setattr(av.estado, "ler", lambda: {"quem-mandou-proibir": {"2027-01-03": {"avulso": True, "titulo": "T", "youtube": {"id": "X"}}}})
    assert av.so_capa(str(arq), str(jpg)) == 1 and enviados == ["X"]

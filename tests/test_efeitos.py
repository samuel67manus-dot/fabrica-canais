"""Som novo (fabrica/efeitos.py): o tempo vem da prancheta, a imagem não muda, a fala fica acima e qualquer falha mantém o som antigo."""
import hashlib
import json
import subprocess

import numpy as np
import pytest

from fabrica import config, efeitos as e, juiz


def _props(d=4.0):
    return {"duracao": d, "musica": None, "legendas": [[.2, 1.8, "um dois", [.3, 1.0]], [2.2, 3.8, "tres quatro", [2.3, 3.0]]], "planos": [
        {"t": 0.0, "d": 2.0, "fundo": "rua", "trecho": "um dois", "coisas": [{"obj": "moeda", "q": .5, "mov": "cai"}], "atores": [], "efeitos": [], "sons": [{"nome": "pop", "q": .1}], "numero": None},
        {"t": 2.0, "d": 2.0, "fundo": "rua", "trecho": "tres quatro", "coisas": [], "atores": [], "efeitos": [{"tipo": "treme", "q": .4}], "sons": [], "numero": {"texto": "9", "q": .7}}]}


def _escolha(): return {"sons": [{"momento": 1, "som": "bolha", "forca": 0}, {"momento": 2, "som": "moeda_mesa", "forca": 3}, {"momento": 5, "som": "impacto_fundo", "forca": 0}],
                        "ambientes": [{"plano": 0, "som": "amb_rua"}, {"plano": 1, "som": "amb_rua"}]}


@pytest.fixture
def pasta(tmp_path):
    p = _props(); (tmp_path / "melhor-props.json").write_text(json.dumps(p), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "aevalsrc='0.5*sin(2*PI*220*t)*gt(mod(t,1),0.25)+0.2*sin(2*PI*1400*t)*gt(mod(t,1),0.25)':d=4:s=24000", str(tmp_path / "melhor-som.wav")], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=108x192:r=30:d=4", "-i", str(tmp_path / "melhor-som.wav"), "-af", "loudnorm=I=-14:TP=-1.5", "-pix_fmt", "yuv420p", "-shortest", str(tmp_path / "video.mp4")], check=True)
    return tmp_path


def test_lista_tem_todos_os_arquivos():
    L = e.lista(); assert len(L) >= 60
    for n, s in L.items():
        assert s["desc"] and s["db"] <= 0
        for arq, sinc in s["arqs"]: assert (e.PASTA / arq).stat().st_size > 500 and 0 <= sinc < 1.2, n


def test_tempo_vem_da_prancheta():
    M = e.momentos(_props()); assert [m["t"] for m in M] == sorted(m["t"] for m in M)
    assert any("moeda" in m["oque"] and abs(m["t"] - 1.0) < .2 for m in M) and all(0 <= m["t"] < 4 for m in M)


def test_no_motor_2d_o_som_cai_com_a_coisa():
    """01/01: num vídeo diário de verdade a queda soava 0,1 a 0,16 s antes de bater, e a escolha não via a fala"""
    p = _props(); [x.pop("trecho") for x in p["planos"]]; p["planos"][1]["coisas"] = [{"obj": "carro", "q": .2, "ate": 1, "mov": "cruza_dir"}]; M = e.momentos(p)
    assert any("moeda: cai" in m["oque"] and abs(m["t"] - 1.26) < .002 for m in M) and not any("moeda aparece" in m["oque"] for m in M)
    assert any("carro: cruza_dir" in m["oque"] and abs(m["t"] - 3.2) < .002 for m in M)
    assert 'Fala: "um dois"' in e.pedido(p) and 'Fala: "tres quatro"' in e.pedido(p)


def test_escolha_estranha_e_descartada():
    s = e.pistas(_props(), {"sons": [{"momento": 99, "som": "bolha", "forca": 0}, {"momento": 0, "som": "nao_existe", "forca": 0}, {"momento": 0, "som": "bolha", "forca": 50}], "ambientes": [{"plano": 9, "som": "amb_rua"}]})
    assert len(s) == 1 and s[0]["db"] == e.lista()["bolha"]["db"] + 3


def test_ambiente_nao_emenda_no_mesmo_lugar():
    a = [s for s in e.pistas(_props(), _escolha()) if "ate" in s]; assert len(a) == 1 and a[0]["t"] == 0 and a[0]["ate"] == 4


def test_troca_so_o_audio(pasta):
    v = pasta / "video.mp4"; antes, im = v.read_bytes(), e._imagem(v); r = e.aplicar({"som": "novo"}, pasta, v, _escolha())
    assert "erro" not in r and v.read_bytes() != antes and e._imagem(v) == im
    assert abs(r["volume"][0] - r["volume"][1]) <= .7 and r["folga_p10"] >= 3


def test_desligado_nao_mexe(pasta):
    v = pasta / "video.mp4"; h = hashlib.sha256(v.read_bytes()).hexdigest()
    assert e.aplicar({}, pasta, v, _escolha()) is None and hashlib.sha256(v.read_bytes()).hexdigest() == h


@pytest.mark.parametrize("quebra", ["claude", "poucos", "voz", "sem_planos"])
def test_falha_mantem_o_som_antigo(pasta, monkeypatch, quebra):
    v = pasta / "video.mp4"; antes = v.read_bytes(); esc = _escolha()
    if quebra == "claude": esc = None; monkeypatch.setattr(e, "escolher", lambda p: (_ for _ in ()).throw(config.ErroFabrica("fora do ar")))
    if quebra == "poucos": esc = {"sons": [], "ambientes": []}
    if quebra == "voz": (pasta / "melhor-som.wav").unlink()
    if quebra == "sem_planos": (pasta / "melhor-props.json").write_text('{"cenas": [], "duracao": 4}', encoding="utf-8")
    r = e.aplicar({"som": "novo"}, pasta, v, esc); assert "erro" in r and v.read_bytes() == antes and not (pasta / "som-novo.mp4").exists()


def test_o_pedido_do_juiz_segue_o_video_com_som_novo(pasta):
    v = pasta / "video.mp4"; g = pasta / "juiz-entradas"; g.mkdir(); (g / f"{juiz.digital(v)}.json").write_text("{}")
    assert "erro" not in e.aplicar({"som": "novo"}, pasta, v, _escolha()) and (g / f"{juiz.digital(v)}.json").exists() and len(list(g.iterdir())) == 2


def test_so_os_canais_certos_ligados():
    lig = {c for c in ("scale-shock", "map-twist", "mind-bugs", "price-time-machine", "corte-das-coisas", "tiny-big-facts", "os-sem-manual", "lenda-viva", "quem-mandou-proibir", "uncle-sam-said-no") if e.ligado(config.carregar_canal(c))}
    assert lig == {"scale-shock", "map-twist", "mind-bugs", "price-time-machine", "corte-das-coisas", "tiny-big-facts"}

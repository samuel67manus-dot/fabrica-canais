"""Voz H em português (VoxCPM2, 01/01): só entra com `voz_nova` no yaml e nunca deixa o dia sem voz."""
import json
import subprocess
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from fabrica import motores, voz, voz_voxcpm
from fabrica.config import ErroFabrica, carregar_canal
from fabrica.fala_pt import para_fala

NOVA = {"voz_nova": {"motor": "voxcpm", "voz": "H"}}


@pytest.mark.parametrize("escrito,falado", [
    ("são 32.768 tremidas", "são trinta e duas mil setecentas e sessenta e oito tremidas"),
    ("Em 1560, um padre", "Em mil quinhentos e sessenta, um padre"),
    ("em 1925.", "em mil novecentos e vinte e cinco."),
    ("chega a 3.000 °C", "chega a três mil graus"),
    ("2 vezes em 2 dias", "duas vezes em dois dias"),
    ("2 milhões de pessoas", "dois milhões de pessoas"),
    ("cerca de 21 mil pessoas", "cerca de vinte e uma mil pessoas"),
    ("R$ 1,50 ou R$ 3 milhões", "um real e cinquenta ou três milhões de reais"),
    ("às 10h30", "às dez e trinta"), ("0,05 mm", "zero vírgula zero cinco milímetros"), ("50%", "cinquenta por cento"),
    ("60 km/h", "sessenta quilômetros por hora"), ("na 1ª vez", "na primeira vez"), ("100 anos", "cem anos"), ("1.000.000", "um milhão"),
    ("A NASA viu", "A NASA viu"), ("sem número nenhum", "sem número nenhum"),
])
def test_numero_vira_palavra(escrito, falado):
    assert para_fala(escrito) == falado


def test_sem_algarismo_depois_da_troca():
    assert not any(ch.isdigit() for ch in para_fala("A 3M vendeu 1.234.567 fitas em 1925, por R$ 2,99, a -5 °C, às 7h."))


def _som(s, taxa=voz_voxcpm.TAXA):
    return (0.3 * np.sin(2 * np.pi * 220 * np.arange(int(s * taxa)) / taxa)).astype(np.float32)


class _Kokoro:
    def __init__(self, *a): pass
    def falar(self, t): return np.full(24000, 0.2, np.float32), None


@pytest.fixture
def mesa(monkeypatch, tmp_path):
    """Troca o processo da voz por um falso que grava um som de 0,4 s por palavra. `pedidos` guarda o que foi pedido."""
    pedidos = []

    def roda(pedido: Path, arq_voz: Path, prazo: float):
        itens = json.loads(pedido.read_text(encoding="utf-8"))
        pedidos.append([i["texto"] for i in itens])
        for i in itens:
            ws = i["texto"].split()
            sf.write(i["saida"], _som(0.4 * len(ws)), voz_voxcpm.TAXA)
            Path(i["saida"]).with_suffix(".json").write_text(json.dumps(
                {"nota": 1.0, "ouvidas": [[w, 0.4 * k, 0.4 * k + 0.35] for k, w in enumerate(ws)]}), encoding="utf-8")
    monkeypatch.setenv("FABRICA_VOXCPM", str(tmp_path / "vox"))
    monkeypatch.setenv("FABRICA_VOZ", "kokoro")
    monkeypatch.setattr(voz_voxcpm, "_rodar", roda)
    monkeypatch.setattr(voz_voxcpm, "_gasto", 0.0)
    monkeypatch.setattr(voz_voxcpm, "_fora", "")
    monkeypatch.setattr(voz, "Voz", _Kokoro)
    return pedidos


CANAL = {**carregar_canal("corte-das-coisas"), **NOVA}


def test_canal_sem_voz_nova_nao_toca_no_motor(mesa, tmp_path):
    c = {k: v for k, v in CANAL.items() if k != "voz_nova"}
    voz.narrar([{"fala": "um dois três"}], c, tmp_path / "v.wav")
    assert not mesa and sf.info(tmp_path / "v.wav").samplerate == 24000


def test_ligada_narra_e_so_refaz_a_fala_que_mudou(mesa, tmp_path):
    cenas, pal, total = voz.narrar([{"fala": "um dois três quatro"}, {"fala": "cinco seis sete oito"}], CANAL, tmp_path / "v.wav")
    a, taxa = sf.read(tmp_path / "v.wav")
    assert taxa == 48000 and abs(len(a) / taxa + voz.CAUDA - total) < 0.01 and len(pal) == 8
    assert abs(pal[4]["t"] - cenas[1]["inicio"]) < 0.05 and abs(pal[5]["t"] - pal[4]["t"] - 0.4) < 0.1
    voz.narrar([{"fala": "um dois três quatro"}, {"fala": "fala nova da segunda volta"}], CANAL, tmp_path / "v.wav")
    assert mesa == [["um dois três quatro", "cinco seis sete oito"], ["fala nova da segunda volta"]]


@pytest.mark.parametrize("falha", ["sem programa", "demora", "fala errada", "voz desconhecida", "teto"])
def test_qualquer_falha_volta_para_a_voz_de_sempre_e_nao_insiste(mesa, monkeypatch, tmp_path, falha):
    chamadas, original, canal = [], voz_voxcpm._rodar, CANAL

    def roda(pedido, v, prazo):
        chamadas.append(1)
        if falha == "sem programa":
            raise FileNotFoundError("python")
        if falha == "demora":
            raise subprocess.TimeoutExpired("python", prazo)
        original(pedido, v, prazo)
        for f in pedido.parent.glob("*.json"):
            if f != pedido:
                f.write_text(json.dumps({**json.loads(f.read_text()), "nota": 0.4}))
    monkeypatch.setattr(voz_voxcpm, "_rodar", roda)
    if falha == "voz desconhecida":
        canal = {**CANAL, "voz_nova": {"motor": "voxcpm", "voz": "../H"}}
    if falha == "teto":
        monkeypatch.setattr(voz_voxcpm, "_gasto", voz_voxcpm.TETO_S)
    for _ in range(2):
        assert voz.narrar([{"fala": "um dois três"}], canal, tmp_path / "v.wav")[2] > 0
        assert sf.info(tmp_path / "v.wav").samplerate == 24000
    assert len(chamadas) == (0 if falha in ("voz desconhecida", "teto") else 1)


def test_conferencia_aceita_numero_escrito_pelo_ouvinte():
    fala = para_fala("Por dentro, são 32.768 tremidas em cada segundo.")
    assert voz_voxcpm.ouvido_bate(fala, "Por dentro, são 32.768 tremidas em cada segundo.") > 0.98
    assert not voz_voxcpm.aprovada(voz_voxcpm.ouvido_bate(fala, "Por dentro, são tremidas de um segundo."))


def test_tempo_da_palavra_segue_o_som():
    a = np.concatenate([_som(1.3), np.zeros(int(0.6 * voz_voxcpm.TAXA), np.float32), _som(0.6)])
    ouvidas = [("São", 0.0, 0.2), ("trinta", 0.2, 0.6), ("e", 0.6, 0.7), ("duas", 0.7, 1.0), ("mil,", 1.0, 1.22), ("só", 1.5, 2.1), ("isso.", 2.1, 2.5)]
    t = voz_voxcpm.tempos("São 32.000, só isso.", ouvidas, a)
    assert [x["w"] for x in t] == ["São", "32.000,", "só", "isso."]
    assert abs(t[1]["t"] - 0.28) < 0.05 and abs(t[1]["t"] + t[1]["d"] - 1.3) < 0.05
    assert abs(t[2]["t"] - 1.9) < 0.03 and abs(t[3]["t"] - 2.18) < 0.05   # o começo ouvido dentro da pausa vai para onde o som volta
    assert all(x["d"] >= 0.06 for x in t) and [x["t"] for x in t] == sorted(x["t"] for x in t)
    assert voz_voxcpm.tempos("nada a ver com aquilo", [("zzz", 0, 1)], a) == [] == voz_voxcpm.tempos("", ouvidas, a)


def test_preparo_so_quando_o_canal_liga(monkeypatch):
    original = motores.carregar_canal
    limpo = lambda s: {k: v for k, v in original(s).items() if k != "voz_nova"}
    monkeypatch.setattr(motores, "carregar_canal", limpo)
    assert "voxcpm" not in motores.usados("todos")
    monkeypatch.setattr(motores, "carregar_canal", lambda s: {**limpo(s), **(NOVA if s == "lenda-viva" else {})})
    assert "voxcpm" in motores.usados("todos") and "voxcpm" not in motores.usados("corte-das-coisas")


def test_arquivo_da_voz_esta_no_repositorio():
    a = np.load(Path(voz_voxcpm.__file__).with_name("vozes") / "H.npy")
    assert a.shape == (39, 4, 64) and a.dtype == np.float32

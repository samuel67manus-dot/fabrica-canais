"""Voz Supertonic em português (31/12): só entra com `voz_nova` no yaml e nunca deixa o dia sem voz."""
import numpy as np
import pytest
import soundfile as sf

from fabrica import lenda, motores, voz, voz_supertonic
from fabrica.config import ErroFabrica, carregar_canal
from fabrica.fala_pt import para_fala

NOVA = {"voz_nova": {"motor": "supertonic", "voz": "F1", "velocidade": 1.2}}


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


def _som(s=1.0):
    t = np.arange(int(s * voz_supertonic.TAXA)) / voz_supertonic.TAXA
    return (0.3 * np.sin(2 * np.pi * 220 * t)).astype(np.float32)


def test_tempos_seguem_a_pausa_do_som():
    a = np.concatenate([_som(1.0), np.zeros(int(0.4 * voz_supertonic.TAXA), np.float32), _som(1.0)])
    t = voz_supertonic.tempos("um dois três, quatro cinco seis", a, voz_supertonic.TAXA)
    assert [x["w"] for x in t] == ["um", "dois", "três,", "quatro", "cinco", "seis"]
    assert abs(t[3]["t"] - 1.4) < 0.03 and t[2]["t"] + t[2]["d"] <= 1.01
    assert voz_supertonic.tempos("", a, voz_supertonic.TAXA) == []


def test_canal_sem_voz_nova_nao_toca_no_motor(monkeypatch, tmp_path):
    monkeypatch.setenv("FABRICA_VOZ", "teste")
    monkeypatch.setattr(voz_supertonic, "falar", lambda *a: (_ for _ in ()).throw(AssertionError("não era para chamar")))
    c = {k: v for k, v in carregar_canal("corte-das-coisas").items() if k != "voz_nova"}
    assert voz.narrar([{"fala": "um dois três"}], c, tmp_path / "v.wav")[2] > 0


def test_ligada_usa_a_voz_nova_a_44100(monkeypatch, tmp_path):
    monkeypatch.setenv("FABRICA_VOZ", "kokoro")
    monkeypatch.setattr(voz_supertonic, "_gerar", lambda *a: (_som(1.5), voz_supertonic.TAXA))
    c = {**carregar_canal("corte-das-coisas"), **NOVA}
    cenas, pal, total = voz.narrar([{"fala": "um dois três quatro"}, {"fala": "cinco seis sete oito"}], c, tmp_path / "v.wav")
    a, taxa = sf.read(tmp_path / "v.wav")
    assert taxa == 44100 and abs(len(a) / taxa + voz.CAUDA - total) < 0.01 and len(pal) == 8
    assert pal[4]["t"] >= cenas[1]["inicio"] - 0.001
    bat, pal, total, motor = lenda.narrar(["um dois três quatro", "cinco seis sete oito"], {**carregar_canal("lenda-viva"), **NOVA}, tmp_path / "l.wav")
    assert motor == "supertonic" and sf.info(tmp_path / "l.wav").samplerate == 44100 and len(bat) == 2 and len(pal) == 8


def test_falha_volta_para_a_voz_de_sempre(monkeypatch, tmp_path):
    def quebra(*a):
        raise ErroFabrica("sem modelo")
    monkeypatch.setattr(voz_supertonic, "_gerar", quebra)
    monkeypatch.setattr(lenda, "_edge", lambda falas, *a: [(np.full(24000, 0.2, np.float32), [(0.0, 1.0, f)]) for f in falas])
    assert lenda.narrar(["um", "dois"], {**carregar_canal("lenda-viva"), **NOVA}, tmp_path / "l.wav")[3] == "edge"
    assert sf.info(tmp_path / "l.wav").samplerate == 24000

    class Falsa:
        def __init__(self, *a): pass
        def falar(self, t): return np.full(24000, 0.2, np.float32), None
    monkeypatch.setattr(voz, "Voz", Falsa)
    monkeypatch.setenv("FABRICA_VOZ", "kokoro")
    voz.narrar([{"fala": "um dois"}], {**carregar_canal("corte-das-coisas"), **NOVA}, tmp_path / "v.wav")
    assert sf.info(tmp_path / "v.wav").samplerate == 24000


def test_audio_estranho_e_refeito_e_depois_da_erro(monkeypatch):
    voltas = []
    monkeypatch.setattr(voz_supertonic, "_gerar", lambda *a: (voltas.append(1), (_som(0.05 if len(voltas) < 2 else 2.0), 44100))[1])
    assert len(voz_supertonic.falar("uma frase de tamanho normal", NOVA)[0]) > 44100 and len(voltas) == 2
    monkeypatch.setattr(voz_supertonic, "_gerar", lambda *a: (_som(0.05), 44100))
    with pytest.raises(ErroFabrica):
        voz_supertonic.falar("uma frase de tamanho normal", NOVA)
    with pytest.raises(ErroFabrica):
        voz_supertonic.falar("oi", {"voz_nova": {"motor": "supertonic", "voz": "X9"}})


def test_preparo_so_quando_o_canal_liga(monkeypatch):
    original = motores.carregar_canal
    limpo = lambda s: {k: v for k, v in original(s).items() if k != "voz_nova"}
    monkeypatch.setattr(motores, "carregar_canal", limpo)
    assert "supertonic" not in motores.usados("todos")
    monkeypatch.setattr(motores, "carregar_canal", lambda s: {**limpo(s), **(NOVA if s == "lenda-viva" else {})})
    assert "supertonic" in motores.usados("todos") and "supertonic" not in motores.usados("corte-das-coisas")

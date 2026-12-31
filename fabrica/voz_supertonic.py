"""Voz Supertonic 3 (Supertone) em português: grátis, roda no processador, 44,1 kHz, 10 vozes prontas (F1 a F5, M1 a M5).

Só entra no canal que tem `voz_nova` no yaml; sem essa linha nada muda. Desligar: apagar a linha.
    voz_nova: {motor: supertonic, voz: F1, velocidade: 1.2}
Licença: código MIT; modelo OpenRAIL-M. O dono do modelo não reivindica o áudio gerado e a licença pede que se diga que a voz é
sintética (o `rodape` do canal já diz). Pacote do sherpa-onnx (Apache-2.0), versão e soma conferidas abaixo.
Qualquer falha (pacote, modelo, áudio estranho) devolve erro e a fábrica usa a voz de sempre no vídeo inteiro."""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import tarfile
import urllib.request
from pathlib import Path

import numpy as np

from .config import ErroFabrica
from .fala_pt import para_fala

PACOTE = "sherpa-onnx-supertonic-3-tts-int8-2026-05-11"
URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/{PACOTE}.tar.bz2"
SHA256 = "82fa96f91c4ef8abaae3a14a3f4153facf88bed821d1f7331cec2700f432c427"
VOZES = ["F1", "F2", "F3", "F4", "F5", "M1", "M2", "M3", "M4", "M5"]  # ordem do arquivo voice.bin (conferida pelo tom de cada uma)
TAXA = 44100
PASSOS = 8  # 14 passos custam 60% a mais e não melhoraram a medida (31/12)
PAUSA_MIN, TOLERANCIA = 12, 0.5  # pausa de 0,12 s ou mais, até 0,5 s do lugar esperado
_MOTOR = None


def ligada(canal: dict) -> bool:
    return (canal.get("voz_nova") or {}).get("motor") == "supertonic"


def pasta_modelo() -> Path:
    return Path(os.environ.get("FABRICA_SUPERTONIC") or Path.home() / ".cache" / "fabrica-supertonic")


def baixar() -> Path:
    """Baixa uma vez, confere a soma e só então abre."""
    pasta = pasta_modelo()
    pronto = pasta / PACOTE
    if (pronto / "voice.bin").exists():
        return pronto
    pasta.mkdir(parents=True, exist_ok=True)
    tar = pasta / "pacote.tar.bz2"
    with urllib.request.urlopen(URL, timeout=120) as r, open(tar, "wb") as f:
        shutil.copyfileobj(r, f)
    soma = hashlib.sha256(tar.read_bytes()).hexdigest()
    if soma != SHA256:
        tar.unlink()
        raise ErroFabrica("voz Supertonic: o arquivo baixado não confere com o esperado")
    tmp = pasta / "abrindo"
    shutil.rmtree(tmp, ignore_errors=True)
    with tarfile.open(tar) as t:
        t.extractall(tmp, filter="data")
    (tmp / PACOTE).replace(pronto)
    shutil.rmtree(tmp, ignore_errors=True)
    tar.unlink()
    return pronto


def _motor():
    global _MOTOR
    if _MOTOR is None:
        import sherpa_onnx as so

        p = baixar()
        _MOTOR = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(
            supertonic=so.OfflineTtsSupertonicModelConfig(
                duration_predictor=str(p / "duration_predictor.int8.onnx"), text_encoder=str(p / "text_encoder.int8.onnx"),
                vector_estimator=str(p / "vector_estimator.int8.onnx"), vocoder=str(p / "vocoder.int8.onnx"),
                tts_json=str(p / "tts.json"), unicode_indexer=str(p / "unicode_indexer.bin"), voice_style=str(p / "voice.bin")),
            num_threads=os.cpu_count() or 2)))
    return _MOTOR


def _gerar(texto: str, voz: str, velocidade: float) -> tuple[np.ndarray, int]:
    import sherpa_onnx as so

    g = so.GenerationConfig()
    g.sid, g.num_steps, g.speed, g.extra = VOZES.index(voz), PASSOS, velocidade, {"lang": "pt"}
    r = _motor().generate(texto, g)
    return np.asarray(r.samples, dtype=np.float32), int(r.sample_rate)


def _aparar(a: np.ndarray, taxa: int) -> np.ndarray:
    """Tira o silêncio das pontas (a voz deixa até 0,5 s) e suaviza a borda para não dar estalo."""
    on = np.flatnonzero(np.abs(a) > 0.012)
    if not len(on):
        return a[:0]
    a = a[max(0, on[0] - int(0.03 * taxa)): on[-1] + int(0.05 * taxa)].copy()
    n = min(int(0.008 * taxa), len(a) // 2)
    if n:
        a[:n] *= np.linspace(0, 1, n)
        a[-n:] *= np.linspace(1, 0, n)
    return a


def tempos(texto: str, audio: np.ndarray, taxa: int) -> list[dict]:
    """Tempo de cada palavra: as pausas do som acertam a pontuação e, entre elas, a divisão é pelo tamanho do que se FALA
    ("1925" pesa "mil novecentos e vinte e cinco")."""
    ws = texto.split()
    if not ws or not len(audio):
        return []
    pesos = [max(2, len(re.sub(r"\W", "", para_fala(w)))) + 1 for w in ws]
    cortes = [i + 1 for i, w in enumerate(ws[:-1]) if re.search(r"[.,!?;:…]['\")”]*$", w)]
    fim = len(audio) / taxa
    jan = max(1, int(0.01 * taxa))
    rms = np.sqrt(np.mean(audio[: len(audio) // jan * jan].reshape(-1, jan) ** 2, axis=1)) if len(audio) >= jan else np.zeros(1)
    mudo = rms < 0.06 * (np.percentile(rms, 95) or 1)
    pausas, i = [], 0
    while i < len(mudo):
        if mudo[i]:
            j = i
            while j < len(mudo) and mudo[j]:
                j += 1
            if j - i >= PAUSA_MIN and i > 0 and j < len(mudo):
                pausas.append((i * 0.01, j * 0.01))
            i = j
        else:
            i += 1
    blocos, a_palavra, a_tempo = [], 0, 0.0
    for c in cortes:
        # onde o corte cairia pela divisão simples do que falta; pausa longe disso é outra coisa (um "p" ou "t" preso)
        esperado = a_tempo + (fim - a_tempo) * sum(pesos[a_palavra:c]) / sum(pesos[a_palavra:])
        perto = [p for p in pausas if p[0] > a_tempo + 0.05 and abs((p[0] + p[1]) / 2 - esperado) < TOLERANCIA]
        if not perto:
            continue
        p = max(perto, key=lambda q: (q[1] - q[0]) - 0.5 * abs((q[0] + q[1]) / 2 - esperado))
        blocos.append((a_palavra, c, a_tempo, p[0]))
        a_palavra, a_tempo = c, p[1]
    blocos.append((a_palavra, len(ws), a_tempo, fim))
    saida = []
    for i0, i1, t0, t1 in blocos:
        soma, t = sum(pesos[i0:i1]), t0
        for k in range(i0, i1):
            d = (t1 - t0) * pesos[k] / soma
            saida.append({"t": round(t, 3), "d": round(d * 0.95, 3), "w": ws[k]})
            t += d
    return saida


def falar(texto: str, canal: dict) -> tuple[np.ndarray, list[dict]]:
    """Uma fala, sem silêncio nas pontas, a 44,1 kHz. Áudio curto ou longo demais para o texto é refeito; na 3ª vez, erro."""
    cfg = canal["voz_nova"]
    voz, vel, lido = str(cfg.get("voz", "F1")), float(cfg.get("velocidade", 1.2)), para_fala(texto)
    if voz not in VOZES:
        raise ErroFabrica(f"voz Supertonic desconhecida: {voz} (use {', '.join(VOZES)})")
    letras = max(1, len(re.sub(r"\W", "", lido)))
    for _ in range(3):
        a, taxa = _gerar(lido, voz, vel)
        if taxa != TAXA:
            raise ErroFabrica(f"voz Supertonic: taxa {taxa} inesperada")
        a = _aparar(a, taxa)
        s = len(a) / taxa * vel
        if letras / 30 <= s <= letras / 6 + 1.2 and np.isfinite(a).all():  # medido: 12 a 17 letras por segundo a 1,0
            break
    else:
        raise ErroFabrica(f"voz Supertonic: áudio de {len(a) / taxa:.1f} s para \"{texto[:40]}\"")
    return a, tempos(texto, a, taxa)

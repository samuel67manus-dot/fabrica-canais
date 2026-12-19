"""Narração com Kokoro (grátis, roda na CPU) + tempos de cada palavra para as legendas."""
from __future__ import annotations

import os
import re
import subprocess
import wave
from pathlib import Path

import numpy as np

TAXA = 24000
PAUSA = 0.18  # segundos entre cenas
INICIO = 0.05  # silêncio antes da 1ª palavra
CAUDA = 0.3    # silêncio depois da última (o render congela no quadro 0 nos últimos 6 quadros)


def _palavras(texto: str) -> list[str]:
    return [w for w in re.split(r"\s+", texto.strip()) if w]


def _tempos_proporcionais(texto: str, inicio: float, dur: float) -> list[dict]:
    ws = _palavras(texto)
    pesos = [max(2, len(re.sub(r"\W", "", w))) + 1 for w in ws]
    total = sum(pesos) or 1
    t, out = inicio, []
    for w, p in zip(ws, pesos):
        d = dur * p / total
        out.append({"t": round(t, 3), "d": round(d * 0.92, 3), "w": w})
        t += d
    return out


class Voz:
    def __init__(self, lang_code: str, voz: str, velocidade: float = 1.0):
        self.voz, self.vel = voz, velocidade
        self.modo = os.environ.get("FABRICA_VOZ", "kokoro")
        self.pipe = None
        if self.modo == "kokoro":
            from kokoro import KPipeline  # import pesado: só quando vai usar

            self.pipe = KPipeline(lang_code=lang_code, repo_id="hexgrad/Kokoro-82M")

    def falar(self, texto: str) -> tuple[np.ndarray, list[dict] | None]:
        """Devolve áudio float32 a 24 kHz e, se o Kokoro der, os tempos de cada palavra (relativos)."""
        if self.modo == "teste":  # tom suave para testes sem baixar o modelo
            dur = max(0.8, len(_palavras(texto)) / 2.7)
            t = np.arange(int(dur * TAXA)) / TAXA
            return (0.08 * np.sin(2 * np.pi * 220 * t)).astype(np.float32), None
        partes, tempos, deslocamento = [], [], 0.0
        for r in self.pipe(texto, voice=self.voz, speed=self.vel):
            audio = r.audio.detach().cpu().numpy() if hasattr(r.audio, "detach") else np.asarray(r.audio)
            try:  # tempos por palavra só existem no inglês; nos outros idiomas, divisão proporcional
                for tk in getattr(r, "tokens", None) or []:
                    ini, fim = getattr(tk, "start_ts", None), getattr(tk, "end_ts", None)
                    if ini is None or fim is None or not re.search(r"\w", tk.text):
                        continue
                    tempos.append({"t": deslocamento + ini, "d": fim - ini, "w": tk.text})
            except (AttributeError, TypeError):
                tempos = []
            partes.append(audio.astype(np.float32))
            deslocamento += len(audio) / TAXA
        if not partes:
            raise RuntimeError("Kokoro não gerou áudio")
        audio = np.concatenate(partes)
        # tempos incompletos (ex.: tokens sem horário) estragam a legenda: usa a divisão proporcional
        if tempos and len(tempos) < 0.8 * len(_palavras(texto)):
            tempos = []
        return audio, (tempos or None)


def narrar(cenas: list[dict], canal: dict, destino: Path) -> tuple[list[dict], list[dict], float]:
    """Gera um único WAV com todas as falas. Devolve (cenas com inicio/duracao, palavras, duração total)."""
    voz = Voz(canal["lang_code"], canal["voz"], canal.get("velocidade", 1.0))
    blocos, palavras, saida_cenas = [], [], []
    t = INICIO  # 19/12: quase sem respiro: a voz do gancho entra no 1º segundo e o loop não fica mudo
    blocos.append(np.zeros(int(t * TAXA), dtype=np.float32))
    for i, c in enumerate(cenas):
        audio, tempos = voz.falar(c["fala"])
        dur = len(audio) / TAXA
        if tempos:
            palavras += [{"t": round(t + p["t"], 3), "d": round(max(0.08, p["d"]), 3), "w": p["w"]} for p in tempos]
        else:
            palavras += _tempos_proporcionais(c["fala"], t, dur)
        pausa = PAUSA if i < len(cenas) - 1 else 0.0  # sem pausa depois da última fala (emenda no gancho)
        saida_cenas.append({**c, "inicio": round(t, 3), "duracao": round(dur + pausa, 3)})
        blocos += [audio, np.zeros(int(pausa * TAXA), dtype=np.float32)]
        t += dur + pausa
    final = np.concatenate(blocos)
    pico = float(np.max(np.abs(final))) or 1.0
    final = np.clip(final / pico * 0.89, -1, 1)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TAXA)
        w.writeframes((final * 32767).astype(np.int16).tobytes())
    total = len(final) / TAXA + CAUDA  # a cauda curta é onde o vídeo congela no quadro 0 (loop)
    # a última cena segura até o fim (respiro para o loop)
    if saida_cenas:
        saida_cenas[-1]["duracao"] = round(total - saida_cenas[-1]["inicio"], 3)
    return saida_cenas, palavras, round(total, 3)


def duracao_wav(caminho: Path) -> float:
    with wave.open(str(caminho)) as w:
        return w.getnframes() / w.getframerate()


def ffprobe_json(caminho: Path) -> dict:
    import json

    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(caminho)],
        capture_output=True, text=True, check=True,
    )
    return json.loads(r.stdout)

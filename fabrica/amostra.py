"""`python -m fabrica amostra`: confere no GitHub que o emoji animado aparece no render (sem gastar Claude Code).

Renderiza o quadro 20 de uma cena de gancho com 🔥 duas vezes, com e sem o emoji animado, e mede a variação
de cor na área do objeto. Sem objeto visível a área fica lisa (só fundo). Sai 1 se o animado sumir."""
from __future__ import annotations

import json
import subprocess
import wave

import numpy as np

from .config import carregar_canal
from .render import PASTA_RENDER, lottie_do_emoji, montar_props


def _quadro(props: dict, nome: str) -> np.ndarray:
    pub = PASTA_RENDER / "public"
    arq = pub / f"amostra-{nome}.json"
    arq.write_text(json.dumps(props), encoding="utf-8")
    png = pub / f"amostra-{nome}.png"
    r = subprocess.run(["npx", "remotion", "still", "src/index.ts", "Short", str(png), f"--props={arq}", "--frame=20",
                        "--log=error"], cwd=PASTA_RENDER, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("still falhou: " + (r.stderr or r.stdout)[-500:])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(png), "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(1920, 1080)


def main() -> int:
    pub = PASTA_RENDER / "public"
    with wave.open(str(pub / "amostra.wav"), "w") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(22050), w.writeframes(b"\0\0" * 22050 * 2)
    canal = carregar_canal("tiny-big-facts")
    cenas = [{"tipo": "gancho", "texto": "FIRE TEST", "icone": "🔥", "inicio": 0, "duracao": 2}]
    props = {**montar_props(canal, cenas, [{"t": 0, "d": 0.5, "w": "fire"}], "amostra.wav", 2.0), "musica": None}
    if not props["cenas"][0].get("lottie"):
        print(f"[amostra] sem emoji animado baixado (lottie_do_emoji = {lottie_do_emoji('🔥')})")
        return 1
    parado = {**props, "cenas": [{k: v for k, v in c.items() if k != "lottie"} for c in props["cenas"]]}
    area = (slice(120, 520), slice(340, 740))
    a, p = _quadro(props, "animado")[area].std(), _quadro(parado, "parado")[area].std()
    print(f"[amostra] variação na área do objeto: animado {a:.1f} x parado {p:.1f}")
    return 0 if a > max(8.0, 0.4 * p) else 1

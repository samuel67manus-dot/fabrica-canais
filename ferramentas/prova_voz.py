"""Narra um roteiro já publicado (relógio de quartzo, 29/12) com a voz H pelo caminho da fábrica e mostra os tempos.
uso: python ferramentas/prova_voz.py <pasta de saída> [falas.json]"""
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fabrica import voz, voz_voxcpm
from fabrica.config import carregar_canal

FALAS = ["Se você usa relógio, ele treme sem parar.", "Por dentro, são 32.768 tremidas em cada segundo.",
         "Quem treme é um cristal de quartzo bem pequeno, cortado como um garfinho.",
         "A pilha manda eletricidade para ele, e o cristal entorta e volta.",
         "Você não vê nem ouve nada: é rápido e pequeno demais.", "Um chip conta tudo, e no fim sai só um pulso por segundo.",
         "Esse pulso gira um motorzinho, e o ponteiro anda um passo. Tique!"]

if __name__ == "__main__":
    pasta = Path(sys.argv[1])
    falas = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")) if len(sys.argv) > 2 else FALAS
    canal = {**carregar_canal("corte-das-coisas"), "voz_nova": {"motor": "voxcpm", "voz": "H"}}
    for volta in ("1ª narração", "2ª volta, nada mudou"):
        t = time.time()
        cenas, palavras, total = voz.narrar([{"fala": f} for f in falas], canal, pasta / "narracao.wav")
        print(f"{volta}: {time.time() - t:.0f} s para {total:.1f} s de vídeo", flush=True)
        if voz_voxcpm._fora:
            sys.exit(f"caiu na voz de sempre: {voz_voxcpm._fora}")
    (pasta / "tempos.json").write_text(json.dumps({"cenas": cenas, "palavras": palavras}, ensure_ascii=False, indent=1), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(pasta / "narracao.wav"), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
                    "-b:a", "192k", str(pasta / "narracao.mp3")], check=True)

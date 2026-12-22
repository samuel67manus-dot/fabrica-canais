"""Copia os SVG coloridos do Fluent Emoji (Microsoft, MIT) de um clone para render/public/icones/<codepoint>.svg."""
import json
import shutil
import sys
from pathlib import Path

origem, destino = Path(sys.argv[1]), Path(sys.argv[2])
destino.mkdir(parents=True, exist_ok=True)
n = 0
for meta in origem.glob("assets/*/metadata.json"):
    glifo = json.loads(meta.read_text(encoding="utf-8")).get("glyph", "")
    cp = "_".join(f"{ord(ch):x}" for ch in glifo if ord(ch) not in (0xFE0F, 0x200D))
    svgs = sorted(meta.parent.glob("Color/*.svg")) or sorted(meta.parent.glob("Default/Color/*.svg"))
    if cp and svgs:
        shutil.copy(svgs[0], destino / f"{cp}.svg")
        n += 1
print(f"{n} ícones")

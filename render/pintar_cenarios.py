"""Pinta os cenários 2.5D dos canais de fatos (src/canais25d) em public/fundos/orbita/<id>.jpg e grava a ficha de cada
um em src/orbita/cenarios.json, com a mesma conta de cenarios.py. Rode dentro de render/:  python pintar_cenarios.py [id ...]
Precisa do Chrome do Remotion (ou REMOTION_CHROME=/caminho/do/chrome) e de numpy + Pillow."""
import json, os, re, shutil, subprocess, sys
import numpy as np
from PIL import Image

B = "public/fundos/orbita/"
TODOS = open("src/canais25d/todos.tsx", encoding="utf-8").read()
H = {}
for arq in re.findall(r'from "\./(cenarios\w+)"', TODOS):
    H.update({k: float(v) for k, v in re.findall(r"(\w+): (0\.\d+)", re.search(r"export const H_\w+ = \{([^}]*)\}", open(f"src/canais25d/{arq}.tsx", encoding="utf-8").read()).group(1))})
LADO = dict(mb_quarto=1, ptm_cofre=1, mt_ilha=-1, ss_cidade=-1, mt_vila=1)
ids = sys.argv[1:] or sorted(H)
chrome = os.environ.get("REMOTION_CHROME")
for n in ids:
    cmd = [shutil.which("npx") or "npx", "remotion", "still", "src/index.ts", "PintaCenario", f"{B}{n}.jpg", f"--props={json.dumps({'id': n})}", "--jpeg-quality=90", "--log=error"]
    if chrome:
        cmd += [f"--browser-executable={chrome}", "--chrome-mode=headless-shell"]
    subprocess.run(cmd, check=True)
fichas = json.load(open("src/orbita/cenarios.json", encoding="utf-8"))
hexa = lambda c: "#%02X%02X%02X" % tuple(int(max(0, min(255, v))) for v in c)
for n in ids:
    im = np.asarray(Image.open(f"{B}{n}.jpg").convert("RGB")).astype(float)
    h = im.shape[0]; hz = int(H[n] * h)
    chao = im[hz:].reshape(-1, 3).mean(0); longe = im[max(0, hz - int(.08 * h)):hz].reshape(-1, 3).mean(0)
    g = im.mean(2); bright = im[g >= np.percentile(g, 98)].mean(0)
    fichas[n] = dict(h=H[n], lado=LADO.get(n, 0), chao=hexa(chao), longe=hexa(longe), luz=hexa(bright * .45 + np.array([255, 240, 215]) * .55),
                     sombra=hexa(chao * .3 + np.array([30, 18, 52]) * .35))
json.dump(dict(sorted(fichas.items())), open("src/orbita/cenarios.json", "w", encoding="utf-8"), indent=0)
print(len(ids), "cenários pintados")

"""Um vídeo do motor maquete sem rodar a fábrica: roteiro do piloto + prancheta pronta + voz, do começo ao MP4.
uso: FABRICA_VOZ=onnx python maquete/previa.py <canal> <saida.mp4> [prancheta.json] [--rascunho]   (--rascunho: só os 3 primeiros segundos; FABRICA_VOZ=teste usa um tom no lugar da voz)"""
import json, sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(RAIZ))
from fabrica import config, maquete, orbita_fatos as o
from fabrica.voz import narrar

curto = "--rascunho" in sys.argv; sys.argv = [a for a in sys.argv if a != "--rascunho"]
canal, saida = sys.argv[1], Path(sys.argv[2]).resolve(); saida.parent.mkdir(parents=True, exist_ok=True)
pr = Path(sys.argv[3]) if len(sys.argv) > 3 else RAIZ / "tests" / "dados" / f"prancheta-25d-{canal}.json"
if not pr.exists(): sys.exit(f"falta a prancheta: {pr}")
c = config.carregar_canal(canal); rot = json.loads((RAIZ / "pilotos" / f"{canal}.json").read_text(encoding="utf-8"))["roteiro"]; wav = saida.with_suffix(".wav")
cenas, pal, tot = narrar(rot["cenas"], c, wav)
p = o.props((o.PranchetaEncomenda if o.oficina.ligada(c) else o.PranchetaFato).model_validate(json.loads(pr.read_text(encoding="utf-8"))), c, rot, cenas, pal, tot, wav, o.direcao(date.today()))
print(len(p["planos"]), "planos,", p["duracao"], "s"); print(maquete.renderizar(p, wav, saida, curto))

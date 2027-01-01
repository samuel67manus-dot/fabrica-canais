"""Só do ensaio: som novo em vídeos diários que a fábrica já produziu (artefatos), com nota do juiz. Nada é publicado nem gravado no estado."""
import hashlib, json, shutil, subprocess, sys, tempfile, traceback, wave
from pathlib import Path
import numpy as np
from fabrica import config, efeitos, juiz
saida = Path(sys.argv[1]); saida.mkdir(parents=True, exist_ok=True); rel = []
def diz(x): print(x, flush=True); rel.append(x)
def ler(a):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(a), "-f", "f32le", "-ac", "1", "-ar", "8000", "-"], capture_output=True); return np.frombuffer(r.stdout, "<f4")
def atraso(voz, mix):
    n = 1 << int(np.ceil(np.log2(len(voz) + len(mix)))); c = np.fft.irfft(np.fft.rfft(mix, n) * np.conj(np.fft.rfft(voz, n)), n); i = int(np.argmax(np.abs(c))); forca = float(abs(c[i]) / (np.linalg.norm(voz) * np.linalg.norm(mix) + 1e-9)); return (i if i < n // 2 else i - n) / 8000, round(forca, 3)
feitos = set(); vistos = set()
for par in sys.argv[2:]:
  rodada, nome = par.split(",")[:2]; t = Path(tempfile.mkdtemp())
  if len(feitos) == 2: break
  r = subprocess.run(["gh", "run", "download", rodada, "-n", nome, "--dir", str(t)], capture_output=True, text=True)
  if r.returncode: diz(f"{par}: não baixou {r.stderr[:200]}"); continue
  for p in sorted({m.parent for m in t.rglob("meta.json")}, reverse=True):
    slug, dia = p.parent.name, p.name
    if slug not in ("corte-das-coisas", "tiny-big-facts") or slug in feitos or not (p / "video.mp4").exists(): continue
    try:
        meta = json.loads((p / "meta.json").read_text()); v = p / "video.mp4"; d0 = juiz.digital(v)
        if d0 in vistos: continue
        vistos.add(d0); pr = json.loads((p / "props.json").read_text()); fim = (pr["planos"][-1]["t"] + pr["planos"][-1]["d"]) if pr.get("planos") else None
        voz, mix = ler(p / "narracao.wav"), ler(v); at = atraso(voz, mix)
        diz(f"== {rodada} {slug} {dia}: {meta.get('titulo')} | nota {meta.get('nota_juiz')} | planos {len(pr.get('planos') or [])}, fim {fim}, vídeo {len(mix)/8000:.2f} s, voz {len(voz)/8000:.2f} s, encaixe {at}, pedido do juiz {(p / 'juiz-entradas' / (d0 + '.json')).exists()}")
        if fim is None or abs(fim - len(mix) / 8000) > .2 or abs(at[0]) > .2 or at[1] < .4: continue
        shutil.copy(p / "props.json", p / "melhor-props.json"); shutil.copy(p / "narracao.wav", p / "melhor-som.wav"); feitos.add(slug)
        shutil.copy(v, saida / f"{slug}-antigo.mp4"); shutil.copy(p / "melhor-props.json", saida / f"{slug}-props.json"); shutil.copy(p / "melhor-som.wav", saida / f"{slug}-voz.wav")
        c = config.carregar_canal(slug) | {"som": "novo"}; e = efeitos.escolher(pr); (saida / f"{slug}-escolha.json").write_text(json.dumps(e, ensure_ascii=False))
        diz(json.dumps(efeitos.pistas(pr, e), ensure_ascii=False)); s = efeitos.aplicar(c, p, v, e); diz(json.dumps(s, ensure_ascii=False))
        shutil.copy(v, saida / f"{slug}-novo.mp4")
        if "erro" in s or not (p / "juiz-entradas" / f"{d0}.json").exists(): continue
        shutil.copy(p / "juiz-entradas" / f"{d0}.json", p / "juiz-entradas" / f"{juiz.digital(v)}.json")
        h = []
        for a in (saida / f"{slug}-antigo.mp4", v):
            q = Path(tempfile.mkdtemp()); ent = json.loads((p / "juiz-entradas" / f"{d0}.json").read_text()); juiz.quadros(a, q, ent["duracao"]); h.append(hashlib.md5(b"".join(x.read_bytes() for x in sorted(q.iterdir()))).hexdigest())
        diz(f"quadros que o juiz vê iguais antes e depois: {h[0] == h[1]}")
        for _ in range(2):
            x = juiz.rejulgar(c, v); diz(f"juiz: {x.nota} | erro de fato {x.erro_de_fato} | {' | '.join(x.problemas)}")
    except Exception: diz(traceback.format_exc()[-900:])
(saida / "relatorio.txt").write_text("\n".join(rel))

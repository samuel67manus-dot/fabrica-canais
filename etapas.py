"""Só do ensaio: que nota as portas de etapa dão aos vídeos que o juiz do vídeo pronto aprovou?"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from fabrica import analise, config, juiz, maquete
L = []
for j in sorted(Path(sys.argv[1]).glob("*.json")):
    d = json.loads(j.read_text(encoding="utf-8")); c = config.carregar_canal(d["canal"]); ctx = analise.brief(d["canal"]); v = j.with_suffix(".mp4"); q = Path("/tmp/q") / j.stem; q.mkdir(parents=True, exist_ok=True)
    P = d["planos"]; n = min(16, len(P)); esc = sorted({round(k * (len(P) - 1) / (n - 1)) for k in range(n)}); info = []
    for i in esc:
        p = P[i]; t = 0 if i == 0 else p["t0"] + p["d"] * .6; nome = f"p{i+1:02d}-{t:05.1f}s.jpg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(v), "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "4", str(q / nome)], check=True)
        info.append({"arquivo": nome, "plano": i + 1, "t": round(t, 1), "trecho": p["trecho"], "quadro": p["quadro"], "fundo": p["fundo"]})
    def r(k):
        (q / f"r{k}").mkdir(exist_ok=True)
        try: return juiz.julgar_roteiro(c, d["roteiro"], d["cenas"], d["duracao"], q / f"r{k}", ctx)
        except Exception as e: return str(e)[:150]
    def s(k):
        try: return juiz.julgar_prancheta(c, d["roteiro"], info, q, d["duracao"], ctx + "\n" + maquete.CONTEXTO_JUIZ)
        except Exception as e: return str(e)[:150]
    with ThreadPoolExecutor(5) as ex: rs, ps = list(ex.map(r, range(3))), list(ex.map(s, range(2)))
    f = lambda xs: [x if isinstance(x, str) else x.nota for x in xs]
    L.append(f"{j.stem}: roteiro {f(rs)} · quadros parados {f(ps)}"); print(L[-1], flush=True)
    L += ["   R " + " | ".join(x.problemas)[:500] for x in rs if not isinstance(x, str)] + ["   P " + " | ".join(x.problemas)[:900] for x in ps if not isinstance(x, str)]
Path(sys.argv[2]).write_text("\n".join(L) + "\n", encoding="utf-8")

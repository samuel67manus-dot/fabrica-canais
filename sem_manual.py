"""Só do ensaio: nota do juiz da fábrica para episódios de Os Sem-Manual, que saem sem juiz por desenho. Tempos refeitos com a mesma narração."""
import json, statistics as st, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from fabrica import config, juiz, serie, skills
slug, linhas = "os-sem-manual", []
c = config.carregar_canal(slug); pac = skills.carregar(config.carregar_canal("lenda-viva"), "julgamento")
elenco = json.loads((serie.PASTA / slug / "elenco.json").read_text(encoding="utf-8"))
for m in sorted(Path("tudo").rglob("meta.json"), reverse=True):
    d = json.loads(m.read_text(encoding="utf-8")); v = m.parent / "video.mp4"
    if slug not in str(m) or not v.exists(): continue
    n = d["episodio"]
    if n != 12: continue
     ep = json.loads((serie.PASTA / slug / f"ep{n:02d}.json").read_text(encoding="utf-8")); t = Path(f"/tmp/ep{n}"); t.mkdir(exist_ok=True)
    pr = serie.montar(ep, elenco, c, t / "narracao.wav")
    cenas = [{"tipo": f"{p.get('fundo')}/{p.get('quadro')}", "inicio": round(q["t"], 2), "duracao": round(q["d"], 2), "texto": p.get("piada", ""), "fala": p.get("tr", "")} for p, q in zip(ep["planos"], pr["planos"])]
    imgs = juiz.quadros(v, t / "q", d["duracao"]); pedido = juiz.montar_pedido(c, d, cenas, [p.name for p in imgs], d["duracao"])
    def le(_):
        try: return juiz.chamar(pedido, juiz.instrucoes() + "\n\n" + pac.texto, juiz.Veredito, t / "q")
        except config.ErroFabrica as e: return str(e)[:200]
    k = 2
    with ThreadPoolExecutor(3) as ex: vs = list(ex.map(le, range(k)))
    ns = [x.nota for x in vs if not isinstance(x, str)]
    linhas.append(f"ep {n}: {ns} mediana {st.median(ns) if ns else None} | duração {d['duracao']:.1f} s, tempos refeitos {pr['duracao']:.1f} s")
    linhas += [f"   {x if isinstance(x, str) else ' | '.join(x.problemas)}" for x in vs]
    Path(sys.argv[1]).write_text("\n".join(linhas) + "\n", encoding="utf-8")

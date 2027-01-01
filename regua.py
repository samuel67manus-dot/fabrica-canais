"""Só do ensaio. regua.py <pasta> <saida.txt> [corvo.json]: 3 leituras do juiz da fábrica, com o pedido exato guardado, para cada video.mp4 da pasta."""
import json, sys, statistics as st
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from fabrica import analise, config, juiz, maquete, massinha, skills
pasta, saida = Path(sys.argv[1]).resolve(), Path(sys.argv[2]); c = config.carregar_canal("tiny-big-facts"); pac = skills.carregar(c, "julgamento"); linhas = []
def le(v, pedido, motor, q): 
    try: return juiz.chamar(pedido, juiz.instrucoes(motor=motor) + "\n\n" + pac.texto, juiz.VereditoMaquete if motor == "maquete" else juiz.Veredito, q)
    except config.ErroFabrica as e: return str(e)[:200]
for v in sorted(pasta.rglob("*.mp4")):
    par = v.with_suffix(".json")
    if v.name != "video.mp4" and not par.exists(): continue
    if par.exists():
        d = json.loads(par.read_text(encoding="utf-8")); c = config.carregar_canal(d["canal"]); pac = skills.carregar(c, "julgamento"); ctx = (massinha if d["canal"] == "tiny-big-facts" else maquete).CONTEXTO_JUIZ; q = v.parent / ("q-" + v.stem); imgs = juiz.quadros(v, q, d["duracao"])
        pedido, motor = juiz.montar_pedido(c, d["roteiro"], d["cenas"], [p.name for p in imgs], d["duracao"], analise.brief(d["canal"]) + "\n" + ctx, fontes=True), "maquete"
    else:
        e = v.parent / "juiz-entradas" / f"{juiz.digital(v)}.json"
        if not e.exists(): linhas.append(f"{v.parent}: sem pedido guardado"); continue
        d = json.loads(e.read_text(encoding="utf-8")); q = v.parent / "q-regua"; juiz.quadros(v, q, d["duracao"]); pedido, motor = d["pedido"], d.get("motor", "short")
    with ThreadPoolExecutor(3) as ex: vs = list(ex.map(lambda _: le(v, pedido, motor, q), range(3)))
    ns = [x.nota for x in vs if not isinstance(x, str)]; linhas.append(f"{v.parent.name}/{v.name} ({motor}): {ns} mediana {st.median(ns) if ns else None}")
    linhas += [f"   {x if isinstance(x, str) else ' | '.join(x.problemas)}" for x in vs]
    print("\n".join(l for l in linhas if not l.startswith("   ")), flush=True)
saida.write_text("\n".join(linhas) + "\n", encoding="utf-8")

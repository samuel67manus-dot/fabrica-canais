"""Gera a voz de cada cena (Kokoro am_michael, mesma do Clean Gateway) e monta o JSON de props do longo e dos cortes."""
import json, re, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
roteiro, modelo, vozes, saida = sys.argv[1:5]
from pathlib import Path
saida = Path(saida); (saida/"audio").mkdir(parents=True, exist_ok=True)
k = Kokoro(modelo, vozes)
SR = 24000
def falar(txt):
    s, sr = k.create(txt, voice="am_michael", speed=0.94, lang="en-us")
    return np.asarray(s, dtype=np.float32)
def palavras(txt, ini, dur):
    ws = txt.split(); p = [max(2, len(re.sub(r"\W", "", w))) + 1 for w in ws]; T = sum(p); t = ini; out = []
    for w, q in zip(ws, p):
        dd = dur * q / T; out.append({"t": round(t, 3), "d": round(dd*0.92, 3), "w": w}); t += dd
    return out
d = json.load(open(roteiro))
import os
PUB = os.environ.get("RENDER_PUBLIC", "")
creditos = {}
if PUB and os.path.exists(os.path.join(PUB, "fotos", "creditos.json")):
    creditos = json.load(open(os.path.join(PUB, "fotos", "creditos.json")))
def enfeitar(c):
    ic = c.get("icone")
    if ic and PUB:
        cp = "_".join(f"{ord(ch):x}" for ch in ic if ord(ch) not in (0xFE0F, 0x200D))
        if os.path.exists(os.path.join(PUB, "icones", cp + ".svg")):
            c["icone_svg"] = f"icones/{cp}.svg"
    b = c.get("imagem_busca")
    if b and b in creditos:
        c["imagem"] = creditos[b]; c["tipo"] = "foto"
    return c
cache = {}
def audio_cena(chave, txt):
    if chave not in cache:
        a = falar(txt); cache[chave] = a
    return cache[chave]
PAUSA, CAP = 0.35, 1.6   # pausa entre cenas; cartão de capítulo (s)
def montar(blocos, nome):
    # blocos: lista de (cena_dict, audio|None, dur_min)
    partes, cenas, pals, t = [np.zeros(int(0.15*SR), np.float32)], [], [], 0.15
    primeiro = True
    for c, a, dmin in blocos:
        if a is None:
            dur = dmin; partes.append(np.zeros(int(dur*SR), np.float32))
        else:
            dfala = len(a)/SR; pals += palavras(c["fala"], t, dfala)
            dur = dfala + PAUSA; partes += [a, np.zeros(int(PAUSA*SR), np.float32)]
        cc = dict(c); cc["inicio"] = 0 if primeiro else round(t, 3); cc["duracao"] = round(dur + (t if primeiro else 0), 3); primeiro = False; cenas.append(cc); t += dur
    partes.append(np.zeros(int(0.4*SR), np.float32)); t += 0.4
    sf.write(saida/"audio"/f"{nome}.wav", np.concatenate(partes), SR)
    return {"cenas": cenas, "palavras": pals, "audio": f"audio/{nome}.wav", "duracao": round(t, 3)}
# longo
blocos, caps = [], []
for i, ch in enumerate(d["capitulos"]):
    if i > 0:
        blocos.append(({"tipo": "capitulo", "numero_cap": i, "texto": ch["titulo"], "capitulo": i}, None, CAP))
    for j, c in enumerate(ch["cenas"]):
        c = enfeitar(dict(c)); c["capitulo"] = i
        blocos.append((c, audio_cena((i, j), c["fala"]), 0))
props = montar(blocos, "longo"); props["capitulos"] = [ch["titulo"] for ch in d["capitulos"]]
props["canal"] = d["canal"]; props["modo"] = "longo"; props["titulo"] = d["titulo"]
json.dump(props, open(saida/"longo.json", "w"), ensure_ascii=False)
# capítulos (para a descrição)
caps = []
for c in props["cenas"]:
    if c["tipo"] == "capitulo" or c is props["cenas"][0]:
        caps.append((c["inicio"], d["capitulos"][c.get("capitulo", 0)]["titulo"]))
# cortes
idx = {ch["titulo"]: i for i, ch in enumerate(d["capitulos"])}
for n, ct in enumerate(d["cortes"]):
    i = idx[ct["de"]]; g = enfeitar(dict(ct["gancho"])); g["tipo"] = "gancho"
    corpo = " ".join(d["capitulos"][i]["cenas"][j]["fala"] for j in ct["cenas"]).lower()
    assert g["destaque"].lower() in corpo, f"gancho do corte {ct['slug']} promete '{g['destaque']}' que o corpo nao paga"
    assert 0 not in ct["cenas"] or i != 0, "corte nao pode usar a abertura do longo"
    b = [(g, falar(g["fala"]), 0)]
    for j in ct["cenas"]:
        c = enfeitar(dict(d["capitulos"][i]["cenas"][j])); b.append((c, audio_cena((i, j), c["fala"]), 0))
    fim = {"tipo": "fim_corte", "texto": ct["final"], "fala": "The full story is in the related video."}
    b.append((fim, falar(fim["fala"]), 0))
    p = montar(b, f"corte{n+1}"); p["canal"] = d["canal"]; p["modo"] = "corte"; p["titulo"] = d["titulo"]
    json.dump(p, open(saida/f"corte{n+1}.json", "w"), ensure_ascii=False)
    print("corte", n+1, ct["slug"], p["duracao"])
print("longo", props["duracao"], "s")
for t, nome in caps: print(f"{int(t//60)}:{int(t%60):02d} {nome}")

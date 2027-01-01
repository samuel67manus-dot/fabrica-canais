"""Só do ensaio: som novo em vídeos diários que a fábrica já produziu (artefatos), com nota do juiz. Nada é publicado nem gravado no estado."""
import hashlib, json, shutil, subprocess, sys, tempfile, traceback, wave
from pathlib import Path
import numpy as np
from fabrica import analise, config, efeitos, juiz, orbita_fatos, render, skills
saida = Path(sys.argv[1]); saida.mkdir(parents=True, exist_ok=True); rel = []
def diz(x): print(x, flush=True); rel.append(x)
def ler(a):
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(a), "-f", "f32le", "-ac", "1", "-ar", "8000", "-"], capture_output=True); return np.frombuffer(r.stdout, "<f4")
def atraso(voz, mix):
    n = 1 << int(np.ceil(np.log2(len(voz) + len(mix)))); c = np.fft.irfft(np.fft.rfft(mix, n) * np.conj(np.fft.rfft(voz, n)), n); i = int(np.argmax(np.abs(c))); forca = float(abs(c[i]) / (np.linalg.norm(voz) * np.linalg.norm(mix) + 1e-9)); return (i if i < n // 2 else i - n) / 8000, round(forca, 3)

base = Path(sys.argv[2])
def caso(slug, dia, p, v, meta):
    pr = json.loads((p / "melhor-props.json").read_text()); c = config.carregar_canal(slug) | {"som": "novo"}; antigo = saida / f"{slug}-antigo.mp4"; shutil.copy(v, antigo)
    voz, mix = ler(p / "melhor-som.wav"), ler(v); diz(f"== {slug} {dia}: {meta.get('titulo')} | nota registrada {meta.get('nota_juiz')} | planos {len(pr['planos'])} | vídeo {len(mix)/8000:.2f} s | encaixe da voz {atraso(voz, mix)}")
    e = efeitos.escolher(pr); (saida / f"{slug}-escolha.json").write_text(json.dumps(e, ensure_ascii=False)); shutil.copy(p / "melhor-props.json", saida / f"{slug}-props.json"); shutil.copy(p / "melhor-som.wav", saida / f"{slug}-voz.wav")
    s = efeitos.aplicar(c, p, v, e); diz(json.dumps(s, ensure_ascii=False)); shutil.copy(v, saida / f"{slug}-novo.mp4")
    if "erro" in s: return
    h = []
    for a in (antigo, v):
        q = Path(tempfile.mkdtemp()); juiz.quadros(a, q, pr["duracao"]); h.append(hashlib.md5(b"".join(x.read_bytes() for x in sorted(q.iterdir()))).hexdigest())
    diz(f"quadros que o juiz vê iguais antes e depois: {h[0] == h[1]}")
    cenas = [{"tipo": "orbita", "inicio": x["t"], "duracao": x["d"], "texto": "", "fala": efeitos.fala_do_plano(pr, x)} for x in pr["planos"]]
    for quem, a in (("antigo", antigo), ("novo", v), ("novo", v)):
        q = Path(tempfile.mkdtemp()); imgs = juiz.quadros(a, q, pr["duracao"]); pac = skills.carregar(c, "julgamento")
        x = juiz.chamar(juiz.montar_pedido(c, meta.get("roteiro") or meta, cenas, [i.name for i in imgs], pr["duracao"], analise.brief(slug) + "\n" + orbita_fatos.CONTEXTO_JUIZ), juiz.instrucoes(motor="short") + "\n\n" + pac.texto, juiz.Veredito, q)
        diz(f"juiz, som {quem}: {x.nota} | erro de fato {x.erro_de_fato} | {' | '.join(x.problemas)}")
def tenta(f):
    try: f()
    except Exception: diz(traceback.format_exc()[-1200:])
def corte():
    t = Path(tempfile.mkdtemp()); subprocess.run(["gh", "run", "download", "52860675185", "-n", "videos-2026-12-30", "--dir", str(t)], check=True)
    p = next(m.parent for m in t.rglob("meta.json") if m.parent.name == "2026-12-30" and m.parent.parent.name == "corte-das-coisas"); shutil.copy(p / "props.json", p / "melhor-props.json"); shutil.copy(p / "narracao.wav", p / "melhor-som.wav")
    caso("corte-das-coisas", "2026-12-30", p, p / "video.mp4", json.loads((p / "meta.json").read_text()))
def tiny():
    t = Path(tempfile.mkdtemp()); subprocess.run(["gh", "run", "download", "53080400057", "-n", "videos-2027-01-01", "--dir", str(t)], check=True)
    o = next(m.parent for m in t.rglob("meta.json") if m.parent.name == "2027-01-01" and m.parent.parent.name == "tiny-big-facts"); p = Path(tempfile.mkdtemp()) / "tiny-big-facts" / "2027-01-01"; p.mkdir(parents=True)
    shutil.copy(o / "props.json", p / "melhor-props.json"); shutil.copy(o / "narracao.wav", p / "melhor-som.wav"); v = p / "video.mp4"; render.renderizar(json.loads((o / "props.json").read_text()), o / "narracao.wav", v, composicao="Orbita")
    caso("tiny-big-facts", "2027-01-01 (última volta, montada de novo)", p, v, json.loads((o / "meta.json").read_text()))
tenta(corte); tenta(tiny)
(saida / "relatorio.txt").write_text("\n".join(rel))

"""Ritmo da imagem de cada Short pronto, só para medir: não muda roteiro, nota, render nem envio.

Pergunta do teste (29/12/2026): o tempo de tela quase parada separa os Shorts que seguram o público dos que não seguram?
  python -m fabrica.ritmo medir <pasta>      <pasta>/<canal>/<dia>/video.mp4 -> uma linha por vídeo em estado/ritmo.jsonl
  python -m fabrica.ritmo comparar           cruza com a retenção de estado/fotos-<canal>.jsonl e dá o veredito
Regra escolhida antes de ver os dados: 20 vídeos ou mais; mais tempo parado tem que vir com menos retenção (correlação de
postos <= -0,4 e menos de 5% de chance de ser acaso), já descontados o canal e a duração. Não passou = tirar este arquivo e o ritmo.yml.

A medida (`_medida`, `amostras`, `parados`) vem de Cinetic Studio, tempo.py e study.py, commit 07e41b2, reduzida ao que se usa aqui.
MIT License. Copyright (c) 2026 Leonxlnx. Permission is hereby granted, free of charge, to any person obtaining a copy of this software
and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the
Software is furnished to do so, subject to the following conditions: The above copyright notice and this permission notice shall be
included in all copies or substantial portions of the Software. THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT
SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ESTADO = Path(__file__).resolve().parent.parent / "estado"
ARQ = ESTADO / "ritmo.jsonl"
LADO, POR_S, FINAL = 192, 10, 0.3   # miniatura; imagens por segundo; o fim congelado do loop fica fora
MINIMO, CORTE, ACASO = 20, -0.4, 0.05


def _medida(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """parte da tela que mudou entre duas imagens (toda, e só o miolo); ignora diferença pequena de grão"""
    mudou = np.max(np.abs(a.astype(np.int16) - b), axis=-1) > 16
    h, w = mudou.shape
    return float(mudou.mean()), float(mudou[h // 4:h - h // 4, w // 4:w - w // 4].mean())


def amostras(video: Path) -> tuple[np.ndarray, float]:
    """10 imagens por segundo, cada uma comparada com a de 200 ms antes -> (n x 2, duração)"""
    m = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration", "-of", "json", str(video)]))
    w0, h0, dur = m["streams"][0]["width"], m["streams"][0]["height"], float(m["format"]["duration"])
    w, h = (max(2, round(v * LADO / max(w0, h0))) for v in (w0, h0))
    bruto = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(video), "-an", "-vf", f"fps={POR_S},scale={w}:{h}:flags=area,format=rgb24", "-f", "rawvideo", "-"],
                           stdout=subprocess.PIPE, check=True).stdout
    q = np.frombuffer(bruto, np.uint8).reshape(-1, h, w, 3)
    return np.array([_medida(q[i - 2], q[i]) for i in range(2, len(q))]), dur


def parados(x: np.ndarray) -> list[tuple[float, float]]:
    """trechos de 0,9 s ou mais com a tela quase parada (uma mexida curta no meio não interrompe)"""
    area, miolo = x[:, 0], x[:, 1]
    calmo = (area < .035) & (miolo < .085)
    if len(calmo) > 2:
        calmo[1:-1] |= calmo[:-2] & calmo[2:] & (area[1:-1] < .065)
    pontas = np.flatnonzero(np.diff(np.r_[False, calmo, False])).reshape(-1, 2)
    return [(round(a / POR_S, 1), round((b - 1) / POR_S + .2, 1)) for a, b in pontas.tolist() if b - a >= 9]


def medir_video(video: Path) -> dict:
    x, dur = amostras(video)
    x = x[:max(1, int((dur - FINAL) * POR_S) - 2)]
    t = parados(x)
    seg = sum(b - a for a, b in t)
    return {"duracao": round(dur, 2), "parado_pct": round(100 * seg / max(.1, dur - FINAL), 1), "maior_parado_s": round(max((b - a for a, b in t), default=0), 1),
            "muda_mediana_pct": round(100 * float(np.median(x[:, 0])), 2), "muda_3s_pct": round(100 * float(x[:30, 0].mean()), 2)}


def medir(pasta: Path) -> int:
    linhas = [json.loads(l) for l in ARQ.read_text(encoding="utf-8").splitlines() if l.strip()] if ARQ.exists() else []
    vistos, novos = {l["sha"] for l in linhas}, []
    for v in sorted(pasta.glob("*/*/video.mp4")):
        canal, dia = v.parts[-3], v.parts[-2]
        if not re.fullmatch(r"[a-z0-9-]+", canal) or not re.fullmatch(r"\d{4}-\d\d-\d\d", dia):
            continue
        sha = hashlib.sha256(v.read_bytes()).hexdigest()[:16]
        if sha in vistos:
            continue
        try:
            titulo = json.loads((v.parent / "meta.json").read_text(encoding="utf-8")).get("titulo", "")
        except (OSError, ValueError, AttributeError):
            titulo = ""
        try:
            novos.append({"canal": canal, "dia": dia, "sha": sha, "titulo": titulo, **medir_video(v)})
        except (subprocess.CalledProcessError, ValueError, KeyError, IndexError) as e:
            print(f"[ritmo] {canal} {dia}: não medi ({type(e).__name__})")   # um vídeo ruim não derruba os outros
            continue
        vistos.add(sha)
    if novos:
        ARQ.parent.mkdir(parents=True, exist_ok=True)
        with ARQ.open("a", encoding="utf-8") as f:
            f.writelines(json.dumps(n, ensure_ascii=False) + "\n" for n in novos)
    print(f"[ritmo] {len(novos)} vídeos novos medidos, {len(linhas) + len(novos)} no total")
    return len(novos)


def _simples(t: str) -> str:
    return re.sub(r"\W+", "", re.sub(r"#\w+", "", t.lower()))


def pares() -> list[dict]:
    """vídeo medido + retenção mais nova. Só entra com o mesmo título e a duração que a retenção indica: assim, um vídeo
    refeito depois do envio não é confundido com o que foi ao ar."""
    ret = {}
    for f in ESTADO.glob("fotos-*.jsonl"):
        for l in f.read_text(encoding="utf-8").splitlines():
            d = json.loads(l) if l.strip() else {}
            if d.get("pct") and d.get("avd_s") and (d.get("views") or 0) >= 20:
                ret[(f.stem[6:], _simples(d["titulo"]))] = d
    out = {}
    for l in ARQ.read_text(encoding="utf-8").splitlines() if ARQ.exists() else []:
        r = json.loads(l) if l.strip() else {}
        d = ret.get((r.get("canal"), _simples(r.get("titulo", ""))))
        # avd_s vem arredondado para segundo inteiro: a duração indicada tem essa folga
        if d and r["titulo"] and abs(d["avd_s"] - r["duracao"] * d["pct"] / 100) <= 1.0:
            out[d["id"]] = {**r, "pct": d["pct"]}
    return list(out.values())


def _postos(v: np.ndarray) -> np.ndarray:
    return np.array([(np.sum(v < x) + np.sum(v <= x) - 1) / 2 for x in v])


def veredito(ps: list[dict]) -> tuple[str, str]:
    n = len(ps)
    if n < MINIMO:
        return "esperar", f"{n} vídeos com retenção e ritmo, mínimo {MINIMO}"
    canais = sorted({p["canal"] for p in ps})
    base = np.array([[float(p["canal"] == c) for c in canais] + [p["duracao"] - 40] for p in ps])
    def resto(v):
        return v - base @ np.linalg.lstsq(base, v, rcond=None)[0]
    x, y = resto(_postos(np.array([p["parado_pct"] for p in ps], float))), resto(_postos(np.array([p["pct"] for p in ps], float)))
    if np.std(x) < 1e-6 or np.std(y) < 1e-6:
        return "descartar", "os vídeos não variam o bastante"
    r = float(np.corrcoef(x, y)[0, 1])
    s = np.random.default_rng(29)
    acaso = float(np.mean([np.corrcoef(s.permutation(x), y)[0, 1] <= r for _ in range(4000)]))
    return ("separa" if r <= CORTE and acaso < ACASO else "descartar"), f"{n} vídeos, correlação {r:+.2f} (precisa {CORTE}), chance de acaso {acaso:.1%}"


if __name__ == "__main__":
    if sys.argv[1:2] == ["medir"] and len(sys.argv) == 3:
        medir(Path(sys.argv[2]))
    elif sys.argv[1:] == ["comparar"]:
        v, porque = veredito(pares())
        print(f"[ritmo] {v}: {porque}")
    else:
        sys.exit(__doc__.split("\n\nA medida")[0])

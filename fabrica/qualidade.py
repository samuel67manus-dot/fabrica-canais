"""Checagens em código do vídeo pronto e nota de potencial de retenção (heurística, não promessa)."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from .voz import ffprobe_json

CONGELADO_MAX = 2.5   # segundos de imagem quase igual antes de reprovar (o fundo vivo se mexe sempre)
DURACAO_MINIMA = 20.0  # segundos. Era 61 (TikTok Creator Rewards só paga > 1 min), mas o programa pede
# 10 mil seguidores e os Shorts de 62-74 s seguravam só 19-40 s (dados de 19/12): agora cada canal diz o
# seu mínimo em `duracao_minima` e o alvo curto vem de `duracao_alvo`.
ALVO_PADRAO = (30, 45)


def minimo_do_canal(canal: dict) -> float:
    return float(canal.get("duracao_minima", DURACAO_MINIMA))

GATILHOS = re.compile(
    r"\d|\?|never|nobody|impossible|secret|actually|wrong|why|how|nunca|ninguém|impossível|segredo|"
    r"na verdade|errado|por que|como|você",
    re.I,
)


def checar_video(video: Path, duracao_esperada: float, alvo: list[int], minimo: float = DURACAO_MINIMA, voz: Path | None = None) -> list[str]:
    """`voz`: a narração sozinha. Com música o silêncio se mede nela: no vídeo pronto a trilha tapa o buraco (02/01/2027)."""
    erros: list[str] = []
    info = ffprobe_json(video)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"]["duration"])
    if not v or (v["width"], v["height"]) != (1080, 1920):
        erros.append("vídeo não está em 1080x1920")
    if not a:
        erros.append("vídeo sem áudio")
    if abs(dur - duracao_esperada) > 1.5:
        erros.append(f"duração {dur:.1f} s diferente da esperada {duracao_esperada:.1f} s")
    if dur < minimo:
        erros.append(f"{dur:.1f} s: abaixo do mínimo do canal ({minimo:.0f} s)")
    if dur > 179:
        erros.append("mais de 3 min: não conta como Short")
    if not alvo[0] * 0.8 <= dur <= alvo[1] * 1.25:
        erros.append(f"duração {dur:.0f} s fora do alvo {alvo[0]}-{alvo[1]} s")
    # tela preta parada (erro de render) e silêncio longo (erro de voz)
    r = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(video), "-vf",
         f"blackdetect=d=0.7:pix_th=0.06,freezedetect=n=0.001:d={CONGELADO_MAX}",
         "-af", "silencedetect=n=-45dB:d=1.6", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    if "black_start" in r.stderr:
        erros.append("trecho de tela preta")
    # QA da claude-animated-shorts: a câmera nunca fica parada; imagem igual por mais de 2,5 s reprova
    congelados = re.findall(r"freeze_duration: ([\d.]+)", r.stderr)
    if congelados:
        erros.append(f"imagem parada por {max(float(x) for x in congelados):.1f} s (máx. {CONGELADO_MAX} s)")
    if voz and Path(voz).exists():
        r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(voz), "-af", "silencedetect=n=-45dB:d=1.6", "-f", "null", "-"],
                           capture_output=True, text=True)
        m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", r.stderr)
        fim_voz = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else dur
        # só o silêncio que vai até o fim é o respiro da última frase
        silencios = [d for fim, d in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", r.stderr) if float(fim) < fim_voz - 0.3]
    else:  # sem a narração à parte (série, com silêncio de propósito, e vídeo feito fora): a regra de sempre
        silencios = re.findall(r"silence_duration: ([\d.]+)", r.stderr)[:-1]
    if any(float(d) > 1.6 for d in silencios):
        erros.append("silêncio longo no meio do vídeo")
    return erros


def nota_retencao(roteiro: dict, cenas: list[dict], duracao: float, alvo=None, gancho_max: float = 3.2) -> tuple[float, list[str]]:
    """Nota 0-10 com motivos. Regras tiradas do que segura Shorts: gancho rápido, cortes frequentes,
    duração curta, final que volta ao começo. Abaixo de 6 a fábrica reescreve o roteiro uma vez."""
    pontos, motivos = 0.0, []
    g = cenas[0] if cenas else None
    if g and g["duracao"] <= gancho_max:
        pontos += 2
    else:
        motivos.append(f"gancho passa de {gancho_max:.0f} s")
    if g and GATILHOS.search(g.get("fala", "") + " " + g.get("texto", "")):
        pontos += 1.5
    else:
        motivos.append("gancho sem número, pergunta ou contradição")
    medias = [c["duracao"] for c in cenas[1:-1]] or [99]
    media = sum(medias) / len(medias)
    if media <= 5.5:
        pontos += 2
    else:
        motivos.append(f"cenas longas (média {media:.1f} s)")
    if max(medias) <= 8:
        pontos += 1
    else:
        motivos.append("alguma cena passa de 8 s parada")
    lo, hi = alvo or ALVO_PADRAO
    if lo * 0.9 <= duracao <= hi * 1.1:
        pontos += 1.5
    else:
        motivos.append(f"duração {duracao:.0f} s fora do alvo {lo}-{hi} s (Short curto segura mais e dá loop)")
    tipos = {c["tipo"] for c in cenas}
    if len(tipos) >= 4:
        pontos += 1
    else:
        motivos.append("pouca variedade de animações")
    if "revelacao" in tipos:
        pontos += 0.5
    else:
        motivos.append("sem cena de virada")
    t = roteiro.get("titulo", "")
    if 15 <= len(t) <= 60:
        pontos += 0.5
    else:
        motivos.append("título fora de 15 a 60 caracteres")
    return round(pontos, 1), motivos

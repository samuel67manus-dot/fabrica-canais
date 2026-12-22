"""Monta as props e renderiza o Short no Remotion (headless), depois normaliza o volume."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

from .config import RAIZ, ErroFabrica

PASTA_RENDER = RAIZ / "render"


CREDITO_LOTTIE = "Animated emoji: Noto Emoji Animation (Google), CC BY 4.0."


def lottie_do_emoji(icone: str | None) -> str | None:
    """Emoji animado do Noto (Google, CC BY 4.0) para o objeto da cena: baixa uma vez para render/public/lottie
    e devolve o caminho dentro de public/. Sem versão animada (ou sem rede): None, fica o emoji parado."""
    if not icone or os.environ.get("FABRICA_SEM_LOTTIE"):
        return None
    cp = "_".join(f"{ord(ch):x}" for ch in icone if ord(ch) not in (0xFE0F, 0x200D))
    if not cp:
        return None
    pasta = PASTA_RENDER / "public" / "lottie"
    pasta.mkdir(parents=True, exist_ok=True)
    arq, falta = pasta / f"{cp}.json", pasta / f"{cp}.sem"
    if arq.exists():
        return f"lottie/{cp}.json"
    if falta.exists():
        return None
    try:
        import requests

        r = requests.get(f"https://fonts.gstatic.com/s/e/notoemoji/latest/{cp}/lottie.json", timeout=15)
        if r.status_code == 200 and r.text.lstrip().startswith("{"):
            json.loads(r.text)
            arq.write_text(r.text, encoding="utf-8")
            return f"lottie/{cp}.json"
        if r.status_code == 404:
            falta.write_text("", encoding="utf-8")
    except Exception:
        pass
    return None


def montar_props(canal: dict, cenas: list[dict], palavras: list[dict], audio_nome: str, duracao: float) -> dict:
    campos = ("tipo", "texto", "destaque", "numero", "a", "b", "itens", "icone", "inicio", "duracao",
              "paises", "pino", "barras", "serie", "humor", "plateia")
    saida = []
    for c in cenas:
        item = {k: c[k] for k in campos if c.get(k) not in (None, "", [])}
        lot = lottie_do_emoji(c.get("icone"))
        if lot:
            item["lottie"] = lot
        saida.append(item)
    return {
        "canal": {
            "nome": canal["nome"],
            "handle": canal["handle"],
            "cta": canal["cta"],
            "paleta": canal["paleta"],
            "mascote": bool(canal.get("mascote")),
            "visual": canal.get("visual") or {},
        },
        "cenas": saida,
        "palavras": palavras,
        "audio": audio_nome,
        "duracao": duracao,
        "musica": canal.get("musica") or None,
    }


def renderizar(props: dict, wav: Path, destino: Path, rascunho: bool = False, composicao: str = "Short") -> Path:
    """Copia o áudio para render/public, roda o Remotion e devolve o MP4 final (com loudnorm)."""
    destino = Path(destino).resolve()  # o Remotion roda dentro de render/, então caminhos relativos quebram
    publico = PASTA_RENDER / "public"
    publico.mkdir(exist_ok=True)
    nome_audio = f"narracao-{destino.parent.parent.name}-{destino.parent.name}.wav"
    shutil.copy(wav, publico / nome_audio)
    props = {**props, "audio": nome_audio}
    if props.get("musica") and not (publico / props["musica"]["arquivo"]).exists():
        raise ErroFabrica(f"música {props['musica']['arquivo']} não está em render/public")
    arq_props = destino.with_name("props.json")
    arq_props.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")
    bruto = destino.with_name("bruto.mp4")
    cmd = [
        "npx", "remotion", "render", "src/index.ts", composicao, str(bruto),
        f"--props={arq_props}", "--codec=h264", "--crf=20", "--audio-bitrate=192k",
        f"--concurrency={os.environ.get('FABRICA_CONCORRENCIA', '100%')}", "--log=error",
    ]
    if os.environ.get("FABRICA_CHROME"):
        cmd.append(f"--browser-executable={os.environ['FABRICA_CHROME']}")
    if rascunho:
        cmd += ["--scale=0.5", "--frames=0-89"]
    r = subprocess.run(cmd, cwd=PASTA_RENDER, capture_output=True, text=True)
    if r.returncode != 0 and any(c.get("lottie") for c in props.get("cenas", [])):
        # o emoji animado é extra: se o render quebrar com ele, refaz com o emoji parado (o dia não fica sem vídeo)
        print("[render] falhou com emoji animado; refaço com o emoji parado: " + (r.stderr or r.stdout)[-300:], flush=True)
        props = {**props, "cenas": [{k: v for k, v in c.items() if k != "lottie"} for c in props["cenas"]]}
        arq_props.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")
        r = subprocess.run(cmd, cwd=PASTA_RENDER, capture_output=True, text=True)
    try:
        (publico / nome_audio).unlink()
    except FileNotFoundError:
        pass
    if r.returncode != 0:
        raise ErroFabrica("render falhou: " + (r.stderr or r.stdout)[-600:])
    # volume padrão de Shorts (-14 LUFS) e faststart para o upload
    r = subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(bruto), "-c:v", "copy",
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", str(destino)],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        raise ErroFabrica("ffmpeg (volume) falhou: " + r.stderr[-400:])
    bruto.unlink(missing_ok=True)
    return destino


def capa(video: Path, segundo: float, destino: Path) -> Path:
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-ss", f"{segundo:.2f}", "-i", str(video), "-frames:v", "1", "-q:v", "2", str(destino)],
        check=True,
    )
    return destino

"""Envio para o TikTok pela Content Posting API.

modo inbox: o vídeo cai nos rascunhos do app (escopo video.upload); você toca em Publicar.
modo direto: posta sozinho (escopo video.publish). Até o app passar pela auditoria do TikTok,
posts diretos só podem sair como "só eu" (SELF_ONLY); a fábrica usa o que o criador permitir.
O TikTok não tem agendamento pela API: o workflow das 18:50 posta na hora.
"""
from __future__ import annotations

import math
from pathlib import Path

import requests

from . import central
from .config import ErroFabrica
from .roteiro import hashtags_txt

API = "https://open.tiktokapis.com/v2"
PEDACO = 10 * 1024 * 1024


def _post(caminho: str, tok: str, corpo: dict) -> dict:
    r = requests.post(f"{API}{caminho}", json=corpo, timeout=60,
                      headers={"authorization": f"Bearer {tok}", "content-type": "application/json; charset=UTF-8"})
    dados = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
    erro = (dados.get("error") or {}).get("code", "")
    if r.status_code != 200 or (erro and erro != "ok"):
        raise ErroFabrica(f"TikTok {caminho} HTTP {r.status_code} {erro}")
    return dados.get("data", {})


def _info_fonte(tamanho: int) -> dict:
    pedaco = tamanho if tamanho <= PEDACO else PEDACO
    total = max(1, math.floor(tamanho / pedaco))
    return {"source": "FILE_UPLOAD", "video_size": tamanho, "chunk_size": pedaco, "total_chunk_count": total}


def _subir(url: str, video: Path, info: dict) -> None:
    tamanho, pedaco, total = info["video_size"], info["chunk_size"], info["total_chunk_count"]
    with video.open("rb") as f:
        for i in range(total):
            ini = i * pedaco
            fim = tamanho - 1 if i == total - 1 else ini + pedaco - 1  # o último pedaço leva o resto
            f.seek(ini)
            bloco = f.read(fim - ini + 1)
            r = requests.put(url, data=bloco, timeout=300, headers={
                "content-type": "video/mp4",
                "content-length": str(len(bloco)),
                "content-range": f"bytes {ini}-{fim}/{tamanho}",
            })
            if r.status_code not in (200, 201, 206):
                raise ErroFabrica(f"TikTok upload pedaço {i + 1}/{total} HTTP {r.status_code}")


def legenda(canal: dict, meta: dict) -> str:
    """Legenda pronta: frase de busca com a palavra-chave + 3 a 5 hashtags de nicho + aviso de voz sintética
    (skills tiktok-script e hashtag-strategy). No modo inbox a API não leva legenda: ela fica no estado e no
    log para colar no app ao publicar o rascunho."""
    base = (meta.get("legenda_tiktok") or meta["titulo"]).strip()
    return " ".join(x for x in (base, hashtags_txt(meta, 5), canal.get("rodape", ""),
                                (canal.get("musica") or {}).get("credito", "")) if x)[:2200]


def enviar(canal: dict, video: Path, meta: dict) -> dict:
    tok = central.token("tiktok", canal["slug"])["access_token"]
    info = _info_fonte(video.stat().st_size)
    modo = canal["tiktok"].get("modo", "inbox")
    if modo == "direto":
        criador = _post("/post/publish/creator_info/query/", tok, {})
        niveis = criador.get("privacy_level_options") or ["SELF_ONLY"]
        if "PUBLIC_TO_EVERYONE" not in niveis:
            # 19/12: os 16 vídeos do TikTok ficaram com 0 view porque app não auditado só posta "só eu"
            # (doc oficial do Content Posting API). Postar privado é pior que não postar: para e avisa.
            raise ErroFabrica("TikTok: este app ainda não pode postar público (sem auditoria); use modo inbox "
                              "e publique pelo app, ou peça a auditoria")
        nivel = "PUBLIC_TO_EVERYONE"
        dados = _post("/post/publish/video/init/", tok, {
            "post_info": {
                "title": legenda(canal, meta),
                "privacy_level": nivel,
                "disable_comment": False,
                "disable_duet": False,
                "disable_stitch": False,
                "is_aigc": True,
            },
            "source_info": info,
        })
    else:
        nivel = "rascunho"
        dados = _post("/post/publish/inbox/video/init/", tok, {"source_info": info})
    _subir(dados["upload_url"], video, info)
    return {"publish_id": dados.get("publish_id"), "modo": modo, "privacidade": nivel, "legenda": legenda(canal, meta)}

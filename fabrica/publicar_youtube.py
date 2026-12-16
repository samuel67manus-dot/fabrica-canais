"""Envio para o YouTube pela API oficial (upload retomável), já agendado com publishAt.

Custo de cota: ~1.600 unidades por upload (a cota grátis padrão é 10.000 por dia).
Enquanto o projeto do Google não passar pela auditoria da API do YouTube, todo vídeo enviado
pela API fica privado. A fábrica detecta isso e avisa em vez de fingir que agendou.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import requests

from . import central
from .config import ErroFabrica

API = "https://www.googleapis.com/youtube/v3"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3/videos"
PEDACO = 8 * 1024 * 1024


def _canal_do_token(tok: str) -> str:
    r = requests.get(f"{API}/channels", params={"part": "id", "mine": "true"},
                     headers={"authorization": f"Bearer {tok}"}, timeout=30)
    if r.status_code != 200:
        raise ErroFabrica(f"YouTube channels HTTP {r.status_code}")
    itens = r.json().get("items") or []
    return itens[0]["id"] if itens else ""


def corpo(canal: dict, meta: dict, quando: datetime) -> dict:
    yt = canal["youtube"]
    descricao = meta["descricao"].strip()
    if meta.get("fontes"):
        descricao += "\n\nSources:\n" + "\n".join(meta["fontes"][:5])
    for extra in (canal.get("rodape"), (canal.get("musica") or {}).get("credito")):
        if extra:
            descricao += "\n" + extra
    return {
        "snippet": {
            "title": meta["titulo"][:100],
            "description": descricao[:4900],
            "tags": [t for t in meta.get("tags", []) if len(t) < 40][:15],
            "categoryId": yt.get("categoria", "27"),
            "defaultLanguage": canal["idioma"],
            "defaultAudioLanguage": yt.get("idioma_audio", canal["idioma"]),
        },
        "status": {
            "privacyStatus": "private",
            "publishAt": quando.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z"),
            "selfDeclaredMadeForKids": False,
            "containsSyntheticMedia": bool(yt.get("conteudo_sintetico", False)),
        },
    }


def enviar(canal: dict, video: Path, meta: dict, quando: datetime) -> dict:
    esperado = canal["youtube"].get("channel_id")
    if not esperado:
        raise ErroFabrica(f"{canal['slug']}: youtube.channel_id vazio no yaml")
    tok = central.token("youtube", canal["slug"])["access_token"]
    # trava de segurança: o token precisa ser do canal certo
    real = _canal_do_token(tok)
    if real != esperado:
        raise ErroFabrica(f"token da central é do canal {real or '?'}, esperado {esperado}; nada foi enviado")
    tamanho = video.stat().st_size
    ini = requests.post(
        UPLOAD,
        params={"uploadType": "resumable", "part": "snippet,status"},
        headers={
            "authorization": f"Bearer {tok}",
            "content-type": "application/json; charset=UTF-8",
            "x-upload-content-type": "video/mp4",
            "x-upload-content-length": str(tamanho),
        },
        data=json.dumps(corpo(canal, meta, quando)),
        timeout=60,
    )
    if ini.status_code != 200 or "location" not in ini.headers:
        raise ErroFabrica(f"YouTube upload (início) HTTP {ini.status_code}: {ini.text[:200]}")
    url = ini.headers["location"]
    resp = None
    with video.open("rb") as f:
        enviado = 0
        while enviado < tamanho:
            bloco = f.read(PEDACO)
            fim = enviado + len(bloco) - 1
            resp = requests.put(url, data=bloco, timeout=300, headers={
                "content-length": str(len(bloco)),
                "content-range": f"bytes {enviado}-{fim}/{tamanho}",
            })
            if resp.status_code in (200, 201):
                break
            if resp.status_code != 308:
                raise ErroFabrica(f"YouTube upload HTTP {resp.status_code}: {resp.text[:200]}")
            faixa = resp.headers.get("range", f"bytes=0-{fim}")
            enviado = int(faixa.split("-")[-1]) + 1
            f.seek(enviado)
    if resp is None or resp.status_code not in (200, 201):
        raise ErroFabrica("YouTube upload terminou sem confirmação")
    dados = resp.json()
    st = dados.get("status", {})
    agendado = bool(st.get("publishAt"))
    return {
        "id": dados.get("id"),
        "url": f"https://youtube.com/shorts/{dados.get('id')}",
        "agendado_para": st.get("publishAt"),
        "privado_por_falta_de_auditoria": not agendado,
    }

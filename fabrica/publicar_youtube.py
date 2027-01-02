"""Envio para o YouTube pela API oficial (upload retomável), já agendado com publishAt.

Cota: cada upload gasta 1 unidade do balde "Video Uploads" (100 por dia, sobra para 3 canais).
Segundo a documentação do videos.insert (lida em 16/12/2026), vídeos de projetos não verificados
não ficam mais presos no modo privado. Mesmo assim, se o YouTube devolver o vídeo sem horário de
publicação, a fábrica avisa em vez de fingir que agendou.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import requests

from . import central
from .config import ErroFabrica
from .roteiro import HASHTAGS_GENERICAS, _sem_acento, hashtags_txt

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


def tags_youtube(meta: dict) -> list[str]:
    """1ª tag = a palavra-chave exata (skill youtube-publishing-and-metadata); sem genéricas, sem repetir."""
    vistos, out = set(), []
    for t in [meta.get("palavra_chave", "")] + list(meta.get("tags", [])):
        t = (t or "").strip().lstrip("#")
        if t and len(t) < 40 and t.lower() not in vistos and _sem_acento(t).replace(" ", "") not in HASHTAGS_GENERICAS:
            vistos.add(t.lower())
            out.append(t)
    return out[:15]


def corpo(canal: dict, meta: dict, quando: datetime) -> dict:
    yt = canal["youtube"]
    descricao = meta["descricao"].strip()
    tags_h = hashtags_txt(meta, 3)  # o YouTube mostra até 3 hashtags acima do título; só de nicho
    if tags_h:
        descricao += "\n\n" + tags_h
    if meta.get("fontes"):
        descricao += f"\n\n{'Fontes' if canal['idioma'].lower().startswith('pt') else 'Sources'}:\n" + "\n".join(meta["fontes"][:24 if meta.get("longo") else 5])  # o longo cita 2 por lenda
    from .render import CREDITO_LOTTIE

    lottie = CREDITO_LOTTIE if meta.get("emoji_animado") else None
    for extra in (canal.get("rodape"), (canal.get("musica") or {}).get("credito"), lottie, *(meta.get("creditos") or [])):
        if extra:
            descricao += "\n" + extra
    return {
        "snippet": {
            "title": meta["titulo"][:100],
            "description": descricao[:4900],
            "tags": tags_youtube(meta),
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
    tok = central.token("youtube", canal.get("segundo_de") or canal["slug"])["access_token"]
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
        "url": f"https://youtube.com/{'watch?v=' if meta.get('longo') else 'shorts/'}{dados.get('id')}",
        "agendado_para": st.get("publishAt"),
        "ficou_sem_agendamento": not agendado,
    }


def enviar_capa(canal: dict, video_id: str, jpg: Path) -> bool:
    """Miniatura personalizada (vídeo longo). O YouTube recusa (403) em canal sem verificação por telefone:
    devolve False e o vídeo fica com o quadro que o YouTube escolher."""
    tok = central.token("youtube", canal["slug"])["access_token"]
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/thumbnails/set", params={"videoId": video_id},
                      headers={"authorization": f"Bearer {tok}", "content-type": "image/jpeg"}, data=jpg.read_bytes(), timeout=120)
    if r.status_code != 200:
        print(f"[youtube] miniatura recusada: HTTP {r.status_code} {r.text[:200]}", flush=True)
    return r.status_code == 200

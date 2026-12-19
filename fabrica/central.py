"""Conversa com a central de métricas na Cloudflare: lê o resumo e pede tokens curtos de acesso.

Os tokens permanentes (refresh) ficam só no banco da central. A fábrica recebe apenas um
access token que vence em ~1 h, e só se mandar o segredo FABRICA_SEGREDO.
"""
from __future__ import annotations

import os

import requests

from .config import ErroFabrica

BASE = os.environ.get("CENTRAL_URL", "https://central-canais.canaisdark.workers.dev")


def resumo() -> dict:
    try:
        # a central só entrega o resumo a quem manda o segredo (rota fechada ao público)
        seg = os.environ.get("FABRICA_SEGREDO", "")
        cab = {"authorization": f"Bearer {seg}"} if len(seg) >= 32 else {}
        r = requests.get(f"{BASE}/api/resumo", headers=cab, timeout=30)
    except requests.RequestException as e:
        raise ErroFabrica(f"central /api/resumo sem conexão ({type(e).__name__})") from e
    if r.status_code != 200:
        raise ErroFabrica(f"central /api/resumo respondeu HTTP {r.status_code}")
    return r.json()


def _cab() -> dict:
    segredo = os.environ.get("FABRICA_SEGREDO", "")
    if len(segredo) < 32:
        raise ErroFabrica("FABRICA_SEGREDO ausente ou curto")
    return {"authorization": f"Bearer {segredo}"}


def _erro(r, rota: str) -> ErroFabrica:
    try:
        motivo = r.json().get("erro", "")
    except ValueError:
        motivo = ""
    return ErroFabrica(f"central {rota} HTTP {r.status_code} {motivo}".strip())


def roteiro_pronto(canal: str, dia: str) -> dict | None:
    """Roteiro que a rotina do Claude Duet deixou na central para o canal e o dia (ou None)."""
    if len(os.environ.get("FABRICA_SEGREDO", "")) < 32:
        return None
    r = requests.get(f"{BASE}/api/roteiro", params={"canal": canal, "dia": dia}, headers=_cab(), timeout=30)
    if r.status_code == 404:
        return None
    if r.status_code != 200:
        raise _erro(r, "/api/roteiro")
    return r.json()


def marcar_roteiro(canal: str, dia: str, status: str, motivo: str = "") -> None:
    """Conta à central (e à rotina do dia seguinte) se o roteiro foi usado ou reprovado e por quê."""
    if len(os.environ.get("FABRICA_SEGREDO", "")) < 32:
        return
    r = requests.post(f"{BASE}/api/roteiro/status", headers=_cab(), timeout=30,
                      json={"canal": canal, "dia": dia, "status": status, "motivo": motivo[:500]})
    if r.status_code != 200:
        raise _erro(r, "/api/roteiro/status")


def token(plataforma: str, canal: str) -> dict:
    r = requests.post(
        f"{BASE}/api/token",
        json={"plataforma": plataforma, "canal": canal},
        headers=_cab(),
        timeout=30,
    )
    if r.status_code != 200:
        raise _erro(r, "/api/token")
    dados = r.json()
    if not dados.get("access_token"):
        raise ErroFabrica("central não devolveu access_token")
    return dados

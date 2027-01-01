"""Memória da fábrica em JSON versionado no próprio repositório (o workflow faz commit)."""
from __future__ import annotations

import json
from pathlib import Path

from .config import ESTADO, irmaos

ARQ = ESTADO / "publicados.json"


def ler() -> dict:
    if not ARQ.exists():
        return {}
    return json.loads(ARQ.read_text(encoding="utf-8") or "{}")


def gravar(dados: dict) -> None:
    ARQ.parent.mkdir(parents=True, exist_ok=True)
    tmp = ARQ.with_suffix(".tmp")
    tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    tmp.replace(ARQ)


def registro(slug: str, dia: str) -> dict:
    return ler().get(slug, {}).get(dia, {})


def atualizar(slug: str, dia: str, **campos) -> dict:
    dados = ler()
    reg = dados.setdefault(slug, {}).setdefault(dia, {})
    reg.update(campos)
    gravar(dados)
    return reg


def pautas_usadas(slug: str) -> set[str]:
    dados = ler()   # a fila do segundo vídeo do dia conta junto: é o mesmo canal
    return {r.get("pauta", "").strip().lower() for s in {slug, *irmaos(slug)} for r in dados.get(s, {}).values() if r.get("pauta")}


def ritmo_voz(slug: str) -> float | None:
    """Palavras por segundo medidas na narração deste canal (média móvel), ou None se nunca mediu."""
    arq = ESTADO / "ritmo_voz.json"
    if not arq.exists():
        return None
    return json.loads(arq.read_text(encoding="utf-8")).get(slug)


def guardar_ritmo_voz(slug: str, pps: float) -> float:
    arq = ESTADO / "ritmo_voz.json"
    dados = json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}
    antes = dados.get(slug)
    dados[slug] = round(pps if antes is None else 0.5 * antes + 0.5 * pps, 3)
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(json.dumps(dados, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    return dados[slug]

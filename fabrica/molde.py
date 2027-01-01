"""Repetições para variar: música, começo de título e cenário de abertura, no canal e entre canais.

Só conta em código, sem IA e sem número de audiência. Entra no relatório de segunda e avisa; não segura vídeo.
"""
from __future__ import annotations

import re
from collections import Counter

from . import estado
from .config import carregar_canal
from .pauta import FEITOS

JANELA = 10   # últimos vídeos do canal
LIMITE = 0.6  # a partir daqui o traço repetido aparece na grade do canal


def _ultimos(slug: str) -> list[dict]:
    regs = estado.ler().get(slug, {})
    return [r for _, r in sorted(regs.items(), reverse=True) if r.get("status") in FEITOS and r.get("titulo")][:JANELA]


def _comeco(titulo: str) -> str:
    return " ".join(re.findall(r"[\w'’]+", titulo.lower())[:2])


def trilhas(slugs: list[str]) -> dict[str, list[str]]:
    """Arquivo de música -> canais que o usam, só quando é mais de um."""
    por = {}
    for s in slugs:
        arq = (carregar_canal(s).get("musica") or {}).get("arquivo")
        if arq:
            por.setdefault(arq, []).append(s)
    return {a: c for a, c in por.items() if len(c) > 1}


def repetido(valores: list[str]) -> tuple[str, int] | None:
    """O valor mais comum, se ele passa do limite numa amostra de 5 ou mais."""
    vs = [v for v in valores if v]
    if len(vs) < 5:
        return None
    v, n = Counter(vs).most_common(1)[0]
    return (v, n) if n / len(vs) >= LIMITE else None


def sinais(slugs: list[str]) -> list[str]:
    nome = {s: carregar_canal(s)["nome"] for s in slugs}
    out = [f"- Mesma música em {len(c)} canais ({', '.join(nome[s] for s in c)}): {a}. Cada canal precisa da sua."
           for a, c in trilhas(slugs).items()]
    for s in slugs:
        regs = _ultimos(s)
        if x := repetido([_comeco(r["titulo"]) for r in regs]):
            out.append(f"- {nome[s]}: {x[1]} dos últimos {len(regs)} títulos começam com \"{x[0]}\".")
        if x := repetido([r.get("abre_em") or "" for r in regs]):
            out.append(f"- {nome[s]}: {x[1]} dos últimos {len(regs)} vídeos abrem no mesmo cenário ({x[0]}).")
    return out

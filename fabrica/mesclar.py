"""Junta o estado desta rodada com o que outra rodada já gravou na main (19/12: duas rodadas mexeram em
estado/publicados.json ao mesmo tempo, o rebase deu conflito e os ids dos Shorts agendados se perderam).

Uso: python -m fabrica.mesclar <pasta com a cópia do estado e das pautas desta rodada> [<pasta com o estado do começo da rodada>]
Roda com a main já atualizada (git reset --hard origin/main). O desta rodada vence chave a chave. Com a 2ª pasta (duas faixas
ao mesmo tempo, fabrica/faixas.py), só entra o que esta rodada mudou desde o começo: o resto fica como a main está."""
from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def fundir(base, nosso):
    if isinstance(base, dict) and isinstance(nosso, dict):
        out = dict(base)
        for k, v in nosso.items():
            out[k] = fundir(base.get(k), v) if k in base else v
        return out
    return nosso


_NADA = object()


def fundir_mudado(base, nosso, inicio):
    """como fundir, mas o valor que esta rodada não mudou não volta por cima do que outra faixa gravou"""
    if nosso == inicio:
        return base
    if isinstance(base, dict) and isinstance(nosso, dict):
        ini = inicio if isinstance(inicio, dict) else {}
        out = dict(base)
        for k, v in nosso.items():
            if k in base:
                out[k] = fundir_mudado(base[k], v, ini.get(k, _NADA))
            elif v != ini.get(k, _NADA):
                out[k] = v
        return out
    return nosso


def linhas_unicas(base: str, nosso: str) -> str:
    vistas, out = set(), []
    for l in base.splitlines() + nosso.splitlines():
        if l.strip() and l not in vistas:
            vistas.add(l)
            out.append(l)
    return "\n".join(out) + "\n"


def mesclar(copia: Path, inicio: Path | None = None) -> list[str]:
    mudou = []
    for arq in sorted(copia.rglob("*")):
        if not arq.is_file():
            continue
        rel = arq.relative_to(copia)
        destino = RAIZ / rel
        nosso = arq.read_text(encoding="utf-8")
        antes = (inicio / rel).read_text(encoding="utf-8") if inicio and (inicio / rel).is_file() else None
        if antes == nosso:
            continue  # esta faixa não mexeu neste arquivo
        if destino.exists():
            base = destino.read_text(encoding="utf-8")
            if base == nosso:
                continue
            if arq.suffix == ".json":
                try:
                    b, n = json.loads(base or "{}"), json.loads(nosso or "{}")
                    texto = json.dumps(fundir(b, n) if antes is None else fundir_mudado(b, n, json.loads(antes or "{}")),
                                       ensure_ascii=False, indent=2, sort_keys=rel.name == "publicados.json")
                except json.JSONDecodeError:
                    texto = nosso
            else:  # .jsonl e pautas .txt: uma entrada por linha
                texto = linhas_unicas(base, nosso)
        else:
            texto = nosso
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto, encoding="utf-8")
        mudou.append(str(rel))
    return mudou


if __name__ == "__main__":
    for r in mesclar(*map(Path, sys.argv[1:3])):
        print(f"[mesclar] {r}")

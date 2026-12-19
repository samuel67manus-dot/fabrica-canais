"""Junta o estado desta rodada com o que outra rodada já gravou na main (19/12: duas rodadas mexeram em
estado/publicados.json ao mesmo tempo, o rebase deu conflito e os ids dos Shorts agendados se perderam).

Uso: python -m fabrica.mesclar <pasta com a cópia do estado e das pautas desta rodada>
Roda com a main já atualizada (git reset --hard origin/main). O desta rodada vence chave a chave."""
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


def linhas_unicas(base: str, nosso: str) -> str:
    vistas, out = set(), []
    for l in base.splitlines() + nosso.splitlines():
        if l.strip() and l not in vistas:
            vistas.add(l)
            out.append(l)
    return "\n".join(out) + "\n"


def mesclar(copia: Path) -> list[str]:
    mudou = []
    for arq in sorted(copia.rglob("*")):
        if not arq.is_file():
            continue
        rel = arq.relative_to(copia)
        destino = RAIZ / rel
        nosso = arq.read_text(encoding="utf-8")
        if destino.exists():
            base = destino.read_text(encoding="utf-8")
            if base == nosso:
                continue
            if arq.suffix == ".json":
                try:
                    texto = json.dumps(fundir(json.loads(base or "{}"), json.loads(nosso or "{}")),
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
    for r in mesclar(Path(sys.argv[1])):
        print(f"[mesclar] {r}")

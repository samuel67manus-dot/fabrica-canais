"""Divide a rodada em faixas, uma máquina do GitHub para cada (30/12/2026).

A massinha leva uns 25 min de render por volta: na fila dos outros canais ela comeria o tempo deles. O canal com
`motor_25d: motor: massinha` ganha a própria faixa, com as 5 horas só para ele. Sem canal na massinha, sai uma faixa só,
igual à rodada de sempre (mesma fila, mesmo nome de artefato).

  python -m fabrica.faixas CMD CANAL DIA EVENTO   ->  faixas=[{canal, grupo, prefixo, varias, propria}] no $GITHUB_OUTPUT
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date

from .config import canais_cadastrados, carregar_canal, todos_canais
from .plano import precisa

DIVIDE = ("ciclo", "conferir", "produzir")


def propria(slug: str) -> bool:
    return (carregar_canal(slug).get("motor_25d") or {}).get("motor") == "massinha"


def dividir(cmd: str, canal: str, dia: date, agendado: bool = False) -> list[dict]:
    base = "novos" if canal == "novos" else "principal"
    inteira = {"canal": canal, "grupo": base, "prefixo": "videos-novos" if base == "novos" else "videos", "varias": False, "propria": False}
    if cmd not in DIVIDE:
        return [inteira]
    if canal in ("todos", "novos"):
        slugs = todos_canais(base)
    else:
        slugs = [c.strip() for c in canal.split(",") if c.strip()]
        if set(slugs) - set(canais_cadastrados()):
            return [inteira]  # canal desconhecido: a rodada diz o erro
    sos = [s for s in slugs if propria(s)]
    if not sos:
        return [inteira]
    resto = [s for s in slugs if s not in sos]
    faixas = [{**inteira, "canal": ",".join(resto)}] if resto else []
    faixas += [{**inteira, "canal": s, "grupo": s, "prefixo": f"videos-{s}", "propria": True} for s in sos]
    if agendado:  # só as faixas com trabalho; se nenhuma tem, o job `plano` já não abre a rodada
        faixas = [f for f in faixas if precisa(cmd, f["canal"], dia)[0]] or faixas[:1]
    # duas faixas (ou a faixa própria ao lado de outra rodada) gravam o estado ao mesmo tempo: cada uma só leva o que mudou
    return [{**f, "varias": True} for f in faixas]


def main(argv=None) -> int:
    cmd, canal, dia, evento = (argv or sys.argv[1:])[:4]
    faixas = dividir(cmd, canal, date.fromisoformat(dia), evento == "schedule")
    print("[faixas] " + " | ".join(f"{f['grupo']}: {f['canal']}" for f in faixas), flush=True)
    if saida := os.environ.get("GITHUB_OUTPUT"):
        with open(saida, "a", encoding="utf-8") as f:
            f.write("faixas=" + json.dumps(faixas) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

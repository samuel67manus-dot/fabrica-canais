"""Alertas da rodada (24/12): dia pulado ficava só no log e ninguém via. Cada linha gravada aqui vira issue no
GitHub (passo "Avisar por issue" do workflow). O repositório é público: só canal, dia e o fato, sem número de
audiência."""
from __future__ import annotations

from . import config


def alertar(msg: str) -> None:
    print(f"[alerta] {msg}", flush=True)
    config.SAIDA.mkdir(parents=True, exist_ok=True)
    with (config.SAIDA / "alertas.txt").open("a", encoding="utf-8") as f:
        f.write(msg + "\n")

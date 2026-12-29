"""Tempo de uma rodada, dividido entre os canais (29/12/2026).

Em 29/12 a rodada que agendava 30/12 bateu no limite de 6 h do GitHub: cada volta do juiz levava 35 a 40 min, o Corte
gastou 6 voltas (2,5 h) e o Tiny Big Facts ficou sem vídeo. Agora cada canal recebe uma fatia: o tempo que sobra da
rodada menos o que os canais seguintes precisam para fazer ao menos um vídeo julgado. Um canal rápido deixa a sobra
para os próximos. Com um vídeo bom na mão, o canal não abre uma volta que passaria da fatia dele.
A nota mínima (FABRICA_NOTA_JUIZ) não muda: só o número de voltas de cada canal.
"""
from __future__ import annotations

import os
import time

INICIO = time.time()
PRAZO_MIN = float(os.environ.get("FABRICA_PRAZO_MIN", "300"))  # o job do GitHub para em 355 min
# minutos para UM vídeo julgado, medidos em 28 e 29/12: lenda ~75 min por volta, série ~30, os outros ~40
RESERVA_MIN = {"orbita-2d": 80.0, "serie": 35.0}
RESERVA_PADRAO = 45.0

_fim_canal: float | None = None


def reserva(metodo: str | None) -> float:
    return RESERVA_MIN.get(metodo or "", RESERVA_PADRAO)


def restante_min(agora: float | None = None) -> float:
    return PRAZO_MIN - ((time.time() if agora is None else agora) - INICIO) / 60


def abrir_canal(metodo: str | None, metodos_depois: list, agora: float | None = None) -> float:
    """Marca o fim da fatia do canal que começa agora; devolve a fatia em minutos."""
    global _fim_canal
    agora = time.time() if agora is None else agora
    fatia = max(reserva(metodo), restante_min(agora) - sum(reserva(m) for m in metodos_depois))
    _fim_canal = agora + fatia * 60
    return fatia


def fechar_canal() -> None:
    global _fim_canal
    _fim_canal = None


def passou(media_volta_s: float = 0.0, agora: float | None = None) -> bool:
    """True quando a rodada passou do prazo ou quando mais uma volta (do tamanho da média) estoura a fatia do canal."""
    agora = time.time() if agora is None else agora
    if (agora - INICIO) / 60 > PRAZO_MIN:
        return True
    return _fim_canal is not None and agora + media_volta_s > _fim_canal

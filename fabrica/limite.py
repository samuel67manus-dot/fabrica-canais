"""Limite de uso do plano Claude (01/01/2027).

Em 31/12 o limite acabou no meio das rodadas: o juiz não respondeu e três vídeos foram para o YouTube sem nota, e cada falha
ainda gastou uma das 3 tentativas do dia. O limite é o mesmo das conversas e das sessões do dono, então a fábrica não controla
o total; ela só controla o que gasta. Aqui:
  - a mensagem de limite vira LimiteClaude: quem chama para na hora, sem trocar de visual nem gastar tentativa do dia;
  - antes de começar um vídeo ou mais uma volta, `motivo()` lê quanto já foi usado e guarda o fim da janela para o juiz."""
from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
import time

from .config import ErroFabrica

# parte da janela em que a produção para; o que sobra é do juiz (uma nota gasta ~1/40 de um vídeo inteiro)
TETO_5H = float(os.environ.get("FABRICA_TETO_5H", "0.85"))
TETO_SEMANA = float(os.environ.get("FABRICA_TETO_SEMANA", "0.95"))
# canais novos: só com folga na janela, e se ainda couber na semana o que os canais no ar e o dono gastam por dia até ela acabar
RESERVA_DIA = float(os.environ.get("FABRICA_RESERVA_DIA", "0.09"))
TETO_5H_NOVOS = float(os.environ.get("FABRICA_TETO_5H_NOVOS", "0.5"))
VALE_S = 600

_FRASE = re.compile(r"hit your .{0,40}limit|usage limit|limit reached|rate.?limit|out of .{0,20}usage|credit balance", re.I)
_lido: tuple[float, dict | None] | None = None
_acabou = False


class LimiteClaude(ErroFabrica):
    """O limite de uso do Claude acabou: não é falha do vídeo, a próxima rodada continua."""


class EsperaNota(ErroFabrica):
    """O vídeo está pronto e guardado; falta só a nota do juiz."""


def erro(texto: str) -> ErroFabrica:
    """O erro certo para a resposta do Claude Code: LimiteClaude quando é o limite de uso, ErroFabrica no resto."""
    global _acabou
    if _FRASE.search(texto):
        _acabou = True
        return LimiteClaude(texto)
    return ErroFabrica(texto)


def respondeu() -> None:
    """O Claude respondeu: a janela abriu de novo."""
    global _acabou
    _acabou = False


def usado(agora: float | None = None) -> dict | None:
    """{'5h': 0.48, 'semana': 0.17, 'semana_fim': epoch} pela resposta de uma pergunta mínima, ou None se não deu para ler.
    Vale 10 min: a leitura custa menos de um milésimo de dólar."""
    global _lido, _acabou
    agora = time.time() if agora is None else agora
    if _lido and agora - _lido[0] < VALE_S:
        return _lido[1]
    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        return None
    dados = None
    try:
        r = subprocess.run(["claude", "-p", "ok", "--model", "haiku", "--output-format", "stream-json", "--verbose", "--max-turns", "1",
                            "--tools", ""], capture_output=True, text=True, encoding="utf-8", timeout=120, stdin=subprocess.DEVNULL,
                           cwd=tempfile.gettempdir())
        for linha in (r.stdout or "").splitlines():
            if '"rate_limit_event"' not in linha:
                continue
            info = json.loads(linha).get("rate_limit_info") or {}
            j = info.get("unifiedWindows") or {}
            dados = {"5h": float((j.get("five_hour") or {}).get("utilization") or 0), "semana": float((j.get("seven_day") or {}).get("utilization") or 0),
                     "semana_fim": float((j.get("seven_day") or {}).get("resetsAt") or 0)}
            _acabou = info.get("status") == "rejected"
    except (OSError, subprocess.TimeoutExpired, ValueError, TypeError, AttributeError):
        dados = None
    _lido = (agora, dados)
    return dados


def motivo(novos: bool = False, agora: float | None = None) -> str:
    """Por que não começar agora um vídeo (ou mais uma volta), ou "" para seguir. Sem leitura, segue como sempre."""
    agora = time.time() if agora is None else agora
    u = usado(agora)
    if _acabou:
        return "o limite do Claude acabou"
    if not u:
        return ""
    teto = TETO_5H_NOVOS if novos else TETO_5H
    if u["5h"] >= teto:
        return f"{u['5h']:.0%} da janela de 5 h já usada (a produção para em {teto:.0%}; o resto é do juiz)"
    if u["semana"] >= TETO_SEMANA:
        return f"{u['semana']:.0%} da semana já usada (a produção para em {TETO_SEMANA:.0%}; o resto é do juiz)"
    if novos and u["semana_fim"]:
        dias = min(7.0, max(0.0, (u["semana_fim"] - agora) / 86400))
        if u["semana"] + RESERVA_DIA * dias > TETO_SEMANA:
            return f"canal novo espera: {u['semana']:.0%} da semana usada e faltam {dias:.1f} dias; o resto é dos canais no ar"
    return ""

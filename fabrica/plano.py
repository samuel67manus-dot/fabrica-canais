"""Antes da rodada pesada: há trabalho para ela? (29/12/2026)

O agendador do GitHub atrasa 4 a 8 h e às vezes pula horários, e até 29/12 o dia só ficava completo se alguém
disparasse a rodada à mão. Agora há vários horários de `ciclo` e `conferir` ao longo do dia. Esta checagem roda
num job leve (só Python e PyYAML): se todos os canais no ar já têm o vídeo do dia enviado (ou estão num estado final,
ou já falharam o número máximo de vezes), a rodada termina aqui, sem instalar nada e sem gastar uso do Claude.

  python -m fabrica.plano CMD CANAL DIA   ->  escreve precisa=sim|nao em $GITHUB_OUTPUT (e imprime o motivo)
"""
from __future__ import annotations

import os
import sys
from datetime import date, timedelta

from . import estado
from .config import carregar_canal

MAX_TENTATIVAS_CICLO = 3  # 29/12: com rodadas extras ao longo do dia, um canal que falha não gasta uso do Claude sem fim
FINAIS = ("abaixo_da_nota", "bloqueado_fato")  # dia sem post por escolha (so_com_nota) ou erro de fato: não refaz


def dia_do_canal(canal: dict, dia) -> bool:
    """01/01/2027: `dias_semana` no yaml (1 = segunda … 7 = domingo) diz em que dias o canal tem vídeo. Sem o campo, todo dia.
    `so_nos_dias` e `sem_video_em` são listas de datas ("2027-01-05"): só nelas, ou em todas menos elas."""
    d = dia.isoformat()
    if d in map(str, canal.get("sem_video_em") or []) or (canal.get("so_nos_dias") and d not in map(str, canal["so_nos_dias"])):
        return False
    dias = canal.get("dias_semana")
    return not dias or dia.isoweekday() in dias


def precisa_rodar(slug: str, dia, cmd: str = "ciclo") -> bool:
    """O canal ainda precisa de trabalho neste dia? (fabrica/plano.py usa para a rodada terminar logo se não.)"""
    canal = carregar_canal(slug)
    if not canal.get("youtube"):
        return False
    reg = estado.registro(slug, dia.isoformat())
    if (reg.get("youtube") or {}).get("ok") or reg.get("status") in FINAIS:
        return False
    if reg.get("status") == "aguardando_juiz":  # 01/01: pronto, falta só a nota; não gasta tentativa
        return True
    if not dia_do_canal(canal, dia):
        return False
    if cmd == "conferir":
        return int((reg.get("conferencia") or {}).get("tentativas", 0)) < 3
    return int(reg.get("ciclo_tentativas", 0)) < MAX_TENTATIVAS_CICLO


def precisa(cmd: str, canal: str, dia: date) -> tuple[bool, str]:
    from .config import canais_cadastrados, todos_canais

    if cmd not in ("ciclo", "conferir"):
        return True, f"comando {cmd}: sempre roda"
    if canal in ("todos", "novos"):
        canais = todos_canais("principal" if canal == "todos" else "novos")
    else:
        canais = [c.strip() for c in canal.split(",") if c.strip() in canais_cadastrados()]
    dias = (dia, dia + timedelta(days=1)) if cmd == "conferir" else (dia,)
    faltam = [f"{s} {d}" for s in canais for d in dias if precisa_rodar(s, d, cmd)]
    if faltam:
        return True, "falta: " + ", ".join(faltam)
    return False, f"nada a fazer: {len(canais)} canal(is) já com vídeo enviado (ou em estado final) para {', '.join(map(str, dias))}"


def main(argv=None) -> int:
    cmd, canal, dia = (argv or sys.argv[1:])[:3]
    ok, motivo = precisa(cmd, canal, date.fromisoformat(dia))
    print(f"[plano] {cmd} {canal} {dia}: {motivo}", flush=True)
    saida = os.environ.get("GITHUB_OUTPUT")
    if saida:
        with open(saida, "a", encoding="utf-8") as f:
            f.write(f"precisa={'sim' if ok else 'nao'}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

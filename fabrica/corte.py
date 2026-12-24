"""Regra de corte (decisão do dono, 19/12/2026): canal com 30 Shorts e 30 dias no ar e mediana abaixo de 500 views
gera um alerta que propõe a pausa. Esta primeira versão só avisa (alerta.py vira issue); quem pausa é o agente ou o
dono, no yaml do canal.

Conta só Short com 40 h ou mais no ar (antes disso as views ainda sobem), pela última foto de cada vídeo em
estado/fotos-<canal>.jsonl: a central lista só os mais recentes, as fotos guardam todos. A mediana é a dos 30 mais
novos, para um canal que melhorou não carregar o começo fraco.

Canal que publica e está sem foto nova há mais de SEM_MEDICAO_DIAS também gera alerta: sem medição a regra fica
cega para ele (24/12: a central não coletava Living Legend Tales desde 22/12 nem Os Sem-Manual desde o início).

O repositório é público: alerta, log e estado/corte.json dizem só que a regra foi atingida, nunca as views."""
from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from statistics import median

from . import estado
from .alerta import alertar
from .analise import MADURO_H, _ok
from .config import ESTADO, SP
from .medir import _fotos, _hora

MIN_VIDEOS, MIN_DIAS, MEDIANA_MINIMA = 30, 30, 500
REAVISAR_DIAS = 7   # enquanto o canal seguir na regra, o alerta se repete uma vez por semana
SEM_MEDICAO_DIAS = 3


def situacao(slug: str) -> dict:
    """Quantos Shorts maduros o canal tem, há quantos dias está no ar e se a regra foi atingida. Sem views na saída."""
    envios = [r.get("youtube") or {} for r in estado.ler().get(slug, {}).values()]
    agendado = {e.get("id"): e.get("agendado_para") for e in envios if isinstance(e, dict)}
    ultima: dict[str, dict] = {}
    for f in _fotos(slug):
        if _ok(f.get("views")) and _hora(f["em"]) >= _hora(ultima.get(f["id"], f)["em"]):
            ultima[f["id"]] = f
    maduros = []
    for f in ultima.values():
        # no vídeo agendado, `publicado` é a hora do envio: a vida conta da hora em que ele foi ao ar
        no_ar = max(_hora(f["publicado"]), _hora(agendado.get(f["id"]) or f["publicado"]))
        if (_hora(f["em"]) - no_ar).total_seconds() >= MADURO_H * 3600:
            maduros.append((no_ar, f["views"]))
    maduros.sort()
    coleta = max((_hora(f["em"]) for f in ultima.values()), default=None)
    dias = (coleta - maduros[0][0]).days if maduros else 0
    corta = (len(maduros) >= MIN_VIDEOS and dias >= MIN_DIAS
             and median(v for _, v in maduros[-MIN_VIDEOS:]) < MEDIANA_MINIMA)
    return {"videos": len(maduros), "dias": dias, "corta": corta,
            "coleta": coleta.astimezone(SP).date().isoformat() if coleta else None}


def marcados() -> dict:
    arq = ESTADO / "corte.json"
    return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}


def _venceu(avisado: str | None, hoje: date) -> bool:
    return not avisado or (hoje - date.fromisoformat(avisado)).days >= REAVISAR_DIAS


def conferir(slugs: list[str], hoje: date | None = None) -> dict:
    """Roda em todo `analisar`. Alerta o canal que entrou na regra e o canal que publica sem ser medido; repete a
    cada REAVISAR_DIAS enquanto durar. Devolve a situação de cada canal."""
    hoje = hoje or datetime.now(SP).date()
    antes = marcados()
    depois = dict(antes)
    limite = (hoje - timedelta(days=SEM_MEDICAO_DIAS)).isoformat()
    out = {}
    for slug in slugs:
        s = out[slug] = situacao(slug)
        a = antes.get(slug) or {}
        novo = {"corta": s["corta"], "desde": None, "avisado": None, "cego_avisado": None}
        publica = any((r.get("youtube") or {}).get("ok") for d, r in estado.ler().get(slug, {}).items() if d < limite)
        s["cego"] = publica and (s["coleta"] or "") < limite
        if s["cego"]:
            novo["cego_avisado"] = a.get("cego_avisado")
            if _venceu(novo["cego_avisado"], hoje):
                alertar(f"{slug}: publica, mas está sem medição de views há mais de {SEM_MEDICAO_DIAS} dias (a central "
                        "não entrega os números do canal). A regra de corte fica cega para ele: reconectar o canal na central.")
                novo["cego_avisado"] = hoje.isoformat()
        if s["corta"]:
            novo["desde"], novo["avisado"] = (a.get("desde"), a.get("avisado")) if a.get("corta") else (None, None)
            if _venceu(novo["avisado"], hoje):
                alertar(f"{slug}: regra de corte atingida ({MIN_VIDEOS} Shorts e {MIN_DIAS} dias no ar, com a mediana "
                        f"abaixo do mínimo). Proposta: pausar o canal (ativo: false em canais/{slug}.yaml) e trocar o "
                        "formato. A fábrica não pausa sozinha.")
                novo["avisado"] = hoje.isoformat()
            novo["desde"] = novo["desde"] or hoje.isoformat()
        if slug in antes or s["corta"] or s["cego"]:
            depois[slug] = novo
    if depois != antes:
        ESTADO.mkdir(exist_ok=True)
        (ESTADO / "corte.json").write_text(json.dumps(depois, ensure_ascii=False, indent=2, sort_keys=True),
                                           encoding="utf-8")
    return out

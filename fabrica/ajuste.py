"""Animação que se ajusta sozinha pelas métricas (pedido dele 21/12: "fórmulas de aprimoramento da animação para
a fábrica se atualizar sozinha, 100% autônoma").

Fórmula (por canal, uma alavanca por vez, subida de encosta com reversão):
  1. Cada alavanca de animação (BOTOES) tem um centro, um passo e limites seguros.
  2. Cada Short sai com o centro, só que a alavanca da vez vai +passo (dias pares) ou -passo (dias ímpares).
     O que foi usado fica no registro do dia (estado: animacao).
  3. Nota de cada Short = ln(1 + views com ~40 h de vida) x (0,5 + % assistido / 100). Fonte: fotos da central
     (fabrica/medir.py), as mesmas do experimento.
  4. Com MIN_POR_BRACO Shorts medidos em cada braço: o braço com média >= GANHO x a do outro vira o centro novo
     (o centro antigo fica guardado em "anterior"). Empate: o centro fica. Em qualquer caso a vez passa para a
     próxima alavanca.
  5. Reversão: depois de mudar o centro, os MIN_REVERSAO Shorts seguintes são comparados com a nota do centro
     antigo; se a média cair abaixo de QUEDA_REVERTE x a antiga, volta ao centro anterior e o passo daquela
     alavanca cai pela metade.
  Tudo grava em estado/animacao-<canal>.json; nada precisa de passo manual.
"""
from __future__ import annotations

import json
import math
from datetime import date

from .config import ESTADO

# alavanca: (padrão, passo, mínimo, máximo). Short.tsx lê cada uma em canal.visual.
BOTOES = {
    "batida_s": (2.5, 0.4, 1.4, 3.6),        # segundos entre trocas de enquadramento da câmera
    "zoom_total": (1.07, 0.03, 1.0, 1.18),   # zoom lento do começo ao fim da cena
    "entrada": (0.16, 0.05, 0.04, 0.3),      # força do "soco" de câmera quando a cena entra
    "deriva_px": (8.0, 4.0, 0.0, 20.0),      # balanço lateral da câmera
    "legenda_px": (82.0, 8.0, 66.0, 100.0),  # tamanho da legenda palavra a palavra
}
# 27/12: canais com motor 2.5D (motor_25d.ligado) não usam as alavancas do Short (o Orbita.tsx não lê canal.visual);
# as deles são da prancheta, lidas em fabrica/orbita_fatos.py. Padrões = o motor como está hoje.
BOTOES_25D = {
    "palavras_plano": (6.0, 1.0, 4.0, 8.0),  # palavras por plano: menos = mais cortes (ritmo)
    "prof_alvo": (0.35, 0.1, 0.2, 0.65),     # fração dos planos abertos que usam a profundidade do cenário
}
ORDEM = list(BOTOES)


def botoes(canal: dict | None) -> dict:
    return BOTOES_25D if ((canal or {}).get("motor_25d") or {}).get("ligado") else BOTOES
MIN_POR_BRACO = 3
GANHO = 1.10
MIN_REVERSAO = 4
QUEDA_REVERTE = 0.85


def _arq(slug: str):
    return ESTADO / f"animacao-{slug}.json"


def ler(slug: str, canal: dict | None = None) -> dict:
    arq = _arq(slug)
    B = botoes(canal) if canal is not None else None
    if arq.exists():
        st = json.loads(arq.read_text(encoding="utf-8"))
        if B is None or set(st.get("centro", {})) == set(B):
            return st
        velho = st  # o canal trocou de motor: as alavancas antigas não valem mais; recomeça e guarda o antigo
    else:
        velho = None
    B = B or BOTOES
    vis = (canal or {}).get("visual") or {}
    centro = {k: float(vis.get(k, d)) for k, (d, _, _, _) in B.items()}
    st = {"versao": (velho or {}).get("versao", 0) + 1, "centro": centro, "passo": {k: v[1] for k, v in B.items()},
          "vez": list(B)[0], "anterior": None, "nota_anterior": None, "historico": (velho or {}).get("historico", [])}
    if velho:
        st["motor_anterior"] = {"centro": velho.get("centro"), "passo": velho.get("passo")}
    return st


def gravar(slug: str, st: dict) -> None:
    ESTADO.mkdir(exist_ok=True)
    _arq(slug).write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")


def _limitar(k: str, v: float) -> float:
    _, _, lo, hi = BOTOES.get(k) or BOTOES_25D[k]
    return round(min(hi, max(lo, v)), 3)


def visual_do_dia(slug: str, canal: dict, dia: date) -> tuple[dict, dict]:
    """(visual para o render, registro do que foi usado). Mantém as chaves não numéricas do canal."""
    st = ler(slug, canal)
    k = st["vez"]
    braco = "+" if dia.toordinal() % 2 == 0 else "-"
    valores = dict(st["centro"])
    valores[k] = _limitar(k, valores[k] + (st["passo"][k] if braco == "+" else -st["passo"][k]))
    visual = {**(canal.get("visual") or {}), **valores}
    return visual, {"versao": st["versao"], "botao": k, "braco": braco, "valor": valores[k], "valores": valores}


def nota(views: float, pct: float | None) -> float:
    return math.log1p(max(0.0, float(views))) * (0.5 + (float(pct) if isinstance(pct, (int, float)) else 30.0) / 100)


def _medidos(slug: str) -> list[dict]:
    """Shorts com foto de ~40 h e com o registro de animação do dia."""
    from . import estado, medir

    por_id = {}
    for dia, r in estado.ler().get(slug, {}).items():
        vid = (r.get("youtube") or {}).get("id")
        if vid and r.get("animacao"):
            por_id[vid] = {**r["animacao"], "dia": dia}
    out = []
    for v in medir.novos(slug, "2026-12-01"):
        a = por_id.get(v["id"])
        if a:
            out.append({**a, "id": v["id"], "nota": nota(v["views"], v.get("pct"))})
    return out


def atualizar(slug: str, canal: dict | None = None, medidos: list[dict] | None = None) -> str:
    """Aplica a fórmula; devolve uma linha do que decidiu (vai para o log e o histórico)."""
    st = ler(slug, canal)
    med = _medidos(slug) if medidos is None else medidos
    da_versao = [m for m in med if m.get("versao") == st["versao"]]
    media = lambda xs: sum(xs) / len(xs) if xs else None  # noqa: E731
    # 5. reversão
    if st.get("anterior") and st.get("nota_anterior") is not None and len(da_versao) >= MIN_REVERSAO:
        atual = media([m["nota"] for m in da_versao])
        if atual < QUEDA_REVERTE * st["nota_anterior"]:
            k = st.get("mudou")
            st["centro"], st["anterior"] = st["anterior"], None
            if k:
                st["passo"][k] = round(st["passo"][k] / 2, 4)
            msg = f"reverti {k}: nota {atual:.2f} < {QUEDA_REVERTE} x {st['nota_anterior']:.2f} do centro anterior"
            return _fechar(slug, st, msg)
        st["anterior"] = None  # passou na prova: o centro novo fica de vez
    k = st["vez"]
    mais = [m["nota"] for m in da_versao if m.get("botao") == k and m.get("braco") == "+"]
    menos = [m["nota"] for m in da_versao if m.get("botao") == k and m.get("braco") == "-"]
    if len(mais) < MIN_POR_BRACO or len(menos) < MIN_POR_BRACO:
        return f"{slug}: medindo {k} ({len(mais)} + / {len(menos)} -, preciso de {MIN_POR_BRACO} em cada)"
    mm, mn = media(mais), media(menos)
    vencedor = "+" if mm >= GANHO * mn else "-" if mn >= GANHO * mm else None
    if vencedor:
        st["anterior"] = dict(st["centro"])
        st["nota_anterior"] = media(mais + menos)
        st["mudou"] = k
        st["centro"][k] = _limitar(k, st["centro"][k] + (st["passo"][k] if vencedor == "+" else -st["passo"][k]))
        msg = f"{k} -> {st['centro'][k]} (braço {vencedor}: {mm:.2f} x {mn:.2f})"
    else:
        msg = f"{k} fica em {st['centro'][k]} (empate: {mm:.2f} x {mn:.2f})"
    ordem = list(st["centro"])
    st["vez"] = ordem[(ordem.index(k) + 1) % len(ordem)]
    return _fechar(slug, st, msg)


def _fechar(slug: str, st: dict, msg: str) -> str:
    from datetime import datetime, timezone

    st["versao"] += 1
    st["historico"] = (st.get("historico") or [])[-40:] + [
        {"em": datetime.now(timezone.utc).isoformat(timespec="minutes"), "decisao": msg, "centro": dict(st["centro"])}]
    gravar(slug, st)
    return f"{slug}: {msg}"

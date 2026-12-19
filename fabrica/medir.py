"""Medir o experimento de engajamento: compara os Shorts novos com a base de antes da mudança.

A cada `analisar`, a fábrica guarda uma foto das views de cada Short (estado/fotos-<canal>.jsonl).
`python -m fabrica medir` pega, para cada Short publicado desde o início do experimento, a foto mais perto
de 40 h de vida (entre 30 e 60 h) e compara a mediana com a base gravada em estado/experimento.json
(os Shorts de 12-15/12, antes da queda, e os de 16-17/12, da queda). O resultado vai para
estado/medicao.json e vira uma linha no brief de dados do roteiro e do juiz.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from statistics import median

from .config import ESTADO

IDADE_ALVO_H, IDADE_MIN_H, IDADE_MAX_H = 40, 30, 60


def _exp() -> dict:
    arq = ESTADO / "experimento.json"
    return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}


def _hora_da_coleta(p: dict) -> datetime | None:
    """A central coleta o YouTube às 09:05 de São Paulo; o perfil traz a data da coleta usada."""
    if not p.get("data"):
        return None
    from datetime import date, time

    from .config import SP

    return datetime.combine(date.fromisoformat(p["data"]), time(9, 5), tzinfo=SP).astimezone(timezone.utc)


def guardar_fotos(resumo: dict, quando: datetime | None = None) -> int:
    """Grava uma linha por Short do YouTube com as views da última coleta da central (hora da coleta, não a
    hora em que a fábrica rodou). Devolve quantas linhas gravou."""
    n = 0
    ESTADO.mkdir(exist_ok=True)
    for c in resumo.get("canais", []):
        for p in c.get("perfis", []):
            if p.get("plataforma") != "youtube":
                continue
            em = quando or _hora_da_coleta(p) or datetime.now(timezone.utc)
            if any(f.get("em") == em.isoformat(timespec="minutes") for f in _fotos(c.get("canal"))):
                continue  # essa coleta já foi guardada (analisar rodou 2 vezes no mesmo dia)
            linhas = []
            for v in p.get("videos", []):
                if v.get("tipo") not in (None, "short") or not v.get("publicado") or not v.get("id"):
                    continue
                linhas.append({"em": em.isoformat(timespec="minutes"), "id": v.get("id"), "titulo": v.get("titulo"),
                               "publicado": v["publicado"], "views": v.get("views"), "pct": v.get("pct_assistido"),
                               "avd_s": v.get("duracao_media_s")})
            if linhas:
                with (ESTADO / f"fotos-{c.get('canal')}.jsonl").open("a", encoding="utf-8") as f:
                    for l in linhas:
                        f.write(json.dumps(l, ensure_ascii=False) + "\n")
                n += len(linhas)
    return n


def _fotos(slug: str) -> list[dict]:
    arq = ESTADO / f"fotos-{slug}.jsonl"
    if not arq.exists():
        return []
    return [json.loads(l) for l in arq.read_text(encoding="utf-8").splitlines() if l.strip()]


def _hora(txt: str) -> datetime:
    h = datetime.fromisoformat(txt.replace("Z", "+00:00"))
    return h if h.tzinfo else h.replace(tzinfo=timezone.utc)  # a central manda UTC; sem fuso, assume UTC


def novos(slug: str, inicio: str) -> list[dict]:
    """Um item por Short publicado desde `inicio`, com a foto mais perto de 40 h de vida."""
    por_id: dict[str, dict] = {}
    for f in _fotos(slug):
        from .config import SP

        if _hora(f["publicado"]).astimezone(SP).date().isoformat() < inicio or not isinstance(f.get("views"), (int, float)):
            continue
        idade = (_hora(f["em"]) - _hora(f["publicado"])).total_seconds() / 3600
        if not IDADE_MIN_H <= idade <= IDADE_MAX_H:
            continue
        atual = por_id.get(f["id"])
        if atual is None or abs(idade - IDADE_ALVO_H) < abs(atual["idade_h"] - IDADE_ALVO_H):
            por_id[f["id"]] = {**f, "idade_h": round(idade, 1)}
    return sorted(por_id.values(), key=lambda x: x["publicado"])


N_DECIDIR = 5   # padrão; o experimento.json pode mudar em metas.n_minimo

ACOES = {
    "meta batida": "manter o formato e dobrar a aposta na estrutura com mais views",
    "melhorou, ainda abaixo de antes da queda": "manter curto e com loop; trocar temas por mais surpreendentes e "
                                               "testar a estrutura que mais segurou",
    "não melhorou": "distribuição provavelmente cortada na conta: conferir 'Exibido no feed' no Studio; se perto "
                    "de 0, pausar 3 dias e voltar com 1 Short/dia bem diferente; persistindo, canal em outra conta",
}


def ids_do_experimento(slug: str, exp: dict) -> set[str]:
    """Só entram Shorts feitos com as regras novas: os que a fábrica agendou com `estrutura` registrada, mais os
    de `incluir_ids` (ex.: lote do PC refeito nas regras novas), menos os de `excluir_ids`."""
    from . import estado

    ids = {(r.get("youtube") or {}).get("id") for r in estado.ler().get(slug, {}).values() if r.get("estrutura")}
    ids |= set((exp.get("incluir_ids") or {}).get(slug, []))
    ids -= set((exp.get("excluir_ids") or {}).get(slug, []))
    ids.discard(None)
    return ids


def medir() -> dict:
    exp = _exp()
    if not exp:
        return {}
    inicio, metas = exp["inicio"], exp.get("metas", {})
    out = {"experimento": exp.get("nome"), "inicio": inicio, "canais": {}, "em": datetime.now(timezone.utc).isoformat(timespec="minutes")}
    for slug, base in exp.get("base", {}).items():
        aceitos = ids_do_experimento(slug, exp)
        todos = novos(slug, inicio)
        vids = [v for v in todos if v["id"] in aceitos]
        antes = median(base["antes_16_12"]["views_40h"])
        queda = median(base["queda_16_12"]["views_40h"])
        item = {"n": len(vids), "fora_do_experimento": len(todos) - len(vids), "base_antes": antes,
                "base_queda": queda, "videos": vids}
        if vids:
            m = median(v["views"] for v in vids)
            pcts = [v["pct"] for v in vids if isinstance(v.get("pct"), (int, float))]
            item.update({
                "mediana_views_40h": m,
                "x_queda": round(m / max(queda, 1), 1),
                "x_antes": round(m / max(antes, 1), 2),
                # % assistido de Short de 35 s não se compara com o de 70 s: só informativo
                "pct_mediano": round(median(pcts), 1) if pcts else None,
            })
            ok_queda = m >= metas.get("views_40h_vs_queda", 5) * queda
            ok_antes = m >= metas.get("views_40h_vs_antes", 1) * antes
            n_min = int(metas.get("n_minimo", N_DECIDIR))
            if len(vids) < n_min:
                item["veredito"] = f"parcial ({len(vids)} de {n_min}): " + (
                    "acima da base de antes" if ok_antes else "acima da queda" if ok_queda else "ainda na faixa da queda")
            else:
                item["veredito"] = ("meta batida" if ok_queda and ok_antes else
                                    "melhorou, ainda abaixo de antes da queda" if ok_queda else "não melhorou")
                item["acao"] = ACOES[item["veredito"]]
        else:
            item["veredito"] = ("sem Short das regras novas com 30-60 h de vida ainda"
                                + (f" ({item['fora_do_experimento']} de outro formato ficaram de fora)"
                                   if item["fora_do_experimento"] else ""))
        out["canais"][slug] = item
    (ESTADO / "medicao.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def linha_brief(slug: str) -> str:
    """Uma linha curta para o brief de dados (vazia se ainda não há medição desse canal)."""
    arq = ESTADO / "medicao.json"
    if not arq.exists():
        return ""
    c = json.loads(arq.read_text(encoding="utf-8")).get("canais", {}).get(slug)
    if not c or not c.get("n"):
        return ""
    return (f"experimento (Shorts curtos com loop, desde {json.loads(arq.read_text(encoding='utf-8'))['inicio']}): "
            f"{c['n']} Shorts novos, mediana {c['mediana_views_40h']:.0f} views em ~40 h "
            f"({c['x_queda']}x a fase da queda, {c['x_antes']}x a de antes); {c['veredito']}"
            + (f"; {c['pct_mediano']}% assistido" if c.get("pct_mediano") is not None else "")
            + (f". Próximo passo: {c['acao']}" if c.get("acao") else "") + ".")

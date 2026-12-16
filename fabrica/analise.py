"""Análise só com código, a partir do resumo da central. O modelo não lê números brutos:
recebe um resumo de 5 linhas com o que funcionou, que vai junto no pedido do roteiro."""
from __future__ import annotations

import json
from statistics import median

from .config import ESTADO


def _ok(x):
    return isinstance(x, (int, float))


def analisar_canal(resumo: dict, slug: str) -> dict:
    canal = next((c for c in resumo.get("canais", []) if c.get("canal") == slug), None)
    if not canal:
        return {"canal": slug, "tem_dados": False, "linhas": [], "avisos": []}
    linhas, plat_out = [], {}
    for p in canal.get("perfis", []):
        vids = [v for v in p.get("videos", []) if _ok(v.get("views"))]
        if not vids:
            continue
        med = median(v["views"] for v in vids)
        top = sorted(vids, key=lambda v: v["views"], reverse=True)[:3]
        fraco = sorted(vids, key=lambda v: v["views"])[:2]
        ret = [v for v in vids if _ok(v.get("pct_assistido"))]
        plat_out[p["plataforma"]] = {
            "mediana_views": med,
            "seguidores": p.get("seguidores"),
            "top": [(v.get("titulo"), v["views"]) for v in top],
            "fracos": [(v.get("titulo"), v["views"]) for v in fraco],
            "retencao_media": round(sum(v["pct_assistido"] for v in ret) / len(ret), 1) if ret else None,
        }
        linhas.append(
            f"{p['plataforma']}: mediana {med:.0f} views; melhores: "
            + "; ".join(f"\"{t}\" ({v})" for t, v in plat_out[p["plataforma"]]["top"])
        )
        if ret:
            pior = min(ret, key=lambda v: v["pct_assistido"])
            linhas.append(f"{p['plataforma']}: retenção média {plat_out[p['plataforma']]['retencao_media']}%; pior: \"{pior.get('titulo')}\" ({pior['pct_assistido']}%)")
    trafego = []
    for p in canal.get("perfis", []):
        for t in p.get("trafego", []) or []:
            trafego.append(t)
    avisos = [a.get("texto") for p in canal.get("perfis", []) for a in p.get("avisos", [])]
    out = {"canal": slug, "tem_dados": bool(plat_out), "plataformas": plat_out, "linhas": linhas[:5], "avisos": avisos}
    return out


def salvar(analise: dict) -> None:
    ESTADO.mkdir(exist_ok=True)
    (ESTADO / f"analise-{analise['canal']}.json").write_text(json.dumps(analise, ensure_ascii=False, indent=2), encoding="utf-8")


def carregar(slug: str) -> dict:
    arq = ESTADO / f"analise-{slug}.json"
    return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {"linhas": []}


def contexto_para_roteiro(slug: str) -> str:
    return "\n".join(carregar(slug).get("linhas", []))

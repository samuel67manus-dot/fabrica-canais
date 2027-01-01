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
                               "avd_s": v.get("duracao_media_s"), **({"passou": passou(v)} if passou(v) is not None else {})})
            if linhas:
                with (ESTADO / f"fotos-{c.get('canal')}.jsonl").open("a", encoding="utf-8") as f:
                    for l in linhas:
                        f.write(json.dumps(l, ensure_ascii=False) + "\n")
                n += len(linhas)
    return n


def passou(v: dict) -> float | None:
    """% das exibições em que a pessoa ficou depois do 1º instante: views engajadas ÷ views, as duas do mesmo relatório do YouTube
    Analytics (a view pública conta qualquer começo desde 31/03/2025). Com menos de 100 exibições o erro passa de 9 pontos: devolve None."""
    eng, tot = v.get("views_engajadas"), v.get("views_medidas")
    if not isinstance(eng, (int, float)) or not isinstance(tot, (int, float)) or tot < 100:
        return None
    return round(100 * eng / tot, 1)


def onde_perde(curva: dict, duracao: float) -> tuple[float, int] | None:
    """(segundo, pontos perdidos) do trecho de 2 s em que mais gente sai, na curva de retenção do Short. Ignora o 1º segundo,
    que é o dedo passando (`passou` mede isso)."""
    r = curva.get("r") or []
    if len(r) < 20 or duracao <= 4:
        return None
    passo = duracao / len(r)
    jan = max(1, round(2 / passo))
    ini = max(1, round(1 / passo))
    quedas = [(r[i] - r[i + jan], i) for i in range(ini, len(r) - jan)]
    if not quedas:
        return None
    q, i = max(quedas)
    return round(i * passo, 1), round(100 * q)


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
    if exp.get("ab"):
        out["ab"] = medir_ab(exp)
    (ESTADO / "medicao.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def medir_ab(exp: dict) -> dict:
    """Teste A/B do gancho (skill experimentation-and-ab-testing). Uma variável (o mecanismo do gancho), braço
    sorteado por dia e canal antes de escrever (fabrica/pauta.py:braco_do_dia), regra de decisão fixada em
    experimento.json ANTES do 1º post. Métrica principal: views em ~40 h relativas à mediana do próprio canal no
    teste (assim os 3 canais somam sem o maior pesar mais). Guarda: % assistido do braço que ganha não pode cair
    mais de `queda_max_pct` pontos. Orgânico não dá significância estatística: é direcional."""
    from . import estado

    ab = exp["ab"]
    braco_de = {}
    for slug, dias in estado.ler().items():
        for r in dias.values():
            yid = (r.get("youtube") or {}).get("id")
            if yid and r.get("braco") in ("A", "B"):
                braco_de[yid] = r["braco"]
    grupos: dict[str, list[dict]] = {"A": [], "B": []}
    for slug in (list(estado.ler()) if braco_de else []):
        vids = [v for v in novos(slug, ab["inicio"]) if v["id"] in braco_de]
        if not vids:
            continue
        med = median(v["views"] for v in vids) or 1
        for v in vids:
            grupos[braco_de[v["id"]]].append({**v, "canal": slug, "rel": round(v["views"] / max(med, 1), 2)})
    res = {"variavel": ab.get("variavel"), "regra": ab.get("regra"), "bracos": {}}
    for b, vs in grupos.items():
        pcts = [v["pct"] for v in vs if isinstance(v.get("pct"), (int, float))]
        res["bracos"][b] = {"n": len(vs), "mediana_rel": round(median(v["rel"] for v in vs), 2) if vs else None,
                            "mediana_views": median(v["views"] for v in vs) if vs else None,
                            "pct_mediano": round(median(pcts), 1) if pcts else None,
                            "videos": [{k: v.get(k) for k in ("canal", "id", "titulo", "views", "pct", "rel")} for v in vs]}
    a, bb = res["bracos"]["A"], res["bracos"]["B"]
    n_min, efeito, guarda = int(ab.get("n_minimo", 6)), float(ab.get("efeito_minimo", 1.2)), float(ab.get("queda_max_pct", 5))
    if min(a["n"], bb["n"]) < n_min:
        res["veredito"] = f"parcial (A {a['n']}, B {bb['n']}; decide com {n_min} em cada)"
        return res

    def ganha(x: dict, y: dict) -> bool:
        pct_ok = x["pct_mediano"] is None or y["pct_mediano"] is None or x["pct_mediano"] >= y["pct_mediano"] - guarda
        return x["mediana_rel"] >= efeito * max(y["mediana_rel"], 0.01) and pct_ok

    res["veredito"] = ("B ganha: gancho em cenário com 'você' vira padrão" if ganha(bb, a) else
                       "A ganha: gancho de contradição/número segue padrão" if ganha(a, bb) else
                       "empate: diferença menor que o limite; testar outra variável")
    return res


def linha_ab() -> str:
    """Resultado do teste A/B para o brief (só quando decidido)."""
    arq = ESTADO / "medicao.json"
    ab = json.loads(arq.read_text(encoding="utf-8")).get("ab") if arq.exists() else None
    if not ab or not ab.get("veredito") or ab["veredito"].startswith("parcial"):
        return ""
    return f"teste A/B do gancho: {ab['veredito']}."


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

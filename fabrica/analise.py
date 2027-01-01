"""Análise de dados antes de cada roteiro: o primeiro passo do ciclo da fábrica.

Tudo em código, a partir do resumo da central (D1 da Cloudflare) e da memória da própria fábrica.
O modelo não lê números brutos: recebe um "brief de dados" curto, que entra no pedido do roteiro e
no juiz. A cada análise, o que mudou no brief fica registrado em estado/evolucao-<canal>.jsonl,
para dar para ver como a fábrica foi se adaptando e por quê.

Tendências do nicho: uma vez por semana por canal, o Claude Code pesquisa na web e deixa 3 a 5 linhas
em estado/tendencias-<canal>.json (opcional; sem o token do plano, a análise segue sem elas).
"""
from __future__ import annotations

import json
import os
import re
import time
from datetime import datetime, timezone
from statistics import median

from .config import ESTADO, SP

TENDENCIAS_DIAS = 7
VALIDADE_H = 20        # análise mais velha que isso é refeita antes de produzir
MIN_COMPARAR = 2       # vídeos de cada lado para comparar grupos
MADURO_H = 40          # mesma idade da medição (fabrica/medir.py): antes disso as views ainda estão subindo


def _ok(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def titulo_limpo(t: str | None) -> str:
    """Tira fontes, créditos e hashtags que algumas plataformas guardam no título."""
    t = (t or "").split(" Sources:")[0].split(" Fontes:")[0]
    t = re.sub(r"#\w+", "", t)
    return re.sub(r"\s+", " ", t).strip()


def _media(xs):
    xs = [x for x in xs if _ok(x)]
    return round(sum(xs) / len(xs), 1) if xs else None


def _publicos(p: dict, slug: str) -> tuple[list[dict], list[dict]]:
    """24/12: a mediana do brief saía abaixo da pública. A central já lista o Short agendado (0 views, com a hora
    do envio em `publicado`) e ele entrava na conta junto com os recém-publicados. Devolve os vídeos que já estavam
    no ar na hora da coleta e, deles, os que tinham MADURO_H horas ou mais de vida."""
    from . import estado
    from .medir import _hora, _hora_da_coleta

    coleta = _hora_da_coleta(p) or datetime.now(timezone.utc)
    envios = [r.get(p.get("plataforma")) or {} for r in estado.ler().get(slug, {}).values()]
    agendado = {e.get("id"): e.get("agendado_para") for e in envios if isinstance(e, dict)}
    publicos, maduros = [], []
    for v in p.get("videos", []):
        ag = agendado.get(v.get("id"))
        if not _ok(v.get("views")) or (ag and _hora(ag) > coleta):
            continue
        publicos.append(v)
        if v.get("publicado") and (coleta - _hora(v["publicado"])).total_seconds() >= MADURO_H * 3600:
            maduros.append(v)
    return publicos, maduros


def _plataforma(p: dict, slug: str = "") -> dict:
    vids, maduros = _publicos(p, slug)
    out = {"plataforma": p.get("plataforma"), "seguidores": p.get("seguidores"), "n": len(vids),
           # a central manda os vídeos do mais novo para o mais velho; o agendado fica aqui para o título não repetir
           "recentes": [titulo_limpo(v.get("titulo")) for v in sorted(
               (v for v in p.get("videos", []) if _ok(v.get("views"))),
               key=lambda v: v.get("publicado") or "", reverse=True)[:5]]}
    if not vids:
        out["sem_dados"] = True
        return out
    if all(v["views"] == 0 for v in vids):
        # dado real (confirmado por ele em 19/12): a plataforma não está entregando esses vídeos
        out["zerado"] = True
        return out
    por_views = sorted(vids, key=lambda v: v["views"], reverse=True)
    metade = max(1, len(por_views) // 2)
    cima, baixo = por_views[:metade], (por_views[-metade:] if len(por_views) > 1 else [])
    out.update({
        "mediana_views": median(v["views"] for v in (maduros if len(maduros) >= MIN_COMPARAR else vids)),
        "top": [(titulo_limpo(v.get("titulo")), v["views"], v.get("pct_assistido")) for v in por_views[:3]],
        "fracos": [(titulo_limpo(v.get("titulo")), v["views"], v.get("pct_assistido")) for v in por_views[-2:]]
        if len(por_views) > 3 else [],
        "retencao_media": _media(v.get("pct_assistido") for v in vids),
        "retencao_top": _media(v.get("pct_assistido") for v in cima),
        "retencao_fracos": _media(v.get("pct_assistido") for v in baixo),
        "assistido_s": _media(v.get("duracao_media_s") for v in vids),
    })
    from .medir import passou

    com = [(v, passou(v)) for v in vids if passou(v) is not None]
    if len(com) >= 4:  # quem passou o vídeo no 1º instante: é o que decide se o YouTube mostra para mais gente
        com.sort(key=lambda x: x[1], reverse=True)
        out["passou"] = {"media": round(sum(x[1] for x in com) / len(com)), "melhor": (titulo_limpo(com[0][0].get("titulo")), com[0][1]),
                         "pior": (titulo_limpo(com[-1][0].get("titulo")), com[-1][1])}
    eng = [((v.get("likes") or 0) + (v.get("comentarios") or 0) * 2 + (v.get("compartilhamentos") or 0) * 3) / v["views"]
           for v in vids if v["views"] >= 50]
    if eng:
        out["engajamento_mediano"] = round(median(eng) * 100, 2)
    return out


def _historico_fabrica(slug: str, yt: dict | None) -> dict:
    """Junta o que a fábrica produziu (nota do juiz, voltas, problemas) com as views no YouTube."""
    from . import estado

    regs = estado.ler().get(slug, {})
    views = {t.lower(): v for t, v, _ in (yt or {}).get("top", []) + (yt or {}).get("fracos", [])}
    feitos = []
    for dia, r in sorted(regs.items()):
        if not r.get("titulo"):
            continue
        feitos.append({"dia": dia, "nota_juiz": r.get("nota_juiz"), "versao": r.get("juiz_versao") or "v1", "views": views.get(titulo_limpo(r["titulo"]).lower()),
                       "problemas": r.get("juiz_problemas") or []})
    # notas de versões diferentes do juiz não se comparam: a conta usa só a versão do último vídeo julgado
    ultima = next((f["versao"] for f in reversed(feitos) if _ok(f["nota_juiz"])), "v1")
    julgados = [f for f in feitos if f["versao"] == ultima]
    altos = [f["views"] for f in julgados if _ok(f["views"]) and _ok(f["nota_juiz"]) and f["nota_juiz"] >= 8]
    baixos = [f["views"] for f in julgados if _ok(f["views"]) and _ok(f["nota_juiz"]) and f["nota_juiz"] < 8]
    out = {"feitos": len(feitos), "problemas_recentes": [p for f in feitos[-3:] for p in f["problemas"]][:5]}
    if len(altos) >= MIN_COMPARAR and len(baixos) >= MIN_COMPARAR:
        out["juiz_x_views"] = {"nota_8_ou_mais": median(altos), "abaixo_de_8": median(baixos)}
    return out


def _tendencias(slug: str) -> dict:
    arq = ESTADO / f"tendencias-{slug}.json"
    return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}


def atualizar_tendencias(canal: dict, forcar: bool = False) -> dict:
    """Uma vez por semana: o Claude Code pesquisa o que está crescendo no nicho do canal (opcional)."""
    import subprocess

    from pydantic import BaseModel

    class Tendencias(BaseModel):
        linhas: list[str]
        fontes: list[str] = []

    slug = canal["slug"]
    atual = _tendencias(slug)
    if canal.get("metodo") == "serie":  # roteiro já fechado: ninguém leria a pesquisa
        return atual
    if not forcar and atual.get("em") and time.time() - atual["em"] < TENDENCIAS_DIAS * 86400:
        return atual
    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        return atual
    pedido = (
        f"Canal de Shorts animados em 2D: {canal['nome']} (idioma {canal['idioma']}). Nicho: {canal['estilo'].strip()}\n"
        "Pesquise na web o que está crescendo agora nesse nicho em Shorts e TikTok (temas, formatos de gancho, "
        "duração, ritmo). Devolva de 3 a 5 linhas curtas e acionáveis para quem escreve o próximo roteiro, "
        "só o que você confirmou numa fonte, com as URLs em 'fontes'. Nada de canais para copiar."
    )
    try:
        r = subprocess.run(
            ["claude", "-p", pedido, "--output-format", "json", "--json-schema", json.dumps(Tendencias.model_json_schema()),
             "--model", os.environ.get("FABRICA_MODELO_CC", "opus"), "--max-turns", "10",
             "--tools", "WebSearch,WebFetch", "--allowedTools", "WebSearch,WebFetch"],
            capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL,
        )
        t = Tendencias.model_validate(json.loads(r.stdout).get("structured_output") or {})
    except Exception:  # tendência é complemento: se falhar, a análise segue com os dados da central
        return atual
    novo = {"em": int(time.time()), "data": datetime.now(SP).date().isoformat(),
            "linhas": [l.strip()[:200] for l in t.linhas if l.strip()][:5], "fontes": t.fontes[:8]}
    ESTADO.mkdir(exist_ok=True)
    (ESTADO / f"tendencias-{slug}.json").write_text(json.dumps(novo, ensure_ascii=False, indent=2), encoding="utf-8")
    return novo


def _trechos_fracos(canal: dict | None, slug: str, n: int = 2) -> list[str]:
    """Com a curva de retenção por Short (central, 01/01), o segundo exato da maior queda nos `n` vídeos que mais perderam."""
    from . import estado
    from .medir import onde_perde

    dur = {(r.get("youtube") or {}).get("id"): r.get("duracao") for r in estado.ler().get(slug, {}).values()}
    achados = []
    for p in (canal or {}).get("perfis", []):
        for c in p.get("curvas") or []:
            x = onde_perde(c, dur.get(c.get("id")) or 0)
            if x and x[1] >= 8:
                achados.append((x[1], f"\"{titulo_limpo(c.get('titulo'))}\" aos {x[0]:.0f} s ({x[1]} pontos em 2 s)"))
    return [t for _, t in sorted(achados, reverse=True)[:n]]


def analisar_canal(resumo: dict, slug: str) -> dict:
    canal = next((c for c in resumo.get("canais", []) if c.get("canal") == slug), None)
    plats = {p.get("plataforma"): _plataforma(p, slug) for p in (canal or {}).get("perfis", [])}
    com = {k: v for k, v in plats.items() if not v.get("sem_dados") and not v.get("zerado")}
    avisos = [a.get("texto") for p in (canal or {}).get("perfis", []) for a in p.get("avisos", [])]
    hist = _historico_fabrica(slug, com.get("youtube"))
    tend = _tendencias(slug)

    linhas = []
    for nome, p in com.items():
        top = "; ".join(f"\"{t}\" ({v} views" + (f", {r:.0f}% assistido" if _ok(r) else "") + ")" for t, v, r in p["top"])
        linhas.append(f"{nome}: mediana {p['mediana_views']:.0f} views. O que mais funcionou: {top}.")
        if p.get("fracos"):
            linhas.append(f"{nome}: o que menos funcionou: " + "; ".join(f"\"{t}\" ({v})" for t, v, _ in p["fracos"]) + ".")
        if _ok(p.get("retencao_top")) and _ok(p.get("retencao_fracos")) and p["retencao_top"] != p["retencao_fracos"]:
            linhas.append(f"{nome}: os mais vistos seguram {p['retencao_top']}% do vídeo; os menos vistos, "
                          f"{p['retencao_fracos']}%. Gancho e ritmo pesam mais que o tema.")
        elif _ok(p.get("retencao_media")):
            linhas.append(f"{nome}: retenção média {p['retencao_media']}%"
                          + (f", {p['assistido_s']} s assistidos em média." if _ok(p.get("assistido_s")) else "."))
    for nome, p in com.items():
        if p.get("passou"):
            x = p["passou"]
            linhas.append(f"{nome}: em média {x['media']}% ficam depois do 1º instante. Abertura que mais segurou: \"{x['melhor'][0]}\" "
                          f"({x['melhor'][1]:.0f}%); a que menos segurou: \"{x['pior'][0]}\" ({x['pior'][1]:.0f}%). Abra como a primeira.")
    sai = _trechos_fracos(canal, slug)
    if sai:
        linhas.append("onde mais gente saiu: " + "; ".join(sai) + ". Não repita esse tipo de trecho.")
    for nome, p in plats.items():
        if p.get("zerado"):
            qtd = "o único vídeo está" if p["n"] == 1 else f"os {p['n']} vídeos estão"
            linhas.append(f"{nome}: {qtd} com 0 views de verdade: a plataforma não está entregando "
                          "esse formato. Não use os títulos de lá como exemplo do que funciona.")
    if hist.get("juiz_x_views"):
        j = hist["juiz_x_views"]
        linhas.append(f"fábrica: vídeos com nota do juiz 8+ tiveram mediana {j['nota_8_ou_mais']:.0f} views; "
                      f"abaixo de 8, {j['abaixo_de_8']:.0f}.")
    if hist.get("problemas_recentes"):
        linhas.append("evite o que o juiz apontou nos últimos vídeos: " + "; ".join(hist["problemas_recentes"][:3]))
    for l in tend.get("linhas", [])[:3]:
        linhas.append(f"tendência ({tend.get('data')}): {l}")
    from .medir import linha_ab, linha_brief

    exp = linha_brief(slug)
    if exp:
        linhas.insert(0, exp)
    ab = linha_ab()
    if ab:
        linhas.insert(0, ab)

    return {"canal": slug, "tem_dados": bool(com) or any(p.get("zerado") for p in plats.values()), "plataformas": plats, "fabrica": hist,
            "tendencias": tend.get("linhas", []), "linhas": linhas[:10], "avisos": avisos,
            "em": int(time.time()), "data": datetime.now(SP).date().isoformat()}


def salvar(analise: dict) -> list[str]:
    """Grava a análise e registra na evolução o que entrou e saiu do brief. Devolve as linhas novas."""
    ESTADO.mkdir(exist_ok=True)
    slug = analise["canal"]
    antes = carregar(slug).get("linhas", [])
    depois = analise.get("linhas", [])
    novas = [l for l in depois if l not in antes]
    saiu = [l for l in antes if l not in depois]
    (ESTADO / f"analise-{slug}.json").write_text(json.dumps(analise, ensure_ascii=False, indent=2), encoding="utf-8")
    if novas or saiu:
        with (ESTADO / f"evolucao-{slug}.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps({"data": analise.get("data"), "entrou": novas, "saiu": saiu}, ensure_ascii=False) + "\n")
    return novas


def carregar(slug: str) -> dict:
    arq = ESTADO / f"analise-{slug}.json"
    return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {"linhas": []}


def recente(slug: str) -> bool:
    em = carregar(slug).get("em")
    return bool(em) and time.time() - em < VALIDADE_H * 3600


def brief(slug: str) -> str:
    """O brief de dados que entra no roteiro e no juiz."""
    a = carregar(slug)
    if not a.get("linhas"):
        return ""
    return f"Dados do canal ({a.get('data', 'sem data')}):\n- " + "\n- ".join(a["linhas"])


def contexto_para_roteiro(slug: str) -> str:  # nome antigo, mantido para quem já chama
    return brief(slug)

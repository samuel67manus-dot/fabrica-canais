"""Método "serie" (Os Sem-Manual): minissérie com história em ordem, elenco fixo e prancheta já dirigida.

Cada episódio é um arquivo series/<slug>/epNN.json (falas, planos, título, descrição). Aqui a nuvem só narra, abre o
tempo das cenas sem narração, renderiza, checa e devolve para a agenda. Não há escritor nem juiz: o roteiro é ficção
fechada e foi julgado antes de entrar na fila. Fila vazia = dia sem vídeo, nunca erro."""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace as N

import numpy as np
import soundfile as sf

from . import estado, lenda, orbita
from .config import RAIZ, ErroFabrica, carregar_canal, pasta_video
from .qualidade import checar_video, minimo_do_canal
from .render import capa, renderizar

PASTA = RAIZ / "series"
RESPIRO = 0.06  # a cena muda entra este tanto antes da palavra seguinte


class SemEpisodio(ErroFabrica):
    """Não há episódio para este dia: o dia é pulado sem marcar falha."""


def episodios(slug: str) -> dict[int, Path]:
    return {int(p.stem[2:]): p for p in sorted((PASTA / slug).glob("ep[0-9][0-9].json"))}


def pauta_de(slug: str, n: int) -> str:
    return f"{slug} episódio {n:02d}"


def escolher(slug: str, dia: str) -> int:
    """O menor episódio que ainda não foi enviado. Nunca passa na frente de um episódio já agendado para depois."""
    enviados = {r.get("pauta"): d for d, r in estado.ler().get(slug, {}).items()
                if (r.get("youtube") or {}).get("ok") and d != dia}
    fila = [n for n in episodios(slug) if pauta_de(slug, n) not in enviados]
    if not fila:
        raise SemEpisodio(f"{slug} {dia}: fila vazia, nenhum episódio novo em series/{slug}/")
    if any(d > dia for d in enviados.values()):
        raise SemEpisodio(f"{slug} {dia}: já há episódio agendado para depois; pulo o dia para não trocar a ordem")
    print(f"[serie] {slug}: episódio {fila[0]}; depois dele restam {len(fila) - 1} na fila", flush=True)
    return fila[0]


def montar(ep: dict, elenco: list, canal: dict, wav: Path) -> dict:
    """Narra e devolve as propriedades da composição Orbita. Plano com `b` acompanha a fala; com `seg` é cena muda."""
    planos = [dict(p) for p in ep["planos"]]
    falados = [p for p in planos if p.get("b")]
    bat, pal, tot, motor = lenda.narrar(ep["falas"], canal, wav)
    rot = N(batidas=[N(fala_pt=f) for f in ep["falas"]])
    pr = N(planos=[N(batida=p["b"], trecho_pt=p["tr"]) for p in falados])
    for p, (t, d) in zip(falados, orbita.tempos(pr, rot, "pt", pal, tot)):
        p |= {"t": float(t), "d": float(d)}
    blocos = []  # (índice do 1º plano mudo, planos mudos)
    for i, p in enumerate(planos):
        if not p.get("b"):
            if i and not planos[i - 1].get("b"):
                blocos[-1][1].append(p)
            else:
                blocos.append((i, [p]))
    voz, taxa = sf.read(wav)
    mudos = []
    for i, bloco in reversed(blocos):  # de trás para a frente: o que já está pronto só anda para a direita
        antes = planos[i - 1]
        corte = bat[antes["b"]]["t"] - RESPIRO if antes["b"] < len(bat) else tot
        for p in bloco:  # o congelamento do golpe soma tempo ao plano
            p["d"] = p["seg"] + sum(k["dur"] for k in (p.get("pos") or {}).get("para", []))
        abre = sum(p["d"] for p in bloco)
        voz = np.concatenate([voz[:int(corte * taxa)], np.zeros(int(abre * taxa)), voz[int(corte * taxa):]])
        for p in planos[i + len(bloco):]:
            p["t"] += abre
        pal = [(a + (abre if a >= corte else 0), b, w) for a, b, w in pal]
        bat = [b | {"t": b["t"] + (abre if b["t"] >= corte else 0)} for b in bat]
        mudos = [(corte, corte + abre)] + [(a + abre, z + abre) for a, z in mudos]
        antes["d"], t = corte - antes["t"], corte
        for p in bloco:
            p["t"] = t
            t += p["d"]
        if i + len(bloco) < len(planos):
            prox = planos[i + len(bloco)]
            prox["d"] += prox["t"] - t
            prox["t"] = t
        tot += abre
    sf.write(wav, voz, taxa)
    leg = lenda.legendas(pal, bat)
    for li in leg:
        for a, _ in mudos:
            if li[0] < a < li[1]:
                li[1] = round(a, 3)
    mus = canal.get("musica")
    return {"lang": "pt", "duracao": round(tot, 3), "audio": wav.name, "motor_voz": motor,
            "musica": {"arquivo": mus["arquivo"], "volume": mus.get("volume", 0.1)} if mus else None,
            "legendas": leg, "boca": lenda.boca(wav, tot), "ambiente": None,
            "direcao": ep.get("direcao") or {"paleta": "roxa", "transicao": "corte", "numero": "carimbo"},
            "elenco": elenco, "desenhos": ep.get("desenhos", []),
            "planos": [{k: v for k, v in p.items() if k not in ("b", "tr", "seg")} for p in planos]}


def produzir(slug: str, dia, rascunho: bool = False) -> dict:
    canal, chave = carregar_canal(slug), dia.isoformat()
    pasta = pasta_video(slug, dia)
    video, reg = pasta / "video.mp4", estado.registro(slug, chave)
    if reg.get("status") in ("pronto", "aguardando_aprovacao", "aprovado") and video.exists() and not rascunho:
        print(f"[produzir] {slug} {dia}: já pronto, pulando", flush=True)
        return reg
    n = escolher(slug, chave)
    ep = json.loads(episodios(slug)[n].read_text(encoding="utf-8"))
    elenco = json.loads((PASTA / slug / "elenco.json").read_text(encoding="utf-8"))
    wav = pasta / "narracao.wav"
    props = montar(ep, elenco, canal, wav)
    motor, total = props.pop("motor_voz"), props["duracao"]
    print(f"[serie] {slug} ep. {n}: voz {motor}, {total:.1f} s, {orbita.ritmo(props['planos'])}", flush=True)
    renderizar(props, wav, video, rascunho=rascunho, composicao="Orbita")
    if rascunho:
        return {"status": "rascunho"}
    problemas = checar_video(video, total, canal["duracao_alvo"], minimo_do_canal(canal))
    if problemas:
        raise ErroFabrica(f"{slug} ep. {n} reprovado na checagem: " + "; ".join(problemas))
    capa(video, min(1.2, total / 2), pasta / "capa.jpg")
    pauta = pauta_de(slug, n)
    meta = {k: ep.get(k) for k in ("titulo", "descricao", "tags", "hashtags", "palavra_chave")}
    meta |= {"pauta": pauta, "episodio": n, "roteiro_por": "serie", "metodo": "serie", "duracao": total,
             "motor_voz": motor, "nota_juiz": None, "falas": ep["falas"]}
    (pasta / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    status = "aguardando_aprovacao" if canal.get("aprovacao_humana") else "pronto"
    print(f"[produzir] {slug} {dia}: {status}, {total:.1f} s, \"{ep['titulo']}\"", flush=True)
    return estado.atualizar(slug, chave, pauta=pauta, episodio=n, status=status, titulo=ep["titulo"], nota_juiz=None,
                            duracao=total, roteiro_por="serie", metodo="serie", motor_voz=motor)

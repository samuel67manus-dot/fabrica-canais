"""Estado real dos vídeos no YouTube (27/12: o dono viu o Tiny sem vídeo, e o registro da fábrica só dizia
"agendado"). Uso: python -m fabrica.youtube_estado <canal|todos> <dia> [segurar:ID,ID]

Sem 3º argumento só lê: para cada canal, mostra os vídeos do registro de ontem a amanhã com privacidade,
horário agendado e processamento. Com segurar:..., tira o agendamento dos IDs dados (ficam privados, não são
apagados) — usado para o envio em dobro de 27/12, quando duas rodadas agendaram o mesmo dia."""
from __future__ import annotations

import sys
from datetime import date, timedelta

import requests

from . import central, estado
from .config import canais_ativos, canal_dono, carregar_canal, irmaos

API = "https://www.googleapis.com/youtube/v3"


def _tok(slug: str) -> str:
    return central.token("youtube", slug)["access_token"]


def ler(tok: str, ids: list[str]) -> list[dict]:
    if not ids:
        return []
    r = requests.get(f"{API}/videos", params={"part": "status,snippet,processingDetails", "id": ",".join(ids)},
                     headers={"authorization": f"Bearer {tok}"}, timeout=30)
    r.raise_for_status()
    return r.json().get("items") or []


def segurar(tok: str, video: dict) -> int:
    st = {k: v for k, v in video["status"].items() if k in ("privacyStatus", "embeddable", "license",
                                                           "publicStatsViewable", "selfDeclaredMadeForKids",
                                                           "containsSyntheticMedia")}
    st["privacyStatus"] = "private"
    r = requests.put(f"{API}/videos", params={"part": "status"}, json={"id": video["id"], "status": st},
                     headers={"authorization": f"Bearer {tok}"}, timeout=30)
    return r.status_code


def main(canal: str, dia: str, extra: str = "") -> int:
    d = date.fromisoformat(dia)
    dias = [(d + timedelta(days=k)).isoformat() for k in (-1, 0, 1)]
    alvo = set(extra.split(":", 1)[1].split(",")) if extra.startswith("segurar:") else set()
    slugs = canais_ativos() if canal in ("todos", "") else [canal]
    reg = estado.ler()
    for slug in slugs:
        yt = carregar_canal(slug).get("youtube") or {}
        if not yt:
            continue
        tok = _tok(canal_dono(slug))
        ids = [(r.get("youtube") or {}).get("id") for s in irmaos(slug) for k, r in (reg.get(s) or {}).items() if k in dias]
        ids = [i for i in ids if i] + sorted(alvo)
        for v in ler(tok, list(dict.fromkeys(ids))):
            if v["snippet"].get("channelId") != yt.get("channel_id"):
                continue
            s, p = v["status"], v.get("processingDetails") or {}
            print(f"[youtube] {slug} {v['id']}: {s.get('privacyStatus')} publishAt={s.get('publishAt')} "
                  f"upload={s.get('uploadStatus')} rejeicao={s.get('rejectionReason') or s.get('failureReason') or '-'} "
                  f"processo={p.get('processingStatus', '-')} | {v['snippet'].get('title', '')[:60]}", flush=True)
            if v["id"] in alvo:
                cod = segurar(tok, v)
                print(f"[youtube] {slug} {v['id']}: " + ("agendamento retirado (fica privado)" if cod == 200 else
                      f"o YouTube recusou tirar o agendamento (HTTP {cod}); a permissão da central só cobre envio"), flush=True)
                alvo.discard(v["id"])
    for i in sorted(alvo):
        print(f"[youtube] {i}: não achei em nenhum canal ativo; nada mudou", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))

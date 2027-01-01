"""Agenda no YouTube UM vídeo feito fora da rodada e aprovado pelo dono, no lugar do vídeo do dia do canal.
O título, a descrição e o horário saem como estão em avulsos/<slug>-<dia>.json. Não apaga nem mexe em vídeo que já existe:
se o dia já tem vídeo, para com o motivo. uso: python ferramentas/agendar_avulso.py avulsos/<arquivo>.json video.mp4 [--ensaio]"""
import hashlib
import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fabrica import estado, juiz, publicar_youtube as py, youtube_estado as ye  # noqa: E402
from fabrica.config import SP, ErroFabrica, carregar_canal, pode_publicar  # noqa: E402


def dia_livre(slug: str, dia: str, pauta: str) -> None:
    for d, r in estado.ler().get(slug, {}).items():
        if d == dia and ((r.get("youtube") or {}).get("ok") or r.get("status")):
            raise ErroFabrica(f"{slug} {dia}: o dia já tem registro ({r.get('status')}); nada foi enviado")
        if d != dia and (r.get("pauta") or "").strip().lower() == pauta.strip().lower():
            raise ErroFabrica(f"{slug}: a pauta já saiu em {d}; nada foi enviado")


def no_youtube(tok: str, dia: str, titulo: str) -> list[str]:
    """o que o próprio YouTube já tem para o dia (ou com o mesmo título) entre os 20 envios mais novos do canal, privados incluídos"""
    cab = {"authorization": f"Bearer {tok}"}
    c = requests.get(f"{py.API}/channels", params={"part": "contentDetails", "mine": "true"}, headers=cab, timeout=30); c.raise_for_status()
    lista = c.json()["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    p = requests.get(f"{py.API}/playlistItems", params={"part": "contentDetails", "playlistId": lista, "maxResults": 20}, headers=cab, timeout=30); p.raise_for_status()
    achados = []
    for v in ye.ler(tok, [i["contentDetails"]["videoId"] for i in p.json().get("items", [])]):
        q = v["status"].get("publishAt") or v["snippet"].get("publishedAt")
        d = datetime.fromisoformat(q.replace("Z", "+00:00")).astimezone(SP).date().isoformat() if q else ""
        if d == dia or v["snippet"]["title"] == titulo:
            achados.append(f"{v['id']} ({v['snippet']['title'][:50]}, {q})")
    return achados


def conferir(ped: dict, v: dict) -> list[str]:
    s, n = v["status"], v["snippet"]; erros = []
    if n["title"] != ped["titulo"]: erros.append("título diferente")
    if n["description"].strip() != ped["descricao"].strip(): erros.append("descrição diferente")
    if not s.get("publishAt") or datetime.fromisoformat(s["publishAt"].replace("Z", "+00:00")) != datetime.fromisoformat(ped["quando"].replace("Z", "+00:00")): erros.append(f"horário {s.get('publishAt')}")
    if s.get("privacyStatus") != "private": erros.append(f"privacidade {s.get('privacyStatus')}")
    return erros


def main(arq: str, video: str, ensaio: bool = False, capa: str = "") -> int:
    ped, video = json.loads(Path(arq).read_text(encoding="utf-8")), Path(video); slug, dia = ped["canal"], ped["dia"]; canal = carregar_canal(slug)
    quando = datetime.fromisoformat(ped["quando"].replace("Z", "+00:00"))
    if hashlib.sha256(video.read_bytes()).hexdigest() != ped["sha256"]: raise ErroFabrica("o vídeo não é o aprovado")
    if quando.astimezone(SP).date().isoformat() != dia or quando < datetime.now(timezone.utc) + timedelta(minutes=30): raise ErroFabrica("horário fora do dia pedido ou perto demais")
    if ped.get("nota_regua") is not None and not (canal.get("so_com_nota") and ped["nota_regua"] >= juiz.minimo_para_ir_ao_ar(canal)):
        raise ErroFabrica(f"nota {ped['nota_regua']}: o canal não publica com essa nota")  # 01/01/2027: canais novos, liberados pela nota
    dia_livre(slug, dia, ped["pauta"]); ok, motivo = pode_publicar(canal, True)
    if not ok: raise ErroFabrica(motivo)
    tok = ye._tok(slug); ja = no_youtube(tok, dia, ped["titulo"])
    if ja: raise ErroFabrica("o YouTube já tem vídeo para esse dia: " + "; ".join(ja) + "; nada foi enviado")
    if ensaio: print("[avulso] ensaio: dia livre no registro e no YouTube; enviaria", ped["titulo"], ped["quando"], flush=True); return 0
    original = py.corpo
    py.corpo = lambda c, m, q: (lambda b: {**b, "snippet": {**b["snippet"], "description": ped["descricao"]}})(original(c, m, q))  # exatamente o texto aprovado
    try: res = py.enviar(canal, video, {"titulo": ped["titulo"], "descricao": ped["descricao"], "tags": ped["tags"], "palavra_chave": ped["palavra_chave"]}, quando)
    finally: py.corpo = original
    base = dict(pauta=ped["pauta"], titulo=ped["titulo"], palavra_chave=ped["palavra_chave"], duracao=ped["duracao"], status="pronto", avulso=True, visual=ped.get("visual"),
                **({"nota_regua": ped["nota_regua"]} if ped.get("nota_regua") is not None else {"aprovado_pelo_dono": True}), braco="", youtube={"ok": True, **res})  # sem nota_juiz nem braço: não entra nos testes em andamento
    estado.atualizar(slug, dia, **base); print("[avulso] enviado:", res, flush=True); v = {}
    for _ in range(12):  # lê de volta do YouTube
        v = next(iter(ye.ler(tok, [res["id"]])), {})
        if v and (v.get("processingDetails") or {}).get("processingStatus") != "processing": break
        time.sleep(15)
    erros = conferir(ped, v) if v else ["o YouTube não devolveu o vídeo"]
    estado.atualizar(slug, dia, conferido_no_youtube={"quando": datetime.now(timezone.utc).isoformat(timespec="seconds"), "erros": erros, "publishAt": (v.get("status") or {}).get("publishAt"),
                     "privacidade": (v.get("status") or {}).get("privacyStatus"), "envio": (v.get("status") or {}).get("uploadStatus"), "processamento": (v.get("processingDetails") or {}).get("processingStatus"),
                     "titulo": (v.get("snippet") or {}).get("title"), "descricao_igual": (v.get("snippet") or {}).get("description", "").strip() == ped["descricao"].strip()})
    print("[avulso] conferido:", erros or "tudo igual ao aprovado", flush=True)
    if capa and not py.enviar_capa(canal, res["id"], Path(capa)): print("[avulso] a miniatura não subiu; o vídeo está agendado", flush=True)
    return 1 if erros else 0


def so_capa(arq: str, jpg: str) -> int:
    """Miniatura de um vídeo avulso que já está no YouTube (o canal só aceita depois do telefone verificado)."""
    ped = json.loads(Path(arq).read_text(encoding="utf-8")); slug, dia = ped["canal"], ped["dia"]; canal = carregar_canal(slug)
    reg = estado.ler().get(slug, {}).get(dia, {}); vid = (reg.get("youtube") or {}).get("id")
    if not vid or not reg.get("avulso") or reg.get("titulo") != ped["titulo"]: raise ErroFabrica(f"{slug} {dia}: o vídeo deste pedido não está no registro; nada foi enviado")
    if Path(jpg).read_bytes()[:3] != b"\xff\xd8\xff" or Path(jpg).stat().st_size > 2_000_000: raise ErroFabrica("a miniatura precisa ser JPG de até 2 MB")
    if not py.enviar_capa(canal, vid, Path(jpg)): return 1
    time.sleep(10); v = next(iter(ye.ler(ye._tok(slug), [vid])), {}); erros = conferir(ped, v) if v else ["o YouTube não devolveu o vídeo"]
    estado.atualizar(slug, dia, capa={"quando": datetime.now(timezone.utc).isoformat(timespec="seconds"), "erros": erros})
    print(f"[avulso] miniatura aceita em {vid}; agendamento depois dela:", erros or "igual ao aprovado", "| tamanhos:", ", ".join((v.get("snippet") or {}).get("thumbnails", {})), flush=True)
    return 1 if erros else 0


if __name__ == "__main__":
    if "--so-capa" in sys.argv: sys.exit(so_capa(sys.argv[1], sys.argv[2]))
    sys.exit(main(sys.argv[1], sys.argv[2], "--ensaio" in sys.argv, next((a[7:] for a in sys.argv if a.startswith("--capa=")), "")))

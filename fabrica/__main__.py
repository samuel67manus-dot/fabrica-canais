"""Uso:
  python -m fabrica analisar [--arquivo resumo.json]
  python -m fabrica produzir --canal tiny-big-facts --data amanha [--rascunho]
  python -m fabrica publicar --canal tiny-big-facts --data amanha --plataforma youtube [--real]
  python -m fabrica aprovar  --canal clean-gateway --data 2026-12-20
  python -m fabrica ciclo    --data amanha [--real]       # analisar + produzir + agendar YouTube
Sem --real nada sai do computador: o envio vira ensaio e mostra o que seria mandado.
"""
from __future__ import annotations

import argparse
import json
import sys
import traceback

from . import analise, central, estado, pauta, roteiro
from .config import ErroFabrica, carregar_canal, data_alvo, horario_publicacao, pasta_video, pode_publicar, todos_canais
from .qualidade import DURACAO_MINIMA, checar_video, nota_retencao
from .render import capa, montar_props, renderizar
from .voz import narrar

NOTA_MINIMA = 6.0


def log(msg: str) -> None:
    print(msg, flush=True)


def cmd_analisar(args) -> int:
    if args.arquivo:
        dados = json.loads(open(args.arquivo, encoding="utf-8").read())
    else:
        from .central import resumo

        dados = resumo()
    for slug in todos_canais():
        a = analise.analisar_canal(dados, slug)
        analise.salvar(a)
        log(f"[analise] {slug}: " + (" | ".join(a["linhas"]) if a["linhas"] else "sem dados ainda"))
        for av in a.get("avisos", []):
            log(f"[aviso] {slug}: {av}")
    return 0


def _avisar_central(slug: str, dia, status: str, motivo: str = "") -> None:
    try:
        central.marcar_roteiro(slug, dia.isoformat(), status, motivo)
    except ErroFabrica as e:
        log(f"[central] não consegui marcar o roteiro como {status}: {e}")


def produzir(slug: str, dia, rascunho: bool = False) -> dict:
    canal = carregar_canal(slug)
    reg = estado.registro(slug, dia.isoformat())
    pasta = pasta_video(slug, dia)
    video = pasta / "video.mp4"
    if reg.get("status") in ("pronto", "aguardando_aprovacao", "aprovado") and video.exists() and not rascunho:
        log(f"[produzir] {slug} {dia}: já pronto, pulando")
        return reg
    try:
        pronto = central.roteiro_pronto(slug, dia.isoformat())
    except ErroFabrica as e:
        log(f"[central] sem roteiro pronto ({e}); escrevo aqui")
        pronto = None
    tema = (pronto or {}).get("pauta") or reg.get("pauta") or pauta.escolher(canal)
    log(f"[produzir] {slug} {dia}: pauta = {tema}")
    contexto = analise.contexto_para_roteiro(slug)
    feedback = ""
    origem = ""
    for tentativa in (1, 2):
        rot, origem = roteiro.gerar_roteiro(canal, tema, contexto, feedback, (pronto or {}).get("roteiro"))
        log(f"[roteiro] tentativa {tentativa}: escrito por {origem}")
        erros = roteiro.validar_roteiro(rot, canal)
        if erros:
            log(f"[roteiro] tentativa {tentativa} reprovada: {'; '.join(erros)}")
            if origem == "central":
                _avisar_central(slug, dia, "reprovado", "; ".join(erros))
            feedback = "; ".join(erros)
            continue
        cenas_in = [c.model_dump() for c in rot.cenas]
        cenas, palavras, duracao = narrar(cenas_in, canal, pasta / "narracao.wav")
        if duracao < DURACAO_MINIMA:
            log(f"[roteiro] tentativa {tentativa}: fala de {duracao:.1f} s, menos de 1 minuto")
            if origem == "central":
                _avisar_central(slug, dia, "reprovado", f"fala de {duracao:.0f} s; precisa passar de 1 minuto")
            feedback = f"a fala narrada ficou com {duracao:.0f} s; escreva mais para chegar a 62 a 80 s (mais de 1 minuto)"
            erros = [feedback]
            continue
        nota, motivos = nota_retencao(rot.model_dump(), cenas, duracao)
        log(f"[retencao] nota {nota}/10" + (f" ({'; '.join(motivos)})" if motivos else ""))
        if nota < NOTA_MINIMA and tentativa == 1:
            if origem == "central":
                _avisar_central(slug, dia, "reprovado", f"nota {nota}: " + "; ".join(motivos))
            feedback = "nota de retenção baixa: " + "; ".join(motivos)
            continue
        break
    else:
        raise ErroFabrica(f"roteiro reprovado duas vezes: {feedback}")
    if erros:
        raise ErroFabrica(f"roteiro reprovado: {'; '.join(erros)}")

    props = montar_props(canal, cenas, palavras, "narracao.wav", duracao)
    renderizar(props, pasta / "narracao.wav", video, rascunho=rascunho)
    problemas = [] if rascunho else checar_video(video, duracao, canal["duracao_alvo"])
    if problemas:
        raise ErroFabrica("vídeo reprovado: " + "; ".join(problemas))
    capa(video, min(1.2, duracao / 2), pasta / "capa.jpg")
    meta = {**rot.model_dump(), "pauta": tema, "roteiro_por": origem, "nota_retencao": nota, "motivos": motivos, "duracao": duracao}
    (pasta / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    status = "rascunho" if rascunho else ("aguardando_aprovacao" if canal.get("aprovacao_humana") else "pronto")
    if not rascunho and origem == "central":
        _avisar_central(slug, dia, "usado")
    log(f"[produzir] {slug} {dia}: {status}, {duracao:.1f} s, nota {nota}, título \"{rot.titulo}\"")
    if rascunho:
        return {"status": status}
    return estado.atualizar(slug, dia.isoformat(), pauta=tema, status=status, titulo=rot.titulo, nota=nota,
                            duracao=duracao, roteiro_por=origem)


def publicar(slug: str, dia, plataforma: str, real: bool) -> dict:
    canal = carregar_canal(slug)
    reg = estado.registro(slug, dia.isoformat())
    pasta = pasta_video(slug, dia)
    video, arq_meta = pasta / "video.mp4", pasta / "meta.json"
    if reg.get(plataforma, {}).get("ok"):
        log(f"[publicar] {slug} {dia} {plataforma}: já enviado")
        return reg
    if reg.get("status") == "aguardando_aprovacao":
        raise ErroFabrica(f"{slug} {dia}: esperando sua aprovação (python -m fabrica aprovar ...)")
    if reg.get("status") not in ("pronto", "aprovado") or not video.exists():
        raise ErroFabrica(f"{slug} {dia}: vídeo não está pronto")
    meta = json.loads(arq_meta.read_text(encoding="utf-8"))
    cfg = canal[plataforma]
    quando = horario_publicacao(dia, cfg.get("horario", "19:00"))
    pode, motivo = pode_publicar(canal, real)
    if not pode:
        log(f"[ensaio] {slug} {plataforma}: enviaria \"{meta['titulo']}\" para {quando.isoformat()} ({motivo})")
        return {"ensaio": True, "motivo": motivo}
    if plataforma == "youtube":
        from .publicar_youtube import enviar

        res = enviar(canal, video, meta, quando)
        if res["ficou_sem_agendamento"]:
            log("[aviso] YouTube aceitou o vídeo mas ele ficou privado, sem horário de publicação: confira no Studio")
    else:
        from .publicar_tiktok import enviar

        res = enviar(canal, video, meta)
    log(f"[publicar] {slug} {plataforma}: {res}")
    return estado.atualizar(slug, dia.isoformat(), **{plataforma: {"ok": True, **res}})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="fabrica")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analisar")
    a.add_argument("--arquivo")
    for nome in ("produzir", "publicar", "aprovar", "ciclo"):
        p = sub.add_parser(nome)
        p.add_argument("--canal", default="todos")
        p.add_argument("--data", default="amanha")
        p.add_argument("--real", action="store_true")
        p.add_argument("--rascunho", action="store_true")
        p.add_argument("--plataforma", choices=["youtube", "tiktok"], default="youtube")
    args = ap.parse_args(argv)
    if args.cmd == "analisar":
        return cmd_analisar(args)
    dia = data_alvo(args.data)
    canais = todos_canais() if args.canal == "todos" else [args.canal]
    falhas = 0
    for slug in canais:
        try:
            if args.cmd == "aprovar":
                estado.atualizar(slug, dia.isoformat(), status="aprovado")
                log(f"[aprovar] {slug} {dia}: aprovado")
                continue
            if args.cmd in ("produzir", "ciclo"):
                produzir(slug, dia, rascunho=args.rascunho)
            if args.cmd == "publicar" or (args.cmd == "ciclo" and not args.rascunho):
                reg = estado.registro(slug, dia.isoformat())
                if args.cmd == "ciclo" and reg.get("status") == "aguardando_aprovacao":
                    log(f"[ciclo] {slug} {dia}: pronto, esperando sua aprovação antes de agendar")
                    continue
                publicar(slug, dia, args.plataforma, args.real)
        except ErroFabrica as e:
            falhas += 1
            log(f"[ERRO] {slug} {dia}: {e}")
        except Exception:  # erro inesperado: mostra o rastro, segue para o próximo canal
            falhas += 1
            log(f"[ERRO] {slug} {dia}: inesperado")
            traceback.print_exc()
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())

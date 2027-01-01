"""Relatório semanal (decisão do dono, 19/12/2026): o que a fábrica fez em 7 dias, em uma issue do repositório.

O repositório é público, então aqui só entra operação: vídeos publicados, dias pulados, rodadas com falha, canais em
alerta e filas perto do fim. Nenhuma view, retenção ou inscrito: isso fica no YouTube Studio e na central.

Uso: python -m fabrica.relatorio [--execucoes execucoes.json] [--hoje AAAA-MM-DD]
execucoes.json é a saída de `gh run list --json workflowName,conclusion,createdAt,url` (o workflow relatorio.yml gera).
Só precisa de pyyaml e pydantic: roda num job leve, sem torch nem render."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timedelta

from . import corte, estado, molde, pauta
from .config import ESTADO, RAIZ, SP, canais_ativos, canais_cadastrados, carregar_canal, todos_canais
from .plano import dia_do_canal

DIAS = 7
FILA_CURTA = 7   # menos que isso = seca em até 7 dias no ritmo de 1 vídeo por dia


def _ok(reg: dict) -> bool:
    return bool((reg.get("youtube") or {}).get("ok"))


def publicados(slug: str, dias: list[str]) -> tuple[list[str], list[str]]:
    """Dias da janela com vídeo enviado ao YouTube e dias pulados (só a partir do 1º registro do canal)."""
    regs = estado.ler().get(slug, {})
    feitos = [d for d in dias if _ok(regs.get(d, {}))]
    canal = carregar_canal(slug)
    pulados = [d for d in dias if regs and d >= min(regs) and d not in feitos and dia_do_canal(canal, date.fromisoformat(d))]
    return feitos, pulados


def fila(canal: dict) -> tuple[int, bool]:
    """Quantos vídeos a fila do canal ainda rende e se a fábrica a repõe sozinha (com o Claude)."""
    slug = canal["slug"]
    if canal.get("metodo") == "serie":
        # mesma conta de serie.escolher, sem importar o módulo (ele puxa numpy e o render)
        enviados = {r.get("pauta") for r in estado.ler().get(slug, {}).values() if _ok(r)}
        eps = [int(p.stem[2:]) for p in (RAIZ / "series" / slug).glob("ep[0-9][0-9].json")]
        return sum(f"{slug} episódio {n:02d}" not in enviados for n in eps), bool(canal.get("escrever_episodios"))
    usadas = estado.pautas_usadas(slug)
    return sum(pauta.separar(p)[1].lower() not in usadas for p in pauta._banco(canal.get("pautas", slug))), True


def _dia(e: dict) -> date:
    return datetime.fromisoformat(e["createdAt"].replace("Z", "+00:00")).astimezone(SP).date()


def falhas(execucoes: list[dict], inicio: date, fim: date) -> tuple[int, list[dict]]:
    """Rodadas do GitHub Actions criadas na janela (dia de São Paulo) e as que falharam."""
    na_janela = [e for e in execucoes if inicio <= _dia(e) <= fim]
    return len(na_janela), [e for e in na_janela if e.get("conclusion") == "failure"]


def montar(hoje: date, execucoes: list[dict] | None = None) -> str:
    fim = hoje - timedelta(days=1)
    inicio = fim - timedelta(days=DIAS - 1)
    dias = [(inicio + timedelta(days=i)).isoformat() for i in range(DIAS)]
    diarios = todos_canais()   # canais no ar: é deles que se espera 1 vídeo por dia
    ativos = canais_ativos()
    nomes = {s: carregar_canal(s)["nome"] for s in canais_cadastrados()}

    linhas_pub, linhas_pulo, total, n_pulados = [], [], 0, 0
    for slug in canais_cadastrados():
        feitos, pulados = publicados(slug, dias)
        total += len(feitos)
        if feitos or slug in diarios:
            linhas_pub.append(f"- {nomes[slug]}: {len(feitos)}" + ("" if slug in ativos else " (canal pausado)"))
        if pulados and slug in diarios and carregar_canal(slug).get("publicar"):
            n_pulados += len(pulados)
            linhas_pulo.append(f"- {nomes[slug]}: {', '.join(d[8:] + '/' + d[5:7] for d in pulados)}")

    marcados = corte.marcados()
    na_regra = [s for s in ativos if (marcados.get(s) or {}).get("corta")]
    cegos = [s for s in ativos if (marcados.get(s) or {}).get("cego_avisado")]
    linhas_alerta = [f"- {nomes[s]}: regra de corte atingida desde {marcados[s]['desde']}. Proposta: pausar o canal."
                     for s in na_regra]
    linhas_alerta += [f"- {nomes[s]}: publica sem medição de views (a central não entrega os números)." for s in cegos]

    linhas_fila = []
    for slug in diarios:
        resta, repoe = fila(carregar_canal(slug))
        if resta < FILA_CURTA:
            linhas_fila.append(f"- {nomes[slug]}: {resta} na fila. " + (
                "A fábrica escreve mais sozinha; se o limite do Claude acabar, seca nesse prazo." if repoe
                else "Ninguém repõe: precisa de pauta nova."))

    arq = ESTADO / "melhoria.jsonl"   # uma linha por rodada da rotina de melhoria (fabrica/melhoria.py)
    rodadas = [json.loads(l) for l in arq.read_text(encoding="utf-8").splitlines() if l.strip()] if arq.exists() else []
    linhas_melhoria = [f"- {r['data'][8:]}/{r['data'][5:7]}: {r.get('resultado')} ({r.get('motivo')})"
                       for r in rodadas if dias[0] <= r.get("data", "") <= dias[-1]]

    linhas_molde = molde.sinais(diarios)

    br = lambda d: d.strftime("%d/%m")
    n_falhas = "?"
    linhas_falha = ["- Sem a lista de execuções (rode pelo workflow `relatorio`)."]
    if execucoes is not None:
        n_exec, quebradas = falhas(execucoes, inicio, fim)
        n_falhas = str(len(quebradas))
        linhas_falha = [f"- {e.get('workflowName', '?')}, {br(_dia(e))}: {e.get('url', '')}" for e in quebradas[:15]]
        linhas_falha.insert(0, f"{len(quebradas)} de {n_exec} rodadas falharam." if quebradas else f"Nenhuma falha em {n_exec} rodadas.")

    partes = [
        f"Semana de {br(inicio)} a {br(fim)}: {total} vídeos publicados, {n_pulados} dias "
        f"pulados, {n_falhas} rodadas com falha, {len(linhas_alerta)} canais em alerta, {len(linhas_fila)} filas perto do fim.",
        "## Vídeos publicados pela fábrica", *linhas_pub,
        "## Dias pulados", *(linhas_pulo or ["Nenhum."]),
        "## Rodadas com falha", *linhas_falha,
        "## Canais em alerta", *(linhas_alerta or ["Nenhum."]),
        "## Filas que secam em 7 dias", *(linhas_fila or ["Nenhuma."]),
        "## Repetições para variar", *(linhas_molde or ["Nenhuma."]),
        "## Rotina de melhoria", *(linhas_melhoria or ["Nenhuma rodada na semana."]),
        "",
        "Sem números de audiência aqui: o repositório é público. Views e retenção ficam no YouTube Studio e na central.",
    ]
    return "\n".join(partes) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="fabrica.relatorio")
    ap.add_argument("--execucoes")
    ap.add_argument("--hoje")
    args = ap.parse_args(argv)
    execs = json.loads(open(args.execucoes, encoding="utf-8").read()) if args.execucoes else None
    hoje = date.fromisoformat(args.hoje) if args.hoje else datetime.now(SP).date()
    sys.stdout.reconfigure(encoding="utf-8")   # Windows: o console padrão não escreve acento em arquivo
    sys.stdout.write(montar(hoje, execs))
    return 0


if __name__ == "__main__":
    sys.exit(main())

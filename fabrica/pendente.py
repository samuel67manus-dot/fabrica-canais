"""Vídeo pronto que ficou sem a nota do juiz (01/01/2027, dono: "concerte isso, pq o juiz nao esta funcionando?").

O vídeo fica guardado no artefato da rodada, com o pedido exato que o juiz ia receber (juiz-entradas/), e o estado marca
`aguardando_juiz` com o endereço dele. As rodadas seguintes baixam o arquivo e pedem só a nota: não escrevem, não montam e não
gastam tentativa do dia. Sem nota, nada vai ao ar.

  python -m fabrica.pendente CMD CANAL DIA   ->  baixa os vídeos que esperam nota para saida/ (usa o gh do GitHub Actions)
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import date, timedelta
from pathlib import Path

from . import efeitos, estado, juiz
from .config import ErroFabrica, carregar_canal, pasta_video
from .limite import EsperaNota

AGUARDA = "aguardando_juiz"


def espera(reg: dict) -> bool:
    """O registro do dia tem vídeo pronto sem nota? Vale também para os `pronto` sem nota de antes desta regra."""
    if (reg.get("youtube") or {}).get("ok"):
        return False
    return reg.get("status") == AGUARDA or (reg.get("status") in ("pronto", "aprovado") and "nota_juiz" in reg and reg["nota_juiz"] is None)


def onde() -> dict:
    """Endereço do artefato desta rodada, para a próxima achar o vídeo."""
    if not os.environ.get("GITHUB_RUN_ID"):
        return {}
    return {"rodada": os.environ["GITHUB_RUN_ID"], "artefato": f"{os.environ.get('PREFIXO', 'videos')}-{os.environ.get('DIA', '')}"}


def _refazer(slug: str, dia, por_que: str) -> dict:
    print(f"[juiz] {slug} {dia}: {por_que}; o vídeo é refeito", flush=True)
    return estado.atualizar(slug, dia.isoformat(), status="refazer", guardado=None)


def julgar(slug: str, dia) -> dict:
    """Pede a nota do vídeo guardado e fecha o estado do dia. Sem resposta do juiz, EsperaNota (ou LimiteClaude) e nada muda."""
    canal, pasta = carregar_canal(slug), pasta_video(slug, dia)
    video, arq = pasta / "video.mp4", pasta / "meta.json"
    if not video.exists() or not arq.exists():
        return _refazer(slug, dia, "o arquivo guardado não está mais no GitHub")
    if not (pasta / "juiz-entradas" / f"{juiz.digital(video)}.json").exists():
        return _refazer(slug, dia, "falta o pedido do juiz junto do vídeo")
    try:
        ver = juiz.rejulgar(canal, video)
    except ErroFabrica as e:
        raise type(e)(f"{slug} {dia}: vídeo pronto, ainda sem a nota do juiz ({e})") if type(e) is not ErroFabrica else \
            EsperaNota(f"{slug} {dia}: vídeo pronto, ainda sem a nota do juiz ({e})") from e
    serie = canal.get("metodo") == "serie"  # ficção em ordem: a nota fica registrada, não barra episódio
    if ver.erro_de_fato and not serie:
        return _refazer(slug, dia, f"o juiz achou erro de fato ({ver.erro_de_fato_qual})")
    status = "aguardando_aprovacao" if canal.get("aprovacao_humana") else "pronto"
    if not serie and canal.get("so_com_nota") and ver.nota < juiz.minimo_para_ir_ao_ar(canal):
        status = "abaixo_da_nota"
    if (pasta / "props.json").exists() and (pasta / "narracao.wav").exists():  # o vídeo guardado saiu com o som antigo: o Claude estava fora
        shutil.copy(pasta / "props.json", pasta / "melhor-props.json"); shutil.copy(pasta / "narracao.wav", pasta / "melhor-som.wav")
        som = efeitos.aplicar(canal, pasta, video)
    else:
        som = None
    meta = json.loads(arq.read_text(encoding="utf-8")) | ({"som": som} if som else {})
    meta |= {"nota_juiz": ver.nota, "juiz_versao": juiz.versao_ativa(), "juiz": ver.model_dump()}
    arq.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[juiz] {slug} {dia}: nota {ver.nota}/10 para o vídeo guardado, {status}", flush=True)
    return estado.atualizar(slug, dia.isoformat(), status=status, nota_juiz=ver.nota, juiz_versao=juiz.versao_ativa(),
                            juiz_problemas=ver.problemas[:3], guardado=None, julgado_depois=True, **({"som": "antigo (falhou)" if som.get("erro") else "novo"} if som else {}))


def baixar(slugs: list, dias: list) -> int:
    """Traz do GitHub os vídeos que esperam nota. Falha de um não segura os outros: sem o arquivo, o vídeo é refeito."""
    n = 0
    for slug in slugs:
        for dia in dias:
            reg = estado.registro(slug, dia.isoformat())
            g = reg.get("guardado") or {}
            if not espera(reg) or not g.get("rodada"):
                continue
            with tempfile.TemporaryDirectory() as t:
                r = subprocess.run(["gh", "run", "download", str(g["rodada"]), "-n", str(g["artefato"]), "--dir", t], capture_output=True, text=True)
                achou = next((m.parent for m in Path(t).rglob("meta.json") if m.parent.name == dia.isoformat() and m.parent.parent.name == slug
                              and (m.parent / "video.mp4").exists()), None)
                if r.returncode or not achou:
                    print(f"[juiz] {slug} {dia}: não baixei o vídeo guardado ({(r.stderr or 'não está no artefato').strip()[:150]})", flush=True)
                    continue
                destino = pasta_video(slug, dia)
                shutil.rmtree(destino)
                shutil.copytree(achou, destino)
                n += 1
                print(f"[juiz] {slug} {dia}: vídeo guardado na rodada {g['rodada']} de volta; falta só a nota", flush=True)
    return n


def main(argv=None) -> int:
    from .config import canais_cadastrados, todos_canais

    cmd, canal, dia = (argv or sys.argv[1:])[:3]
    d = date.fromisoformat(dia)
    slugs = todos_canais("principal" if canal == "todos" else "novos") if canal in ("todos", "novos") else \
        [c.strip() for c in canal.split(",") if c.strip() in canais_cadastrados()]
    print(f"[juiz] {baixar(slugs, [d, d + timedelta(days=1)] if cmd == 'conferir' else [d])} vídeo(s) esperando só a nota", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

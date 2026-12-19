"""Julgar o vídeo pronto: o Claude Code olha quadros de verdade do MP4 e dá nota com as skills de julgamento.

É o passo "julgar e identificar" do ciclo fazer → julgar → identificar → melhorar (até 7 voltas).
O código já reprovou o que tem regra (duração, cortes, tela preta, quadro congelado, volume);
o juiz só entra no que pede olho: o gancho prende? a tela muda o tempo todo? dá vontade de rever?
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

from . import skills
from .config import ErroFabrica

QUADROS = 12
NOTA_APROVA = float(os.environ.get("FABRICA_NOTA_JUIZ", "8"))


class Veredito(BaseModel):
    nota: float = Field(ge=0, le=10, description="0 a 10: chance de segurar o público do canal até o fim.")
    problemas: list[str] = Field(description="Cada problema visto, com o segundo e o quadro (ex.: '12 s: texto cobre o objeto').")
    correcoes: str = Field(description="O que mudar no roteiro na próxima volta, em instruções curtas e concretas.")


INSTRUCOES = """Você é o juiz de qualidade de Shorts animados em 2D feitos em código (Remotion).
Recebe quadros reais do vídeo, a lista de cenas com os tempos e o roteiro. Abra cada imagem com Read.
Julgue como o público do canal: gancho dos 3 primeiros segundos, se a tela muda a cada 2 a 3 s, se o
texto na tela se lê no celular sem cobrir o que importa, variedade de planos, se a virada surpreende e
se o final volta ao gancho. Dados reais do canal (19/12/2026): Shorts de 62-74 s perdiam metade do
público; quem sai, sai no começo. A duração alvo vem no pedido (curta; a completa existe só para TikTok com
10 mil+ seguidores); cobre o ritmo dentro dela. Cobre com rigor, nesta ordem:
1) Quadro 0 (o primeiro): já tem movimento e o texto do gancho legível? Tela branca, vazia ou texto ainda
   entrando no quadro 0 é problema grave (o feed mostra esse quadro antes do som).
2) A fala do primeiro segundo já é o fato/pergunta? Abertura morna derruba a nota para no máximo 6.
3) Duração dentro do alvo do canal e nenhuma cena enrolando.
4) Loop: o último quadro e a última frase emendam no primeiro? Cartão de "siga" ou fim parado é problema.
5) Parece molde repetido? Compare só com o que o pedido trouxer (títulos recentes e sequência de cenas do
   último vídeo); se o pedido não trouxer, não julgue este item.
Seja duro: 8 é bom de verdade, 6 é mediano. Só aponte o que viu nos quadros
ou no roteiro; não invente. Em 'correcoes', escreva só o que o roteiro pode mudar (cenas, falas, textos,
tipos de cena, ordem), porque o visual de cada tipo de cena é fixo no código."""


def quadros(video: Path, pasta: Path, duracao: float, n: int = QUADROS) -> list[Path]:
    """Tira n quadros espalhados pelo vídeo (o 1º é o quadro 0, que o feed mostra antes do som)."""
    pasta.mkdir(parents=True, exist_ok=True)
    tempos = [0.0] + [duracao * i / (n - 1) for i in range(1, n - 1)] + [max(0.0, duracao - 0.5)]
    saida = []
    for i, t in enumerate(tempos):
        arq = pasta / f"q{i:02d}-{t:05.1f}s.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
             "-vf", "scale=540:-2", "-q:v", "4", str(arq)],
            check=True,
        )
        saida.append(arq)
    return saida


def julgar(canal: dict, roteiro: dict, cenas: list[dict], video: Path, duracao: float,
           brief_dados: str = "") -> tuple[Veredito, list[str]]:
    """Devolve (veredito, skills usadas). Sem o token do plano, levanta ErroFabrica (quem chama decide)."""
    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        raise ErroFabrica("sem CLAUDE_CODE_OAUTH_TOKEN: juiz indisponível")
    pasta = video.parent / "juiz"
    imgs = quadros(video, pasta, duracao)
    pac = skills.carregar(canal, "julgamento")
    resumo_cenas = [
        {"tipo": c["tipo"], "inicio": c["inicio"], "duracao": c["duracao"], "texto": c.get("texto", ""), "fala": c.get("fala", "")}
        for c in cenas
    ]
    pedido = (
        f"Canal: {canal['nome']} ({canal['idioma']}). Estilo: {canal['estilo'].strip()}\n"
        f"Quadros (abra todos): {', '.join(p.name for p in imgs)}\n"
        f"Título: {roteiro.get('titulo', '')}\n"
        f"Duração alvo: {canal['duracao_alvo'][0]} a {canal['duracao_alvo'][1]} s (versão {canal.get('versao', 'curta')}); "
        f"este vídeo tem {duracao:.0f} s.\n"
        + (f"{brief_dados}\nUse esses dados: cobre do vídeo o que funcionou no canal e aponte se repete o que não funcionou.\n"
           if brief_dados else "")
        + 
        f"Cenas com tempos (s):\n{json.dumps(resumo_cenas, ensure_ascii=False)}\n"
        "Devolva o veredito no esquema pedido."
    )
    sistema = INSTRUCOES + ("\n\n" + pac.texto if pac.texto else "")
    cmd = [
        "claude", "-p", pedido,
        "--output-format", "json",
        "--json-schema", json.dumps(Veredito.model_json_schema(), ensure_ascii=False),
        "--append-system-prompt", sistema,
        "--model", os.environ.get("FABRICA_MODELO_JUIZ", os.environ.get("FABRICA_MODELO_CC", "opus")),
        "--max-turns", "20",
        "--tools", "Read",
        "--allowedTools", "Read",
    ]
    try:
        r = subprocess.run(cmd, cwd=pasta, capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL)
    except FileNotFoundError as e:
        raise ErroFabrica("Claude Code não instalado (juiz)") from e
    except subprocess.TimeoutExpired as e:
        raise ErroFabrica("juiz passou de 15 min") from e
    try:
        saida = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise ErroFabrica(f"juiz sem JSON (código {r.returncode}): {(r.stderr or r.stdout)[-300:]}")
    if saida.get("is_error") or saida.get("subtype") not in (None, "success"):
        raise ErroFabrica(f"juiz falhou: {str(saida.get('result') or saida.get('subtype'))[:300]}")
    try:
        return Veredito.model_validate(saida.get("structured_output")), pac.usadas
    except ValidationError as e:
        raise ErroFabrica("juiz devolveu veredito fora do esquema") from e

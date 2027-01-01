"""Skills de verdade dentro da fábrica.

Cada canal lista, em `skills:` no yaml, quais skills entram em cada etapa (roteiro, julgamento).
O texto do SKILL.md vai inteiro no prompt do Claude Code daquela etapa, e o nome de cada skill
carregada (ou faltando) fica gravado no meta.json do vídeo. Assim dá para conferir, vídeo a vídeo,
que a skill foi usada, em vez de confiar que o modelo "lembrou" dela.

As skills moram em `skills/<nome>/SKILL.md` no próprio repositório, porque o GitHub Actions não
enxerga as skills instaladas no PC.
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path

from .config import RAIZ

PASTA = RAIZ / "skills"
ETAPAS = ("roteiro", "julgamento")
LIMITE_CARACTERES = 60_000  # por etapa: evita estourar o contexto se alguém copiar uma skill enorme


@dataclass
class Pacote:
    etapa: str
    texto: str = ""
    usadas: list[str] = field(default_factory=list)
    faltando: list[str] = field(default_factory=list)


def _corpo(md: str) -> str:
    """Tira o cabeçalho YAML (--- ... ---) do SKILL.md."""
    return re.sub(r"\A---\n.*?\n---\n", "", md, count=1, flags=re.S).strip()


def carregar(canal: dict, etapa: str) -> Pacote:
    if etapa not in ETAPAS:
        raise ValueError(f"etapa desconhecida: {etapa}")
    nomes = (canal.get("skills") or {}).get(etapa) or []
    dono = os.environ.get("FABRICA_SKILLS")          # 01/01/2027: skill do dono que vem cifrada (fabrica/cofre.py), no lugar da aberta
    nomes = [(canal.get("skills_do_dono") or {}).get(n, n) if dono else n for n in nomes]
    pac = Pacote(etapa)
    partes = []
    for nome in nomes:
        if not re.fullmatch(r"[a-z0-9-]{2,60}", nome):
            pac.faltando.append(nome)
            continue
        arq = PASTA / nome / "SKILL.md"
        if dono and not arq.exists():
            arq = Path(dono) / nome / "SKILL.md"
        if not arq.exists():
            pac.faltando.append(nome)
            continue
        partes.append(f"<skill nome=\"{nome}\">\n{_corpo(arq.read_text(encoding='utf-8'))}\n</skill>")
        pac.usadas.append(nome)
    texto = "\n\n".join(partes)
    if len(texto) > LIMITE_CARACTERES:
        texto = texto[:LIMITE_CARACTERES] + "\n[skill cortada no limite de tamanho]"
    if texto:
        pac.texto = (
            f"Siga as skills abaixo nesta etapa ({etapa}). Elas valem mais que o seu estilo padrão, mas as "
            "regras desta fábrica e do canal vencem quando houver conflito: idioma do canal, duração, palavras "
            "por segundo, número e tipos de cena, legendas na tela (a fábrica usa) e fontes. Onde uma skill "
            "pedir ferramenta, 3D, arquivo ou etapa que esta fábrica não tem (animação 2D em Remotion com tipos "
            "de cena fixos), aproveite a regra e adapte ao que existe.\n\n" + texto
        )
    return pac

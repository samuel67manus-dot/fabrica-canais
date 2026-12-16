"""Escolhe a pauta do dia: a primeira do banco ainda não usada. Quando o banco fica curto,
o modelo sugere novas pautas parecidas com as que mais deram views (uma chamada barata)."""
from __future__ import annotations

import os

from pydantic import BaseModel

from . import estado
from .analise import carregar
from .config import RAIZ, ErroFabrica


class Ideias(BaseModel):
    pautas: list[str]


def _banco(slug: str) -> list[str]:
    arq = RAIZ / "pautas" / f"{slug}.txt"
    if not arq.exists():
        return []
    return [l.strip() for l in arq.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def _sugerir(canal: dict, usadas: list[str], quantas: int = 10) -> list[str]:
    """Pede pautas novas ao Claude Code com o token do plano (só quando o banco fica curto)."""
    import json
    import subprocess

    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        return []
    an = carregar(canal["slug"])
    pedido = (
        f"Canal {canal['nome']} ({canal['idioma']}). Estilo: {canal['estilo'].strip()}\n"
        f"Dados recentes:\n" + "\n".join(an.get("linhas", [])) + "\n"
        f"Já feitas (não repita): {'; '.join(usadas[-40:])}\n"
        f"Sugira {quantas} pautas novas de Short, cada uma um fato verificável e surpreendente, "
        f"no idioma do canal, com até 80 caracteres."
    )
    try:
        r = subprocess.run(
            ["claude", "-p", pedido, "--output-format", "json", "--json-schema",
             json.dumps(Ideias.model_json_schema()), "--max-turns", "3", "--tools", ""],
            capture_output=True, text=True, timeout=300, stdin=subprocess.DEVNULL,
        )
        dados = json.loads(r.stdout).get("structured_output") or {}
        ideias = Ideias.model_validate(dados).pautas
    except Exception:  # sugestão é opcional: sem ela, a fábrica avisa que o banco acabou
        return []
    return [p.strip() for p in ideias if 5 < len(p.strip()) <= 120]


def escolher(canal: dict) -> str:
    slug = canal["slug"]
    usadas = estado.pautas_usadas(slug)
    livres = [p for p in _banco(slug) if p.lower() not in usadas]
    if len(livres) < 3:
        novas = [p for p in _sugerir(canal, sorted(usadas)) if p.lower() not in usadas and p not in livres]
        if novas:
            arq = RAIZ / "pautas" / f"{slug}.txt"
            with arq.open("a", encoding="utf-8") as f:
                f.write("\n" + "\n".join(novas) + "\n")
            livres += novas
    if not livres:
        raise ErroFabrica(f"sem pautas livres para {slug}: adicione linhas em pautas/{slug}.txt")
    return livres[0]

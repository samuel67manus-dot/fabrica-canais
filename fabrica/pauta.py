"""Escolhe a pauta do dia: a primeira do banco ainda não usada. Quando o banco fica curto,
o modelo sugere novas pautas parecidas com as que mais deram views (uma chamada barata)."""
from __future__ import annotations

import os

from pydantic import BaseModel

from . import estado
from .analise import carregar
from .config import todos_canais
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


def estrutura_do_dia(canal: dict, dia) -> str:
    """Gira as estruturas do canal por dia: dois dias seguidos nunca usam a mesma (fuga do molde repetido,
    que a política de conteúdo inautêntico do YouTube cita: 'template-based, little variation')."""
    lista = canal.get("estruturas") or []
    return lista[dia.toordinal() % len(lista)] if lista else ""


def titulos_recentes(slug: str) -> list[str]:
    """Até 5 títulos mais novos do canal: os da fábrica e os que a central viu no YouTube."""
    regs = estado.ler().get(slug, {})
    da_fabrica = [r["titulo"] for _, r in sorted(regs.items(), reverse=True) if r.get("titulo")]
    yt = (carregar(slug).get("plataformas") or {}).get("youtube") or {}
    vistos, out = set(), []
    for t in da_fabrica + list(yt.get("recentes") or []):
        if t and t.lower() not in vistos:
            vistos.add(t.lower())
            out.append(t)
    return out[:5]


def _temas_dos_outros(slug: str) -> set[str]:
    """Raízes das palavras dos temas já usados nos OUTROS canais da mesma conta (o velcro saiu no Corte e no
    Tiny em 12 e 13/12; o mesmo assunto em dois canais da conta parece rede repetida). Só pautas e títulos
    limpos (sem hashtag, fonte e rodapé)."""
    from .analise import titulo_limpo
    from .roteiro import _raizes

    raizes: set[str] = set()
    for outro in todos_canais():
        if outro == slug:
            continue
        for p in estado.pautas_usadas(outro):
            raizes |= _raizes(p)
        for t in titulos_recentes(outro):
            raizes |= _raizes(titulo_limpo(t))
        a = carregar(outro).get("plataformas") or {}
        for plat in a.values():
            for item in (plat.get("top") or []) + (plat.get("fracos") or []):
                raizes |= _raizes(titulo_limpo(str(item[0])))
    return raizes


def repete_tema(texto: str, outros: set[str]) -> bool:
    """Repete quando divide 2 raízes com os temas dos outros canais, ou 1 raiz de palavra longa (6+ letras,
    tipo 'velcro', 'geladeira'). Uma palavra comum sozinha ('never', 'água') não basta."""
    from .roteiro import _chaves

    comuns = [w for w in _chaves(texto) if w[:5] in outros]
    return len({w[:5] for w in comuns}) >= 2 or any(len(w) >= 6 for w in comuns)


def escolher(canal: dict) -> str:
    slug = canal["slug"]
    usadas = estado.pautas_usadas(slug)
    outros = _temas_dos_outros(slug)
    banco = [p for p in _banco(slug) if p.lower() not in usadas]
    livres = [p for p in banco if not repete_tema(p, outros)] or banco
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

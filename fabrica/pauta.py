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


def braco_do_dia(canal: dict, dia) -> str:
    """Teste A/B do gancho (estado/experimento.json, campo 'ab'): 'A' ou 'B', alternando por dia e defasado
    entre canais, para que todo dia haja os 2 braços na conta. '' se o teste não está ligado ou acabou."""
    import json

    from .config import ESTADO

    arq = ESTADO / "experimento.json"
    ab = (json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}).get("ab") or {}
    if not ab.get("ligado") or dia.isoformat() < ab.get("inicio", "9999") or dia.isoformat() > ab.get("fim", "0000"):
        return ""
    return "AB"[(dia.toordinal() + sum(map(ord, canal["slug"]))) % 2]


FEITOS = ("pronto", "aprovado", "aguardando_aprovacao")


def titulos_recentes(slug: str, antes_de: str | None = None) -> list[str]:
    """Até 5 títulos mais novos do canal (limpos de hashtag e fonte): os da fábrica que ficaram prontos e os
    que a central viu no YouTube, sem contar o mesmo vídeo duas vezes."""
    from .analise import titulo_limpo

    regs = estado.ler().get(slug, {})
    da_fabrica = [r["titulo"] for d, r in sorted(regs.items(), reverse=True)
                  if r.get("titulo") and r.get("status") in FEITOS and (antes_de is None or d < antes_de)]
    yt = (carregar(slug).get("plataformas") or {}).get("youtube") or {}
    vistos, out = set(), []
    proprio = titulo_limpo(regs.get(antes_de, {}).get("titulo", "")).lower() if antes_de else ""
    for t in da_fabrica + [x for x in (yt.get("recentes") or []) if titulo_limpo(x).lower() != proprio]:
        limpo = titulo_limpo(t)
        if limpo and limpo.lower() not in vistos:
            vistos.add(limpo.lower())
            out.append(limpo)
    return out[:5]


def sequencia_anterior(slug: str, antes_de: str | None = None) -> list[str]:
    """Tipos de cena, em ordem, do último vídeo pronto do canal (para não repetir o molde)."""
    regs = estado.ler().get(slug, {})
    for d, r in sorted(regs.items(), reverse=True):
        if r.get("cenas_tipos") and r.get("status") in FEITOS and (antes_de is None or d < antes_de):
            return list(r["cenas_tipos"])
    return []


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


COMUNS_LONGAS = set("""million millions billion minutes seconds hundred thousand people inside outside without
because everything something nothing anything really little before after through around another should
milhões milhão minutos segundos centenas milhares pessoas através depois antes sempre alguma alguém
qualquer""".split())


def repete_tema(texto: str, outros: set[str], palavras_outros: set[str] | None = None) -> bool:
    """Repete quando divide 2 raízes com os temas dos outros canais, ou a MESMA palavra longa (6+ letras, fora
    das comuns: 'velcro', 'geladeira'). Uma palavra comum sozinha ('never', 'million') não basta."""
    from .roteiro import _chaves

    ws = _chaves(texto)
    raizes = {w[:5] for w in ws if w[:5] in outros}
    if len(raizes) >= 2:
        return True
    return any(len(w) >= 6 and w not in COMUNS_LONGAS and w in (palavras_outros or set()) for w in ws)


def palavras_dos_outros(slug: str) -> set[str]:
    from .analise import titulo_limpo
    from .roteiro import _chaves

    ps: set[str] = set()
    for outro in todos_canais():
        if outro == slug:
            continue
        for p in estado.pautas_usadas(outro):
            ps |= _chaves(p)
        for t in titulos_recentes(outro):
            ps |= _chaves(titulo_limpo(t))
        for plat in (carregar(outro).get("plataformas") or {}).values():
            for item in (plat.get("top") or []) + (plat.get("fracos") or []):
                ps |= _chaves(titulo_limpo(str(item[0])))
    return ps


def escolher(canal: dict) -> str:
    slug = canal["slug"]
    usadas = estado.pautas_usadas(slug)
    outros, palavras = _temas_dos_outros(slug), palavras_dos_outros(slug)
    banco = [p for p in _banco(slug) if p.lower() not in usadas]
    livres = [p for p in banco if not repete_tema(p, outros, palavras)]
    if banco and not livres:
        print(f"[pauta] {slug}: todas as pautas livres lembram temas de outro canal; sigo com a 1ª do banco", flush=True)
        livres = banco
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

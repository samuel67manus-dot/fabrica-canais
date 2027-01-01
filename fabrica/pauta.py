"""Escolhe a pauta do dia: a primeira do banco ainda não usada. Quando o banco fica curto,
o modelo sugere novas pautas parecidas com as que mais deram views (uma chamada barata)."""
from __future__ import annotations

import os
import re

from pydantic import BaseModel

from . import estado
from .analise import carregar
from .config import canais_ativos
from .config import RAIZ, ErroFabrica


class Ideias(BaseModel):
    pautas: list[str]


def _banco(slug: str) -> list[str]:
    arq = RAIZ / "pautas" / f"{slug}.txt"
    if not arq.exists():
        return []
    return [l.strip() for l in arq.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def _sugerir(canal: dict, usadas: list[str], quantas: int = 10, rotacao: bool = False) -> list[str]:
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
        + (" Varie culturas e mitologias do mundo (Brasil, Grécia, Japão, Celta, Nórdica, China, Américas, Árabe, "
           "Eslava, África, Mesopotâmia, Egito, Pérsia, Coreia...): folclore e mitos antigos sem culto vivo, nada de "
           "religião viva, sem sangue nem morte, personagem humanoide. Comece cada uma com a região entre colchetes: "
           "'[Japão] Kappa: ...'." if rotacao else "")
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
    return [p.strip() for p in ideias if 5 < len(p.strip()) <= 120 and (not rotacao or REGIAO.match(p.strip()))]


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


def foco_do_dia(canal: dict, dia) -> tuple[str, str] | None:
    """29/12/2026: foco de pauta do canal (bloco pauta_foco no yaml): num dia de foco, a pauta vem do arquivo do foco
    e não do roteiro da central. `dias` lista os dias do teste (no Corte, 2 dias em cada braço do teste A/B do gancho,
    para o tema não se misturar com o gancho); sem `dias`, vale de `de` até `ate`. Devolve (nome, pauta) ou None
    quando o dia não é de foco ou o arquivo acabou (aí segue a pauta normal)."""
    f = canal.get("pauta_foco") or {}
    d = dia.isoformat()
    if not f or (f.get("dias") and d not in f["dias"]) or (not f.get("dias") and not (f.get("de", "9999") <= d <= f.get("ate", "0000"))):
        return None
    arq = RAIZ / "pautas" / f["arquivo"]
    linhas = [l.strip() for l in arq.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")] if arq.exists() else []
    usadas = estado.pautas_usadas(canal["slug"])
    outros, palavras = _temas_dos_outros(canal["slug"]), palavras_dos_outros(canal["slug"])
    for l in linhas:
        if l.lower() not in usadas and not repete_tema(l, outros, palavras):
            return f["nome"], l
    return None


def proxima(banco: str, slug: str, de_hoje: str | None = None) -> str | None:
    """1ª linha de pautas/<banco>.txt que o canal ainda não usou (banco de um formato em teste); None se acabou.
    `de_hoje`: a pauta que o dia já tinha escolhido, se for deste banco, fica (a 2ª tentativa não gasta outra)."""
    arq = RAIZ / "pautas" / f"{banco}.txt"
    linhas = [l.strip() for l in arq.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")] if arq.exists() else []
    if de_hoje and de_hoje in linhas:
        return de_hoje
    usadas = estado.pautas_usadas(slug)
    return next((l for l in linhas if l.lower() not in usadas), None)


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


def cenarios_de_abertura(slug: str, antes_de: str | None = None, n: int = 2) -> list[str]:
    """Cenário do quadro 0 dos últimos `n` vídeos prontos do canal, do mais novo para o mais velho, sem repetir."""
    regs = estado.ler().get(slug, {})
    vistos = [r["abre_em"] for d, r in sorted(regs.items(), reverse=True)
              if r.get("abre_em") and r.get("status") in FEITOS and (antes_de is None or d < antes_de)]
    return list(dict.fromkeys(vistos[:n]))


def _temas_dos_outros(slug: str) -> set[str]:
    """Raízes das palavras dos temas já usados nos OUTROS canais da mesma conta (o velcro saiu no Corte e no
    Tiny em 12 e 13/12; o mesmo assunto em dois canais da conta parece rede repetida). Só pautas e títulos
    limpos (sem hashtag, fonte e rodapé)."""
    from .analise import titulo_limpo
    from .roteiro import _raizes

    raizes: set[str] = set()
    for outro in canais_ativos():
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
    for outro in canais_ativos():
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


REGIAO = re.compile(r"^\[([^\]]+)\]\s*(.+)$")
CASA = "Brasil"      # Lenda Viva: o Brasil volta a cada CADA_CASA dias; nos outros gira o mundo
CADA_CASA = 3


def separar(linha: str) -> tuple[str, str]:
    """'[Grécia] Ícaro: ...' -> ('Grécia', 'Ícaro: ...'); sem etiqueta -> ('', linha)."""
    m = REGIAO.match(linha.strip())
    return (m.group(1).strip(), m.group(2).strip()) if m else ("", linha.strip())


def regioes_recentes(slug: str, banco: list[str]) -> list[str]:
    """Regiões dos últimos vídeos do canal, do mais novo para o mais velho (pelo texto da pauta no banco)."""
    reg = {separar(l)[1].lower(): separar(l)[0] for l in banco}
    dias = sorted(estado.ler().get(slug, {}).items(), reverse=True)
    out = []
    for _, r in dias:
        p = (r.get("pauta") or r.get("pauta_anterior") or "").strip().lower()
        if p and reg.get(p):
            out.append(reg[p])
    return out


def _por_regiao(livres: list[tuple[str, str]], recentes: list[str]) -> tuple[str, str]:
    regioes = {r for r, _ in livres}
    casa_recente = CASA in recentes[: CADA_CASA - 1]
    if CASA in regioes and not casa_recente:
        alvo = CASA
    else:
        fora = [r for r in regioes if r != CASA] or list(regioes)
        # a região que está há mais tempo sem sair (nunca saiu = primeiro)
        alvo = max(fora, key=lambda r: (recentes.index(r) if r in recentes else 10**6, -min(
            i for i, (rr, _) in enumerate(livres) if rr == r)))
    return next(x for x in livres if x[0] == alvo)


def escolher(canal: dict) -> str:
    slug = canal["slug"]
    usadas = estado.pautas_usadas(slug)
    outros, palavras = _temas_dos_outros(slug), palavras_dos_outros(slug)
    bruto = _banco(slug)
    banco = [separar(p) for p in bruto if separar(p)[1].lower() not in usadas]
    livres = [x for x in banco if not repete_tema(x[1], outros, palavras)]
    if banco and not livres:
        print(f"[pauta] {slug}: todas as pautas livres lembram temas de outro canal; sigo com a 1ª do banco", flush=True)
        livres = banco
    rotacao = any(r for r, _ in banco)
    if len(livres) < 3 or (rotacao and len({r for r, _ in livres}) < 3):
        novas = [p for p in _sugerir(canal, sorted(usadas), rotacao=rotacao)
                 if separar(p)[1].lower() not in usadas and separar(p) not in livres]
        if novas:
            arq = RAIZ / "pautas" / f"{slug}.txt"
            with arq.open("a", encoding="utf-8") as f:
                f.write("\n" + "\n".join(novas) + "\n")
            livres += [separar(p) for p in novas]
    if not livres:
        raise ErroFabrica(f"sem pautas livres para {slug}: adicione linhas em pautas/{slug}.txt")
    if rotacao:
        regiao, texto = _por_regiao(livres, regioes_recentes(slug, bruto))
        print(f"[pauta] {slug}: região de hoje = {regiao}", flush=True)
        return texto
    return livres[0][1]

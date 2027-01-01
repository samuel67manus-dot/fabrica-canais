from __future__ import annotations

import json
import os
import re
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

RAIZ = Path(__file__).resolve().parent.parent
SP = ZoneInfo("America/Sao_Paulo")
SAIDA = Path(os.environ.get("FABRICA_SAIDA", RAIZ / "saida")).resolve()  # absoluto: o Remotion roda dentro de render/
ESTADO = RAIZ / "estado"


class ErroFabrica(Exception):
    """Erro com mensagem curta e clara, sem dados sensíveis."""


def regra(nome: str, reserva: str = "") -> str:
    """Texto de regra do dono que não fica neste repositório público: vem de regras_privadas/ (ou da pasta em FABRICA_REGRAS).
    Sem o arquivo, devolve a reserva e a fábrica segue com as regras de sempre."""
    arq = Path(os.environ.get("FABRICA_REGRAS") or RAIZ / "regras_privadas") / f"{nome}.txt"
    return arq.read_text(encoding="utf-8") if arq.is_file() else reserva


def escrita_nova(canal: dict) -> str:
    """01/01/2027: jeito novo de escrever, ligado por canal (`escrita_nova: true` no yaml). Devolve o texto do dono (escrita.txt das
    regras privadas, ou o arquivo em FABRICA_ESCRITA, aberto de escrita.bin na rodada) ou "". Sem a chave ou sem o texto vale,
    inteira, a regra de antes: para voltar atrás basta tirar a linha do yaml."""
    if not canal.get("escrita_nova"):
        return ""
    arq = Path(os.environ.get("FABRICA_ESCRITA") or "nada")
    return (arq.read_text(encoding="utf-8") if arq.is_file() else regra("escrita")).strip()


def exemplo(slug: str) -> dict:
    """01/01/2027: vídeo do canal que o juiz aprovou ({nota, canal, roteiro, prancheta}), vindo do pacote do dono; {} se não há."""
    pasta = os.environ.get("FABRICA_EXEMPLOS")
    for nome in (slug, "map-twist") if pasta else ():
        arq = Path(pasta) / f"{nome}.json"
        if arq.is_file():
            return json.loads(arq.read_text(encoding="utf-8"))
    return {}


def carregar_canal(slug: str) -> dict:
    if not re.fullmatch(r"[a-z0-9-]{2,40}", slug or ""):
        raise ErroFabrica("nome de canal inválido")
    caminho = RAIZ / "canais" / f"{slug}.yaml"
    if not caminho.exists():
        raise ErroFabrica(f"canal desconhecido: {slug}")
    c = yaml.safe_load(caminho.read_text(encoding="utf-8"))
    if c.get("segundo_de"):  # 01/01/2027: segundo vídeo do dia do mesmo canal: herda tudo e troca só o que o yaml dele diz
        dono = carregar_canal(c["segundo_de"])
        c = {**dono, **c, "youtube": {**dono["youtube"], **(c.get("youtube") or {})}}
    for campo in ("slug", "nome", "idioma", "voz", "lang_code", "paleta", "youtube", "tiktok", "duracao_alvo"):
        if campo not in c:
            raise ErroFabrica(f"{slug}.yaml sem o campo '{campo}'")
    return c


def canais_cadastrados() -> list[str]:
    """Todos os yaml, inclusive os canais novos que ainda não existem no YouTube (ativo: false).
    `amostra: true` não é canal (cópia de um yaml para testar visual): só abre por carregar_canal, nunca entra em rodada."""
    return sorted(p.stem for p in (RAIZ / "canais").glob("*.yaml") if not re.search(r"^amostra:\s*true\b", p.read_text(encoding="utf-8"), re.M))


def no_dia(canal: dict, dia: date) -> dict:
    """O canal como ele vale neste dia: o bloco `no_periodo: {de, ate, troca}` do yaml muda campos só entre as duas datas."""
    p = canal.get("no_periodo") or {}
    return {**canal, **p["troca"]} if p and str(p["de"]) <= dia.isoformat() <= str(p["ate"]) else canal


def canal_ativo(slug: str) -> bool:
    """ativo: false = canal planejado (22/12/2026): fica fora do ciclo diário, da conferência e da análise.
    Só roda quando é pedido pelo nome (piloto, lote ou --canal). Vira true depois que o dono cria o canal."""
    c = yaml.safe_load((RAIZ / "canais" / f"{slug}.yaml").read_text(encoding="utf-8")) or {}
    return c.get("ativo", True) is not False


def grupo_canal(slug: str) -> str:
    """grupo: novos (22/12/2026) = canais novos que rodam numa rodada própria (12:00 SP), para a rodada das 10:00
    dos canais no ar não passar do limite de 6 h do GitHub com 9 canais e até 6 voltas cada."""
    c = yaml.safe_load((RAIZ / "canais" / f"{slug}.yaml").read_text(encoding="utf-8")) or {}
    return str(c.get("grupo") or "principal")


def canal_dono(slug: str) -> str:
    """O canal do YouTube por trás do slug: o próprio, ou o de `segundo_de` na fila do segundo vídeo do dia."""
    arq = RAIZ / "canais" / f"{slug}.yaml"
    m = re.search(r"^segundo_de:\s*([a-z0-9-]+)", arq.read_text(encoding="utf-8"), re.M) if arq.exists() else None
    return m.group(1) if m else slug


def irmaos(slug: str) -> list[str]:
    """As filas do mesmo canal do YouTube (a principal e a do segundo vídeo do dia, se houver)."""
    dono = canal_dono(slug)
    return [dono] + [s for s in canais_cadastrados() if s != dono and canal_dono(s) == dono]


def canais_ativos() -> list[str]:
    """Todos os canais que existem no YouTube, de qualquer grupo (análise e temas repetidos entre canais)."""
    return [s for s in canais_cadastrados() if canal_ativo(s) and canal_dono(s) == s]


def todos_canais(grupo: str = "principal") -> list[str]:
    """Canais que rodam sozinhos todo dia ("todos" = grupo principal; "novos" = grupo novos)."""
    return [s for s in canais_cadastrados() if canal_ativo(s) and grupo_canal(s) == grupo]


def hoje_sp() -> date:
    return datetime.now(SP).date()


def data_alvo(txt: str | None) -> date:
    hoje = datetime.now(SP).date()
    if not txt or txt == "hoje":
        return hoje
    if txt == "amanha":
        return hoje + timedelta(days=1)
    return date.fromisoformat(txt)


def horario_publicacao(dia: date, hhmm: str) -> datetime:
    h, m = (int(x) for x in hhmm.split(":"))
    return datetime.combine(dia, time(h, m), tzinfo=SP).astimezone(timezone.utc)


def jitter_minutos(slug: str, dia: date, maximo: int) -> int:
    """Desvio fixo por canal e dia, entre -maximo e +maximo minutos (pesquisa 19/12: não postar no
    mesmo minuto todo dia nem nos 3 canais juntos). Determinístico: rodar de novo dá o mesmo horário."""
    if maximo <= 0:
        return 0
    import hashlib

    h = int(hashlib.sha256(f"{slug}|{dia.isoformat()}".encode()).hexdigest()[:8], 16)
    return h % (2 * maximo + 1) - maximo


def horario_canal(canal: dict, plataforma: str, dia: date) -> datetime:
    base = horario_publicacao(dia, canal[plataforma].get("horario", "19:00"))
    return base + timedelta(minutes=jitter_minutos(canal["slug"], dia, int(canal.get("jitter_min", 0))))


# Regra dele (19/12/2026): "os shorts podem ser curtos sempre, no tik tok, eles sao curtos ate os 10k".
# YouTube: sempre a versão curta. TikTok: a mesma curta até a conta do TikTok ter LIMITE_SEGUIDORES; daí
# em diante a fábrica faz também uma versão completa (62-80 s) só para o TikTok (Creator Rewards: > 1 min).
LIMITE_SEGUIDORES = 10_000
DURACAO_COMPLETA = (62, 80)
MINIMO_COMPLETO = 61


def versao_tiktok(canal: dict, plataformas: dict | None) -> str:
    """'curta' ou 'completa', pelos seguidores da conta do TikTok na análise. Sem dado fica curta."""
    seg = ((plataformas or {}).get("tiktok") or {}).get("seguidores")
    limite = canal.get("limite_seguidores", LIMITE_SEGUIDORES)
    return "completa" if isinstance(seg, (int, float)) and seg >= limite else "curta"


def canal_completo(canal: dict) -> dict:
    """Cópia do canal com a duração da versão completa (não mexe no yaml)."""
    c = dict(canal)
    c["duracao_alvo"] = list(canal.get("duracao_completa", DURACAO_COMPLETA))
    c["duracao_minima"] = canal.get("duracao_minima_completa", MINIMO_COMPLETO)
    c["versao"] = "completa"
    return c


def pasta_video(slug: str, dia: date) -> Path:
    p = SAIDA / slug / dia.isoformat()
    p.mkdir(parents=True, exist_ok=True)
    return p


def pode_publicar(canal: dict, real: bool) -> tuple[bool, str]:
    """Três travas: o canal liberado no yaml, a flag --real e PUBLICAR=sim no ambiente."""
    if not real:
        return False, "ensaio (sem --real)"
    if canal.get("ativo", True) is False:
        return False, f"canal {canal['slug']} ainda não existe no YouTube (ativo: false)"
    if not canal.get("publicar"):
        return False, f"canal {canal['slug']} com publicar: false"
    if os.environ.get("PUBLICAR", "").lower() != "sim":
        return False, "variável PUBLICAR diferente de 'sim'"
    return True, "liberado"

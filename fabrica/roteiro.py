"""Roteiro: o modelo escreve (julgamento), o código valida tudo o que tem regra."""
from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path
from typing import Literal, Optional

from pydantic import BaseModel, Field, ValidationError

from . import skills
from .config import RAIZ, ErroFabrica

MODELO = os.environ.get("FABRICA_MODELO", "claude-opus-5-5")
CACHE = RAIZ / ".cache" / "roteiros"
PALAVRAS_POR_SEG = {"en": 2.7, "pt-BR": 2.5}
PROIBIDO_GERAL = ["subscribe", "inscreva-se", "link in bio", "link na bio", "cure", "cura garantida"]

TipoCena = Literal["gancho", "numero", "comparacao", "lista", "passos", "revelacao", "mascote", "final"]


class Numero(BaseModel):
    valor: float
    unidade: str = ""
    prefixo: str = ""
    casas: int = 0


class Barra(BaseModel):
    rotulo: str
    valor: float


class CenaRoteiro(BaseModel):
    tipo: TipoCena
    fala: str = Field(description="O que a voz diz nesta cena (1 a 3 frases curtas).")
    texto: str = Field(description="Texto grande na tela, no máximo 7 palavras.")
    destaque: str = Field(default="", description="Uma palavra de 'texto' para pintar com a cor de destaque.")
    numero: Optional[Numero] = None
    a: Optional[Barra] = None
    b: Optional[Barra] = None
    itens: list[str] = Field(default_factory=list)


class Roteiro(BaseModel):
    titulo: str = Field(description="Título do Short, até 60 caracteres, com curiosidade, sem clickbait mentiroso.")
    descricao: str
    tags: list[str]
    cenas: list[CenaRoteiro]
    fontes: list[str] = Field(default_factory=list, description="URLs que confirmam cada fato.")


INSTRUCOES = """Você escreve roteiros de YouTube Shorts / TikTok animados em 2D, feitos em código.
Cada cena vira uma animação de um tipo fixo:
- gancho: primeira cena, 1 frase de até 2,5 s que prende (número surpreendente, pergunta ou contradição).
- numero: um número grande que conta até o valor (campo numero obrigatório).
- comparacao: duas barras (campos a e b obrigatórios, valores na mesma unidade).
- lista: 2 a 5 itens curtos (campo itens).
- passos: 2 a 4 etapas em ordem (campo itens).
- revelacao: a virada do vídeo, um "?" que vira a resposta.
- mascote: o mascote fala uma frase curta e divertida (só se o canal tiver mascote).
- final: fecha o assunto e conecta de volta com o gancho, para o vídeo dar vontade de rever.
Regras: 10 a 16 cenas; primeira = gancho; última = final; troque de cena a cada 3 a 6 segundos;
'texto' com no máximo 7 palavras e diferente da fala (é o resumo visual); nada de pedir inscrição
na fala; só fatos verdadeiros e confirmados, com as URLs das fontes em 'fontes';
título no idioma do canal. Escreva tudo no idioma do canal.
Fórmula (claude-animated-shorts, medida em Shorts virais): 1) gancho com um fato absurdo;
2) escalada: cada cena piora ou aumenta a situação, sem entregar a resposta cedo;
3) virada com "You see," (em português: "Sabe por quê?") e uma comparação com algo do dia a dia;
4) final irônico que volta ao gancho, para o vídeo dar vontade de rever. Nada de fim morto
("e é isso", "agora você sabe"). Fala com cara de gente: sem "não é X, é Y" por enfeite, sem trios
forçados, sem frase de efeito no fim de cada cena (regras da skill humanizer)."""


def _chave_cache(canal: dict, pauta: str, feedback: str) -> str:
    base = json.dumps([MODELO, canal["slug"], pauta, feedback, INSTRUCOES, skills.carregar(canal, "roteiro").texto],
                      ensure_ascii=False)
    return hashlib.sha256(base.encode()).hexdigest()[:16]


def _pedido(canal: dict, pauta: str, contexto_analise: str, feedback: str) -> str:
    pedido = (
        f"Canal: {canal['nome']} (idioma {canal['idioma']}, mascote: {'sim' if canal.get('mascote') else 'não'}).\n"
        f"Estilo: {canal['estilo'].strip()}\n"
        f"Duração alvo: {canal['duracao_alvo'][0]} a {canal['duracao_alvo'][1]} s de fala.\n"
        f"Pauta: {pauta}\n"
    )
    if contexto_analise:
        pedido += (f"\nAntes de escrever, leia os dados e adapte o roteiro a eles (tema, gancho, ritmo):\n"
                   f"{contexto_analise}\n")
    if feedback:
        pedido += f"\nA versão anterior foi reprovada pela checagem automática. Corrija: {feedback}\n"
    return pedido


def _sistema(canal: dict) -> str:
    """Instruções fixas + o texto das skills de roteiro do canal (carregadas de fato, não só citadas)."""
    pac = skills.carregar(canal, "roteiro")
    return INSTRUCOES + ("\n\n" + pac.texto if pac.texto else "")


def _via_claude_code(canal: dict, pedido: str) -> Roteiro:
    """Claude Code em modo headless, pago com os créditos do plano Claude (CLAUDE_CODE_OAUTH_TOKEN,
    gerado com `claude setup-token`). Divide o limite de uso com as sessões do Claude Code do PC."""
    import subprocess

    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        raise ErroFabrica("sem CLAUDE_CODE_OAUTH_TOKEN para o Claude Code")
    ferramentas = "WebSearch,WebFetch" if canal.get("checar_fatos") else ""
    cmd = [
        "claude", "-p", pedido + "\nPesquise para confirmar cada fato e devolva o roteiro no esquema pedido.",
        "--output-format", "json",
        "--json-schema", json.dumps(Roteiro.model_json_schema(), ensure_ascii=False),
        "--append-system-prompt", _sistema(canal),
        "--model", os.environ.get("FABRICA_MODELO_CC", "opus"),
        "--max-turns", "12",
        "--tools", ferramentas,
        "--allowedTools", ferramentas,
    ]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL)
    except FileNotFoundError as e:
        raise ErroFabrica("Claude Code não instalado (npm i -g @anthropic-ai/claude-code)") from e
    except subprocess.TimeoutExpired as e:
        raise ErroFabrica("Claude Code passou de 15 min") from e
    try:
        saida = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise ErroFabrica(f"Claude Code sem JSON (código {r.returncode}): {(r.stderr or r.stdout)[-300:]}")
    if saida.get("is_error") or saida.get("subtype") not in (None, "success"):
        motivo = saida.get("result") or saida.get("subtype") or "erro"
        raise ErroFabrica(f"Claude Code falhou: {str(motivo)[:300]}")
    dados = saida.get("structured_output")
    if dados is None:
        texto = str(saida.get("result", "")).strip()
        texto = texto[texto.find("{"): texto.rfind("}") + 1]
        try:
            dados = json.loads(texto)
        except json.JSONDecodeError as e:
            raise ErroFabrica("Claude Code devolveu texto que não é o roteiro") from e
    try:
        return Roteiro.model_validate(dados)
    except ValidationError as e:
        raise ErroFabrica(f"roteiro fora do esquema: {e.errors()[0]['msg']}") from e


def _via_api(canal: dict, pedido: str) -> Roteiro:
    """API paga da Anthropic. Desligada por padrão: só entra com FABRICA_ROTEIRO contendo 'api'."""
    import anthropic

    client = anthropic.Anthropic()
    sistema = [{"type": "text", "text": _sistema(canal), "cache_control": {"type": "ephemeral"}}]
    ferramentas = []
    if canal.get("checar_fatos"):
        ferramentas.append({"type": "web_search_20260318", "name": "web_search", "max_uses": 4})
    kwargs = {"tools": ferramentas} if ferramentas else {}
    try:
        msg = client.messages.parse(
            model=MODELO,
            max_tokens=16000,
            system=sistema,
            output_config={"effort": "medium"},
            output_format=Roteiro,
            messages=[{"role": "user", "content": pedido + "\nResponda só com o JSON do roteiro."}],
            **kwargs,
        )
    except anthropic.APIStatusError as e:
        raise ErroFabrica(f"API do Claude respondeu HTTP {e.status_code}") from e
    except anthropic.APIConnectionError as e:
        raise ErroFabrica("sem conexão com a API do Claude") from e
    if msg.stop_reason == "refusal":
        raise ErroFabrica("o modelo recusou a pauta; troque a pauta")
    if msg.parsed_output is None:
        raise ErroFabrica(f"resposta sem roteiro válido (stop_reason={msg.stop_reason})")
    return msg.parsed_output


def fontes_configuradas() -> list[str]:
    """Ordem de tentativa. Padrão: o roteiro que a rotina do Claude Duet deixou na central,
    depois o Claude Code com o token do plano. A API paga só entra se for pedida."""
    return [x.strip() for x in os.environ.get("FABRICA_ROTEIRO", "central,claude-code").split(",") if x.strip()]


def gerar_roteiro(canal: dict, pauta: str, contexto_analise: str = "", feedback: str = "",
                  pronto: dict | None = None) -> tuple[Roteiro, str]:
    """Devolve (roteiro, origem). `pronto` é o roteiro que a rotina já escreveu para o dia.
    Se ele foi reprovado (há feedback), a reescrita vai para o Claude Code."""
    CACHE.mkdir(parents=True, exist_ok=True)
    arq = CACHE / f"{_chave_cache(canal, pauta, feedback)}.json"
    if arq.exists():
        return Roteiro.model_validate_json(arq.read_text(encoding="utf-8")), "cache"
    if os.environ.get("FABRICA_VOZ") == "teste" and not any(
        os.environ.get(k) for k in ("CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY", "FABRICA_SEGREDO")
    ):
        exemplo = RAIZ / "tests" / "dados" / f"roteiro-{canal['slug']}.json"
        if exemplo.exists():
            return Roteiro.model_validate_json(exemplo.read_text(encoding="utf-8")), "exemplo"
    pedido = _pedido(canal, pauta, contexto_analise, feedback)
    erros = []
    for fonte in fontes_configuradas():
        try:
            if fonte == "central":
                if pronto and not feedback:
                    return Roteiro.model_validate(pronto), "central"
                continue
            if fonte == "claude-code":
                rot = _via_claude_code(canal, pedido)
            elif fonte == "api" and os.environ.get("ANTHROPIC_API_KEY"):
                rot = _via_api(canal, pedido)
            else:
                continue
        except (ErroFabrica, ValidationError) as e:
            erros.append(f"{fonte}: {e}")
            continue
        arq.write_text(rot.model_dump_json(indent=2), encoding="utf-8")
        return rot, fonte
    raise ErroFabrica("nenhuma fonte de roteiro funcionou: " + (" | ".join(erros) or "nenhuma configurada"))


def _palavras(t: str) -> int:
    return len(re.findall(r"[\w'’-]+", t))


def validar_roteiro(rot: Roteiro, canal: dict) -> list[str]:
    """Regras em código. Devolve a lista de problemas (vazia = aprovado)."""
    erros: list[str] = []
    n = len(rot.cenas)
    if not 9 <= n <= 17:
        erros.append(f"{n} cenas (esperado 10 a 16)")
    if n and rot.cenas[0].tipo != "gancho":
        erros.append("a primeira cena precisa ser 'gancho'")
    if n and rot.cenas[-1].tipo != "final":
        erros.append("a última cena precisa ser 'final'")
    if len(rot.titulo) > 70 or len(rot.titulo) < 10:
        erros.append("título com tamanho fora de 10 a 70 caracteres")
    pps = PALAVRAS_POR_SEG.get(canal["idioma"], 2.6)
    total = sum(_palavras(c.fala) for c in rot.cenas) / pps
    lo, hi = canal["duracao_alvo"]
    if not lo * 0.95 <= total <= hi * 1.1:
        erros.append(f"fala estimada em {total:.0f} s (alvo {lo} a {hi} s)")
    if n and _palavras(rot.cenas[0].fala) / pps > 3.5:
        erros.append("gancho longo demais: precisa caber em ~3 s")
    proibido = [p.lower() for p in PROIBIDO_GERAL + canal.get("proibido", [])]
    for i, c in enumerate(rot.cenas, 1):
        if _palavras(c.texto) > 8:
            erros.append(f"cena {i}: texto na tela com mais de 7 palavras")
        if c.tipo == "numero" and c.numero is None:
            erros.append(f"cena {i}: tipo numero sem o campo numero")
        if c.tipo == "comparacao" and (c.a is None or c.b is None):
            erros.append(f"cena {i}: comparacao sem a e b")
        if c.tipo in ("lista", "passos") and not 2 <= len(c.itens) <= 5:
            erros.append(f"cena {i}: {c.tipo} precisa de 2 a 5 itens")
        if c.tipo == "mascote" and not canal.get("mascote"):
            erros.append(f"cena {i}: canal sem mascote")
        dur = _palavras(c.fala) / pps
        if dur > 8:
            erros.append(f"cena {i}: {dur:.0f} s de fala numa cena só (máx. ~7 s)")
        baixo = (c.fala + " " + c.texto).lower()
        for p in proibido:
            if p in baixo:
                erros.append(f"cena {i}: termo proibido '{p}'")
    urls = {f.strip() for f in rot.fontes if f.strip().startswith("http")}
    if canal.get("checar_fatos") and not urls:
        erros.append("sem fontes: o fato precisa de pelo menos 1 URL")
    elif len(urls) < int(canal.get("fontes_minimas", 1)):
        erros.append(f"só {len(urls)} fonte(s); este canal pede {canal['fontes_minimas']} URLs diferentes")
    return erros

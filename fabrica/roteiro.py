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
    icone: str = Field(default="", description="1 emoji do objeto, animal ou pessoa de que a cena fala (ex.: 🐟). "
                       "Aparece grande e animado no topo da tela. Obrigatório no gancho.")


class Roteiro(BaseModel):
    titulo: str = Field(description="Título do Short, até 60 caracteres, com curiosidade, sem clickbait mentiroso.")
    descricao: str
    tags: list[str]
    cenas: list[CenaRoteiro]
    fontes: list[str] = Field(default_factory=list, description="URLs que confirmam cada fato.")


INSTRUCOES = """Você escreve roteiros de YouTube Shorts / TikTok animados em 2D, feitos em código.
Cada cena vira uma animação de um tipo fixo:
- gancho: primeira cena, 1 frase de até 2 s que prende (número surpreendente, pergunta ou contradição).
- numero: um número grande que conta até o valor (campo numero obrigatório).
- comparacao: duas barras (campos a e b obrigatórios, valores na mesma unidade).
- lista: 2 a 5 itens curtos (campo itens).
- passos: 2 a 4 etapas em ordem (campo itens).
- revelacao: a virada do vídeo, um "?" que vira a resposta.
- mascote: o mascote fala uma frase curta e divertida (só se o canal tiver mascote).
- final: fecha o assunto e emenda de volta no gancho, para o vídeo rodar em loop.
Regras: o número de cenas segue a duração (uma cena a cada 2,5 a 5 s); primeira = gancho; última = final;
'texto' com no máximo 7 palavras e diferente da fala (é o resumo visual); nada de pedir inscrição nem de
"segue o canal" na fala; só fatos verdadeiros e confirmados, com as URLs das fontes em 'fontes';
título no idioma do canal. Escreva tudo no idioma do canal.

O que os dados do canal mostraram (19/12/2026): Shorts de 62 a 74 s seguravam só 19 a 40 s, e quem sai
sai nos primeiros segundos. Por isso:
1) GANCHO NO PRIMEIRO SEGUNDO: a primeira palavra falada já é o fato ou a pergunta. Proibido abrir com
   "Did you know", "Have you ever", "Today", "In this video", "Você sabia", "Hoje", "Neste vídeo",
   "Já parou pra pensar". O 'texto' do gancho tem que funcionar sem som (muita gente vê mudo): a contradição
   ou o número escrito, até 5 palavras e 28 caracteres contando espaços (números contam como palavra).
2) CURTO: cumpra a duração alvo. Corte apresentação, repetição e explicação dupla. Entregue a resposta
   até 80% do vídeo e saia logo depois.
3) LOOP: a última frase do final termina de um jeito que emenda na primeira frase do gancho, como se o
   vídeo recomeçasse no meio da conversa (ex.: final "...e é exatamente por isso que" → gancho "o velcro gruda
   sem cola"). Repita no final pelo menos uma palavra-chave do gancho. Sem fim morto ("e é isso",
   "agora você sabe") e sem chamada para seguir.
4) VARIEDADE: siga a estrutura do dia que vier no pedido. Não repita o molde dos últimos vídeos (mesma
   abertura, mesma ordem de cenas, mesmo tipo de título).
5) TÍTULO: diga a coisa surpreendente de forma concreta (número, contradição ou consequência), não só
   "Why does X...?"/"Por que X?". Até 60 caracteres, no máximo 1 hashtag, sem mentir.
Fórmula (claude-animated-shorts, medida em Shorts virais): 1) gancho com um fato absurdo;
2) escalada: cada cena piora ou aumenta a situação, sem entregar a resposta cedo;
3) virada com uma comparação com algo do dia a dia; 4) final irônico que volta ao gancho.
OBJETO NA TELA: preencha 'icone' com 1 emoji do objeto/animal/pessoa da cena (o zíper, o peixe, o banco)
no gancho e em pelo menos metade das cenas. Sem isso a tela é só texto, e quem vê mudo não sabe do que é.
Fala com cara de gente: sem "não é X, é Y" por enfeite, sem trios forçados, sem frase de efeito no fim de
cada cena (regras da skill humanizer)."""

ABERTURAS_PROIBIDAS = ["did you know", "have you ever", "ever wondered", "today", "in this video", "hey guys",
                       "você sabia", "voce sabia", "hoje", "neste vídeo", "nesse vídeo", "já parou pra pensar",
                       "ja parou pra pensar", "olá", "fala galera"]
CTA_PROIBIDO = ["follow for", "follow me", "segue pra", "segue o canal", "siga o canal", "se inscreve"]
PARADAS = set("""the and that this with from your you they them their what when where which there here into than then
have has had was were are is its it's for not but just like about because does did doing been being very more most
only also even still some any all one two three would could should will can our out over under why how who
que com para por uma umas uns dos das nos nas pelo pela isso esse essa este esta como mais muito muita quando onde
porque você voce ele ela eles elas tem têm ser são foi era está estão sem num numa seu sua seus suas mas também ainda
cada todo toda tudo nada aqui ali então entao pra pro never nothing nobody inside hours week weeks year years
day days time times people thing things make made makes mesmo mesma fazer faz fica ficar quase sempre nunca coisa
coisas dentro tempo dias anos shorts short synthetic voice sources fontes music narração narracao animation
animação animacao made code código codigo imagens geradas""".split())


def _chaves(txt: str) -> set[str]:
    return {w for w in re.findall(r"[\w'’]+", txt.lower()) if len(w) >= 4 and w not in PARADAS and not w.isdigit()}


def _raizes(txt: str) -> set[str]:
    """Raiz simples (5 primeiras letras) para 'gruda'/'grudar' ou 'heart'/'hearts' contarem como a mesma palavra."""
    return {w[:5] for w in _chaves(txt)}


ARTIGOS = {"o", "a", "os", "as", "um", "uma", "the", "an"}


def primeira_palavra(titulo: str) -> str:
    """1ª palavra do título sem hashtag, fonte nem artigo ("O que o código..." -> "que")."""
    from .analise import titulo_limpo

    ws = re.findall(r"[\w'’]+", titulo_limpo(titulo).lower())
    while ws and ws[0] in ARTIGOS:
        ws = ws[1:]
    return ws[0] if ws else ""


def faixa_cenas(canal: dict) -> tuple[int, int]:
    """Quantas cenas cabem na duração alvo (uma a cada ~2,5 a 5 s)."""
    lo, hi = canal["duracao_alvo"]
    n_min = max(6, round(lo / 5))
    return n_min, min(16, max(n_min + 3, round(hi / 2.6)))


def versao_anterior(rot: Roteiro) -> str:
    """A versão reprovada, compacta, para o próximo pedido editar em vez de recomeçar do zero."""
    linhas = [f"{i}. [{c.tipo}] ({_palavras(c.fala)} palavras) fala: {c.fala} | tela: {c.texto}"
              for i, c in enumerate(rot.cenas, 1)]
    return f"Título: {rot.titulo}\n" + "\n".join(linhas)


def palavras_por_segundo(canal: dict) -> float:
    """Ritmo da voz: o medido nas narrações do canal, senão a tabela ajustada pela velocidade (a tabela
    é de 1,05). 19/12: o Clean (velocidade 1,0, nomes e anos) narrou 65-70 s com estimativa de 55 s."""
    if canal.get("pps_medido"):
        return float(canal["pps_medido"])
    return PALAVRAS_POR_SEG.get(canal["idioma"], 2.6) * float(canal.get("velocidade", 1.05)) / 1.05


def orcamento(canal: dict) -> dict:
    """Limites em PALAVRAS (o modelo conta palavras melhor do que segundos). Mesma conta da checagem."""
    pps = palavras_por_segundo(canal)
    lo, hi = canal["duracao_alvo"]
    n_min, n_max = faixa_cenas(canal)
    n_med = (n_min + n_max) // 2
    pausas = 0.18 * (n_med - 1) + 0.35
    return {"min": int((lo - pausas) * pps) + 1, "max": int((hi - pausas) * pps),
            "gancho": int(2.6 * pps), "cena": int(7 * pps), "pps": pps}


def _chave_cache(canal: dict, pauta: str, feedback: str, contexto: str = "") -> str:
    base = json.dumps([MODELO, canal["slug"], pauta, feedback, contexto, canal.get("duracao_alvo"), INSTRUCOES,
                       skills.carregar(canal, "roteiro").texto],
                      ensure_ascii=False)
    return hashlib.sha256(base.encode()).hexdigest()[:16]


def _pedido(canal: dict, pauta: str, contexto_analise: str, feedback: str) -> str:
    pedido = (
        f"Canal: {canal['nome']} (idioma {canal['idioma']}, mascote: {'sim' if canal.get('mascote') else 'não'}).\n"
        f"Estilo: {canal['estilo'].strip()}\n"
        f"Duração alvo: {canal['duracao_alvo'][0]} a {canal['duracao_alvo'][1]} s de fala, "
        f"{faixa_cenas(canal)[0]} a {faixa_cenas(canal)[1]} cenas.\n"
        f"ORÇAMENTO DE PALAVRAS (obrigatório; conte antes de devolver): somando a 'fala' de todas as cenas, "
        f"entre {orcamento(canal)['min']} e {orcamento(canal)['max']} palavras. Gancho: até "
        f"{orcamento(canal)['gancho']} palavras de fala. Cada cena: até {orcamento(canal)['cena']} palavras. "
        f"Roteiro acima disso é reprovado sem leitura.\n"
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
        "claude", "-p", pedido + "\nPesquise para confirmar cada fato. Antes de devolver, conte as palavras da fala de cada cena e o total; "
        "se passar do orçamento, corte até caber. Devolva o roteiro no esquema pedido.",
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
    arq = CACHE / f"{_chave_cache(canal, pauta, feedback, contexto_analise)}.json"
    # com feedback, nunca usa cache: duas voltas com o mesmo motivo devolveriam o mesmo roteiro reprovado
    usar_cache = not feedback
    if usar_cache and arq.exists():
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
        if usar_cache:
            arq.write_text(rot.model_dump_json(indent=2), encoding="utf-8")
        return rot, fonte
    raise ErroFabrica("nenhuma fonte de roteiro funcionou: " + (" | ".join(erros) or "nenhuma configurada"))


def _palavras(t: str) -> int:
    return len(re.findall(r"[\w'’-]+", t))


def validar_roteiro(rot: Roteiro, canal: dict, recentes: list[str] | tuple = (),
                    seq_anterior: list[str] | tuple = ()) -> list[str]:
    """Regras em código. Devolve a lista de problemas (vazia = aprovado).
    `recentes`: títulos mais novos do canal, para não repetir o mesmo molde de título."""
    erros: list[str] = []
    n = len(rot.cenas)
    n_min, n_max = faixa_cenas(canal)
    if not n_min <= n <= n_max:
        erros.append(f"{n} cenas (esperado {n_min} a {n_max} para {canal['duracao_alvo'][0]}-{canal['duracao_alvo'][1]} s)")
    if n and rot.cenas[0].tipo != "gancho":
        erros.append("a primeira cena precisa ser 'gancho'")
    if n and rot.cenas[-1].tipo != "final":
        erros.append("a última cena precisa ser 'final'")
    if len(rot.titulo) > 70 or len(rot.titulo) < 10:
        erros.append("título com tamanho fora de 10 a 70 caracteres")
    pps = palavras_por_segundo(canal)
    # fala + pausas entre cenas + silêncio de início e fim (fabrica/voz.py)
    total = sum(_palavras(c.fala) for c in rot.cenas) / pps + 0.18 * max(0, n - 1) + 0.35
    lo, hi = canal["duracao_alvo"]
    orc = orcamento(canal)
    soma = sum(_palavras(c.fala) for c in rot.cenas)
    if not lo * 0.95 <= total <= hi * 1.1:
        if soma > orc["max"]:
            dica = f"corte {soma - orc['max']} palavras ou mais (máximo {orc['max']})"
        else:
            dica = f"escreva mais {max(1, orc['min'] - soma)} palavras (mínimo {orc['min']})"
        erros.append(f"fala estimada em {total:.0f} s (alvo {lo} a {hi} s): a fala tem {soma} palavras; {dica}")
    if n and _palavras(rot.cenas[0].fala) / pps > 3.0:
        erros.append(f"gancho longo demais: {_palavras(rot.cenas[0].fala)} palavras de fala; use até {orc['gancho']}")
    if n:
        abre = rot.cenas[0].fala.strip().lower()
        for a in ABERTURAS_PROIBIDAS:
            if abre.startswith(a):
                erros.append(f"gancho abre com '{a}': a primeira palavra tem que ser o fato ou a pergunta")
                break
        if not 1 <= _palavras(rot.cenas[0].texto) <= 5 or len(rot.cenas[0].texto) > 28:
            erros.append("texto do gancho precisa ter 1 a 5 palavras e até 28 letras (ler mudo no 1º segundo, sem cobrir a legenda)")
    if n >= 2 and not (_raizes(rot.cenas[-1].fala) & _raizes(rot.cenas[0].fala + " " + rot.cenas[0].texto)):
        erros.append("final não volta ao gancho: repita no final uma palavra-chave do gancho para o vídeo emendar em loop")
    if n:
        fim = rot.cenas[-1].fala.lower()
        for c in CTA_PROIBIDO:
            if c in fim:
                erros.append(f"final com chamada '{c}': quebra o loop; termine emendando no gancho")
                break
    if seq_anterior:
        atual = [c.tipo for c in rot.cenas]
        iguais = sum(1 for a, b in zip(atual, seq_anterior) if a == b)
        if iguais / max(len(atual), len(seq_anterior)) >= 0.8:
            erros.append("mesma sequência de tipos de cena do vídeo anterior: mude a ordem e os tipos (molde repetido)")
    if rot.titulo.count("#") > 1:
        erros.append("título com mais de 1 hashtag")
    prim = primeira_palavra(rot.titulo)
    iguais = sum(1 for r in list(recentes)[:5] if primeira_palavra(r) == prim)
    if prim and iguais >= 2:
        erros.append(f"título começa com '{prim}' como {iguais} dos últimos 5: varie (número, contradição, consequência)")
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
            erros.append(f"cena {i}: {dur:.0f} s de fala numa cena só ({_palavras(c.fala)} palavras; máx. {orc['cena']})")
        baixo = (c.fala + " " + c.texto).lower()
        for p in proibido:
            if p in baixo:
                erros.append(f"cena {i}: termo proibido '{p}'")
    com_icone = [c for c in rot.cenas if c.icone.strip()]
    if n and not rot.cenas[0].icone.strip():
        erros.append("gancho sem 'icone': ponha 1 emoji do objeto/animal (aparece no quadro 0)")
    elif n and len(com_icone) * 2 < n:
        erros.append(f"só {len(com_icone)} de {n} cenas com 'icone': ponha o emoji do objeto em pelo menos metade")
    for i, c in enumerate(com_icone, 1):
        if len(c.icone.strip()) > 8 or re.search(r"[A-Za-z0-9À-ÿ]", c.icone):
            erros.append(f"'icone' precisa ser só 1 emoji (veio {c.icone[:12]!r})")
            break
    urls = {f.strip() for f in rot.fontes if f.strip().startswith("http")}
    if canal.get("checar_fatos") and not urls:
        erros.append("sem fontes: o fato precisa de pelo menos 1 URL")
    elif len(urls) < int(canal.get("fontes_minimas", 1)):
        erros.append(f"só {len(urls)} fonte(s); este canal pede {canal['fontes_minimas']} URLs diferentes")
    return erros

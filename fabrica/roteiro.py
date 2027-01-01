"""Roteiro: o modelo escreve (julgamento), o código valida tudo o que tem regra."""
from __future__ import annotations

import hashlib
import json
import os
import re
import unicodedata
from pathlib import Path
from typing import Literal, Optional

from pydantic import BaseModel, Field, ValidationError, field_validator

from . import limite, skills
from .config import RAIZ, ErroFabrica, escrita_nova, exemplo, regra

MODELO = os.environ.get("FABRICA_MODELO", "claude-opus-5-5")
CACHE = RAIZ / ".cache" / "roteiros"
PALAVRAS_POR_SEG = {"en": 2.7, "pt-BR": 2.5}
PROIBIDO_GERAL = ["subscribe", "inscreva-se", "link in bio", "link na bio", "cure", "cura garantida"]

TipoCena = Literal["gancho", "numero", "comparacao", "lista", "passos", "revelacao", "mascote", "final",
                   "mapa", "corrida", "grafico", "personagem"]
# 22/12/2026: cenas próprias dos canais novos (render/src/CenasExtras.tsx). Só valem no canal que as lista em
# `cenas_extras`; os canais antigos seguem com as 8 de sempre.
EXTRAS = {
    "mapa": "mapa real (Natural Earth): campo 'paises' com 1 a 4 nomes de país em inglês como no Natural Earth "
            "('Belgium', 'United States of America'); o 1º fica em destaque; 'pino' opcional {lat, lon, rotulo} "
            "marca um lugar. A câmera sai do globo e dá zoom até eles.",
    "corrida": "corrida de barras com zoom out de escala: campo 'barras' com 2 a 4 {rotulo, valor, unidade}, na "
               "MESMA unidade; a régua começa do tamanho da menor e afasta até caber a maior (a menor vira um risco).",
    "grafico": "gráfico de linha que se desenha: campo 'serie' {pontos: 3 a 8 {rotulo, valor}, prefixo, unidade} "
               "(ex.: preço por ano).",
    "personagem": "boneco com holofote e balão de pensamento: 'texto' vira o balão (até 7 palavras); 'humor' um de "
                  "feliz, vergonha, pensando, surpreso; 'plateia' 0 a 6 bonecos de costas em volta.",
}


class Numero(BaseModel):
    valor: float
    unidade: str = ""
    prefixo: str = ""
    casas: int = 0


class Barra(BaseModel):
    rotulo: str
    valor: float


def _norm_pais(n: str) -> str:
    n = re.sub(r"[^a-z]", "", n.lower())
    return {"usa": "unitedstatesofamerica", "unitedstates": "unitedstatesofamerica", "us": "unitedstatesofamerica",
            "uk": "unitedkingdom", "holland": "netherlands"}.get(n, n)


PAISES_NE = {_norm_pais(l) for l in (Path(__file__).parent / "paises_natural_earth.txt").read_text(encoding="utf-8").splitlines() if l.strip()}


class Pino(BaseModel):
    lat: float
    lon: float
    rotulo: str = ""


class BarraCorrida(BaseModel):
    rotulo: str
    valor: float
    unidade: str = ""


class Ponto(BaseModel):
    rotulo: str
    valor: float


class Serie(BaseModel):
    pontos: list[Ponto]
    prefixo: str = ""
    unidade: str = ""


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
    paises: list[str] = Field(default_factory=list, description="Só na cena mapa.")
    pino: Optional[Pino] = None
    barras: list[BarraCorrida] = Field(default_factory=list, description="Só na cena corrida.")
    serie: Optional[Serie] = None
    humor: str = Field(default="", description="Só na cena personagem.")
    plateia: int = 0


MECANISMOS = ("contradicao", "numero", "cenario_voce", "pergunta", "consequencia", "erro_comum", "historia")


class Roteiro(BaseModel):
    titulo: str = Field(description="Título do Short, até 60 caracteres, com curiosidade, sem clickbait mentiroso. "
                        "A palavra_chave nos primeiros 40 caracteres.")
    descricao: str = Field(description="1ª linha: o valor do vídeo com a palavra_chave (até 120 caracteres). "
                           "Depois 1 a 2 frases naturais. Sem hashtags (vão em 'hashtags').")
    tags: list[str] = Field(description="3 a 8 tags; a 1ª é a palavra_chave exata.")
    cenas: list[CenaRoteiro]
    fontes: list[str] = Field(default_factory=list, description="URLs que confirmam cada fato.")
    palavra_chave: str = Field(default="", description="O nome do objeto/animal/caso como o público digita na busca "
                               "(1 a 3 palavras: 'zíper', 'octopus', 'Antwerp heist'). Tem que aparecer no título "
                               "(primeiros 40 caracteres), no gancho (fala ou texto) e na 1ª linha da descrição.")
    mecanismo_gancho: str = Field(default="", description="Mecanismo do gancho escolhido: " + ", ".join(MECANISMOS) + ".")
    ganchos_alternativos: list[str] = Field(default_factory=list, description="As outras 4 aberturas que você "
                                            "escreveu antes de escolher, cada uma com outro mecanismo (hook-writer).")
    hashtags: list[str] = Field(default_factory=list, description="2 a 4 hashtags de nicho (#zíper, #comofunciona), "
                                "nunca genéricas (#fyp, #viral, #foryou, #shorts, #trending).")
    legenda_tiktok: str = Field(default="", description="Legenda do TikTok (sem hashtags): começa pela palavra_chave, "
                                "até 150 caracteres, frase de busca ('como o zíper fecha sem...').")

    @field_validator("ganchos_alternativos", mode="before")
    @classmethod
    def _ganchos_como_texto(cls, v):
        # 21/12: a rotina da central mandou {"texto": ..., "mecanismo": ...}; aceita e vira texto
        if not isinstance(v, list):
            return v
        out = []
        for a in v:
            if isinstance(a, dict):
                txt = str(a.get("texto") or a.get("gancho") or "").strip()
                mec = str(a.get("mecanismo") or "").strip()
                out.append(f"{txt} ({mec})" if mec else txt)
            else:
                out.append(a)
        return out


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
   O PRIMEIRO QUADRO MOSTRA A SURPRESA: a fala do gancho diz o resultado concreto e mais forte, o mesmo que o
   título promete (o que acontece, com o quê), nunca só uma reação vaga como "ouch" ou "cuidado"; o porquê fica
   para depois. Escreva o gancho como uma ação que se vê acontecendo, não como a apresentação de um objeto parado,
   e, se ele é um contraste ("só você gruda"), a fala nomeia os dois lados para os dois aparecerem na tela.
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
cada cena (regras da skill humanizer).

Regras das skills de redes sociais (youtube-shorts, tiktok-script, hook-writer, hashtag-strategy, 19/12/2026):
6) PALAVRA-CHAVE TRIPLA: escolha a 'palavra_chave' (o nome do objeto/animal/caso como alguém busca) e ponha
   nos 3 lugares que as plataformas leem: dita ou escrita no gancho, no título (primeiros 40 caracteres) e na
   1ª linha da descrição. Quem vê mudo precisa saber DO QUE é o vídeo no primeiro segundo.
7) VÁRIOS GANCHOS, ESCOLHA UM: escreva 5 aberturas com mecanismos diferentes (contradição, número, cenário
   com "você", pergunta, consequência, erro comum, história), escolha a que abre a maior lacuna e que o vídeo
   paga de verdade; ponha o mecanismo em 'mecanismo_gancho' e as outras 4 em 'ganchos_alternativos'.
   A promessa do gancho tem que ser paga no vídeo (isca sem resposta derruba a retenção no meio).
8) CONTINUIDADE NOS PRIMEIROS 6 s: a 2ª cena continua no mesmo objeto do gancho (mesmo 'icone'), sem trocar de
   assunto. 89% dos explainers animados com mais de 60 milhões de views não cortam nos 6 s iniciais.
9) ÂNGULO: escolha o detalhe que quase ninguém conta sobre o tema, não o fato mais repetido do nicho.
10) HASHTAGS E LEGENDA: 2 a 4 hashtags de nicho em 'hashtags' (nada de #fyp, #viral, #foryou, #shorts);
   'legenda_tiktok' começa pela palavra_chave, como frase de busca, até 150 caracteres.
O que os Shorts animados mais vistos fazem (estudo de 46 Shorts com 60 milhões+ de views, nov/2026):
a imagem já se mexe no 1º segundo; a voz abre com "If/When you..." ("Se você/Quando você...") em 69% dos
explainers e diz "you/você" nos 3 primeiros segundos; pergunta pura só em 17%; mediana de 30 s. Títulos que
funcionam dizem o objeto de forma concreta: "How Stitches Work", "The Reason The McFlurry Spoon Looks Weird",
"Saws That Stop For Fingers (How?)". Em casos reais: contraste entre o plano gigante e a causa banal que derrubou
tudo ("pegos por um sanduíche"), valor + tempo ("$136 milhões em 60 segundos") e a pergunta "então como
pegaram eles?" no meio, antes da resposta."""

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


def regras_novas(canal: dict) -> bool:
    """Regras de roteiro de 28/12 (1ª frase até 4,5 s, padrão 8,5, soco no fim): só nos canais com `etapas: true` (motor
    maquete). Os outros canais no ar seguem as regras de antes, até a mudança ser provada neles."""
    return bool(canal.get("etapas") and PADRAO_85)  # sem o texto do padrão (regras_privadas/), vale a regra de sempre


def consertar_gancho(rot, aprovado: str = "") -> bool:
    """28/12: metade das voltas morria em 'texto do gancho diz outra coisa que a fala' ou 'gancho não diz nem mostra
    a palavra-chave'. O texto sai da própria fala (palavras fortes, na ordem, até 5 palavras e 28 letras) e ganha a
    palavra-chave quando ela não cabe na fala. Devolve True se trocou.
    01/01/2027: se o juiz já aprovou um texto na etapa do gancho, é ele que volta. As primeiras palavras da fala saíam cortadas
    ("WALK DEAD STRAIGHT ALONG" no lugar de "STRAIGHT BORDER, WRONG SIDE") e derrubaram as 6 voltas do Map Twist."""
    if not rot.cenas:
        return False
    g, mudou = rot.cenas[0], False
    chave = (getattr(rot, "palavra_chave", "") or "").strip()
    caixa = g.texto.isupper()
    if aprovado and g.texto != aprovado and len(_raizes(g.texto) - _raizes(g.fala) - _raizes(chave)) > 1:
        g.texto, mudou = aprovado, True
    elif g.texto != aprovado and len(_raizes(g.texto) - _raizes(g.fala) - _raizes(chave)) > 1:
        fortes = [w for w in re.findall(r"[$€£]?[\w'’.,%]*\w%?", g.fala)
                  if any(ch.isdigit() for ch in w) or (len(w) >= 4 and w.lower() not in PARADAS)]
        novo = ""
        for w in fortes[:5]:
            if len((novo + " " + w).strip()) > 28:
                break
            novo = (novo + " " + w).strip()
        if novo:
            g.texto, mudou = novo, True
    if chave and len(chave) <= 28 and not tem_chave(chave, g.fala + " " + g.texto):
        junto = f"{chave}: {g.texto}"
        g.texto, mudou = (junto if len(junto) <= 28 and _palavras(junto) <= 5 else chave), True
    if mudou:
        g.texto = g.texto.upper() if caixa else g.texto
        if g.destaque and g.destaque.lower() not in g.texto.lower():
            g.destaque = ""
    return mudou


def primeira_palavra(titulo: str) -> str:
    """1ª palavra do título sem hashtag, fonte nem artigo ("O que o código..." -> "que")."""
    from .analise import titulo_limpo

    ws = re.findall(r"[\w'’]+", titulo_limpo(titulo).lower())
    while ws and ws[0] in ARTIGOS:
        ws = ws[1:]
    return ws[0] if ws else ""


def _sem_acento(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


def tem_chave(chave: str, texto: str) -> bool:
    """A palavra-chave está no texto? Compara sem acento e pela raiz (5 letras), pela palavra mais longa da chave,
    para 'zíper'/'zíperes' ou 'octopus'/'octopuses' contarem."""
    ws = [w for w in re.findall(r"[\w'’]+", _sem_acento(chave)) if len(w) >= 3 and w not in ARTIGOS]
    if not ws:
        return False
    alvo = max(ws, key=len)
    raiz = alvo[: min(5, len(alvo))]
    return any(w.startswith(raiz) for w in re.findall(r"[\w'’]+", _sem_acento(texto)))


HASHTAGS_GENERICAS = {"fyp", "foryou", "foryoupage", "fy", "viral", "viralvideo", "trending", "shorts", "short",
                      "explore", "parati", "paravoce", "tiktok", "youtube", "youtubeshorts", "reels", "fypシ"}

ABERTURA_CENARIO = re.compile(r"^(if|when|imagine|se|quando|imagina)\b", re.I)
SEGUNDA_PESSOA = re.compile(r"\b(you|your|você|voce|seu|sua|te|teu|tua)\b", re.I)


def braco_ok(rot: "Roteiro", braco: str) -> str:
    """Teste A/B do gancho (estado/experimento.json, 'ab'). Devolve o problema ou ''.
    A = gancho de contradição/número (o jeito de antes); B = cenário em 2ª pessoa ("Se você..."/"When you...")."""
    if not braco or not rot.cenas:
        return ""
    fala = rot.cenas[0].fala.strip()
    cenario = bool(ABERTURA_CENARIO.match(fala)) and bool(SEGUNDA_PESSOA.search(" ".join(fala.split()[:8])))
    if braco == "B" and not cenario:
        return ("teste A/B de hoje = braço B: o gancho abre com um cenário na 2ª pessoa ('Se você...'/'Quando você...'/"
                "'If you...'/'When you...') e mecanismo_gancho 'cenario_voce'")
    if braco == "A" and (cenario or rot.mecanismo_gancho == "cenario_voce"):
        return ("teste A/B de hoje = braço A: gancho de contradição ou número, sem abrir com 'Se você'/'Quando você'/"
                "'If you'/'When you'")
    return ""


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


# 28/12: padrão de roteiro dos canais com `etapas: true`; o texto fica fora do repositório público (config.regra)
PADRAO_85 = regra("padrao_85")
PALCO = regra("palco")  # 01/01/2027: roteiro pensado para ser mostrado (um lugar, um objeto, um gesto por frase); texto fora do repositório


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
    return {"min": int((lo - pausas) * pps) + 1, "max": int((hi - pausas - 1.5) * pps),  # 25/12: 1,5 s de folga; 3 vídeos passaram do alvo por 1,3 a 1,5 s e o juiz travou em 7
            "gancho": int((5.2 if escrita_nova(canal) else 4.5 if regras_novas(canal) else 2.6) * pps), "cena": int(7 * pps), "pps": pps}  # 28/12: 4,5 s nos canais com etapas; nos virais medidos a 1ª frase fecha em 2,8 a 5,1 s


def _chave_cache(canal: dict, pauta: str, feedback: str, contexto: str = "") -> str:
    base = json.dumps([MODELO, canal["slug"], pauta, feedback, contexto, canal.get("duracao_alvo"), INSTRUCOES, *([escrita_nova(canal)] if escrita_nova(canal) else []),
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
        f"{orcamento(canal)['gancho']} palavras de fala"
        + (", em frase inteira e natural, com artigo e verbo ('A trillion seconds ago, mammoths ruled.'), nunca telegrama "
           "('Trillion seconds ago, mammoths'), e sem palavra inventada" if regras_novas(canal) or escrita_nova(canal) else "")
        + f". Cada cena: até {orcamento(canal)['cena']} palavras. "
        f"Roteiro acima disso é reprovado sem leitura.\n"
        + (PADRAO_85 + _modelo(canal) + (PALCO and "\n" + PALCO + "\n") if regras_novas(canal) else "") +
        f"Pauta: {pauta}\n"
    )
    extras = [t for t in canal.get("cenas_extras", []) if t in EXTRAS]
    if extras:
        pedido += ("\nEste canal tem cenas próprias, além das 8 de sempre. Use pelo menos 2 delas no vídeo (são a "
                   "identidade do canal) e não repita o mesmo tipo de cena 3 vezes:\n"
                   + "\n".join(f"- {t}: {EXTRAS[t]}" for t in extras) + "\n")
    if contexto_analise:
        pedido += (f"\nAntes de escrever, leia os dados e adapte o roteiro a eles (tema, gancho, ritmo):\n"
                   f"{contexto_analise}\n")
    if feedback:
        pedido += f"\nA versão anterior foi reprovada pela checagem automática. Corrija: {feedback}\n"
    return pedido


def _modelo(canal: dict) -> str:
    """01/01/2027: um roteiro que o juiz aprovou (pacote do dono) ensina o tom melhor que regra escrita."""
    ex = exemplo(canal["slug"])
    if not ex:
        return ""
    r = ex["roteiro"]
    return (f"\nROTEIRO QUE O JUIZ APROVOU (canal {ex['canal']}, nota {ex['nota']}). Copie o jeito: alguém dentro da situação, frases curtas, uma coisa que se "
            "opõe e volta, piada na escalada, soco no fim. Não copie o assunto, a piada, o personagem nem a ordem das cenas.\n"
            f"Título: {r['titulo']}\n" + "\n".join(f"{i}. [{c['tipo']}] {c['fala']}   | tela: {c.get('texto', '')}" for i, c in enumerate(r["cenas"], 1)) + "\n\n")


# trechos das instruções que o jeito novo de escrever troca (só nos canais com `escrita_nova: true`)
_TROCAS_ESCRITA = (
    ("1 frase de até 2 s que prende", "1 frase inteira de até 5 s que prende"),
    ("""3) LOOP: a última frase do final termina de um jeito que emenda na primeira frase do gancho, como se o
   vídeo recomeçasse no meio da conversa (ex.: final "...e é exatamente por isso que" → gancho "o velcro gruda
   sem cola"). Repita no final pelo menos uma palavra-chave do gancho. Sem fim morto ("e é isso",
   "agora você sabe") e sem chamada para seguir.""",
     """3) FIM: a última frase é inteira e fecha o assunto. Não precisa emendar no gancho. Sem fim morto ("e é isso",
   "agora você sabe") e sem chamada para seguir."""),
    ("4) final irônico que volta ao gancho.", "4) final que fecha a história."),
)
FINAL_LOOP = "- final: fecha o assunto e emenda de volta no gancho, para o vídeo rodar em loop."
FINAL_SOCO = "- final: fecha o assunto com um soco (virada seca, piada ou ameaça) numa frase inteira, com o objeto do gancho de volta."


def _sistema(canal: dict) -> str:
    """Instruções fixas + o texto das skills de roteiro do canal (carregadas de fato, não só citadas)."""
    pac = skills.carregar(canal, "roteiro")
    base = INSTRUCOES.replace(FINAL_LOOP, FINAL_SOCO) if regras_novas(canal) else INSTRUCOES
    texto = base + ("\n\n" + pac.texto if pac.texto else "")
    if not escrita_nova(canal):
        return texto
    for antes, depois in ((FINAL_LOOP, "- final: fecha o assunto numa frase inteira."), *_TROCAS_ESCRITA):
        texto = texto.replace(antes, depois)
    return texto + "\n\n" + escrita_nova(canal)


def _via_claude_code(canal: dict, pedido: str) -> Roteiro:
    """Claude Code em modo headless, pago com os créditos do plano Claude (CLAUDE_CODE_OAUTH_TOKEN,
    gerado com `claude setup-token`). Divide o limite de uso com as sessões do Claude Code do PC."""
    import subprocess

    if not (os.environ.get("CLAUDE_CODE_OAUTH_TOKEN") or os.environ.get("FABRICA_CLAUDE_LOCAL")):  # local: PC com o Claude Code já logado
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
    entrada = None
    if os.name == "nt":  # Windows corta a linha de comando em 32 mil caracteres: pedido e regras vão pela entrada padrão
        i = cmd.index("--append-system-prompt")
        entrada = cmd[i + 1] + "\n\n" + cmd[2]
        cmd = [cmd[0], "-p"] + cmd[3:i] + cmd[i + 2:]
        # o PC carrega plugins, skills e conectores do dono (mais de 1 milhão de tokens): roda limpo, como na nuvem
        cmd += ["--safe-mode", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=900, encoding="utf-8", **({"input": entrada} if entrada else {"stdin": subprocess.DEVNULL}))
    except FileNotFoundError as e:
        raise ErroFabrica("Claude Code não instalado (npm i -g @anthropic-ai/claude-code)") from e
    except subprocess.TimeoutExpired as e:
        raise ErroFabrica("Claude Code passou de 15 min") from e
    try:
        saida = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise limite.erro(f"Claude Code sem JSON (código {r.returncode}): {(r.stderr or r.stdout)[-300:]}")
    if saida.get("is_error") or saida.get("subtype") not in (None, "success"):
        motivo = saida.get("result") or saida.get("subtype") or "erro"
        raise limite.erro(f"Claude Code falhou: {str(motivo)[:300]}")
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
    raise limite.erro("nenhuma fonte de roteiro funcionou: " + (" | ".join(erros) or "nenhuma configurada"))


def _palavras(t: str) -> int:
    return len(re.findall(r"[\w'’-]+", t))


def validar_roteiro(rot: Roteiro, canal: dict, recentes: list[str] | tuple = (),
                    seq_anterior: list[str] | tuple = (), braco: str = "", texto_ok: str = "") -> list[str]:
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
    solta = bool(escrita_nova(canal))  # jeito novo de escrever: 1ª frase mais longa, fim sem emenda, frases ligadas
    novas = regras_novas(canal) or solta
    if n and (_palavras(rot.cenas[0].fala) > max(4, orc["gancho"]) if novas else _palavras(rot.cenas[0].fala) / pps > 3.0):
        erros.append(f"gancho longo demais: {_palavras(rot.cenas[0].fala)} palavras de fala; use até {orc['gancho']}")
    if n:
        abre = rot.cenas[0].fala.strip().lower()
        for a in ABERTURAS_PROIBIDAS:
            if abre.startswith(a):
                erros.append(f"gancho abre com '{a}': a primeira palavra tem que ser o fato ou a pergunta")
                break
        if not 1 <= _palavras(rot.cenas[0].texto) <= 5 or len(rot.cenas[0].texto) > 28:
            erros.append("texto do gancho precisa ter 1 a 5 palavras e até 28 letras (ler mudo no 1º segundo, sem cobrir a legenda)")
        if rot.cenas[0].texto != texto_ok and len(_raizes(rot.cenas[0].texto) - _raizes(rot.cenas[0].fala) - (_raizes(rot.palavra_chave) if novas else set())) > 1:  # regras novas: a palavra-chave pode vir só no texto
            # 25/12: o juiz reclamou 3 vezes de texto telegráfico que a fala não diz ('HALF RANGE' x 'fly half as far')
            erros.append("texto do gancho diz outra coisa que a fala: escreva no texto as palavras fortes que a fala do gancho diz")
    if n and rot.cenas[0].fala.strip() and rot.cenas[0].fala.strip()[-1] not in ".!?…\"'”":
        # 22/12: o juiz pegou "Se você riscar fósforo na parede," sem o resultado; gancho é frase inteira
        erros.append("gancho com frase cortada: a fala do gancho termina com o resultado e ponto (. ! ?), sem vírgula no fim")
    if n >= 2 and not solta and not (_raizes(rot.cenas[-1].fala) & _raizes(rot.cenas[0].fala + " " + rot.cenas[0].texto)):
        erros.append("final não volta ao gancho: traga de volta no final o objeto ou a palavra-chave do gancho" if novas else
                     "final não volta ao gancho: repita no final uma palavra-chave do gancho para o vídeo emendar em loop")
    if novas and n >= 2 and rot.cenas[-1].fala.strip()[-1:] not in tuple(".!?\"'”"):
        # 28/12: nos virais medidos o fim é um soco; o juiz deu 3 em 'loop' ao nosso final cortado em "because"
        erros.append("final com frase cortada: a última fala é uma frase inteira que termina em ponto (. ! ?), com o soco da história")
    if n:
        fim = rot.cenas[-1].fala.lower()
        for c in CTA_PROIBIDO:
            if c in fim:
                erros.append(f"final com chamada '{c}': " + ("termine com o soco da história, não com pedido" if novas else
                                                                  "quebra o loop; termine emendando no gancho"))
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
        if c.tipo in EXTRAS and c.tipo not in canal.get("cenas_extras", []):
            erros.append(f"cena {i}: o tipo {c.tipo} não existe neste canal")
        if c.tipo == "mapa" and not 1 <= len(c.paises) <= 4:
            erros.append(f"cena {i}: mapa precisa de 1 a 4 países em 'paises'")
        for nome in c.paises:
            if _norm_pais(nome) not in PAISES_NE:
                erros.append(f"cena {i}: país '{nome}' não está no mapa (use o nome em inglês do Natural Earth, "
                             "ex.: 'Belgium', 'United States of America')")
        if c.tipo == "corrida" and not 2 <= len(c.barras) <= 4:
            erros.append(f"cena {i}: corrida precisa de 2 a 4 'barras'")
        if c.tipo == "grafico" and not (c.serie and 3 <= len(c.serie.pontos) <= 8):
            erros.append(f"cena {i}: grafico precisa de 'serie' com 3 a 8 pontos")
        if c.tipo == "personagem" and c.humor not in ("", "feliz", "vergonha", "pensando", "surpreso"):
            erros.append(f"cena {i}: humor do personagem inválido")
        dur = _palavras(c.fala) / pps
        if dur > 8:
            erros.append(f"cena {i}: {dur:.0f} s de fala numa cena só ({_palavras(c.fala)} palavras; máx. {orc['cena']})")
        baixo = (c.fala + " " + c.texto).lower()
        for p in proibido:
            if p in baixo:
                erros.append(f"cena {i}: termo proibido '{p}'")
    if n and canal.get("gancho_segunda_pessoa"):
        abertura = " ".join(c.fala for c in rot.cenas[:2]).lower()
        if not re.search(r"\b(you|your|you're|você|voce|seu|sua|te)\b", abertura):
            erros.append("gancho em 3ª pessoa: fale com quem assiste ('you'/'você') no gancho ou na 2ª cena")
    com_icone = [c for c in rot.cenas if c.icone.strip()]
    if n and not rot.cenas[0].icone.strip():
        erros.append("gancho sem 'icone': ponha 1 emoji do objeto/animal (aparece no quadro 0)")
    elif n and len(com_icone) * 2 < n:
        erros.append(f"só {len(com_icone)} de {n} cenas com 'icone': ponha o emoji do objeto em pelo menos metade")
    for i, c in enumerate(com_icone, 1):
        if len(c.icone.strip()) > 8 or re.search(r"[A-Za-z0-9À-ÿ]", c.icone):
            erros.append(f"'icone' precisa ser só 1 emoji (veio {c.icone[:12]!r})")
            break
    erros += validar_redes(rot, braco)
    if solta:
        erros += validar_ligacao(rot)
    elif novas:
        erros += validar_viral(rot)
    urls = {f.strip() for f in rot.fontes if f.strip().startswith("http")}
    if canal.get("checar_fatos") and not urls:
        erros.append("sem fontes: o fato precisa de pelo menos 1 URL")
    elif len(urls) < int(canal.get("fontes_minimas", 1)):
        erros.append(f"só {len(urls)} fonte(s); este canal pede {canal['fontes_minimas']} URLs diferentes")
    return erros


def validar_ligacao(rot: Roteiro) -> list[str]:
    """Jeito novo de escrever: barra só o que dá para medir, o telegrama. Conta palavras por frase na fala inteira."""
    frases = [f for c in rot.cenas for f in re.split(r"(?<=[.!?…])\s+", c.fala.strip()) if f]
    media = sum(_palavras(f) for f in frases) / max(1, len(frases))
    seguidas = next((i for i in range(len(frases) - 2) if all(_palavras(f) <= 5 for f in frases[i:i + 3])), None)
    if media < 9:
        return [f"fala picada: {media:.1f} palavras por frase em média; junte as frases que dependem uma da outra (mas, então, porque) "
                "e, se faltar espaço, corte um fato inteiro"]
    if seguidas is not None:
        return [f"fala picada: três frases curtas seguidas ('{frases[seguidas]}'); ligue uma na outra"]
    return []


def validar_viral(rot: Roteiro) -> list[str]:
    """28/12: o juiz cobra o método viral (skills/metodo-viral-animado) e o roteiro chegava sem ele em 3 filas
    seguidas. Duas das seis regras dão para medir no texto: a virada antes de 60% e a fala de reação."""
    erros: list[str] = []
    pal = [_palavras(c.fala) for c in rot.cenas]
    total = sum(pal) or 1
    vir = next((i for i, c in enumerate(rot.cenas) if c.tipo == "revelacao"), None)
    if vir is not None and sum(pal[:vir]) / total > 0.6:
        erros.append(f"método viral 3: a virada (cena 'revelacao') começa em {sum(pal[:vir]) / total:.0%} da fala; "
                     "traga para antes de 60% e deixe o fato real e a colheita para depois dela")
    frases = [f for c in rot.cenas[1:] for f in re.split(r"(?<=[.!?…])\s+", c.fala.strip()) if f]
    if not any(1 <= _palavras(f) <= 3 for f in frases):
        erros.append("padrão 8,5 (5): falta uma fala de reação de 1 a 3 palavras, com ponto ('Sneaky.', 'Oops.', 'Claro.'), "
                     "numa virada")
    todas = [f for c in rot.cenas for f in re.split(r"(?<=[.!?…])\s+", c.fala.strip()) if f]
    longas = [f for f in todas[1:] if _palavras(f) > 16]
    if longas:
        erros.append(f"padrão 8,5 (5): frase com mais de 16 palavras ('{longas[0][:60]}...'); parta em duas, uma imagem por frase")
    if todas and _palavras(todas[-1]) > 8:
        erros.append(f"padrão 8,5 (6): o soco final tem {_palavras(todas[-1])} palavras; feche em até 8, sem nada depois")
    return erros


def validar_redes(rot: Roteiro, braco: str = "") -> list[str]:
    """Regras das skills de redes sociais (19/12/2026): palavra-chave tripla, vários ganchos, continuidade nos
    6 s iniciais, hashtags de nicho, legenda do TikTok e o braço do teste A/B."""
    erros: list[str] = []
    chave = rot.palavra_chave.strip()
    if not chave or len(chave) > 30 or len(chave.split()) > 3:
        erros.append("palavra_chave vazia ou longa: ponha o nome do objeto/animal/caso como se busca (1 a 3 palavras)")
    else:
        if not tem_chave(chave, rot.titulo[:45]):
            erros.append(f"título sem a palavra_chave '{chave}' nos primeiros 40 caracteres (busca de Shorts)")
        if rot.cenas and not tem_chave(chave, rot.cenas[0].fala + " " + rot.cenas[0].texto):
            erros.append(f"gancho não diz nem mostra '{chave}': quem vê mudo não sabe do que é o vídeo")
        if not tem_chave(chave, rot.descricao.strip().split("\n")[0][:120]):
            erros.append(f"1ª linha da descrição sem '{chave}'")
        if rot.tags and not tem_chave(chave, rot.tags[0]):
            erros.append(f"a 1ª tag tem que ser a palavra_chave ('{chave}')")
    alts = {a.strip().lower() for a in rot.ganchos_alternativos if a.strip()}
    if rot.cenas:
        alts.discard(rot.cenas[0].fala.strip().lower())
    if len(alts) < 3:
        erros.append("escreva pelo menos 4 ganchos alternativos com mecanismos diferentes em 'ganchos_alternativos' "
                     "e escolha o melhor para a 1ª cena")
    if rot.mecanismo_gancho not in MECANISMOS:
        erros.append(f"mecanismo_gancho precisa ser um de: {', '.join(MECANISMOS)}")
    if len(rot.cenas) >= 2 and rot.cenas[0].icone.strip() and rot.cenas[1].icone.strip() != rot.cenas[0].icone.strip():
        erros.append("2ª cena troca de objeto: repita o 'icone' do gancho na 2ª cena (sem corte de assunto nos 6 s iniciais)")
    tags_h = [h.strip().lstrip("#") for h in rot.hashtags if h.strip()]
    if not 2 <= len(tags_h) <= 4:
        erros.append("use 2 a 4 hashtags de nicho em 'hashtags'")
    genericas = [h for h in tags_h if _sem_acento(h) in HASHTAGS_GENERICAS]
    if genericas:
        erros.append(f"hashtag genérica ({', '.join('#' + g for g in genericas)}): troque por uma do nicho")
    if any(" " in h for h in tags_h):
        erros.append("hashtag com espaço")
    leg = rot.legenda_tiktok.strip()
    if not leg or len(leg) > 150 or "#" in leg:
        erros.append("legenda_tiktok vazia, com hashtag ou com mais de 150 caracteres")
    elif chave and not tem_chave(chave, leg[:60]):
        erros.append(f"legenda_tiktok não começa pela palavra_chave '{chave}'")
    prob = braco_ok(rot, braco)
    if prob:
        erros.append(prob)
    return erros


def hashtags_txt(meta: dict, n: int = 4) -> str:
    """'#zíper #comofunciona' a partir do roteiro, sem as genéricas e sem repetir."""
    vistos, out = set(), []
    for h in meta.get("hashtags") or []:
        h = h.strip().lstrip("#").replace(" ", "")
        if h and _sem_acento(h) not in HASHTAGS_GENERICAS and h.lower() not in vistos:
            vistos.add(h.lower())
            out.append("#" + h)
    return " ".join(out[:n])


# Regras de forma/SEO: melhoram o vídeo, mas não valem um dia sem post. Só seguram enquanto ainda há volta
# para reescrever; na última volta (ou com o escritor fora do ar) o vídeo sai e o aviso fica no log/meta.
_LEVES = ("fala picada", "final não volta ao gancho", "gancho com frase cortada", "final com chamada", "mesma sequência de tipos", "título começa com",
          "gancho em 3ª pessoa", "gancho sem 'icone'", "só ", "'icone' precisa", "palavra_chave", "título sem a palavra_chave",
          "gancho não diz nem mostra", "1ª linha da descrição", "a 1ª tag", "escreva pelo menos 4 ganchos",
          "mecanismo_gancho", "2ª cena troca", "use 2 a 4 hashtags", "hashtag", "legenda_tiktok", "título com mais de 1 hashtag")


def erro_leve(e: str) -> bool:
    if e.startswith("só ") and "fonte" in e:
        return False  # fontes mínimas é regra dura
    return e.startswith(_LEVES)


def erros_duros(erros: list[str]) -> list[str]:
    return [e for e in erros if not erro_leve(e)]

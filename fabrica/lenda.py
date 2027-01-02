"""Método "orbita-2d" (Lenda Viva / Living Legend Tales): o personagem da lenda conta a própria história em 1ª pessoa.

Um roteiro bilíngue por dia serve os dois canais: o canal principal (PT) escreve, narra, renderiza e julga até
ITERACOES voltas; o canal par (EN, yaml `par: lenda-viva`) reaproveita o roteiro final do mesmo dia.
O visual padrão (yaml `visual: orbita-v6`) é a prancheta de planos de fabrica/orbita.py, no estilo do Saci v6 aprovado
em 22/12/2026. Se ela falhar, entra a composição antiga `Lenda` (render/src/Lenda.tsx) com o mesmo roteiro.

Regra do dono (aprovada 20/12): mitos antigos sem culto vivo e folclore podem; religião viva não; lutas sem
sangue e sem morte. O prompt pede isso e o código barra as palavras de religião viva (RELIGIAO_VIVA).
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import shutil
import subprocess
import time
from datetime import timedelta
from pathlib import Path
from typing import Literal

import numpy as np
import soundfile as sf
from pydantic import BaseModel, Field, ValidationError

from . import estado, juiz, limite, orbita, pauta, pendente, prazo
from .config import ErroFabrica, carregar_canal, pasta_video, no_dia
from .qualidade import checar_video
from .render import capa, renderizar

ITERACOES = max(1, min(9, int(os.environ.get("FABRICA_ITERACOES", "6"))))
FPS = 30
TAXA = 24000
INICIO, PAUSA, CAUDA = 0.15, 0.28, 0.7
UMA_JULGADA = bool(os.environ.get("FABRICA_UMA_JULGADA"))  # prova da rotina de melhoria: para no primeiro vídeo julgado
PRAZO_MIN = float(os.environ.get("FABRICA_LENDA_MIN", "70"))  # com um vídeo pronto na mão, não abre volta nova depois disto
PALAVRAS = {"pt": (68, 95), "en": (68, 98)}  # ep01: 87 palavras PT = 40 s no edge (2,2 palavras/s)
# Teste de formato (24/12/2026): "Você nasceu como X" / "You Were Born as X". Narrador em 2ª pessoa, título de regra
# fixa com número de série, 60 a 75 s. Liga pelo yaml do canal que escreve (`formato_teste` ou `formato: nasceu`).
# Palavras medidas em 23/12: PT 2,85 por segundo de fala, EN 3,5 (3,2 com a taxa de -12% do yaml), mais 0,28 s por batida.
NASCEU = {"duracao": [60, 75], "minimo": 51, "palavras": {"pt": (160, 184), "en": (168, 194)}, "batidas": (16, 26), "numeros": 3}
CLASSICO = {"palavras": PALAVRAS, "batidas": (8, 14), "numeros": 2}
# Teste de formato (01/01/2027): "casa". Uma criança percebe uma coisa errada dentro de casa e pergunta; a lenda é a resposta.
# Mesma duração do formato antigo, para o teste medir só a história. De onde veio: um canal pequeno de folclore fazia 2 a 12 mil
# views com terror genérico e passou a 51 a 648 mil em 12 de 12 Shorts quando juntou pergunta de criança, detalhe impossível no
# quadro 0 e criatura conhecida. É a mecânica que se usa, nunca as cenas dele: as pautas são próprias (pautas/lenda-viva-casa.txt).
CASA = {"palavras": PALAVRAS, "batidas": (8, 14), "numeros": 1}
REGRAS = {"primeira": CLASSICO, "nasceu": NASCEU, "casa": CASA}
# vozes do formato "casa" (edge): (voz, tom). Sem entrada = a voz do canal.
VOZES_CASA = {"pt": {"crianca": ("pt-BR-ThalitaMultilingualNeural", "+28Hz"), "adulto": ("pt-BR-FranciscaNeural", "-4Hz"),
                     "criatura": ("pt-BR-AntonioNeural", "-32Hz")},
              "en": {"crianca": ("en-US-AnaNeural", "+0Hz"), "adulto": ("en-US-AvaMultilingualNeural", "-4Hz"),
                     "criatura": ("en-US-AndrewMultilingualNeural", "-32Hz")}}

Gesto = Literal["parado", "olhaPe", "riso", "orgulho", "conta", "abre", "assobia", "tcharam", "aponta", "tras",
                "bravo", "susto", "anda", "some", "aparece"]
Plano = Literal["close", "corpo", "geral", "dois", "outro", "baixo"]
Acao = Literal["nenhum", "parado", "entra", "procura", "susto", "foge"]
Efeito = Literal["nenhum", "fogo", "brilho", "fumaca", "agua"]
Objeto = Literal["nenhum", "redemoinho", "pegadas", "fogueira", "tesouro", "peneira"]
Hex = Field(pattern=r"^#[0-9A-Fa-f]{6}$")

# religião viva fora (regra do dono). Minúsculas e sem acento; casa palavra inteira. Sem "deus"/"god"/"santo":
# mito grego pode falar dos deuses dele (aprovado); os nomes de religião viva ficam aqui e o prompt cobre o resto.
RELIGIAO_VIVA = ["iemanja", "oxum", "orixa", "orixas", "exu", "ogum", "xango", "oxossi", "iansa", "oxala", "nana",
                 "jesus", "cristo", "nossa senhora", "virgem maria", "anjo", "diabo", "demonio",
                 "angel", "devil", "satan", "allah", "maome", "muhammad", "buda", "buddha",
                 "shiva", "vishnu", "krishna", "ganesha", "kali", "brahma", "inari", "amaterasu", "biblia", "bible",
                 "alcorao", "quran", "igreja", "church", "templo de", "umbanda", "candomble", "macumba"]


class Numero(BaseModel):
    valor: float = Field(description="Número dito na fala (ano, quantidade). Vira número grande na tela.")
    rotulo_pt: str = Field(description="Explicação curta em PT, até 6 palavras (ex.: '1º registro escrito do Curupira').")
    rotulo_en: str = Field(description="A mesma explicação em inglês, até 6 palavras.")


class Batida(BaseModel):
    fala_pt: str = Field(description="Uma frase da narração, PT-BR falado, 4 a 14 palavras (na pessoa que o formato pede).")
    fala_en: str = Field(description="A mesma frase em inglês natural (não literal), 4 a 14 palavras.")
    gesto: Gesto
    plano: Plano
    outro: Acao = Field(description="O que a 2ª figura faz nesta frase ('nenhum' se ela não aparece).")
    efeito: Efeito = "nenhum"
    objeto: Objeto = Field("nenhum", description="Objeto citado na fala que aparece na cena nesta batida ('nenhum' se nada).")
    numero: Numero | None = None
    quem: Literal["narrador", "crianca", "adulto", "criatura"] = Field("narrador", description="Quem fala esta frase. Só o formato "
                                                                       "'casa' usa; nos outros é sempre 'narrador'.")


class Personagem(BaseModel):
    pele: str = Hex
    cabelo: Literal["fogo", "longo", "curto", "capacete", "coroa", "chifres", "careca", "gorro", "chapeu"]
    corCabelo: str = Hex
    roupa: Literal["folhas", "tunica", "armadura", "vestido", "manto", "cauda"]
    corRoupa: str = Hex
    pes: Literal["normal", "tras"] = "normal"
    porte: Literal["crianca", "adulto", "gigante"]
    acessorio: Literal["nenhum", "lanca", "tridente", "cajado", "escudo", "tocha"] = "nenhum"
    olhos: str = Hex
    aura: str = Hex
    pernas: Literal[1, 2] = 2
    ciclope: bool = False


class Pacote(BaseModel):
    titulo: str = Field(description="Título do Short, até 70 caracteres, com o nome da lenda.")
    descricao: str = Field(description="2 a 3 frases sobre a lenda e a origem dela.")
    tags: list[str]
    hashtags: list[str] = Field(description="3 a 5, sem #; a 1ª é o nome da lenda.")


class RoteiroLenda(BaseModel):
    lenda: str
    origem_pt: str = Field(description="Povo/região e de onde vem o registro, em PT (ex.: 'Tupi; carta de Anchieta, 1560').")
    origem_en: str = Field(description="O mesmo em inglês (ex.: 'Tupi; letter by José de Anchieta, 1560').")
    cenario: Literal["mata", "mar", "montanha", "templo"]
    personagem: Personagem
    outro: Literal["cacador", "pescador", "viajante", "guerreiro", "nenhum"]
    batidas: list[Batida] = Field(min_length=8, max_length=26)
    formato: Literal["primeira", "nasceu", "casa"] = "primeira"
    gancho_pt: str = Field("", max_length=30, description="Só no formato 'casa': texto grande do quadro 0, 3 a 6 palavras, a regra "
                           "normal da casa que a imagem desmente (ex.: 'O quarto tá vazio').")
    gancho_en: str = Field("", max_length=30, description="O mesmo em inglês, natural.")
    nasceu_pt: str = Field("", max_length=40, description="Só no formato 'nasceu': o que completa 'Você nasceu como ...', "
                           "com artigo (ex.: 'o Curupira', 'um Kraken', 'Medusa').")
    nasceu_en: str = Field("", max_length=40, description="Só no formato 'nasceu': o que completa 'You Were Born as ...', "
                           "com artigo e maiúsculas de título (ex.: 'the Curupira', 'a Kraken', 'Medusa').")
    pt: Pacote
    en: Pacote
    fontes: list[str] = Field(description="Links ou referências que confirmam os fatos.")
    palavra_chave: str
    mecanismo_gancho: str


SISTEMA = """Você escreve Shorts de 30 a 42 s em que o PRÓPRIO personagem de uma lenda conta a lenda dele em 1ª pessoa,
animado em 2D por código. Referência aprovada pelo dono (ep01, Curupira, PT):
"Meus pés são virados pra trás. Nenhum caçador me acha. | Eu sou o Curupira. | Em 1560 já escreviam sobre mim. |
Eu protejo os bichos desta floresta. | Quem entra na mata pra matar... | segue minhas pegadas e elas apontam pro lado
errado. | Eu assobio de um lado. | E apareço do outro. | O caçador anda em círculo até desistir. | Então, se você achar
pegadas na mata, olha pra onde elas apontam..."
Regras:
1) Batida 1 = gancho: o fato mais estranho do personagem, dito por ele, em até 1,5 s. Sem apresentação antes.
2) Uma frase por batida, 4 a 14 palavras, fácil de falar. Total PT entre {pmin} e {pmax} palavras; EN parecido.
3) Um número verdadeiro (ano do 1º registro, tamanho, quantidade) com `numero` preenchido na batida em que é dito.
   No máximo 2 números. O número tem que estar escrito com algarismos na fala (ex.: "Em 1560").
4) Uma virada no meio (o truque, o segredo, o que quase ninguém sabe) e um final que emenda no começo (loop).
5) Fatos de folclore verificáveis: diga "dizem", "contam" quando for crença. Pelo menos 2 fontes reais e diferentes em
   `fontes` (de preferência uma da própria cultura). Lenda de outro país: conte como a cultura de origem conta (nome
   original, lugar, época), sem caricatura, sotaque forçado ou deboche.
6) PODE: folclore (Saci, Iara, Curupira, Caipora, Mapinguari, Boitatá contado pelo personagem humano que o vê etc.) e mitos
   antigos sem culto vivo (gregos, nórdicos antigos como personagens de história). NÃO PODE: religião viva (orixás como
   Iemanjá, Oxum, Exu; santos, Jesus, anjos, demônios; deuses hindus; Buda; Inari), política, crimes reais, saúde.
   Luta só sem sangue e sem morte: o adversário foge, se perde, desiste.
7) Visual: escolha o personagem no vocabulário (pele, cabelo, roupa, cores hex). 'cauda' = sereia; pernas 1 = Saci;
   ciclope = um olho. A 2ª figura (`outro`) é um humano sem arma (caçador, pescador, viajante, guerreiro) ou 'nenhum'.
   Planos: a batida 1 é 'close'; nunca o mesmo plano em duas batidas seguidas; use 'geral' na batida do número;
   'outro' e 'dois' só com a 2ª figura em cena. Gestos combinam com a fala (riso, orgulho, conta, aponta, susto...).
   'some' = o personagem desaparece; 'aparece' = surge de repente (com 'outro' faz o susto na 2ª figura).
   `objeto`: quando a fala cita uma coisa que existe no vocabulário (redemoinho, pegadas, fogueira, tesouro, peneira),
   ponha o objeto na batida em que ela é dita (plano corpo, geral, baixo ou dois; em 'close' ele não cabe):
   o público tem que VER o que ouve. Fora disso, 'nenhum'.
   Loops de curiosidade: a batida 1 levanta uma pergunta concreta; cada batida seguinte responde a uma pergunta em
   aberto com algo que se vê ou ouve, e só abre outra se ela nasce da resposta; a última fecha o que a 1ª prometeu.
8) Títulos: PT para o canal Lenda Viva, EN para Living Legend Tales. Hashtags de nicho, sem #.
"""

SISTEMA_NASCEU = """Você escreve Shorts de 60 a 75 s da série "Você nasceu como X" / "You Were Born as X". Um narrador fala
com o espectador em 2ª pessoa, no presente, como se ELE fosse a criatura ou o herói da lenda, do nascimento ao destino.
A animação é 2D por código e o personagem na tela é o espectador. Tom (EN, só para o ritmo, não copie):
"You were born as a kraken, and your eye is the size of a dinner plate. | You wake up a mile under the sea, in the dark. |
You are hungry, so you rise. | A fishing boat floats above you, small as a nutshell. | The sailors see an island. |
It is your back."
Regras:
1) Batida 1 = premissa e gancho na mesma frase: começa com "Você nasceu como X" (PT) e "You were born as X" (EN) e já
   traz o fato mais estranho do corpo ou do poder dele. Nada antes disso. No máximo 11 palavras: a fórmula e o fato
   em até 6 palavras. Melhor ainda se o fato já é a regra do jogo e o risco ("uma cauda nova a cada 100 anos").
   A batida 2 ou a 3 diz o porquê desse fato (ou o que ele causa); a última batida volta a ele.
2) Sempre 2ª pessoa e presente: "você acorda", "seus pés", "you wake up", "your feet". Nunca "eu"; nunca "ele" ou "ela"
   para o personagem. Crença é dita pelos outros: "os pescadores contam que você...", "sailors say you...".
3) Uma frase por batida, 4 a 14 palavras, fácil de falar e ligada à anterior (nada de telegrama). Exceção: 1 ou 2
   falas de reação de 1 a 4 palavras, com voz de gente ("Opa.", "Claro, a chuva."), na virada e no fim. De {bmin} a {bmax} batidas. Total PT entre {pmin} e {pmax}
   palavras; EN entre {emin} e {emax}. O EN vai para o canal líder: escreva natural, não traduza ao pé da letra.
4) A história é uma vida, nesta ordem: (a) nascer e descobrir o corpo estranho; (b) o lugar onde você vive e a sua regra
   ou poder; (c) o primeiro humano que cruza o seu caminho e o que você faz com ele; (d) a virada, perto da metade
   (antes de 55% das batidas): a situação vira contra você, ou aparece o que quase ninguém sabe sobre você; (e) a sua
   fraqueza, o seu preço ou o que você nunca pode fazer; (f) perto do fim, uma batida marca o que é real no mundo de
   hoje, com data ou número que a pesquisa confirmou ("E essa parte é real. Em 2022, a pedra rachou ao meio.");
   (g) o fim, que emenda na batida 1.
   O meio é uma ESCADA COM CONTADOR: a mesma coisa cresce em 3 degraus, com o número dito em cada um (1 cauda,
   5 caudas, 9 caudas), cada degrau mais forte ou mais absurdo. Sem escada vira lista de fatos soltos.
   PLANTA E COLHE: um objeto ou detalhe aparece nas 5 primeiras batidas sem explicação e volta na última, que muda o
   sentido dele, de preferência com ironia. O vídeo acaba nessa frase: sem despedida, sem resumo, sem "siga".
5) Para segurar 60 s: a cada 3 ou 4 batidas, uma batida abre uma pergunta que só a seguinte responde ("Mas tem uma coisa
   que você não pode fazer."). Cada batida traz um fato, uma ação ou uma virada que se desenha, e muda de lugar, de
   objeto ou de distância em relação à anterior. Nada abstrato: "você sente o peso do destino" não se desenha. Humor seco é bem-vindo.
6) Números verdadeiros, escritos com algarismos na fala (ex.: "Em 1560, um padre escreve sobre você."). `numero` (o
   número grande na tela) em 1 a 3 batidas: prefira o último degrau da escada e a data do fato real.
7) Fatos de folclore verificáveis. Pelo menos 2 fontes reais e diferentes em `fontes` (de preferência uma da própria
   cultura). Lenda de outro país: conte como a cultura de origem conta (nome original, lugar, época), sem caricatura,
   sotaque forçado ou deboche.
8) PODE: folclore e mitos antigos sem culto vivo (gregos, nórdicos antigos como personagens de história). NÃO PODE:
   religião viva (orixás, santos, Jesus, anjos, demônios, deuses hindus, Buda, Inari), política, crimes reais, saúde,
   investimento. Luta só sem sangue e sem morte: o adversário foge, se perde, desiste. Você nunca mata ninguém.
9) Visual: escolha o personagem no vocabulário (pele, cabelo, roupa, cores hex). 'cauda' = sereia; pernas 1 = Saci;
   ciclope = um olho. A 2ª figura (`outro`) é um humano sem arma (caçador, pescador, viajante, guerreiro) ou 'nenhum'.
   Planos: a batida 1 é 'close'; nunca o mesmo plano em duas batidas seguidas; use 'geral' na batida do número;
   'outro' e 'dois' só com a 2ª figura em cena. `objeto`: quando a fala cita uma coisa do vocabulário (redemoinho,
   pegadas, fogueira, tesouro, peneira), ponha na batida em que é dita, fora de 'close'. Fora disso, 'nenhum'.
10) `nasceu_pt` e `nasceu_en`: só o X, com artigo ("o Curupira" / "the Curupira"; "um Kraken" / "a Kraken"). O código monta
   o título da série ("Você nasceu como X | Parte N"). Em `titulo` repita "Você nasceu como X" / "You Were Born as X".
   `descricao`: 2 a 3 frases sobre a lenda e a origem dela, em 3ª pessoa. Hashtags de nicho, sem #.
Público: curiosos de folclore e mitologia, 13 a 35 anos.
"""


SISTEMA_CASA = """Você escreve Shorts de 30 a 42 s, animados em 2D por código, em que uma CRIANÇA percebe uma coisa errada dentro
de casa e pergunta a um adulto. A resposta é uma criatura do folclore. É suspense leve de família, com humor seco, para público de
13 a 35 anos: dá arrepio, não dá trauma.
Regras:
1) Batida 1 = a pergunta da criança (`quem` = crianca), dita em até 2 s e com no máximo 9 palavras. A pergunta aponta para um
   detalhe IMPOSSÍVEL que se vê na hora, sem som: a conta que não fecha (5 pratos para 4 pessoas), o rastro no sentido
   errado, a coisa que mudou de lugar, a parte do corpo que não devia estar ali. Nada de "era uma vez", nada de apresentar.
2) `gancho_pt` / `gancho_en`: 3 a 6 palavras, até 26 letras. É a verdade normal da casa que a imagem desmente. Não repete a pergunta.
3) Diálogo de verdade: criança, adulto e, no máximo em 2 batidas, a criatura (`criatura`). O `narrador` entra em até 3 batidas,
   só para ligar cenas. Frases de gente, 3 a 12 palavras, uma por batida, fáceis de falar. Total PT entre {pmin} e {pmax}
   palavras; EN natural, não traduzido ao pé da letra, parecido.
4) Ordem: (a) a pergunta; (b) o adulto percebe, e a reação dele diz que é sério; (c) a regra da criatura, a que o folclore
   conta mesmo (o que ela quer, o que nunca fazer, como se engana); (d) a regra é quebrada ou quase, a tensão sobe em 2 ou 3 passos
   que se veem; (e) eles usam a regra e a criatura desiste, aceita a troca ou vai embora; (f) última batida: uma frase curta
   que muda o que se viu na primeira e faz querer rever o quadro 0. Sem moral, sem despedida, sem "siga".
5) O folclore é o verdadeiro: nome, sinal e regra da criatura como a cultura de origem conta, com pelo menos 2 fontes reais e
   diferentes em `fontes`. Uma batida traz o fato menos conhecido. No máximo 1 número, com algarismos.
6) Ninguém morre, ninguém sangra, ninguém se machuca; a criança nunca fica em perigo de verdade por mais de uma batida e termina
   bem. Sem arma. NÃO PODE: religião viva (orixás, santos, Jesus, anjos, demônios, deuses hindus, Buda, Inari), reza, igreja,
   crime real, violência em família, sequestro, conteúdo sexual ou de namoro, doença.
7) ORIGINAL: a cena, o detalhe impossível e a virada são seus. Não copie vídeo que exista, inclusive os canais de terror
   de folclore. O detalhe tem que nascer da característica própria desta criatura, não servir para qualquer monstro.
8) `personagem` descreve a CRIATURA (cores, cabelo, roupa, porte). `outro` é sempre 'viajante' (o adulto da casa). Planos da batida
   são só um rascunho: nunca o mesmo em duas seguidas. Na batida 1 use 'dois'. `objeto`: 'nenhum', salvo se estiver na lista.
9) Título (`titulo`): só a pergunta da criança, até 60 letras, com ponto de interrogação e sem aspas; o código põe as aspas e a
   hashtag da criatura. A 1ª hashtag é o nome da criatura, numa palavra só. `descricao`: 2 a 3 frases sobre a lenda e a origem dela.
"""


def _sem_acento(t: str) -> str:
    import unicodedata

    return "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")


def _n(t: str) -> int:
    return len(re.findall(r"\w+", t))


def _enviados(slug: str, dia, nome: str = "nasceu") -> int:
    """Vídeos do formato em teste ('nasceu' ou 'casa') de dias anteriores, na fila ou já enviados. Refeito, piloto e bloqueado não gastam número."""
    return sum(1 for d, r in estado.ler().get(slug, {}).items()
               if d < dia.isoformat() and r.get("formato") == nome
               and (r.get("status") in ("pronto", "aprovado", "aguardando_aprovacao") or (r.get("youtube") or {}).get("ok")))


def formato_do_dia(canal: dict, dia) -> tuple[str, int]:
    """(nome do formato, parte da série) ou ('primeira', 0). Quem decide é o yaml do canal que escreve o roteiro (o par segue):
    `formato: nasceu` (ou `casa`) fica de vez; `formato_teste: {nome: casa, videos: 6}` vale até esse canal ter 6 feitos e volta sozinho."""
    dono = carregar_canal(canal["par"]) if canal.get("par") else canal
    teste, nome = dono.get("formato_teste") or {}, dono.get("formato")
    if nome not in ("nasceu", "casa"):
        nome = teste.get("nome")
        if nome not in ("nasceu", "casa") or _enviados(dono["slug"], dia, nome) >= int(teste.get("videos", 6)):
            return "primeira", 0
    return nome, _enviados(canal["slug"], dia, nome) + 1


def titulo_serie(rot: RoteiroLenda, lang: str, parte: int) -> str:
    """Regra fixa do título: premissa + número da série. Sai do código, não do modelo."""
    return (f"Você nasceu como {rot.nasceu_pt.strip()} | Parte {parte}" if lang == "pt"
            else f"You Were Born as {rot.nasceu_en.strip()} | Part {parte}")


def titulo_casa(pac: Pacote) -> str:
    """A pergunta da criança entre aspas e a hashtag da criatura: '"Pai, se as pegadas saem, quem entrou?" #curupira'."""
    q = pac.titulo.split("#")[0].strip().strip('"“”').strip()
    tag = re.sub(r"[^0-9A-Za-zÀ-ÿ]", "", (pac.hashtags or [""])[0]).lower()
    return f'"{q}"' + (f" #{tag}" if tag else "")


def validar_casa(rot: RoteiroLenda) -> list[str]:
    erros, b1 = [], rot.batidas[0]
    if b1.quem != "crianca" or not b1.fala_pt.strip().endswith("?") or not b1.fala_en.strip().endswith("?"):
        erros.append("a batida 1 é a pergunta da criança (`quem` = crianca), terminando em '?' em PT e EN")
    if max(_n(b1.fala_pt), _n(b1.fala_en)) > 10:
        erros.append("a pergunta da batida 1 passa de 9 palavras")
    for lang in ("pt", "en"):
        g, t = getattr(rot, f"gancho_{lang}").strip(), getattr(rot, lang).titulo.split("#")[0].strip().strip('"“”')
        if not 2 <= _n(g) <= 7:
            erros.append(f"`gancho_{lang}` precisa de 3 a 6 palavras (a verdade normal que a imagem desmente)")
        if not t.endswith("?") or len(t) > 64:
            erros.append(f"o título {lang.upper()} é só a pergunta da criança, até 60 letras, com '?'")
    vozes = [b.quem for b in rot.batidas]
    if vozes.count("narrador") > 3 or vozes.count("criatura") > 2 or vozes.count("adulto") < 2:
        erros.append("diálogo: narrador em até 3 batidas, criatura em até 2 e o adulto em pelo menos 2")
    return erros


def validar(rot: RoteiroLenda, fontes_minimas: int = 2) -> list[str]:
    erros = []
    regras = REGRAS[rot.formato]
    if rot.formato == "casa":
        erros += validar_casa(rot)
    if rot.formato == "nasceu":
        if not rot.nasceu_pt.strip() or not rot.nasceu_en.strip():
            erros.append("faltou `nasceu_pt`/`nasceu_en` (o X do título, com artigo)")
        if not _sem_acento(rot.batidas[0].fala_pt).startswith("voce nasceu como") or \
                not rot.batidas[0].fala_en.lower().startswith("you were born as"):
            erros.append("a batida 1 começa com 'Você nasceu como X' (PT) e 'You were born as X' (EN)")
        if max(_n(rot.batidas[0].fala_pt), _n(rot.batidas[0].fala_en)) > 11:
            erros.append("a batida 1 passa de 11 palavras: a fórmula e o fato estranho em até 6 palavras")
    lo, hi = regras["batidas"]
    if not lo <= len(rot.batidas) <= hi:
        erros.append(f"{len(rot.batidas)} batidas; este formato pede de {lo} a {hi}")
    if len({f.strip() for f in rot.fontes if f.strip()}) < fontes_minimas:
        erros.append(f"só {len(rot.fontes)} fonte(s): a lenda pede {fontes_minimas} fontes diferentes (origem da cultura)")
    texto = " ".join([b.fala_pt + " " + b.fala_en for b in rot.batidas] + [rot.pt.titulo, rot.en.titulo, rot.lenda, rot.gancho_pt, rot.gancho_en])
    limpo = " " + re.sub(r"[^a-z0-9 ]", " ", _sem_acento(texto)) + " "
    proibidas = [p for p in RELIGIAO_VIVA if f" {p} " in limpo]
    if proibidas:
        erros.append(f"cita religião viva ({', '.join(proibidas)}): troque de lenda ou tire a menção")
    for lang in ("pt", "en"):
        tot = sum(_n(getattr(b, f"fala_{lang}")) for b in rot.batidas)
        lo, hi = regras["palavras"][lang]
        if not lo <= tot <= hi:
            erros.append(f"fala {lang.upper()} com {tot} palavras; o alvo é {lo} a {hi}")
    longas = [i + 1 for i, b in enumerate(rot.batidas) if _n(b.fala_pt) > 16 or _n(b.fala_en) > 16]
    if longas:
        erros.append(f"batidas {longas} passam de 16 palavras: divida em duas")
    if rot.formato != "casa" and rot.batidas[0].plano != "close":
        erros.append("a batida 1 tem que ser plano 'close'")
    seguidos = [i + 1 for i in range(1, len(rot.batidas)) if rot.batidas[i].plano == rot.batidas[i - 1].plano]
    if seguidos:
        erros.append(f"plano repetido em seguida nas batidas {seguidos}")
    if sum(1 for b in rot.batidas if b.numero) > regras["numeros"]:
        erros.append(f"mais de {regras['numeros']} números na tela")
    for i, b in enumerate(rot.batidas):
        if b.numero and not re.search(r"\d", b.fala_pt + b.fala_en):
            erros.append(f"batida {i + 1}: o número da tela não está dito com algarismos na fala")
    perto = [i + 1 for i, b in enumerate(rot.batidas) if b.objeto != "nenhum" and b.plano == "close"]
    if perto:
        erros.append(f"batidas {perto}: objeto em plano 'close' não aparece; use corpo, geral, baixo ou dois")
    if rot.outro == "nenhum" and any(b.outro != "nenhum" or b.plano in ("outro", "dois") for b in rot.batidas):
        erros.append("sem 2ª figura ('outro' = nenhum), mas há batida com ação dela ou plano 'outro'/'dois'")
    return erros


def gerar(canal: dict, tema: str, feedback: str = "", anterior: RoteiroLenda | None = None,
          formato: str = "primeira") -> RoteiroLenda:
    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        raise ErroFabrica("sem CLAUDE_CODE_OAUTH_TOKEN para o Claude Code")
    pmin, pmax = PALAVRAS["pt"]
    sistema = SISTEMA.format(pmin=pmin, pmax=pmax) + "\n" + canal.get("estilo", "")
    pedido = f"Lenda de hoje: {tema}\n"
    if formato == "nasceu":  # o `estilo` do yaml fala em 1ª pessoa: não entra aqui
        (pmin, pmax), (emin, emax), (bmin, bmax) = NASCEU["palavras"]["pt"], NASCEU["palavras"]["en"], NASCEU["batidas"]
        sistema = SISTEMA_NASCEU.format(pmin=pmin, pmax=pmax, emin=emin, emax=emax, bmin=bmin, bmax=bmax)
        pedido += "Formato: série 'Você nasceu como X', 2ª pessoa, 60 a 75 s. Preencha `formato` com 'nasceu'.\n"
    elif formato == "casa":
        sistema = SISTEMA_CASA.format(pmin=pmin, pmax=pmax)
        pedido = f"Ideia de hoje (criatura: cena de partida; melhore se achar cena mais forte com a mesma criatura): {tema}\n"
        pedido += "Formato: 'casa'. Preencha `formato` com 'casa', `gancho_pt`, `gancho_en` e `quem` em toda batida.\n"
    if feedback:
        pedido += f"A versão anterior foi reprovada. Corrija: {feedback}\n"
    if anterior:
        pedido += "Versão anterior (edite esta, mantenha o que está certo):\n" + anterior.model_dump_json() + "\n"
    pedido += ("Pesquise para confirmar cada fato e o ano do registro. Conte as palavras de PT e EN antes de devolver. "
               "Devolva no esquema pedido.")
    ferramentas = "WebSearch,WebFetch"
    cmd = ["claude", "-p", pedido, "--output-format", "json",
           "--json-schema", json.dumps(RoteiroLenda.model_json_schema(), ensure_ascii=False),
           "--append-system-prompt", sistema,
           "--model", os.environ.get("FABRICA_MODELO_CC", "opus"), "--max-turns", "14",
           "--tools", ferramentas, "--allowedTools", ferramentas]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL, encoding="utf-8")
    except FileNotFoundError as e:
        raise ErroFabrica("Claude Code não instalado") from e
    except subprocess.TimeoutExpired as e:
        raise ErroFabrica("Claude Code passou de 15 min (roteiro da lenda)") from e
    try:
        saida = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise limite.erro(f"Claude Code sem JSON (código {r.returncode}): {(r.stderr or r.stdout)[-300:]}")
    if saida.get("is_error") or saida.get("subtype") not in (None, "success"):
        raise limite.erro(f"Claude Code falhou: {str(saida.get('result') or saida.get('subtype'))[:300]}")
    try:
        return RoteiroLenda.model_validate(saida.get("structured_output")).model_copy(update={"formato": formato})
    except ValidationError as e:
        raise ErroFabrica(f"roteiro da lenda fora do esquema: {e.errors()[0]['loc']} {e.errors()[0]['msg']}") from e


# ---------- voz ----------
def _decodificar(mp3: bytes) -> np.ndarray:
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "f32le", "-ac", "1", "-ar", str(TAXA), "pipe:1"],
                       input=mp3, capture_output=True, check=True)
    return np.frombuffer(r.stdout, dtype=np.float32)


async def _edge_uma(texto: str, voz: str, taxa: str, tom: str = "+0Hz") -> tuple[bytes, list[tuple[float, float, str]]]:
    import edge_tts

    com = edge_tts.Communicate(texto, voz, rate=taxa, pitch=tom, boundary="WordBoundary")
    audio, palavras = bytearray(), []
    async for ch in com.stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            palavras.append((ch["offset"] / 1e7, ch["duration"] / 1e7, ch["text"]))
    if not audio:
        raise ErroFabrica("edge-tts sem áudio")
    return bytes(audio), palavras


def _edge(falas: list[str], voz: str, taxa: str, vozes: list[tuple[str, str] | None] | None = None) -> list[tuple[np.ndarray, list]]:
    """`vozes` (formato 'casa'): (voz, tom) de cada fala; None = a voz do canal. Cada clipe sai no mesmo volume."""
    import time

    saida = []
    for f, propria in zip(falas, vozes or [None] * len(falas)):
        v, tom = propria or (voz, "+0Hz")
        for espera in (0, 10, 20, 40):
            time.sleep(espera)
            try:
                mp3, pal = asyncio.run(_edge_uma(f, v, taxa, tom))
                audio = _decodificar(mp3)
                if vozes:  # vozes diferentes saem do serviço em alturas diferentes
                    fortes = np.abs(audio)[np.abs(audio) > 0.02]
                    audio = audio * min(3.0, 0.11 / max(1e-4, float(np.sqrt(np.mean(fortes ** 2))))) if len(fortes) else audio
                saida.append((audio, pal))
                break
            except Exception as e:  # rede/limite do serviço (1006): tenta de novo
                erro = e
        else:
            raise ErroFabrica(f"edge-tts falhou: {erro}")
    return saida


def _kokoro(falas: list[str], canal: dict) -> list[tuple[np.ndarray, list]]:
    from .voz import Voz, _tempos_proporcionais

    voz = Voz(canal["lang_code"], canal["voz"], float(canal.get("velocidade", 1.0)))
    saida = []
    for f in falas:
        audio, tempos = voz.falar(f)
        tempos = tempos or _tempos_proporcionais(f, 0.0, len(audio) / TAXA)
        saida.append((audio, [(x["t"], x["d"], x["w"]) for x in tempos]))
    return saida


def alinhar(fala: str, pal: list) -> list[tuple[float, float, str]]:
    """Uma entrada por palavra do roteiro. O edge tira a pontuação e junta coisas como "Em 1917" numa entrada só."""
    toks, quebra = fala.split(), [(t, d, max(1, len(str(w).split()))) for t, d, w in pal]
    if not toks or not quebra:
        return []
    if sum(n for *_, n in quebra) == len(toks):
        tempos = [(t + d * k / n, d / n) for t, d, n in quebra for k in range(n)]
    else:  # contagem diferente: reparte o tempo da frase pelo tamanho das palavras
        ini, fim = quebra[0][0], quebra[-1][0] + quebra[-1][1]
        pesos = [len(w) + 1 for w in toks]
        passo, tempos, feito = (fim - ini) / sum(pesos), [], 0
        for p in pesos:
            tempos.append((ini + feito * passo, p * passo))
            feito += p
    return [(t, d, w) for (t, d), w in zip(tempos, toks)]


def narrar(falas: list[str], canal: dict, destino: Path, vozes: list[tuple[str, str] | None] | None = None) -> tuple[list[dict], list[tuple[float, float, str]], float, str]:
    """Uma frase por vez (o tempo de cada batida sai exato). Edge com espera; se cair, Kokoro em tudo (voz única)."""
    motor = "edge"
    try:
        clipes = _edge(falas, canal["voz_edge"], canal.get("taxa_edge", "-4%"), vozes)
    except Exception as e:
        print(f"[voz] edge indisponível ({e}); uso Kokoro", flush=True)
        clipes, motor = _kokoro(falas, canal), "kokoro"
    blocos, batidas, palavras, t = [np.zeros(int(INICIO * TAXA), np.float32)], [], [], INICIO
    for fala, (audio, pal) in zip(falas, clipes):
        pal = alinhar(fala, pal)
        on = np.flatnonzero(np.abs(audio) > 0.012)
        a0, a1 = (on[0], on[-1] + 1) if len(on) else (0, len(audio))
        a0 = max(0, a0 - int(0.03 * TAXA))
        trecho = audio[a0:a1]
        corte = a0 / TAXA
        batidas.append({"t": round(t, 3), "d": round(len(trecho) / TAXA, 3)})
        for (pt, pd, w) in pal:
            palavras.append((round(t + max(0.0, pt - corte), 3), round(pd, 3), w))
        blocos += [trecho, np.zeros(int(PAUSA * TAXA), np.float32)]
        t += len(trecho) / TAXA + PAUSA
    blocos[-1] = np.zeros(int(CAUDA * TAXA), np.float32)
    voz = np.concatenate(blocos)
    voz = voz / max(1e-6, float(np.abs(voz).max())) * 0.89
    sf.write(destino, voz, TAXA)
    return batidas, palavras, len(voz) / TAXA, motor


def boca(wav: Path, total: float) -> list[float]:
    """Abertura da boca por quadro (30 fps) pelo volume da voz."""
    a, taxa = sf.read(wav)
    n = int(total * FPS) + 2
    jan = taxa // FPS
    rms = np.array([np.sqrt(np.mean(a[i * jan:(i + 1) * jan] ** 2)) if i * jan < len(a) else 0.0 for i in range(n)])
    ref = np.percentile(rms[rms > 0], 95) if (rms > 0).any() else 1.0
    v = np.clip(rms / ref, 0, 1) ** 0.8
    v[v < 0.12] = 0
    return [round(float(x), 3) for x in v]


def legendas(palavras: list, batidas: list[dict]) -> list:
    """Linhas de até 4 palavras / 18 letras; quebra na pontuação e na troca de batida."""
    inicios = [b["t"] for b in batidas]
    linhas, atual = [], []

    def fecha():
        if atual:
            linhas.append(list(atual))
            atual.clear()
    for i, p in enumerate(palavras):
        if atual and any(atual[0][0] < t0 <= p[0] for t0 in inicios):
            fecha()
        atual.append(p)
        texto = " ".join(w for _, _, w in atual)
        if len(atual) >= 4 or len(texto) >= 18 or re.search(r"[.,!?…;:]$", p[2]):
            fecha()
    fecha()
    saida = []
    for j, ln in enumerate(linhas):
        a = ln[0][0]
        z = linhas[j + 1][0][0] if j + 1 < len(linhas) else ln[-1][0] + ln[-1][1] + 0.4
        z = min(z, ln[-1][0] + ln[-1][1] + 0.6)
        saida.append([round(a, 3), round(z, 3), " ".join(w for _, _, w in ln), [w[0] for w in ln]])
    return saida


def montar_props(rot: RoteiroLenda, lang: str, canal: dict, batidas: list[dict], palavras: list, wav: Path, total: float) -> dict:
    bats = []
    for b, tm in zip(rot.batidas, batidas):
        d = {"t": tm["t"], "d": tm["d"], "gesto": b.gesto, "plano": b.plano, "outro": b.outro, "efeito": b.efeito, "objeto": b.objeto}
        if b.numero:
            d["numero"] = {"valor": b.numero.valor, "rotulo": getattr(b.numero, f"rotulo_{lang}")}
        bats.append(d)
    bats[0]["t"] = 0.0
    mus = canal.get("musica")
    return {"lang": lang, "duracao": round(total, 3), "audio": wav.name, "cenario": rot.cenario,
            "musica": {"arquivo": mus["arquivo"], "volume": mus.get("volume", 0.1)} if mus else None,
            "personagem": rot.personagem.model_dump(), "outro": rot.outro, "batidas": bats,
            "legendas": legendas(palavras, batidas), "boca": boca(wav, total)}


# ---------- produção ----------
def _uma_volta(rot: RoteiroLenda, lang: str, canal: dict, pasta: Path, rascunho: bool, contexto: str,
               pr: "orbita.Prancheta | None" = None, dr: dict | None = None) -> dict:
    """Narra, renderiza, checa e julga. Devolve o resultado da volta (reprovacao = motivo, ou None)."""
    falas = [getattr(b, f"fala_{lang}") for b in rot.batidas]
    wav = pasta / "narracao.wav"
    vozes = [VOZES_CASA[lang].get(b.quem) for b in rot.batidas] if rot.formato == "casa" else None
    batidas, palavras, total, motor = narrar(falas, canal, wav, vozes) if vozes else narrar(falas, canal, wav)
    lo, hi = canal["duracao_alvo"]
    res = {"duracao": total, "motor_voz": motor, "juiz": None, "reprovacao": None}
    print(f"[lenda] {canal['slug']}: voz {motor}, {total:.1f} s, {sum(_n(f) for f in falas)} palavras", flush=True)
    if not lo * 0.85 <= total <= hi * 1.1:
        res["reprovacao"] = f"a fala {lang.upper()} ficou com {total:.0f} s; o alvo é {lo} a {hi} s: " + (
            "corte palavras" if total > hi else "escreva mais")
        return res
    video = pasta / "video.mp4"
    props = montar_props(rot, lang, canal, batidas, palavras, wav, total)
    if pr:
        novos = orbita.props(pr, rot, lang, palavras, total, dr)
        if rot.formato == "casa":
            novos["gancho"] = getattr(rot, f"gancho_{lang}").strip()
        base = {k: props[k] for k in ("lang", "duracao", "audio", "musica", "legendas", "boca")}
        print(f"[lenda] prancheta: {orbita.ritmo(novos['planos'])}", flush=True)
        try:
            renderizar(base | novos, wav, video, rascunho=rascunho, composicao="Orbita")
        except ErroFabrica as e:
            if rot.formato == "casa":  # o visual antigo só tem o personagem em 1ª pessoa: não conta esta história
                raise
            print(f"[lenda] prancheta não renderizou ({e}); uso o visual antigo", flush=True)
            pr = None
    res["visual"] = "orbita-v6" if pr else "orbita-2d"
    if not pr:
        renderizar(props, wav, video, rascunho=rascunho, composicao="Lenda")
    if rascunho:
        return res
    problemas = checar_video(video, total, canal["duracao_alvo"], canal.get("duracao_minima", 20), voz=wav)
    if problemas:
        res["reprovacao"] = "vídeo reprovado na checagem: " + "; ".join(problemas)
        return res
    cenas = [{"tipo": f"{b.gesto}/{b.plano}", "inicio": tm["t"], "duracao": tm["d"],
              "texto": getattr(b.numero, f"rotulo_{lang}") if b.numero else "", "fala": getattr(b, f"fala_{lang}")}
             for b, tm in zip(rot.batidas, batidas)]
    if pr:
        cenas = [{"tipo": f"{p.fundo}/{p.quadro}", "inicio": x["t"], "duracao": x["d"], "texto": p.piada,
                  "fala": getattr(p, f"trecho_{lang}")} for p, x in zip(pr.planos, novos["planos"])]
    pac = getattr(rot, lang)
    try:
        ver, _ = juiz.julgar(canal, {"titulo": pac.titulo, "palavra_chave": rot.palavra_chave,
                                     "mecanismo_gancho": rot.mecanismo_gancho}, cenas, video, total, contexto)
        res["juiz"] = ver.model_dump()
        print(f"[lenda] juiz {ver.nota}/10" + (f" ({'; '.join(ver.problemas)})" if ver.problemas else ""), flush=True)
        if ver.erro_de_fato or ver.nota < juiz.NOTA_APROVA:
            res["reprovacao"] = (f"ERRO DE FATO: {ver.erro_de_fato_qual}. " if ver.erro_de_fato else "") + \
                f"nota do juiz {ver.nota}/10. Problemas: {'; '.join(ver.problemas)}. Corrija: {ver.correcoes}"
    except ErroFabrica as e:
        print(f"[lenda] juiz indisponível ({e}); o vídeo espera a nota", flush=True)
    return res


def produzir(slug: str, dia, rascunho: bool = False, pauta_forcada: str | None = None) -> dict:
    canal = no_dia(carregar_canal(slug), dia)
    lang = "pt" if canal["idioma"].lower().startswith("pt") else "en"
    reg = estado.registro(slug, dia.isoformat())
    pasta = pasta_video(slug, dia)
    video = pasta / "video.mp4"
    if reg.get("status") in ("pronto", "aguardando_aprovacao", "aprovado") and video.exists() and not rascunho:
        print(f"[produzir] {slug} {dia}: já pronto, pulando", flush=True)
        return reg
    arq_rot = pasta / "roteiro_lenda.json"
    fixo = None
    par = canal.get("par")
    if par:
        arq_par = pasta_video(par, dia) / "roteiro_lenda.json"
        if arq_par.exists():
            fixo = RoteiroLenda.model_validate_json(arq_par.read_text(encoding="utf-8"))
            tema = estado.registro(par, dia.isoformat()).get("pauta") or fixo.lenda
            print(f"[produzir] {slug} {dia}: uso o roteiro de {par} ({fixo.lenda})", flush=True)
    fmt, parte = formato_do_dia(canal, dia)
    if fmt == "casa" and int(reg.get("ciclo_tentativas") or 0) >= 3:  # última tentativa do dia: volta ao formato seguro
        fmt, parte = "primeira", 0
    if fixo is not None:  # o roteiro do par já vem num formato; o número da série é o deste canal
        fmt, parte = fixo.formato, (_enviados(slug, dia, fixo.formato) + 1 if fixo.formato != "primeira" else 0)
    if fixo is None:
        banco = canal.get("pautas", slug)
        casa = pauta.proxima(f"{banco}-casa", slug, reg.get("pauta")) if fmt == "casa" else None
        if fmt == "casa" and not (pauta_forcada or casa):
            print("[lenda] acabaram as pautas do formato 'casa'; sigo no formato antigo", flush=True)
            fmt, parte = "primeira", 0
        if canal.get("pautas_em_ordem") and not casa:
            casa = pauta.proxima(banco, slug, reg.get("pauta"))
        tema = pauta_forcada or casa or reg.get("pauta") or pauta.escolher({**canal, "slug": banco})
    print(f"[produzir] {slug} {dia}: pauta = {tema}", flush=True)
    if fmt == "nasceu":
        canal = {**canal, "duracao_alvo": NASCEU["duracao"], "duracao_minima": NASCEU["minimo"],
                 "taxa_edge": canal.get("taxa_edge_nasceu", canal.get("taxa_edge", "-4%"))}
        print(f"[lenda] {slug} {dia}: formato 'nasceu' (2ª pessoa, 60 a 75 s), parte {parte} da série", flush=True)
    contexto = ""
    try:
        from . import analise

        contexto = analise.brief(canal.get("segundo_de") or slug)
    except Exception:
        pass
    # o juiz foi escrito para explainers de objeto; este formato é outro
    contexto = (contexto + "\n" if contexto else "") + (
        "Formato deste vídeo (teste de 24/12/2026): série 'Você nasceu como X'. Um narrador fala em 2ª pessoa, no presente, "
        "e o espectador é a criatura da lenda, do nascimento ao destino. A premissa 'Você nasceu como X' com o fato mais "
        "estranho vale como o item 7c. A duração de 60 a 75 s é o que o teste mede: não peça para encurtar nem cobre a "
        "faixa curta dos dados do canal; cobre se cada trecho de 10 s traz fato, ação ou virada nova. O título segue a "
        "regra fixa da série ('... | Parte N'): não peça para mudar. O personagem na tela não fala, quem fala é o narrador. "
        "A fórmula de abertura é fixa e leva cerca de 1,7 s: cobre o fato estranho fechado até 4 s, não 2,5 s. A legenda "
        "entra palavra por palavra, então o nome da criatura aparece quando é dito (perto de 1 s), não no quadro 0. "
        if fmt == "nasceu" else
        "Formato deste vídeo (teste de 01/01/2027), 'casa': uma criança percebe um detalhe impossível dentro de casa e pergunta a um "
        "adulto; a resposta é uma criatura do folclore. Suspense leve, em diálogo. Cobre: o detalhe impossível da pergunta é visto no "
        "quadro 0 sem som, grande, e o texto fixo do topo (a verdade normal da casa) é desmentido pela imagem; a tensão sobe em passos "
        "que se veem; a regra da criatura é a do folclore; a última frase muda o que o quadro 0 queria dizer. O texto do topo só fica "
        "no plano 1, é do formato. O título é a pergunta da criança: não peça para mudar. Dê no máximo 7 se o detalhe do quadro 0 não "
        "se entende sem som. Não peça mais susto, sangue nem perigo para a criança. "
        if fmt == "casa" else
        "Formato deste canal: o personagem da lenda conta a própria história em 1ª pessoa. O gancho em 1ª pessoa "
        "sobre o fato mais estranho dele vale como o item 7c (mostra algo que o espectador sente: estranheza). ") + (
        "O 'objeto' do item 7a é o personagem na tela. É folclore/mito: 'dizem'/'contam' não é erro de fato.")

    dr = orbita.direcao(dia + timedelta(days=3) if canal.get("segundo_de") else dia)  # o 2º do dia não sai com a cara do 1º
    v6, pr, arq_pr, inicio = canal.get("visual") == "orbita-v6", None, pasta / "prancheta.json", time.time()
    if v6:
        contexto += (" Visual: um plano por pedaço de fala (1 a 2 s), pose que troca rápido e assenta, legenda de 1 ou 2 "
                     "palavras no centro. Isso é o estilo aprovado, não defeito: cobre se cada plano MOSTRA o que a fala diz. "
                     + ("Fora o texto do topo no plano 1, não peça texto fixo, emoji nem cartela." if fmt == "casa" else
                        "Não peça texto fixo de gancho, emoji nem cartela: a legenda e o número são o único texto deste estilo."))
    melhor, historico, feedback, rot = None, [], "", None
    for volta in range(1, (1 if fixo else ITERACOES) + 1):
        if fixo:
            rot = fixo
        else:
            try:
                rot = gerar(canal, tema, feedback, rot, fmt)
            except ErroFabrica as e:
                historico.append({"volta": volta, "sem_roteiro": str(e)[:200]})
                if melhor:
                    break
                raise
            erros = validar(rot, int(canal.get("fontes_minimas", 2)))
            if erros:
                feedback = "; ".join(erros)
                print(f"[volta {volta}] reprovada no código: {feedback}", flush=True)
                historico.append({"volta": volta, "reprovado": feedback[:300]})
                continue
        if fmt == "nasceu":
            getattr(rot, lang).titulo = titulo_serie(rot, lang, parte)
        elif fmt == "casa":
            getattr(rot, lang).titulo = titulo_casa(getattr(rot, lang))
        if v6:
            try:
                par_pr = pasta_video(par, dia) / "prancheta.json" if fixo else None
                if par_pr and par_pr.exists():
                    pr = orbita.Prancheta.model_validate_json(par_pr.read_text(encoding="utf-8"))
                    if orbita.validar(pr, rot):
                        pr = orbita.montar(rot, dr=dr)
                else:
                    pr = orbita.montar(rot, feedback if pr else "", pr, dr=dr)
            except limite.LimiteClaude as e:  # 01/01: sem uso do Claude não troca de visual; fica a volta julgada ou a próxima rodada
                historico.append({"volta": volta, "sem_prancheta": str(e)[:200]})
                if melhor:
                    break
                raise
            except (ErroFabrica, ValidationError) as e:
                if fmt == "casa":  # sem a prancheta não há cena: tenta outra volta
                    historico.append({"volta": volta, "sem_prancheta": str(e)[:200]})
                    feedback, pr = "", None
                    continue
                print(f"[lenda] sem prancheta ({str(e)[:200]}); uso o visual antigo nesta volta", flush=True)
                pr = None
        res = _uma_volta(rot, lang, canal, pasta, rascunho, contexto, pr, dr)
        if rascunho:
            return {"status": "rascunho"}
        nota = (res["juiz"] or {}).get("nota", -1)
        erro_fato = bool((res["juiz"] or {}).get("erro_de_fato"))
        historico.append({"volta": volta, "nota_juiz": nota if nota >= 0 else None, "reprovado": (res["reprovacao"] or "")[:300]})
        so_juiz = res["reprovacao"] is None or res["reprovacao"].startswith(("nota do juiz", "ERRO DE FATO"))
        if video.exists() and so_juiz and (melhor is None or (not erro_fato and nota > melhor[0])):
            melhor = (nota, rot, res, pr)
            shutil.copy(video, pasta / "melhor.mp4")
            shutil.copy(pasta / "narracao.wav", pasta / "melhor.wav")
        if res["reprovacao"] is None or (UMA_JULGADA and melhor):
            break
        feedback = res["reprovacao"]
        print(f"[volta {volta}] reprovada: {feedback}", flush=True)
        if melhor and (time.time() - inicio) / 60 > PRAZO_MIN:
            print(f"[lenda] {PRAZO_MIN:.0f} min: fico com a melhor volta", flush=True)
            break
        if melhor and prazo.passou((time.time() - inicio) / volta):  # 29/12: fatia do canal na rodada
            print("[lenda] mais uma volta passaria do tempo deste canal na rodada; fico com a melhor volta", flush=True)
            break
        if melhor and (falta := limite.motivo()):
            print(f"[lenda] {falta}; fico com a melhor volta", flush=True)
            break
    if melhor is None:
        raise ErroFabrica(f"nenhuma volta da lenda passou: {feedback}")
    nota, rot, res, pr = melhor
    shutil.move(pasta / "melhor.mp4", video)
    (pasta / "melhor.wav").unlink(missing_ok=True)
    arq_rot.write_text(rot.model_dump_json(indent=1), encoding="utf-8")
    if pr and res["visual"] == "orbita-v6":
        arq_pr.write_text(pr.model_dump_json(indent=1, exclude_defaults=True), encoding="utf-8")
    else:
        arq_pr.unlink(missing_ok=True)
    capa(video, min(1.2, res["duracao"] / 2), pasta / "capa.jpg")
    pac = getattr(rot, lang)
    serie = {"formato": fmt, "serie_parte": parte} if fmt != "primeira" else {}
    if fmt == "nasceu":  # série que pede o próximo: a descrição diz que há outro vídeo depois deste
        pac.descricao += ("\n\nSérie \"Você nasceu como...\": uma criatura nova a cada vídeo." if lang == "pt"
                          else "\n\nSeries \"You Were Born as...\": a new creature in every video.")
    meta = {**serie, "titulo": pac.titulo, "descricao": pac.descricao + "\n\n" + getattr(rot, f"origem_{lang}"), "tags": pac.tags,
            "hashtags": pac.hashtags, "fontes": rot.fontes, "legenda_tiktok": pac.titulo,
            "palavra_chave": rot.palavra_chave, "mecanismo_gancho": rot.mecanismo_gancho,
            "pauta": tema, "roteiro_por": "par" if fixo else "claude-code", "metodo": res["visual"],
            "duracao": res["duracao"], "motor_voz": res["motor_voz"], "nota_juiz": nota if nota >= 0 else None,
            "juiz_versao": juiz.versao_ativa(), "juiz": res["juiz"], "voltas": historico, "lenda": rot.lenda,
            "falas": [getattr(b, f"fala_{lang}") for b in rot.batidas]}
    (pasta / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    status = "aguardando_aprovacao" if canal.get("aprovacao_humana") else "pronto"
    if (res["juiz"] or {}).get("erro_de_fato"):
        status = "bloqueado_fato"
    sem_nota = meta["nota_juiz"] is None
    if sem_nota:
        status = pendente.AGUARDA
    print(f"[produzir] {slug} {dia}: {status}, {res['duracao']:.1f} s, juiz {meta['nota_juiz']}, \"{pac.titulo}\"", flush=True)
    return estado.atualizar(slug, dia.isoformat(), pauta=tema, status=status, titulo=pac.titulo,
                            nota_juiz=meta["nota_juiz"], juiz_versao=meta["juiz_versao"], duracao=res["duracao"], roteiro_por=meta["roteiro_por"], guardado=pendente.onde() if sem_nota else None,
                            voltas=len(historico), metodo=res["visual"], motor_voz=res["motor_voz"], **(serie or ({"formato": None, "serie_parte": None} if estado.ler().get(slug, {}).get(dia.isoformat(), {}).get("formato") else {})))  # refeito fora da série perde a marca: o Leprechaun de 26/12 gastou a Parte 1 assim

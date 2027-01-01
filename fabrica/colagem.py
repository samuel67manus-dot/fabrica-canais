"""Canais de colagem (dono, 01/01/2027): "Quem Mandou Proibir" (Brasil) e "Uncle Sam Said No" (EUA).

Por semana e por canal: 1 vídeo longo 16:9 de 6,5 a 9 min e 3 Shorts do mesmo tema, em colagem de papel (pasta colagem/).
  python -m fabrica colagem --canal quem-mandou-proibir [--data AAAA-MM-DD] [--real] [--tema "..."] [--ate etapa]

Ordem: roteiro com fontes -> revisão de fatos -> fotos livres -> prancheta (JSON conferido em código) -> narração ->
um quadro por cena -> revisor de imagem -> juiz -> só então o render. Nada com nota menor que 8,5 é agendado: a nota sai
dos quadros antes do render, que é a parte cara. Cada etapa grava o resultado na pasta da semana; a rodada seguinte
continua de onde parou. `--data` é sempre o dia do vídeo longo; os Shorts saem nos dias do yaml (colagem.curtos)."""
from __future__ import annotations

import difflib
import html
import json
import os
import re
import shutil
import subprocess
import threading
import time
import unicodedata
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import numpy as np
from pydantic import BaseModel, Field, ValidationError

from . import config, estado, juiz, limite, skills
from .alerta import alertar
from .config import RAIZ, SP, ErroFabrica, carregar_canal, horario_publicacao, pode_publicar
from .voz import ffprobe_json

MOTOR = RAIZ / "colagem"
CURTOS = ("s1", "s2", "s3")
PALAVRAS_LONGO, PALAVRAS_CURTO = (930, 1330), (68, 118)   # pilotos: 1.115 palavras = 7min30; 83 a 118 = 29 a 43 s
DURACAO_LONGO, DURACAO_CURTO = (380, 570), (22, 50)
VOLTAS = int(os.environ.get("COLAGEM_VOLTAS", "4"))
FUNDOS = {"papel", "creme", "tinta", "tomate", "verde", "ceu", "rosa", "azul", "cinza", "mostarda"}
PECAS = {"etiq", "escada", "eua", "lente", "brasil", "mundo", "lei", "mural", "litro", "folhinha", "jornal", "balao", "turba", "corrida",
         "placa", "furos", "linha", "porta", "painel"}
EXIGE = {"lente": ["id"], "lei": ["linhas"], "mural": ["fichas"], "folhinha": ["mes", "de"], "jornal": ["nome", "man"], "balao": ["txt"],
         "turba": ["ids", "n", "col"], "corrida": ["itens", "max"], "linha": ["marcos"], "litro": ["fatias"], "etiq": ["l1", "l2"],
         "placa": ["l1", "l2"], "escada": ["itens", "ate"], "painel": ["w"]}
PROPRIOS = {"k_mao", "k_cartola", "k_proibe", "k_chapeu", "k_distintivo", "k_pombo", "k_estrela", "k_gaivota", "k_espingarda", "k_revolver",
            "k_lata", "k_calhambeque", "k_lupa", "k_real", "k_cent", "k_dolar", "k_bomba", "k_carro", "k_bico", "k_frentista0", "k_frentista1",
            "k_frentista2",
            "p_bomba", "p_cadeado", "p_porta", "p_carimbo", "p_martelo", "p_bico", "p_moeda", "p_cent", "p_dolar", "p_revolver", "p_balanca", "p_maleta",
            "p_jornal"}   # p_ = objeto em meio-tom, cara de recorte de jornal (01/01/2027: 7,7 contra 7,1 dos desenhos chapados em 12 cenas)
ISNET = ("https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx",
         "60920e99c45464f2ba57bee2ad08c919a52bbf852739e96947fbb4358c0d964a")


# ---------- o que o Claude devolve ----------
class Fonte(BaseModel):
    url: str
    prova: str = Field(description="O fato que esta página confirma, em uma frase.")


class Foto(BaseModel):
    id: str = Field(description="Nome curto só com letras minúsculas, números e _ (ex.: 'senado_1998').")
    busca: str = Field(description="Busca no Wikimedia Commons, 2 a 5 palavras, no idioma em que o arquivo está descrito.")
    mostra: str = Field(description="O que a foto precisa mostrar para servir.")
    recorte: bool = Field(description="true = recortar a pessoa ou o objeto do fundo; false = foto inteira em cartão.")


class Capitulo(BaseModel):
    nome: str = Field(description="Nome curto para a marca de capítulo.")
    frases: list[str]


class Curto(BaseModel):
    titulo: str
    descricao: str
    tags: list[str]
    frases: list[str]


class Roteiro(BaseModel):
    titulo: str
    palavra_chave: str
    descricao: str
    capa: str = Field(description="2 a 4 palavras para a miniatura, diferentes do título.")
    tags: list[str]
    capitulos: list[Capitulo]
    curtos: list[Curto]
    fontes: list[Fonte]
    fotos: list[Foto]


class Revisao(BaseModel):
    erros: list[str] = Field(description="Cada afirmação falsa ou sem prova nas fontes, com a correção e o link. Vazio se está certo.")


class Cena(BaseModel):
    em: str | None = None
    bg: str | None = None
    fd: str | None = None
    chao: float | None = None
    cchao: str | None = None
    cam: dict[str, float] | None = None
    el: list[list[Any]] = Field(default_factory=list)


class Plano(Cena):
    f: str = Field(description="A frase da narração, copiada sem mudar nada.")
    tr: str | None = None
    sub: list[Cena] | None = None


class Prancheta(BaseModel):
    planos: list[Plano]


class Capa(BaseModel):
    bg: str
    fd: str | None = None
    el: list[list[Any]]


class Conserto(BaseModel):
    plano: int = Field(description="Número do plano, como no pedido.")
    problema: str
    novo: Plano


class Consertos(BaseModel):
    consertos: list[Conserto] = Field(description="Só os planos que precisam mudar. Vazio se está tudo bom.")


class Escolha(BaseModel):
    id: str
    n: int = Field(description="Número da foto escolhida na folha, ou 0 se nenhuma serve.")


class Escolhas(BaseModel):
    escolhas: list[Escolha]


# ---------- Claude ----------
def claude(pedido: str, esquema: type[BaseModel], sistema: str, o_que: str, pasta: Path | None = None, web: bool = False,
           turnos: int = 4, prazo_min: int = 25) -> Any:
    """Uma chamada ao Claude Code com resposta no esquema. Pedido pela entrada padrão e instruções por arquivo (são longos).
    Com `pasta`, pode só ler imagens dela; com `web`, só pesquisar; sem nenhum, só escrever."""
    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        raise ErroFabrica(f"sem CLAUDE_CODE_OAUTH_TOKEN ({o_que})")
    tmp = config.SAIDA / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    arq = tmp / f"sistema-{threading.get_ident()}.md"
    arq.write_text(sistema, encoding="utf-8")
    cmd = ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(esquema.model_json_schema(), ensure_ascii=False),
           "--append-system-prompt-file", str(arq), "--model", os.environ.get("FABRICA_MODELO_CC", "opus"), "--max-turns", str(turnos)]
    if pasta:
        cmd += ["--tools", "Read", "--allowedTools", "Read(./**)"]
    elif web:
        cmd += ["--tools", "WebSearch,WebFetch", "--allowedTools", "WebSearch,WebFetch"]
    else:
        cmd += ["--tools", ""]
    for tentativa in (1, 2):
        try:
            r = subprocess.run(cmd, input=pedido, cwd=pasta or tmp, capture_output=True, text=True, encoding="utf-8", timeout=prazo_min * 60)
            saida = json.loads(r.stdout)
            if saida.get("is_error") or saida.get("subtype") not in (None, "success"):
                raise limite.erro(f"{o_que}: {str(saida.get('result') or saida.get('subtype'))[:300]}")
            limite.respondeu()
            return esquema.model_validate(saida.get("structured_output"))
        except limite.LimiteClaude:
            raise
        except FileNotFoundError as e:
            raise ErroFabrica("Claude Code não instalado") from e
        except (subprocess.TimeoutExpired, json.JSONDecodeError, ValidationError, ErroFabrica) as e:
            erro = limite.erro(f"{o_que}: {str(e)[:300]}")
            if isinstance(erro, limite.LimiteClaude) or tentativa == 2:
                raise erro from e
            print(f"[colagem] {o_que}: {str(e)[:200]}; tento de novo", flush=True)


# ---------- roteiro ----------
SISTEMA_ROTEIRO = """Você escreve para um canal de explicação do YouTube. Cada vídeo pega UMA coisa comum que é proibida e descobre quem mandou
proibir, por quê, quem ganhou e o que sobrou. Tom de conversa, curioso, com humor seco. Sem partido, sem chamar ninguém de
ladrão ou burro, sem conselho jurídico. {idioma}

Entregue 1 roteiro longo e 3 Shorts do mesmo tema.

LONGO ({pmin} a {pmax} palavras no total; 95 a 125 frases; 6 a 8 capítulos):
1) Uma frase por item, 4 a 18 palavras, fácil de falar em voz alta. Cada frase mostra uma coisa que dá para DESENHAR: objeto, pessoa,
   lugar, documento, mapa, número. Nada abstrato ("isso gerou debate").
2) Capítulo 1 (gancho, até 30 s): a 1ª frase é a regra absurda, com "você" ou um objeto que a pessoa usa. Em seguida o tamanho da
   punição, o contraste (onde pode), e a investigação: "alguém mandou proibir, e eu tenho N suspeitos" (ou outra promessa concreta).
3) Um capítulo por suspeito ou pista. Cada um: o que dizem, a prova contra ou a favor (número, data, documento), e um veredito curto.
   No fim de cada capítulo, uma frase que puxa o próximo.
4) A resposta principal aparece entre 55% e 75% do vídeo; depois vem a consequência de hoje e uma virada que o público não espera.
   Não entregue o culpado antes: nenhum placar, imagem ou frase que já conte a resposta. O 1º suspeito entra até 45 s. Nenhum trecho de mais de 20 s
   sem o objeto do vídeo ou as pessoas da história (histórico de agência e lista de datas: uma frase, ou corte).
   Varie o tamanho das frases e reaja ao absurdo nas viradas.
5) Última frase: volta ao objeto da primeira e faz uma pergunta para os comentários. Sem "obrigado por assistir".
6) Nomes próprios, datas e valores de verdade. Dado velho vai com o ano ("em 2019"). Se duas fontes discordam, diga as duas.

SHORTS (3; cada um com {cmin} a {cmax} palavras, 10 a 16 frases de 2 a 11 palavras):
- Cada um conta UMA história completa do tema, com ângulo diferente, e faz sentido sozinho.
- A 1ª frase é a surpresa inteira (quem, o quê, o castigo), em até 11 palavras, sem contexto antes.
- Cada frase traz uma informação NOVA. Duas frases que dizem a mesma coisa com outras palavras: corte uma. Lista e detalhamento de número já
  dito não contam como novidade.
- QUEM mandou ou QUEM ganhou com a regra é DITO na narração, e a virada chega até 65% das palavras. O que só aparece na tela não conta.
- Uma reação curta e específica do absurdo ("embalsamar o quê, se é só a caixa?"). Nada de "Hmm", "Yikes", "Sério" soltos.
- A última frase é incompleta e emenda na primeira: leia as duas coladas em voz alta; tem que dar uma frase correta. Sem "veja o vídeo completo".
- `titulo` até 45 letras. `descricao`: 1 ou 2 frases.

FATOS: pesquise antes de escrever. Cada lei, data, valor, nome e número precisa de página que você abriu; lei e decisão na fonte oficial.
`fontes`: 8 a 20, com o fato que cada uma prova; pelo menos 4 sites diferentes. O que não achou prova, tire. Acusação contra pessoa ou
empresa viva só com documento público ou decisão, e diga que é alegação quando for.
NÃO PODE: crime sangrento, sexo, saúde como conselho, tragédia recente, política partidária atual.

`titulo` do longo: até 62 letras, a pergunta ou a proibição, com a palavra que se digita na busca. `capa`: 2 a 4 palavras.
`descricao`: 2 frases. `tags`: 8 a 12.
`fotos`: 8 a 16 fotos reais e antigas que dão para achar no Wikimedia Commons (pessoas da história, prédios, objetos, ruas da época).
Não peça foto de pessoa comum identificável, de criança ou de marca atual.
"""
IDIOMA = {"pt-BR": "Escreva em português do Brasil falado.", "en": "Write everything (script, titles, descriptions) in spoken American English."}


def _n(frases: list[str]) -> int:
    return sum(len(re.findall(r"\w+(?:[.,]\d+)*", f)) for f in frases)


def validar_roteiro(r: Roteiro) -> list[str]:
    erros, longo = [], [f for c in r.capitulos for f in c.frases]
    if not PALAVRAS_LONGO[0] <= _n(longo) <= PALAVRAS_LONGO[1]:
        erros.append(f"o longo tem {_n(longo)} palavras; o alvo é {PALAVRAS_LONGO[0]} a {PALAVRAS_LONGO[1]}")
    if not 5 <= len(r.capitulos) <= 9:
        erros.append(f"{len(r.capitulos)} capítulos; o alvo é 6 a 8")
    if len(r.curtos) != 3:
        erros.append(f"{len(r.curtos)} Shorts; são 3")
    for k, c in enumerate(r.curtos, 1):
        if not PALAVRAS_CURTO[0] <= _n(c.frases) <= PALAVRAS_CURTO[1]:
            erros.append(f"Short {k} com {_n(c.frases)} palavras; o alvo é {PALAVRAS_CURTO[0]} a {PALAVRAS_CURTO[1]}")
        if len(c.titulo) > 50:
            erros.append(f"título do Short {k} com {len(c.titulo)} letras; o máximo é 45")
    todas = longo + [f for c in r.curtos for f in c.frases]
    if longas := [f[:45] for f in todas if _n([f]) > 24]:
        erros.append(f"frases com mais de 24 palavras (divida): {longas[:4]}")
    if len(r.titulo) > 70:
        erros.append(f"título com {len(r.titulo)} letras; o máximo é 62")
    if not 1 <= len(r.capa.split()) <= 5:
        erros.append("a capa leva de 2 a 4 palavras")
    sites = {urllib.parse.urlparse(f.url).netloc.removeprefix("www.") for f in r.fontes}
    if len(r.fontes) < 6 or len(sites) < 4:
        erros.append(f"{len(r.fontes)} fontes em {len(sites)} sites; o mínimo é 8 fontes em 4 sites")
    if ruins := [f.id for f in r.fotos if not re.fullmatch(r"[a-z0-9_]{2,40}", f.id)]:
        erros.append(f"id de foto inválido: {ruins}")
    return erros


NOTA_ROTEIRO = 8.0   # dono, 28/12/2026: roteiro com 8,0 ou mais; o vídeo pronto segue com 8,5
JUIZ_TEXTO = """Você julga só o ROTEIRO de vídeos de explicação: 1 longo de 7 a 9 min e 3 Shorts de 25 a 45 s. O desenho vem depois; não cobre imagem.
Dê nota de 0 a 10, com uma casa, para cada um, e liste os problemas com a frase citada e a correção. Seja duro: 8 é roteiro que prende do começo
ao fim; 7 é mediano. Tetos: gancho sem surpresa na 1ª frase (6); informação repetida com outras palavras (7); virada do Short depois de 70% (7);
quem mandou ou quem ganhou com a regra não é dito na narração (7); última frase do Short que não emenda na primeira (7.5); no longo, resposta
entregue antes da hora ou trecho de mais de 20 s sem tensão (7); frase confusa ou que não dá para desenhar (7.5)."""


class NotaTexto(BaseModel):
    video: str = Field(description="longo, s1, s2 ou s3")
    nota: float
    problemas: list[str]


class NotasTexto(BaseModel):
    notas: list[NotaTexto]


def julgar_texto(canal: dict, rot: Roteiro) -> dict[str, NotaTexto]:
    pac = skills.carregar(canal, "julgamento")
    textos = {"longo": {"titulo": rot.titulo, "capitulos": [c.model_dump() for c in rot.capitulos]}, **{s: {"titulo": c.titulo, "frases": c.frases} for s, c in zip(CURTOS, rot.curtos)}}
    r = claude(f"Canal: {canal['nome']} ({canal['idioma']}).\n{json.dumps(textos, ensure_ascii=False)}\nDevolva as 4 notas.", NotasTexto,
               JUIZ_TEXTO + ("\n\n" + pac.texto if pac.texto else ""), "juiz do roteiro")
    return {n.video: n for n in r.notas if n.video in ("longo", *CURTOS)}


def escrever(canal: dict, tema: str) -> Roteiro:
    sistema = SISTEMA_ROTEIRO.format(idioma=IDIOMA[canal["idioma"]], pmin=PALAVRAS_LONGO[0] + 70, pmax=PALAVRAS_LONGO[1] - 100,
                                     cmin=PALAVRAS_CURTO[0] + 7, cmax=PALAVRAS_CURTO[1] - 8) + "\n" + canal["estilo"]
    pac = skills.carregar(canal, "roteiro")
    sistema += ("\n\n" + pac.texto if pac.texto else "") + licoes(canal["slug"])
    from . import analise

    if dados := analise.brief(canal["slug"]):
        sistema += "\n\n# Dados reais do canal: repita o que segurou o público, mude o que não segurou\n" + dados
    rot, volta_atras, textos = None, "", 0
    for volta in range(1, 8):
        pedido = f"Tema da semana: {tema}\n"
        if rot:
            pedido += f"A versão anterior foi reprovada. Corrija o que está aqui e mantenha o que não foi citado: {volta_atras}\nVersão anterior:\n{rot.model_dump_json()}\n"
        rot = claude(pedido + "Pesquise, confirme cada fato, conte as palavras e devolva no esquema.", Roteiro, sistema, "roteiro", web=True, turnos=60, prazo_min=45)
        erros = validar_roteiro(rot)
        if not erros and textos < 3:   # primeiro a história, depois a conferência dos fatos (que é a parte cara)
            textos += 1
            notas = julgar_texto(canal, rot)
            print("[colagem] roteiro: " + ", ".join(f"{v} {n.nota:.1f}" for v, n in notas.items()), flush=True)
            erros = [f"{v} (nota {n.nota:.1f}): " + " | ".join(n.problemas[:6]) for v, n in notas.items() if n.nota < NOTA_ROTEIRO]
        if not erros:
            erros = claude("Confira este roteiro. Abra as fontes e pesquise cada data, valor, nome, lei e número citado. Em `erros`, só afirmação "
                           "concreta que é falsa ou que nenhuma fonte confiável confirma, com a correção e o link. Opinião, humor e estilo não são erro.\n\n"
                           + rot.model_dump_json(), Revisao, "Você é checador de fatos. Seja exato e curto.", "revisão de fatos", web=True, turnos=50, prazo_min=35).erros
            if not erros:
                return rot
        volta_atras = "; ".join(erros)[:7000]
        print(f"[colagem] roteiro, volta {volta}: {volta_atras[:500]}", flush=True)
    raise ErroFabrica(f"o roteiro não passou em 7 voltas: {volta_atras[:300]}")


# ---------- fotos do Wikimedia Commons ----------
API_COMMONS = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "fabrica-video-pipeline/1.0 (documentary collage)"}
LICENCA_OK = re.compile(r"^(cc0|public domain|pd\b|no restrictions|cc.by(.sa)?[ -][0-9.]+)", re.I)


def _baixar(url: str, tentativas: int = 4) -> bytes:
    for i in range(tentativas):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except OSError:
            if i == tentativas - 1:
                raise
            time.sleep(5 * (i + 1))
    return b""


def _limpo(s: str | None) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s or ""))).strip()


def candidatas(busca: str, maximo: int = 6) -> list[dict]:
    q = {"action": "query", "format": "json", "generator": "search", "gsrsearch": f"{busca} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": 20,
         "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 1280}
    d = json.loads(_baixar(API_COMMONS + "?" + urllib.parse.urlencode(q)))
    saida = []
    for p in sorted((d.get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        ii = (p.get("imageinfo") or [{}])[0]
        m = ii.get("extmetadata") or {}
        lic = _limpo((m.get("LicenseShortName") or {}).get("value"))
        if LICENCA_OK.match(lic) and ii.get("width", 0) >= 700:
            saida.append({"url": ii.get("thumburl") or ii["url"], "pagina": ii.get("descriptionurl"), "licenca": lic, "titulo": p["title"].removeprefix("File:"),
                          "autor": _limpo((m.get("Artist") or {}).get("value"))[:90] or "autor desconhecido"})
    return saida[:maximo]


def buscar_fotos(r: Roteiro, pasta: Path) -> dict:
    """Até 6 candidatas por pedido, numa folha; o Claude escolhe olhando. Devolve {id: crédito}; pedido sem foto boa fica de fora."""
    from PIL import Image, ImageDraw

    destino, folhas = MOTOR / "fotos", pasta / "folhas"
    destino.mkdir(exist_ok=True)
    folhas.mkdir(exist_ok=True)
    achadas: dict[str, list] = {}
    for f in r.fotos[:16]:
        try:
            cs = candidatas(f.busca)
        except (OSError, ValueError, KeyError) as e:
            print(f"[fotos] {f.id}: {e}", flush=True)
            continue
        folha, boas = Image.new("RGB", (1260, 620), "white"), []
        for c in cs:
            try:
                arq = folhas / f"{f.id}-{len(boas) + 1}.img"
                arq.write_bytes(_baixar(c["url"], 2))
                im = Image.open(arq).convert("RGB")
            except OSError:
                continue
            boas.append({**c, "arq": str(arq)})
            k = len(boas) - 1
            mini = im.copy()
            mini.thumbnail((410, 285))
            folha.paste(mini, (k % 3 * 420 + 5, k // 3 * 310 + 22))
            ImageDraw.Draw(folha).text((k % 3 * 420 + 6, k // 3 * 310 + 4), f"{k + 1}: {c['titulo'][:58].encode('ascii', 'replace').decode()}", fill="red")
        if boas:
            folha.save(folhas / f"{f.id}.jpg", quality=80)
            achadas[f.id] = boas
    if not achadas:
        return {}
    pedidos = [{"id": f.id, "folha": f"{f.id}.jpg", "mostra": f.mostra, "vai_ser_recortada": f.recorte} for f in r.fotos if f.id in achadas]
    esc = claude("Abra cada folha com Read e escolha a foto que mostra o pedido. Nenhuma serve: n = 0. Prefira nítida, com o assunto grande e, se for "
                 "recortada, com o corpo inteiro ou o objeto inteiro longe de outras coisas. Recuse foto de outra pessoa, de outro lugar, com criança ou "
                 f"com ferimento.\n{json.dumps(pedidos, ensure_ascii=False)}", Escolhas, "Você escolhe fotos de arquivo para um documentário.", "escolha de fotos",
                 pasta=folhas, turnos=len(pedidos) + 6).escolhas
    opcoes, creditos = {"r": {}, "f": {}}, {}
    for e in esc:
        f = next((x for x in r.fotos if x.id == e.id), None)
        if not f or not 1 <= e.n <= len(achadas.get(e.id, [])):
            continue
        c = achadas[e.id][e.n - 1]
        Image.open(c["arq"]).convert("RGB").save(destino / f"{e.id}.png")
        opcoes["r" if f.recorte else "f"][e.id] = {}
        creditos[("r_" if f.recorte else "f_") + e.id] = {k: c[k] for k in ("titulo", "autor", "licenca", "pagina")} | {"mostra": f.mostra}
    (destino / "opcoes.json").write_text(json.dumps(opcoes), encoding="utf-8")
    shutil.copytree(destino, pasta / "fotos", dirs_exist_ok=True)   # a rodada seguinte não baixa nem escolhe de novo
    shutil.rmtree(folhas)
    return creditos


# ---------- desenhos só deste vídeo ----------
class Desenho(BaseModel):
    id: str = Field(description="d_ + letras minúsculas, números e _ (ex.: 'd_monge').")
    mostra: str = Field(description="O que é, em poucas palavras, e quando usar.")
    svg: str = Field(description="Só o miolo do SVG, para viewBox 0 0 400 400.")


class Desenhos(BaseModel):
    desenhos: list[Desenho]


SISTEMA_DESENHO = """Você desenha as peças de um vídeo de colagem de papel, em SVG. Faça de 6 a 10 peças que os ícones comuns não têm e que se repetem na
história: cada personagem importante (reconhecível em 1 segundo, mudo: o monge tem hábito e capuz, o juiz tem toga), o objeto do vídeo em 2 ou 3
ângulos ou estados (fechado, aberto, empilhado), e o lugar. Personagens diferentes têm silhueta e cor diferentes.
Todo objeto do título ou do gancho que não tenha ícone exato ganha desenho próprio: trocar por um parecido derruba o vídeo (rolo de papel higiênico no
lugar de gaze deu nota 6). Objeto que se confunde com outro (gaze, esparadrapo, atadura) é desenhado dentro da embalagem ou da maleta dele.
Regras: viewBox 0 0 400 400, figura ocupando quase tudo, formas grandes e chapadas, no máximo 40 formas por peça. Só estas tags: g, path, circle, ellipse,
rect, polygon, polyline, line. Só estas cores: #EFE5CF #FBF5E6 #1E1B22 #E5432D #17605A #A9CFD0 #F0B7A4 #26406B #B9B1A0 #C98F68 #8A5A3C #D9973A. Traço com
no mínimo 8 de largura. Sem texto, sem fundo, sem sombra, sem degradê. Corpo inteiro ou da cintura para cima, com a cabeça encaixada no corpo.
Rosto: dois olhos e boca simples. Não desenhe marca, logotipo nem personagem conhecido, e não faça retrato de pessoa viva."""
_TAGS = {"g", "path", "circle", "ellipse", "rect", "polygon", "polyline", "line"}


def erros_desenho(d: Desenho) -> list[str]:
    import xml.etree.ElementTree as ET

    if not re.fullmatch(r"d_[a-z0-9_]{2,30}", d.id):
        return [f"id '{d.id}' inválido"]
    if len(d.svg) > 14000:
        return [f"{d.id}: SVG grande demais"]
    try:
        nos = list(ET.fromstring(f"<g>{d.svg}</g>").iter())
    except ET.ParseError as e:
        return [f"{d.id}: SVG quebrado ({e})"]
    er = [f"{d.id}: tag '{n.tag}' não pode" for n in nos if n.tag not in _TAGS]
    er += [f"{d.id}: atributo '{k}' não pode" for n in nos for k, v in n.attrib.items() if k.lower().startswith("on") or "href" in k.lower() or k == "style" or "url(" in v]
    return er + ([f"{d.id}: vazio"] if len(nos) < 4 else [])


def pecas_proprias(rot: Roteiro, pasta: Path) -> dict:
    """Desenhos do vídeo, conferidos em código e depois olhados por quem desenhou. Devolve {id: {mostra, desenho}}; falha aqui não para o vídeo."""
    from PIL import Image, ImageDraw

    arq = pasta / "desenhos.json"
    historia = "\n".join(f for c in rot.capitulos for f in c.frases) + "\n\nShorts:\n" + "\n".join(f for c in rot.curtos for f in c.frases)
    feitos = {d["id"]: d for d in (_ler(arq) or [])}
    (MOTOR / "obra").mkdir(exist_ok=True)

    def grava() -> None:
        _gravar(arq, list(feitos.values()))
        (MOTOR / "obra/desenhos.json").write_text(json.dumps({i: "<!--0 0 400 400-->" + d["svg"] for i, d in feitos.items()}, ensure_ascii=False), encoding="utf-8")

    def aceita(lote: list[Desenho]) -> list[str]:
        ruins = []
        for d in lote[:12]:
            er = erros_desenho(d)
            ruins += er
            if not er:
                feitos[d.id] = d.model_dump()
        return ruins

    try:
        if not feitos:
            pedido = f"Título: {rot.titulo}\nHistória:\n{historia}"
            ruins = aceita(claude(pedido, Desenhos, SISTEMA_DESENHO, "desenhos").desenhos)
            if ruins:
                print(f"[desenhos] recusados: {'; '.join(ruins)[:300]}", flush=True)
            grava()
            _gravar(MOTOR / "obra/tudo.json", {"videos": {"x": {"planos": [{"el": [{"y0": "ic", "id": i} for i in feitos]}], "voz": []}}, "capas": {}})
            _node("assar.mjs")
            olhar = pasta / "olhar"
            olhar.mkdir(exist_ok=True)
            folha = Image.new("RGB", (1320, 340 * -(-len(feitos) // 4)), "#A9CFD0")
            for k, i in enumerate(feitos):
                im = Image.open(MOTOR / f"public/bk/{i}-0.webp").convert("RGBA")
                im.thumbnail((310, 310))
                folha.paste(im, (k % 4 * 330 + 8, k // 4 * 340 + 24), im)
                ImageDraw.Draw(folha).text((k % 4 * 330 + 8, k // 4 * 340 + 6), i, fill="black")
            folha.save(olhar / "pecas.jpg", quality=88)
            novos = claude("Abra pecas.jpg com Read. São as peças que você desenhou. Devolva refeitas (mesmo id) só as que não se reconhecem em 1 segundo, têm parte "
                           f"solta do corpo ou ficaram feias; lista vazia se estão boas.\n{json.dumps(list(feitos.values()), ensure_ascii=False)}", Desenhos, SISTEMA_DESENHO,
                           "revisão dos desenhos", pasta=olhar, turnos=8).desenhos
            aceita([d for d in novos if d.id in feitos])
            for d in novos:
                for p in (MOTOR / "public/bk").glob(f"{d.id}-*.webp"):
                    p.unlink()
            tam = _ler(MOTOR / "public/bk/tam.json") or {}
            _gravar(MOTOR / "public/bk/tam.json", {k: v for k, v in tam.items() if k not in {d.id for d in novos}})
            shutil.rmtree(olhar)
        grava()
    except limite.LimiteClaude:
        raise
    except (ErroFabrica, OSError, ValueError) as e:
        print(f"[desenhos] sigo sem desenhos próprios: {str(e)[:200]}", flush=True)
        feitos.clear()
        grava()
    return {i: {"mostra": d["mostra"], "desenho": True} for i, d in feitos.items()}


# ---------- o que o juiz já ensinou (a fábrica melhora sozinha) ----------
LICOES = config.ESTADO / "colagem_licoes.json"


def licoes(slug: str) -> str:
    """Os defeitos que o juiz mais apontou nas últimas semanas entram no pedido seguinte, e as views entram pelo brief de dados."""
    d = json.loads(LICOES.read_text(encoding="utf-8")).get(slug, []) if LICOES.exists() else []
    return "\n\n# O juiz apontou nas últimas semanas deste canal (não repita)\n" + "\n".join(f"- {x['problema']}" for x in d[-24:]) if d else ""


def aprender(slug: str, dia: date, notas: dict) -> None:
    d = json.loads(LICOES.read_text(encoding="utf-8")) if LICOES.exists() else {}
    antigas = [x for x in d.get(slug, []) if x["dia"] != dia.isoformat()]
    novas = [{"dia": dia.isoformat(), "video": v, "nota": n["nota"], "problema": p[:220]} for v, n in notas.items() for p in n.get("problemas", [])[:4]]
    d[slug] = (antigas + novas)[-60:]
    LICOES.write_text(json.dumps(d, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")


# ---------- prancheta ----------
def _sem_acento(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))


_ICONES: set[str] | None = None


def icones() -> set[str]:
    global _ICONES
    if _ICONES is None:
        j = json.loads((MOTOR / "node_modules/@iconify-json/fluent-emoji-flat/icons.json").read_text(encoding="utf-8"))
        _ICONES = set(j["icons"]) | set(j.get("aliases") or {})
    return _ICONES


def _largura(t: str, s: float, fonte: str) -> float:
    k = {"o": 0.575, "s": 0.55}.get(fonte, 0.47)
    return sum(0.55 if re.match(r"[ilI1.,:;'!| ]", c) else 1.45 if c in "mwMW%" else 1.03 for c in t) * k * s


def _caixa(e: list, W: int, H: int) -> tuple[float, float, float, float] | None:
    """Retângulo de uma tira, número ou carimbo na tela (a mesma conta de colagem/src/motor.tsx)."""
    o = e[-1] if isinstance(e[-1], dict) else {}
    if e[0] == "nu":
        _, _de, ate, x, y, s = e[:6]
        alvo = ate if abs(ate) >= abs(_de) else _de
        txt = f"{o.get('pre', '')}{alvo:,.{int(o.get('dec', 0))}f}{o.get('suf', '')}"
    elif e[0] in ("tx", "cb"):
        _, txt, x, y, s = e[:5]
    else:
        return None
    linhas, fonte = str(txt).split("\n"), "t" if e[0] == "cb" else o.get("fonte", "t")
    w0 = max(_largura(l, s, fonte) for l in linhas) + s * 0.8
    cabe = min(1.0, (W - 70) / w0)
    w, h = w0 * cabe, (s * 1.42 if e[0] == "cb" else s * (1.02 if fonte == "t" else 1.22) * len(linhas) + s * 0.35) * cabe
    cx = max(w / 2 + 34, min(W - w / 2 - 34, x / 100 * W))
    return cx - w / 2, y / 100 * H - h / 2, cx + w / 2, y / 100 * H + h / 2


def _dentro(palavra: Any, fala: str) -> bool:
    return not isinstance(palavra, str) or _sem_acento(palavra.split("+")[0]) in _sem_acento(fala)


def erros_cena(c: Cena, fala: str, fotos: set[str], curto: bool, primeira: bool) -> list[str]:
    W, H = (1080, 1920) if curto else (1920, 1080)
    er: list[str] = []
    if c.fd and c.fd not in ("raios", "grade", "ret"):
        er.append(f"fd '{c.fd}' não existe")
    if not c.el:
        er.append("cena sem elemento")
    caixas, tem_objeto = [], False

    def id_ok(i: Any) -> None:
        if i in PROPRIOS or i in fotos or i in icones():
            return
        perto = difflib.get_close_matches(str(i), list(fotos) + list(PROPRIOS) + list(icones()), 3, 0.6)
        er.append(f"recorte '{i}' não existe (parecidos: {', '.join(perto) or 'nenhum'})")

    for e in c.el:
        try:
            tipo, o = e[0], (e[-1] if isinstance(e[-1], dict) else {})
            n = {"ic": 5, "tx": 5, "cb": 5, "cp": 5, "nu": 6, "risco": 5, "seta": 5}[tipo]
            corpo = e[:-1] if isinstance(e[-1], dict) else e
            if len(corpo) != n:
                er.append(f"{tipo} com {len(corpo)} valores; são {n} antes das opções")
                continue
            nums = corpo[1:] if tipo in ("nu", "risco", "seta") else corpo[2:]
            if not all(isinstance(v, (int, float)) for v in nums):
                er.append(f"{tipo} '{corpo[1]}' com posição que não é número")
                continue
            if tipo == "ic":
                id_ok(corpo[1])
            elif tipo == "cp":
                if corpo[1] not in PECAS:
                    er.append(f"peça '{corpo[1]}' não existe")
                    continue
                if falta := [k for k in EXIGE.get(corpo[1], []) if k not in o]:
                    er.append(f"peça {corpo[1]} sem {', '.join(falta)}")
                    continue
                for i in (o.get("ids") or []) if corpo[1] == "turba" else [f[1] for f in o.get("fichas", [])] if corpo[1] == "mural" else [o["foto"]] if o.get("foto") else []:
                    id_ok(i)
                if corpo[1] == "lei" and any(len(str(l)) > 44 for l in o["linhas"]):
                    er.append("linha de lei com mais de 40 letras")
            tem_objeto = tem_objeto or tipo in ("ic", "cp", "nu") and corpo[1] != "p_jornal"
            for k in ("at", "sai"):
                if k in o and not _dentro(o[k], fala):
                    er.append(f"{k} '{o[k]}' não está na frase")
            if tipo in ("tx", "cb"):
                if max(len(l) for l in str(corpo[1]).split("\n")) > (46 if o.get("fonte") in ("o", "s") else 30):
                    er.append(f"texto longo demais na tela: '{corpo[1]}'")
            if cx := _caixa(e, W, H):
                if curto and cx[3] > 0.785 * H and cx[1] < 0.845 * H:
                    er.append(f"'{corpo[1]}' fica em cima da legenda (y {corpo[-2]}): suba")
                if "sai" not in o:
                    for outro, nome in caixas:
                        iw, ih = min(cx[2], outro[2]) - max(cx[0], outro[0]), min(cx[3], outro[3]) - max(cx[1], outro[1])
                        menor = min((cx[2] - cx[0]) * (cx[3] - cx[1]), (outro[2] - outro[0]) * (outro[3] - outro[1]))
                        if iw > 0 and ih > 0 and iw * ih > 0.3 * menor:
                            er.append(f"'{corpo[1]}' cobre '{nome}'")
                    caixas.append((cx, corpo[1]))
        except (KeyError, IndexError, TypeError, ValueError) as x:
            er.append(f"elemento inválido {json.dumps(e, ensure_ascii=False)[:80]}: {x}")
    if c.el and not tem_objeto:
        er.append("cena só com texto: ponha um objeto")
    if primeira and not any(isinstance(e[-1], dict) and e[-1].get("at") == 0 for e in c.el if e and e[0] == "tx"):
        er.append("o 1º plano precisa de um texto com \"at\": 0 dizendo a surpresa")
    return er


def validar_planos(planos: list[Plano], frases: list[str], fotos: set[str], curto: bool, comeco: int = 0) -> list[str]:
    er = []
    if len(planos) != len(frases):
        er.append(f"{len(planos)} planos para {len(frases)} frases: é um plano por frase, na ordem")
    for i, (p, f) in enumerate(zip(planos, frases)):
        if _sem_acento(p.f).strip() != _sem_acento(f).strip():
            er.append(f"plano {comeco + i}: `f` diferente da frase \"{f[:50]}\"")
        p.f = f
        if p.tr and p.tr not in ("esq", "dir", "cima", "baixo"):
            er.append(f"plano {comeco + i}: tr '{p.tr}' não existe")
        n, quer = _n([f]), 0
        if curto and n > 8:   # a tela muda a cada 2 s: 6 palavras faladas levam perto de 2 s
            quer = 2 if n <= 15 else 3
        elif not curto and n > 18:
            quer = 2
        if quer and len(p.sub or [1]) < quer:
            er.append(f"plano {comeco + i}: frase de {n} palavras pede {quer} cenas em `sub` (corte a cada 2 s), cada uma com outra composição")
        if p.sub is not None and len(p.sub) < 2:
            er.append(f"plano {comeco + i}: `sub` precisa de 2 cenas ou mais; com uma, use `el`")
        for k, c in enumerate(p.sub or [p]):
            if (c.bg or p.bg) not in FUNDOS:
                er.append(f"plano {comeco + i}: bg '{c.bg or p.bg}' não existe")
            if k and not (c.em and _dentro(c.em, f)):
                er.append(f"plano {comeco + i}: `em` '{c.em}' não está na frase")
            er += [f"plano {comeco + i}: {x}" for x in erros_cena(c, f, fotos, curto, comeco + i == 0 and k == 0)]
    return er


def _objeto(e: list) -> dict:
    """A forma curta da prancheta vira o objeto que o motor lê."""
    o = dict(e[-1]) if isinstance(e[-1], dict) else {}
    v = e[:-1] if isinstance(e[-1], dict) else e
    campos = {"ic": ("id", "x", "y", "s"), "tx": ("txt", "x", "y", "s"), "cb": ("txt", "x", "y", "s"), "nu": ("de", "ate", "x", "y", "s"),
              "cp": ("nome", "x", "y", "s"), "risco": ("x", "y", "w", "h"), "seta": ("x", "y", "x2", "y2")}[v[0]]
    return {"y0": v[0], **({"som": "tique"} if v[0] in ("risco", "seta") else {}), **{k: x for k, x in o.items() if k not in campos or v[0] == "cp"}, **dict(zip(campos, v[1:]))}


def para_motor(planos: list[Plano]) -> list[dict]:
    saida = []
    for p in planos:
        d = p.model_dump(exclude_none=True)
        if p.sub:
            d["sub"] = [{**c, "el": [_objeto(e) for e in c["el"]]} for c in d["sub"]]
            d.pop("el", None)
        else:
            d["el"] = [_objeto(e) for e in d["el"]]
        saida.append(d)
    return saida


def _sistema_prancheta(curto: bool, canal: dict) -> str:
    if not (MOTOR / "exemplos.json").exists():
        raise ErroFabrica("faltam os exemplos da colagem (colagem/exemplos.bin, aberto com a senha da fábrica)")
    ex = json.loads((MOTOR / "exemplos.json").read_text(encoding="utf-8"))
    br = canal["idioma"].startswith("pt")
    amostra = (ex["br_s2" if br else "us_s1"] + ex["us_s1" if br else "br_s2"]) if curto else ex["br" if br else "us"][:46]
    return (MOTOR / "GUIA.md").read_text(encoding="utf-8") + licoes(canal["slug"]) + "\n\n# Exemplo aprovado (nota 8,5 ou mais)\n" + json.dumps(amostra, ensure_ascii=False)


def desenhar(frases: list[str], inicios: set[int], canal: dict, creditos: dict, curto: bool, tema: str, cobranca: str = "") -> list[Plano]:
    """Prancheta em blocos de até 28 frases, cada um conferido em código até 4 vezes."""
    sistema, fotos, todos = _sistema_prancheta(curto, canal), set(creditos), []
    lista_fotos = json.dumps({k: v["mostra"] for k, v in creditos.items()}, ensure_ascii=False)
    cortes, i = [], 0
    while i < len(frases):
        fim = min(len(frases), i + 28)
        melhor = [k for k in sorted(inicios) if i + 12 <= k <= fim]
        fim = len(frases) if len(frases) - i <= 32 else (melhor[-1] if melhor else fim)
        cortes.append((i, fim))
        i = fim
    for a, b in cortes:
        bloco, volta_atras, planos = frases[a:b], "", []
        for volta in range(1, 5):
            pedido = (f"Vídeo {'Short 9:16' if curto else 'longo 16:9'} sobre: {tema}\nFotos e desenhos deste vídeo (use os desenhos d_ para os personagens e o objeto): {lista_fotos}\n"
                      + (f"Últimos planos já feitos (não repita a composição): {json.dumps([p.model_dump(exclude_none=True) for p in todos[-4:]], ensure_ascii=False)}\n" if todos else "")
                      + (f"O juiz reprovou a versão anterior deste vídeo. Não repita estes problemas:\n{cobranca}\n" if cobranca else "")
                      + f"Desenhe os planos {a} a {b - 1}, um por frase, na ordem" + (f"; `tr` nos planos {sorted(k for k in inicios if a <= k < b and k)}" if not curto else "") + ":\n"
                      + "\n".join(f"{a + k}. {f}" for k, f in enumerate(bloco)))
            if volta_atras:
                pedido += f"\n\nA versão anterior tem estes erros; corrija e devolva todos os planos:\n{volta_atras}\nVersão anterior:\n{json.dumps([p.model_dump(exclude_none=True) for p in planos], ensure_ascii=False)}"
            planos = claude(pedido, Prancheta, sistema, f"prancheta {a}-{b - 1}").planos
            erros = validar_planos(planos, bloco, fotos, curto, a)
            if not erros:
                break
            volta_atras = "\n".join(erros[:40])
            print(f"[colagem] prancheta {a}-{b - 1}, volta {volta}: {len(erros)} erro(s): {erros[0][:160]}", flush=True)
        else:
            raise ErroFabrica(f"a prancheta {a}-{b - 1} não passou em 4 voltas: {volta_atras[:200]}")
        todos += planos
    return todos


# ---------- narração ----------
def _falas_h(frases: list[str], canal: dict, guarda: Path, v: Any) -> list[np.ndarray]:
    """Voz H em grupos de 15 frases. A frase que sai estranha é tentada de novo com outra pontuação, sem derrubar as outras.
    As prontas ficam também na pasta da semana: a rodada seguinte não narra de novo."""
    casa = v._pasta() / "falas"
    casa.mkdir(parents=True, exist_ok=True)
    guarda.mkdir(parents=True, exist_ok=True)
    for a in guarda.glob("*.*"):
        if not (casa / a.name).exists():
            shutil.copy(a, casa / a.name)
    saida: list[np.ndarray] = []
    try:
        for i in range(0, len(frases), 15):
            grupo = frases[i:i + 15]
            try:
                saida += [a for a, _ in v.falar(grupo, canal)]
                continue
            except ErroFabrica as e:
                print(f"[colagem] voz H: {e}; vou frase por frase", flush=True)
            for f in grupo:
                for jeito in (f, f.rstrip(".") + "!", f.replace(", ", ". "), f.replace(",", "")):
                    v._fora = ""
                    try:
                        saida.append(v.falar([jeito], canal)[0][0])
                        break
                    except ErroFabrica as e:
                        ultimo = e
                else:
                    raise ultimo
    finally:
        v._fora = ""
        for a in casa.glob("*.*"):
            if a.suffix in (".wav", ".json") and not a.name.startswith("pedido") and not (guarda / a.name).exists():
                shutil.copy(a, guarda / a.name)
    return saida


def _falas(frases: list[str], canal: dict, curto: bool, guarda: Path) -> list[tuple[np.ndarray, int]]:
    if (canal.get("voz_nova") or {}).get("motor") == "voxcpm":
        try:
            from . import voz_voxcpm
        except ImportError as e:
            raise ErroFabrica("a voz H ainda não está na fábrica (fabrica/voz_voxcpm.py)") from e
        return [(a, voz_voxcpm.TAXA) for a in _falas_h(frases, canal, guarda, voz_voxcpm)]
    import hashlib

    import soundfile as sf

    from .voz import TAXA, Voz

    vel, v, saida = float(canal.get("velocidade_curto" if curto else "velocidade", 1.0)), None, []
    guarda.mkdir(parents=True, exist_ok=True)
    for f in frases:
        arq = guarda / (hashlib.md5(f"{f}|{canal['voz']}|{vel}".encode()).hexdigest() + ".wav")
        if not arq.exists():
            v = v or Voz(canal["lang_code"], canal["voz"], vel)
            sf.write(arq, v.falar(f)[0], TAXA)
        saida.append(sf.read(str(arq), dtype="float32"))
    return saida


def narrar(planos: list[Plano], canal: dict, curto: bool, destino: Path, guarda: Path) -> list[dict]:
    """Junta as frases num WAV e devolve início e fim de cada uma. Capítulo novo ganha uma pausa maior."""
    import soundfile as sf

    blocos, tempos, t, taxa = [], [], 0.05, 48000
    for i, (a, taxa) in enumerate(_falas([p.f for p in planos], canal, curto, guarda)):
        on = np.flatnonzero(np.abs(a) > 0.01)
        a = a[max(0, on[0] - int(taxa * 0.017)): on[-1] + int(taxa * 0.037)]
        a = a * min(2.2, 0.1 / (float(np.sqrt(np.mean(a ** 2))) + 1e-6))
        if not i:
            blocos.append(np.zeros(int(taxa * t), dtype=np.float32))
        pausa = 0.16 if curto else 0.55 if i + 1 < len(planos) and planos[i + 1].tr else 0.2
        tempos.append({"inicio": round(t, 3), "fim": round(t + len(a) / taxa, 3)})
        blocos += [a, np.zeros(int(taxa * pausa), dtype=np.float32)]
        t += len(a) / taxa + int(taxa * pausa) / taxa
    y = np.concatenate(blocos)
    sf.write(str(destino), y / (np.abs(y).max() + 1e-9) * 0.9, taxa)
    return tempos


# ---------- motor ----------
def _node(*args: str, prazo_min: int = 30, env: dict | None = None) -> str:
    r = subprocess.run(["node", *args], cwd=MOTOR, capture_output=True, text=True, encoding="utf-8", timeout=prazo_min * 60, env={**os.environ, **(env or {})})
    if r.returncode:
        raise ErroFabrica(f"{args[0]}: {(r.stderr or r.stdout)[-500:]}")
    return r.stdout


def preparar(videos: dict[str, dict], capa: dict | None = None) -> dict:
    """Grava obra/tudo.json, assa as peças novas e calcula a linha do tempo. Devolve {id: cenas}."""
    (MOTOR / "obra").mkdir(exist_ok=True)
    (MOTOR / "tmpi").mkdir(exist_ok=True)
    (MOTOR / "obra/tudo.json").write_text(json.dumps({"videos": videos, "capas": {"longo": capa} if capa else {}}, ensure_ascii=False), encoding="utf-8")
    modelo = MOTOR / "modelos/isnet-general-use.onnx"
    if not modelo.exists():
        import hashlib

        modelo.parent.mkdir(exist_ok=True)
        dados = _baixar(ISNET[0])
        if hashlib.sha256(dados).hexdigest() != ISNET[1]:
            raise ErroFabrica("o modelo de recorte não confere com o esperado")
        modelo.write_bytes(dados)
    print(_node("assar.mjs").strip()[-300:], flush=True)
    print(_node("eventos.mjs", *videos).strip(), flush=True)
    return {v: json.loads((MOTOR / f"tmpi/{v}.ev.json").read_text(encoding="utf-8")) for v in videos}


def folhas(vid: str, ev: dict, curto: bool, destino: Path) -> list[dict]:
    """Um quadro por cena (mais o quadro 0), em folhas de 12. Devolve [{folha, cenas: [[plano, segundo], ...]}]."""
    from PIL import Image, ImageDraw

    origem = MOTOR / f"tmpi/fl/{vid}"
    shutil.rmtree(origem, ignore_errors=True)
    _node("folhas.mjs", vid, env={"C": "3"})
    cenas = ev["cenas"]
    itens = [(Image.open(origem / f"{i:03d}.jpg"), c["n"], c["a"] / 30) for i, c in enumerate(cenas)]
    w, h, col = (230, 409, 6) if curto else (480, 270, 4)
    destino.mkdir(parents=True, exist_ok=True)
    saida = []
    for a in range(0, len(itens), 12):
        parte = itens[a:a + 12]
        folha = Image.new("RGB", (w * col, (h + 18) * -(-len(parte) // col)), "white")
        for k, (im, n, t) in enumerate(parte):
            x, y = k % col * w, k // col * (h + 18)
            folha.paste(im.resize((w, h)), (x, y + 18))
            ImageDraw.Draw(folha).text((x + 4, y + 3), f"plano {n}  {t:.1f}s", fill="red")
        nome = f"{vid}-{a // 12:02d}.jpg"
        folha.save(destino / nome, quality=84)
        saida.append({"folha": nome, "cenas": [[n, round(t, 1)] for _, n, t in parte]})
    return saida


REVISOR = """Você é o diretor de arte. Abra cada folha com Read: há um quadro por cena, com o número do plano. Compare com a frase e com a
prancheta. Conserte (devolva o plano inteiro, no mesmo formato do guia) só quando: texto cobre rosto, objeto ou outro texto; objeto cortado,
minúsculo ou que não mostra o que a frase diz; quadro vazio ou confuso; número ou nome falado que não aparece; foto errada ou recorte quebrado
(troque por outro elemento); a mesma composição em planos seguidos. Não mexa no que está bom. Máximo de 24 consertos; os piores primeiro.
Não mude `f`.

"""
JUIZ_LONGO = """
ESTE É UM VÍDEO LONGO 16:9 de colagem animada, não um Short. Onde as regras acima falam em Short, leia assim: o gancho são os 30
primeiros segundos; a tela muda a cada 2 a 5 s; em vez de emendar no começo, o final paga a promessa e devolve uma pergunta; duração de 6,5 a
9,5 min é a certa. Cada quadro é uma cena parada, antes do render: não cobre movimento. Julgue se alguém que clicou no título fica até o fim:
curiosidade renovada a cada capítulo, prova na tela, resposta na hora certa, variedade das imagens. Os Shorts do canal são julgados à parte.
"""
JUIZ_CURTO = """
Short de colagem animada. Os quadros são um por cena, tirados antes do render: não cobre movimento nem som.
"""


def revisar(vid: str, planos: list[Plano], fls: list[dict], pasta: Path, canal: dict, creditos: dict, curto: bool, cobranca: str = "") -> int:
    """O revisor olha as folhas e devolve os planos refeitos; só entra o que passa na conferência em código."""
    pedido = (f"Vídeo: {'Short' if curto else 'longo'} do canal {canal['nome']}.\nFolhas: {json.dumps(fls)}\nFotos disponíveis: "
              f"{json.dumps({k: v['mostra'] for k, v in creditos.items()}, ensure_ascii=False)}\n"
              + (f"O juiz reprovou o vídeo. Resolva primeiro o que ele apontou:\n{cobranca}\n" if cobranca else "")
              + "Prancheta:\n" + "\n".join(f"{i}: {json.dumps(p.model_dump(exclude_none=True), ensure_ascii=False)}" for i, p in enumerate(planos)))
    feitos = 0
    for c in claude(pedido, Consertos, REVISOR + _sistema_prancheta(curto, canal), f"revisão de imagem {vid}", pasta=pasta, turnos=len(fls) + 8).consertos:
        if not 0 <= c.plano < len(planos):
            continue
        novo = c.novo.model_copy(update={"f": planos[c.plano].f, "tr": planos[c.plano].tr})
        if erros := validar_planos([novo], [novo.f], set(creditos), curto, c.plano):
            print(f"[colagem] conserto do plano {c.plano} recusado: {erros[0][:140]}", flush=True)
            continue
        planos[c.plano] = novo
        feitos += 1
    print(f"[colagem] {vid}: {feitos} plano(s) refeitos", flush=True)
    return feitos


class Falas(BaseModel):
    frases: list[str]


def reescrever_curto(canal: dict, rot: Roteiro, v: str, problemas: list[str], correcoes: str) -> list[str]:
    """O Short que o juiz reprovou pela história ganha outra narração, só com fatos que já foram conferidos."""
    atual = rot.curtos[CURTOS.index(v)]
    pedido = (f"Short \"{atual.titulo}\". O juiz reprovou:\n" + "\n".join(problemas) + f"\n{correcoes}\n\nNarração atual:\n" + "\n".join(atual.frases)
              + "\n\nReescreva a narração resolvendo o que for de texto (o que for só de imagem, deixe). Use SÓ fatos deste material já conferido; não pesquise nem acrescente:\n"
              + "\n".join(f for c in rot.capitulos for f in c.frases) + "\n" + "\n".join(f.prova for f in rot.fontes)
              + f"\nDe {PALAVRAS_CURTO[0] + 7} a {PALAVRAS_CURTO[1] - 8} palavras, 10 a 16 frases de 2 a 11 palavras. Se a narração já está boa, devolva igual.")
    sistema = SISTEMA_ROTEIRO.format(idioma=IDIOMA[canal["idioma"]], pmin=0, pmax=0, cmin=PALAVRAS_CURTO[0] + 7, cmax=PALAVRAS_CURTO[1] - 8)
    for _ in range(3):
        fs = claude(pedido, Falas, sistema, f"narração {v}").frases
        if PALAVRAS_CURTO[0] <= _n(fs) <= PALAVRAS_CURTO[1]:
            return fs
        pedido += f"\nA resposta anterior tinha {_n(fs)} palavras."
    return atual.frases


def nota(vid: str, planos: list[Plano], tempos: list[dict], fls: list[dict], pasta: Path, canal: dict, titulo: str, fontes: list[dict], curto: bool) -> juiz.Veredito:
    pac = skills.carregar(canal, "julgamento")
    pedido = (f"Canal: {canal['nome']} ({canal['idioma']}). Estilo: {canal['estilo'].strip()}\nTítulo: {titulo}\nFolhas de quadros (abra todas): {json.dumps(fls)}\n"
              f"Duração: {tempos[-1]['fim']:.0f} s.\nFontes: {json.dumps(fontes, ensure_ascii=False)}\nNarração com tempos:\n"
              + "\n".join(f"{t['inicio']:.1f}s (plano {i}) {p.f}" for i, (p, t) in enumerate(zip(planos, tempos))) + "\nDevolva o veredito no esquema.")
    ver = claude(pedido, juiz.Veredito, juiz.instrucoes() + (JUIZ_CURTO if curto else JUIZ_LONGO) + ("\n\n" + pac.texto if pac.texto else ""), f"juiz {vid}",
                 pasta=pasta, turnos=len(fls) + 8)
    return ver.model_copy(update={"nota": juiz.aplicar_ajuste(ver.nota)})


# ---------- arquivo final ----------
def _volume(arq: Path) -> tuple[float, float]:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(arq), "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-[\d.]+) LUFS", r)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+)", r)[-1])


def finalizar(vid: str, curto: bool, destino: Path) -> float:
    """Render, som, volume em -14 LUFS e conferência do arquivo. Devolve a duração."""
    som = subprocess.run(["python", "som.py", vid, f"public/{vid}.wav"], cwd=MOTOR, capture_output=True, text=True)
    if som.returncode:
        raise ErroFabrica(f"trilha de {vid}: {som.stderr[-300:]}")
    print(_node("render.mjs", vid, prazo_min=120).strip(), flush=True)
    bruto = MOTOR / f"out/{vid}.mp4"
    i, pico = _volume(bruto)
    video = ["-c:v", "copy"] if curto else ["-c:v", "libx264", "-preset", "faster", "-crf", "25", "-pix_fmt", "yuv420p"]
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(bruto), *video, "-af", f"volume={min(-14 - i, -1.5 - pico):.2f}dB", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", str(destino)], capture_output=True, text=True)
    if r.returncode:
        raise ErroFabrica(f"arquivo final de {vid}: {r.stderr[-300:]}")
    info = ffprobe_json(destino)
    v, dur = next(s for s in info["streams"] if s["codec_type"] == "video"), float(info["format"]["duration"])
    lo, hi = DURACAO_CURTO if curto else DURACAO_LONGO
    if (v["width"], v["height"]) != ((1080, 1920) if curto else (1920, 1080)) or not any(s["codec_type"] == "audio" for s in info["streams"]):
        raise ErroFabrica(f"{vid}: arquivo fora do formato")
    if not lo <= dur <= hi:
        raise ErroFabrica(f"{vid}: {dur:.0f} s, fora de {lo} a {hi}")
    return dur


TEXTOS = {"pt-BR": ("FONTES", "FOTOS (recortadas e com retícula)", "Este vídeo conta a história de uma lei e não é orientação jurídica.", "O vídeo completo está no canal.", "CAPÍTULOS"),
          "en": ("SOURCES", "PHOTOS (cut out and halftoned)", "This video tells the story of a law. It is not legal advice.", "The full story is on the channel.", "CHAPTERS")}


def descricao(canal: dict, texto: str, fontes: list[dict], usadas: list[dict], capitulos: list[tuple[int, str]], curto: bool) -> str:
    """Capítulos, fontes e crédito de cada foto usada (CC BY e CC BY-SA pedem autor, licença e link). O rodapé vem do yaml."""
    tf, tp, aviso, completo, tc = TEXTOS[canal["idioma"]]
    partes = [texto.strip()]
    if capitulos:
        partes.append(tc + "\n" + "\n".join(f"{s // 60:02d}:{s % 60:02d} {n}" for s, n in capitulos))
    if curto:
        partes.append(completo)
    partes.append(tf + "\n" + "\n".join(dict.fromkeys(f["url"] for f in fontes[:4 if curto else 20])))
    if usadas:
        partes.append(tp + "\n" + "\n".join(dict.fromkeys(f"{c['titulo'][:80]}, {c['autor'][:60]}, {c['licenca']}, {c['pagina']}" for c in usadas)))
    return "\n\n".join(partes + [aviso])


def capa(canal: dict, rot: Roteiro, creditos: dict) -> dict:
    """A miniatura em forma de prancheta: um objeto enorme e 2 a 4 palavras."""
    volta = ""
    for _ in range(3):
        c = claude(f"Desenhe a miniatura 16:9 (1920x1080) deste vídeo: \"{rot.titulo}\". Texto na tela: \"{rot.capa.upper()}\" (2 linhas no máximo, s de 220 a 330, "
                   "de um lado), e do outro lado UM objeto ou rosto enorme (s de 850 a 1100) que mostra a proibição. Fundo de cor forte. Sem legenda, sem texto "
                   f"pequeno. Fotos disponíveis: {json.dumps({k: v['mostra'] for k, v in creditos.items()}, ensure_ascii=False)}\n{volta}",
                   Capa, _sistema_prancheta(False, canal), "miniatura")
        erros = erros_cena(Cena(el=[[*e[:-1], {k: v for k, v in e[-1].items() if k not in ("at", "sai")}] if isinstance(e[-1], dict) else e for e in c.el]), "", set(creditos), False, False)
        if c.bg in FUNDOS and not erros:
            return {"bg": c.bg, "fd": c.fd, "el": [_objeto(e) for e in c.el]}
        volta = "Corrija: " + "; ".join(erros[:8])
    raise ErroFabrica("a miniatura não passou na conferência")


# ---------- a semana ----------
def proxima_data(canal: dict, hoje: date) -> date:
    """O próximo dia de vídeo longo, nunca antes de `comeca`: a semana anterior é do piloto, feito à mão."""
    d = hoje + timedelta(days=(int(canal["colagem"]["dia_semana"]) - hoje.weekday() - 1) % 7 + 1)
    return max(d, date.fromisoformat(str(canal["colagem"]["comeca"])))


def agenda(canal: dict, dia: date) -> dict[str, datetime]:
    """{longo, s1, s2, s3: horário de publicação}. `curtos` no yaml: [dias depois do longo, hora]."""
    c = canal["colagem"]
    return {"longo": horario_publicacao(dia, c["horario"]), **{s: horario_publicacao(dia + timedelta(days=int(d)), h) for s, (d, h) in zip(CURTOS, c["curtos"])}}


def banco(slug: str) -> list[str]:
    arq = RAIZ / "pautas" / f"colagem-{slug}.txt"
    return [l.strip() for l in arq.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")] if arq.exists() else []


def escolher_tema(slug: str, dia: date) -> str:
    usados = {r.get("tema") for d, r in estado.ler().get(slug, {}).items() if d != dia.isoformat()}
    livres = [t for t in banco(slug) if t not in usados]
    if not livres:
        raise ErroFabrica(f"o banco de temas de {slug} acabou (pautas/colagem-{slug}.txt)")
    if len(livres) <= 3:
        alertar(f"{slug}: restam {len(livres)} tema(s) em pautas/colagem-{slug}.txt")
    return livres[0]


def _ler(arq: Path) -> Any:
    return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else None


def _gravar(arq: Path, dados: Any) -> None:
    arq.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")


def produzir(slug: str, dia: date, tema: str | None = None, ate: str = "") -> dict:
    """Do tema aos 4 arquivos prontos. Devolve {video: {nota, arquivo, ...}}; quem ficou abaixo de 8,5 sai sem arquivo."""
    canal = carregar_canal(slug)
    pasta = config.SAIDA / "colagem" / slug / dia.isoformat()
    pasta.mkdir(parents=True, exist_ok=True)
    tema = tema or (_ler(pasta / "tema.json") or {}).get("tema") or escolher_tema(slug, dia)
    _gravar(pasta / "tema.json", {"tema": tema})
    marca = time.time()

    def etapa(nome: str) -> bool:
        nonlocal marca
        print(f"[colagem] limite do Claude: {limite.usado()}", flush=True)
        print(f"[colagem] {slug} {dia}: {nome} em {(time.time() - marca) / 60:.1f} min", flush=True)
        marca = time.time()
        return ate == nome

    d = _ler(pasta / "roteiro.json")
    rot = Roteiro.model_validate(d) if d else escrever(canal, tema)
    _gravar(pasta / "roteiro.json", rot.model_dump())
    if etapa("roteiro"):
        return {}

    frases = {"longo": [f for c in rot.capitulos for f in c.frases], **{s: c.frases for s, c in zip(CURTOS, rot.curtos)}}
    # a voz é a parte mais lenta e só depende do texto: começa já, enquanto o Claude desenha. Cada frase pronta fica guardada.
    falha: list[Exception] = []

    def adianta() -> None:
        try:
            for v, fs in sorted(frases.items(), key=lambda x: len(x[1])):
                _falas(fs, canal, v != "longo", pasta / "falas")
        except Exception as e:  # noqa: BLE001 (a narração de verdade, abaixo, repete e mostra o erro)
            falha.append(e)

    voz = threading.Thread(target=adianta, daemon=True)
    voz.start()

    creditos = _ler(pasta / "creditos.json")
    if creditos is None:
        creditos = {**buscar_fotos(rot, pasta), **pecas_proprias(rot, pasta)}
        _gravar(pasta / "creditos.json", creditos)
    elif (pasta / "fotos").exists():
        shutil.copytree(pasta / "fotos", MOTOR / "fotos", dirs_exist_ok=True)
    if not any(c.get("desenho") for c in creditos.values()):   # semana começada antes dos desenhos próprios: ganha os dela agora
        creditos.update(pecas_proprias(rot, pasta))
        _gravar(pasta / "creditos.json", creditos)
    elif not (MOTOR / "obra/desenhos.json").exists():
        pecas_proprias(rot, pasta)
    if etapa("fotos"):
        return {}

    inicios, k = set(), 0
    for c in rot.capitulos:
        inicios.add(k)
        k += len(c.frases)
    planos: dict[str, list[Plano]] = {}
    for v, fs in frases.items():
        arq = pasta / f"prancheta-{v}.json"
        d = _ler(arq)
        fs = [p["f"] for p in d] if d and v != "longo" else fs
        planos[v] = [Plano.model_validate(p) for p in d] if d else desenhar(fs, inicios if v == "longo" else set(), canal, creditos, v != "longo", tema)
        if v == "longo":
            for i, p in enumerate(planos[v]):   # troca de capítulo: transição e trilha nova só onde o capítulo começa
                p.tr = (p.tr or "dir") if i and i in inicios else None
        _gravar(arq, [p.model_dump(exclude_none=True) for p in planos[v]])
    arq_capa = pasta / "capa.json"
    mini = _ler(arq_capa) or capa(canal, rot, creditos)
    _gravar(arq_capa, mini)
    if etapa("prancheta"):
        return {}

    voz.join()
    if falha:
        raise ErroFabrica(f"narração: {falha[0]}")
    titulos = {"longo": rot.titulo, **{s: c.titulo for s, c in zip(CURTOS, rot.curtos)}}
    notas = _ler(pasta / "notas.json") or {}
    fontes = [f.model_dump() for f in rot.fontes]

    frases_de = lambda v: [p.f for p in planos[v]]

    def monta(quais: list[str]) -> dict:
        vids = {}
        for v in planos:
            arq = pasta / f"tempos-{v}.json"
            if v in quais or not arq.exists() or not (MOTOR / f"public/{v}.wav").exists():
                _gravar(arq, narrar(planos[v], canal, v != "longo", MOTOR / f"public/{v}.wav", pasta / "falas"))
            vids[v] = {"planos": para_motor(planos[v]), "voz": _ler(arq), **({"short": 1} if v != "longo" else {})}
        return preparar(vids, mini)

    (MOTOR / "public").mkdir(exist_ok=True)
    evs, abertos = monta(list(planos)), [v for v in planos if (notas.get(v) or {}).get("nota", 0) < juiz.NOTA_APROVA]
    if etapa("narração"):
        return {}
    melhor = {v: (notas.get(v, {}).get("nota", 0.0), [p.model_copy(deep=True) for p in planos[v]]) for v in planos}
    for volta in range(1, VOLTAS + 1):
        if abertos and (limite.usado() or {}).get("5h", 0) >= limite.TETO_5H:   # o resto da janela é da produção diária
            raise limite.LimiteClaude(f"janela de 5 h do Claude em {limite.usado()['5h']:.0%} antes da volta {volta} do juiz")
        for v in list(abertos):
            curto, fdir = v != "longo", pasta / "quadros"
            fls = folhas(v, evs[v], curto, fdir)
            if volta == 1 and v not in notas and revisar(v, planos[v], fls, fdir, canal, creditos, curto):
                evs = monta([])
                fls = folhas(v, evs[v], curto, fdir)
            ver = nota(v, planos[v], _ler(pasta / f"tempos-{v}.json"), fls, fdir, canal, titulos[v], fontes, curto)
            print(f"[colagem] {v}, volta {volta}: nota {ver.nota:.1f}{' ERRO DE FATO: ' + ver.erro_de_fato_qual if ver.erro_de_fato else ''}", flush=True)
            valor = min(ver.nota, 5.0) if ver.erro_de_fato else ver.nota
            if valor >= melhor[v][0]:
                melhor[v] = (valor, [p.model_copy(deep=True) for p in planos[v]])
                notas[v] = {"nota": valor, "problemas": ver.problemas, "correcoes": ver.correcoes, "versao": juiz.versao_ativa(), "volta": volta}
                _gravar(pasta / "notas.json", notas)
            if valor >= juiz.NOTA_APROVA or ver.erro_de_fato:   # fato errado não se conserta na imagem: o vídeo fica fora e o aviso diz qual
                abertos.remove(v)
                if ver.erro_de_fato:
                    alertar(f"{slug} {v} de {dia}: o juiz apontou erro de fato: {ver.erro_de_fato_qual[:200]}")
            elif volta < VOLTAS:
                cobranca = "; ".join(ver.problemas) + "\n" + ver.correcoes
                if curto:   # Short é pequeno: refaz inteiro, a partir da melhor versão, com narração nova se o problema é a história
                    k = CURTOS.index(v)
                    novas = reescrever_curto(canal, rot, v, ver.problemas, ver.correcoes)
                    try:
                        planos[v] = desenhar(novas, set(), canal, creditos, True, tema, cobranca)
                        rot.curtos[k].frases = novas
                        evs = monta([v])
                    except limite.LimiteClaude:
                        raise
                    except ErroFabrica as e:
                        print(f"[colagem] {v}: refeito não serviu ({str(e)[:160]}); só conserto", flush=True)
                        revisar(v, planos[v], fls, fdir, canal, creditos, curto, cobranca)
                        evs = monta([v])
                else:
                    revisar(v, planos[v], fls, fdir, canal, creditos, curto, cobranca)
                    evs = monta([])
        if not abertos:
            break
    for v in planos:
        if v != "longo" and frases_de(v) != [p.f for p in melhor[v][1]]:
            (pasta / f"tempos-{v}.json").unlink(missing_ok=True)   # a melhor versão tem outra narração
        planos[v] = melhor[v][1]
        if v != "longo":
            rot.curtos[CURTOS.index(v)].frases = frases_de(v)
        _gravar(pasta / f"prancheta-{v}.json", [p.model_dump(exclude_none=True) for p in planos[v]])
    _gravar(pasta / "roteiro.json", rot.model_dump())
    evs = monta([])
    aprender(slug, dia, notas)
    if etapa("juiz"):
        return {v: dict(n) for v, n in notas.items()}

    saida = {}
    for v in [*CURTOS, "longo"]:
        curto, n = v != "longo", notas[v]["nota"]
        if n < juiz.NOTA_APROVA:
            saida[v] = {"nota": n, "status": "abaixo_da_nota", "titulo": titulos[v]}
            alertar(f"{slug}: {titulos[v]} ({v} de {dia}) ficou com nota {n:.1f} e não vai ao ar")
            continue
        arq = pasta / f"{v}.mp4"
        if not (arq.exists() and _ler(pasta / f"meta-{v}.json")):
            dur = finalizar(v, curto, arq)
            texto = json.dumps(para_motor(planos[v]), ensure_ascii=False)
            usadas = [c for i, c in creditos.items() if f'"{i}"' in texto and not c.get("desenho")]
            tempos = _ler(pasta / f"tempos-{v}.json")
            caps = [] if curto else [(0 if not i else int(tempos[i]["inicio"]), c.nome) for i, c in zip(sorted(inicios), rot.capitulos)]
            cur = rot.curtos[CURTOS.index(v)] if curto else None
            _gravar(pasta / f"meta-{v}.json", {
                "titulo": titulos[v], "descricao": descricao(canal, cur.descricao if cur else rot.descricao, fontes, usadas, caps, curto), "palavra_chave": rot.palavra_chave,
                "tags": cur.tags if cur else rot.tags, "duracao": round(dur, 1), "nota": n, "tema": tema, "longo": not curto})
        saida[v] = {"nota": n, "status": "pronto", "titulo": titulos[v], "arquivo": str(arq)}
    if saida["longo"]["status"] == "pronto" and not (pasta / "capa.jpg").exists():
        _node("folhas.mjs", "capa-longo", "0", "0", "0.5", "0", env={"S": "0.6667"})
        shutil.copy(MOTOR / "tmpi/fl/capa-longo/q00000.jpg", pasta / "capa.jpg")
    etapa("render")
    return saida


def publicar(slug: str, dia: date, feitos: dict, real: bool) -> None:
    """Agenda o que passou. O registro de cada vídeo vai para estado/publicados.json, pelo dia em que ele sai."""
    from . import publicar_youtube

    canal, pasta = carregar_canal(slug), config.SAIDA / "colagem" / slug / dia.isoformat()
    for v, quando in agenda(canal, dia).items():
        f = feitos.get(v) or {}
        dia_v = quando.astimezone(SP).date().isoformat()
        reg = estado.registro(slug, dia_v)
        if (reg.get("youtube") or {}).get("ok"):
            print(f"[colagem] {slug} {v} {dia_v}: já agendado", flush=True)
            continue
        if f.get("status") != "pronto":
            if f:
                estado.atualizar(slug, dia_v, status=f["status"], titulo=f["titulo"], nota_juiz=f["nota"], formato=v, vezes=reg.get("vezes", 0) + 1)
            continue
        meta = _ler(pasta / f"meta-{v}.json")
        base = dict(status="pronto", titulo=meta["titulo"], pauta=meta["titulo"], tema=meta["tema"], nota_juiz=meta["nota"], duracao=meta["duracao"], formato=v, visual="colagem")
        if quando < datetime.now(timezone.utc) + timedelta(minutes=20):
            alertar(f"{slug}: {v} de {dia_v} ficou pronto depois do horário e não foi agendado")
            continue
        pode, motivo = pode_publicar(canal, real)
        if not pode:
            print(f"[ensaio] {slug} {v}: agendaria \"{meta['titulo']}\" para {quando.isoformat()} ({motivo})", flush=True)
            estado.atualizar(slug, dia_v, **base, ensaio=motivo)
            continue
        res = publicar_youtube.enviar(canal, Path(f["arquivo"]), meta, quando)
        estado.atualizar(slug, dia_v, **base, youtube={"ok": True, **res})
        if res.get("ficou_sem_agendamento"):
            alertar(f"{slug}: {v} de {dia_v} subiu sem horário de publicação; confira no Studio")
        if v == "longo" and (pasta / "capa.jpg").exists() and not publicar_youtube.enviar_capa(canal, res["id"], pasta / "capa.jpg"):
            alertar(f"{slug}: o longo de {dia_v} está agendado, mas a miniatura não subiu (o canal precisa da verificação por telefone)")


def completo(slug: str, dia: date) -> bool:
    """Os 4 vídeos da semana já estão agendados, ou em estado final? Antes de `comeca` a semana é dos pilotos, feitos à mão."""
    if dia < date.fromisoformat(str(carregar_canal(slug)["colagem"]["comeca"])):
        return True
    regs = _regs(slug, dia)
    return not refazer(slug, dia) and all((r.get("youtube") or {}).get("ok") or r.get("status") == "abaixo_da_nota" for r in regs)


def _regs(slug: str, dia: date) -> list[dict]:
    return [estado.registro(slug, q.astimezone(SP).date().isoformat()) for q in agenda(carregar_canal(slug), dia).values()]


def refazer(slug: str, dia: date) -> bool:
    """A semana começa de novo, do tema: por ordem de quem disparou (FABRICA_DO_ZERO) ou, uma vez só, quando o longo ficou abaixo da nota e nada foi agendado."""
    regs = _regs(slug, dia)
    if any((r.get("youtube") or {}).get("ok") for r in regs):
        return False
    if os.environ.get("FABRICA_DO_ZERO") == "sim":
        return True
    return regs[0].get("status") == "abaixo_da_nota" and regs[0].get("vezes", 1) < 2


def cmd(args) -> int:
    canal = carregar_canal(args.canal)
    if "colagem" not in canal:
        raise ErroFabrica(f"{args.canal} não é canal de colagem")
    dia = date.fromisoformat(args.data) if args.data else proxima_data(canal, datetime.now(SP).date())
    if args.so_data:
        print(dia.isoformat())
        return 0
    if completo(args.canal, dia):
        print(f"[colagem] {args.canal} {dia}: a semana já está completa", flush=True)
        return 0
    if not args.sem_espera and (m := limite.motivo(novos=True)):
        print(f"[colagem] {args.canal} {dia}: não começo agora: {m}", flush=True)
        return 0
    if refazer(args.canal, dia):   # marca antes: se a rodada parar no meio, a próxima continua em vez de recomeçar
        for q in agenda(canal, dia).values():
            estado.atualizar(args.canal, q.astimezone(SP).date().isoformat(), status="refazendo")
    print(f"[colagem] limite do Claude no começo: {limite.usado()}", flush=True)
    try:
        publicar(args.canal, dia, produzir(args.canal, dia, args.tema or None, args.ate), args.real)
    except limite.LimiteClaude as e:
        print(f"[colagem] {args.canal} {dia}: {e}; a próxima rodada continua daqui", flush=True)
        return 0
    except Exception as e:
        alertar(f"{args.canal}: a semana de {dia} não saiu: {str(e)[:300]}")
        raise
    return 0

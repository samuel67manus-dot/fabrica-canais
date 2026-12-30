"""Vídeo longo semanal (decisão do dono, 24/12/2026: 1 longo por semana, em inglês, nos canais de história).

Formato: 6 lendas de um mesmo tema num vídeo 16:9 de 8 a 12 minutos. Cada criatura conta a própria lenda em 1ª pessoa,
como nos Shorts, e passa a vez para a próxima; um anfitrião fixo do canal abre e fecha. Reaproveita o motor Órbita:
uma prancheta por capítulo (fabrica/orbita.py), a voz do edge (fabrica/lenda.py) e a composição OrbitaLongo, que é o
mesmo palco 1080x1920 visto por uma janela 16:9 (render/src/orbita/Orbita.tsx, prop `largo`).

O estado fica em estado/longos.json, pela data de PUBLICAÇÃO, separado do Short do dia (estado/publicados.json).
Uso: python -m fabrica longo --canal living-legend-tales [--data AAAA-MM-DD] [--real] [--conferir] [--tema "..."]
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

from pydantic import BaseModel, Field, ValidationError

from . import config, lenda, orbita, maquete
from .alerta import alertar
from .config import ESTADO, RAIZ, SP, ErroFabrica, carregar_canal, horario_publicacao, pode_publicar
from .render import PASTA_RENDER, renderizar
from .voz import ffprobe_json

ARQ = ESTADO / "longos.json"
LENDAS = 6
DURACAO = (480, 720)          # 8 a 12 min (docs/revisao-2026-12-24/benchmark-canais.md, seções 3 e 5)
PALAVRAS_CAP = (215, 290)     # por lenda: 80 a 105 s (a voz do edge mede ~165 palavras por minuto)
PALAVRAS_TOTAL = (1450, 1850) # 8,8 a 11,2 min
PLANOS_CAP = (24, 48)
PALAVRAS_PLANO = 9            # até ~3,5 s por plano; o Short usa 6
VOLTAS_ROTEIRO = 3
TENTATIVAS_PRANCHETA = 4


# ---------- roteiro ----------
class NumeroL(BaseModel):
    valor: float = Field(description="Número dito na fala (ano, quantidade). Vira número grande na tela.")
    rotulo: str = Field(max_length=34, description="Explicação curta em inglês, até 6 palavras.")


class Fala(BaseModel):
    fala: str = Field(description="Uma frase em inglês falado, 4 a 16 palavras.")
    numero: NumeroL | None = None


class Capitulo(BaseModel):
    nome: str = Field(description="Nome da criatura como a cultura de origem chama.")
    origem: str = Field(max_length=40, description="Povo e região, curto (ex.: 'Tupi folklore, Brazil').")
    aparencia: str = Field(description="Como a tradição descreve a criatura, 1 a 2 frases concretas, para o desenhista.")
    outro: str = Field(description="A figura humana que contracena (hunter, fisherman, traveler...) ou 'nobody'.")
    feminina: bool = False
    falas: list[Fala] = Field(min_length=12, max_length=30)
    fontes: list[str] = Field(description="Links que confirmam os fatos desta lenda (2 ou mais, diferentes).")


class RoteiroLongo(BaseModel):
    tema: str
    titulo: str
    palavra_chave: str = Field(description="A frase exata que a pessoa digita na busca (ex.: 'brazilian folklore creatures').")
    descricao: str
    capa: str = Field(description="2 a 4 palavras para a miniatura, diferentes do título.")
    tags: list[str]
    hashtags: list[str]
    abertura: list[Fala] = Field(min_length=3, max_length=6)
    capitulos: list[Capitulo]
    fecho: list[Fala] = Field(min_length=3, max_length=5)


class Revisao(BaseModel):
    erros: list[str] = Field(description="Cada afirmação concreta e falsa, com a correção e a fonte. Vazio se está tudo certo.")


SISTEMA = """Você escreve o roteiro de um vídeo longo de YouTube (16:9, 9 a 11 minutos, em inglês) de um canal de lendas.
Formato fixo do canal: {n} lendas de um mesmo tema; CADA criatura conta a própria lenda em 1ª pessoa, com humor seco, como
nos Shorts do canal; o anfitrião do canal ({anfitriao}) abre e fecha. Quem assiste chegou pela busca ou pela tela inicial e
escolheu ver: não é feed de Shorts. Entregue o que o título promete.
Regras:
1) `abertura` (anfitrião, 3 a 5 falas, 40 a 60 palavras): a 1ª fala é o fato mais estranho do vídeo inteiro, já no 1º
   segundo; depois diz o que a pessoa vai ver (as criaturas, na voz delas) e planta uma pergunta que só a última lenda
   responde. A lenda mais forte fica por último. Sem "welcome", sem "in this video", sem pedir inscrição.
2) Cada capítulo: {pmin} a {pmax} palavras, em falas de 4 a 16 palavras, uma frase por fala, fácil de falar em voz alta.
   Estrutura: gancho (o fato mais estranho da criatura, dito por ela) -> quem ela é e de onde vem (povo, região) -> o
   registro mais antigo com o ANO em algarismos (`numero` preenchido nessa fala; 1 ou 2 números por capítulo) -> o que ela
   faz, com um caso contado como cena (lugar, pessoa, objeto, ação) -> a virada (o que quase ninguém sabe, ou o que a
   história diz que ela pode ser) -> a regra para quem cruzar com ela -> a ÚLTIMA fala passa a vez: provoca a próxima
   criatura sem contar tudo (ex.: "But I only fool hunters. The next one sings them into the river."). A última
   criatura devolve a palavra ao anfitrião. Escreva coisas que dá para DESENHAR: objeto, ação, lugar; nada abstrato.
   Varie o jeito de cada criatura (uma vaidosa, uma ranzinza, uma tímida...) para as {n} não soarem iguais.
3) `fecho` (anfitrião, 3 a 4 falas, 30 a 45 palavras): responde a pergunta da abertura, liga as {n} lendas numa ideia e
   termina com uma pergunta para os comentários sobre a lenda da região de quem assiste. Sem "thanks for watching".
4) Fatos: folclore verificável. Crença vai com "they say", "people tell". Ano, povo, lugar e autor do registro: só o que
   você confirmou na pesquisa. `fontes` de cada capítulo: 2 ou mais links diferentes, de preferência um da própria
   cultura. Lenda de outra cultura: conte como a cultura de origem conta (nome original, lugar, época), sem caricatura,
   sotaque forçado ou deboche.
5) PODE: folclore e mitos antigos sem culto vivo. NÃO PODE: religião viva (orixás, santos, Jesus, anjos, demônios,
   deuses hindus, Buda, divindades cultuadas hoje), política, crimes reais, saúde. Sem sangue e sem morte: a vítima
   foge, se perde, desiste, some. Criatura humanoide ou meio humana: o desenho é um boneco de corpo humano (existem
   sereia, ciclope, gigante, uma perna só, chifres, garras, pelo, boca na barriga; cobra, cavalo e pássaro não).
6) `aparencia`: porte, pele, cabelo, roupa e o traço estranho, como a tradição descreve. `outro`: quem contracena.
   `feminina`: true se a criatura fala com voz de mulher.
7) `titulo` (até 70 caracteres) para BUSCA e tela inicial: número + o tema com as palavras que as pessoas digitam + a
   premissa fixa do canal. Modelo: "6 Brazilian Folklore Creatures, Explained by the Creatures Themselves". Sem caixa
   alta, sem "you won't believe". `capa`: 2 a 4 palavras para a miniatura, diferentes do título (ex.: "THEY TALK BACK").
   `descricao`: 2 a 3 frases; a 1ª repete o tema com as palavras da busca e cita 2 ou 3 criaturas pelo nome.
   `tags`: 8 a 12 (nomes das criaturas, o tema, folklore, mythology explained). `hashtags`: 3, sem #.
"""

EXTRA = """
MODO VÍDEO LONGO (onde contrariar a skill, vale isto): este é um trecho de um vídeo 16:9 de 10 minutos.
- A fala está só em inglês: em cada plano `trecho_pt` é a cópia exata do `trecho_en`; nos números, `rotulo_pt` = `rotulo_en`.
- {lo} a {hi} planos, até {palavras} palavras por plano. Corte o plano onde a imagem muda, não a cada duas palavras.
- A tela é larga. O palco continua com 1080 de largura, mas a câmera mostra uma faixa horizontal em volta dos atores e o
  cenário continua para os lados. Espalhe os atores na horizontal (x de 200 a 880), ponha dois ou três em cena quando a
  fala pedir e deixe os objetos na altura das mãos ou do chão. O que fica muito acima da cabeça do ator mais alto sai do
  quadro: nada de empilhar na vertical nem `dy` muito negativo.
- É uma história de um minuto e meio, não um Short: o 1º e o último plano continuam com o herói no mesmo cenário.
"""
EXTRA_CAP = """- Capítulo {k} de {n}: a última fala passa a vez para a próxima criatura; nela o herói olha ou aponta para fora da tela.
"""
EXTRA_ANF = """- Este trecho é a ABERTURA (batidas 1 a {k}) e o FECHO (batidas {k1} a {n}) do vídeo, ditos pelo anfitrião do canal.
  O herói é ele: {aparencia} Ele segura a lanterna em todos os planos (`mao_esq: lampada`).
- Na abertura, enquanto ele fala das criaturas, mostre duas ou três delas de relance, cada uma no cenário dela (figuras
  a mais no elenco): {criaturas}
- O 1º plano do fecho (batida {k1}) volta ao cenário do 1º plano da abertura.
"""


def _palavras(falas: list[Fala]) -> int:
    return sum(lenda._n(f.fala) for f in falas)


def validar(rot: RoteiroLongo) -> list[str]:
    erros = []
    if len(rot.capitulos) != LENDAS:
        erros.append(f"{len(rot.capitulos)} capítulos; o formato pede {LENDAS}")
    lo, hi = PALAVRAS_CAP
    for k, c in enumerate(rot.capitulos, 1):
        n = _palavras(c.falas)
        if not lo <= n <= hi:
            erros.append(f"capítulo {k} ({c.nome}) com {n} palavras; o alvo é {lo} a {hi}")
        nums = [f for f in c.falas if f.numero]
        if not 1 <= len(nums) <= 3:
            erros.append(f"capítulo {k} ({c.nome}) com {len(nums)} número(s) na tela; o alvo é 1 ou 2")
        if any(not re.search(r"\d", f.fala) for f in nums):
            erros.append(f"capítulo {k} ({c.nome}): o número da tela não está dito com algarismos na fala")
        if len({f.strip() for f in c.fontes if f.strip()}) < 2:
            erros.append(f"capítulo {k} ({c.nome}) com menos de 2 fontes diferentes")
    for nome, falas, (a, z) in (("abertura", rot.abertura, (30, 70)), ("fecho", rot.fecho, (22, 55))):
        if not a <= _palavras(falas) <= z:
            erros.append(f"{nome} com {_palavras(falas)} palavras; o alvo é {a} a {z}")
    todas = rot.abertura + [f for c in rot.capitulos for f in c.falas] + rot.fecho
    longas = [f.fala[:40] for f in todas if lenda._n(f.fala) > 18]
    if longas:
        erros.append(f"falas com mais de 18 palavras (divida em duas): {longas[:4]}")
    lo, hi = PALAVRAS_TOTAL
    if not lo <= _palavras(todas) <= hi:
        erros.append(f"o vídeo tem {_palavras(todas)} palavras; o alvo é {lo} a {hi} (9 a 11 minutos)")
    texto = " ".join([f.fala for f in todas] + [rot.titulo, rot.descricao, rot.capa] + [c.nome for c in rot.capitulos])
    limpo = " " + re.sub(r"[^a-z0-9 ]", " ", lenda._sem_acento(texto)) + " "
    if proibidas := [p for p in lenda.RELIGIAO_VIVA if f" {p} " in limpo]:
        erros.append(f"cita religião viva ({', '.join(proibidas)}): troque a lenda ou tire a menção")
    if len(rot.titulo) > 90:
        erros.append(f"título com {len(rot.titulo)} caracteres; o máximo é 70")
    if not 1 <= len(rot.capa.split()) <= 4:
        erros.append("a capa leva de 2 a 4 palavras")
    return erros


def _claude(pedido: str, esquema: type[BaseModel], sistema: str, turnos: int, prazo_min: int, o_que: str) -> BaseModel:
    """Uma chamada ao Claude Code com pesquisa na web e resposta no esquema pedido."""
    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        raise ErroFabrica("sem CLAUDE_CODE_OAUTH_TOKEN para o Claude Code")
    cmd = ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(esquema.model_json_schema(), ensure_ascii=False),
           "--append-system-prompt", sistema, "--model", os.environ.get("FABRICA_MODELO_CC", "opus"), "--max-turns", str(turnos),
           "--tools", "WebSearch,WebFetch", "--allowedTools", "WebSearch,WebFetch"]
    try:  # o pedido vai pela entrada padrão: com o roteiro anterior ele passa do limite de argumento do Windows
        r = subprocess.run(cmd, input=pedido, capture_output=True, text=True, timeout=prazo_min * 60, encoding="utf-8")
    except FileNotFoundError as e:
        raise ErroFabrica("Claude Code não instalado") from e
    except subprocess.TimeoutExpired as e:
        raise ErroFabrica(f"Claude Code passou de {prazo_min} min ({o_que})") from e
    try:
        saida = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise ErroFabrica(f"Claude Code sem JSON (código {r.returncode}): {(r.stderr or r.stdout)[-300:]}")
    if saida.get("is_error") or saida.get("subtype") not in (None, "success"):
        raise ErroFabrica(f"Claude Code falhou ({o_que}): {str(saida.get('result') or saida.get('subtype'))[:300]}")
    try:
        return esquema.model_validate(saida.get("structured_output"))
    except ValidationError as e:
        raise ErroFabrica(f"{o_que} fora do esquema: {e.errors()[0]['loc']} {e.errors()[0]['msg']}") from e


def escrever(canal: dict, tema: str) -> RoteiroLongo:
    """Escreve, confere em código e manda um revisor de fatos ler. Cada reprovação volta como correção."""
    sistema = SISTEMA.format(n=LENDAS, anfitriao=canal["longo"]["anfitriao"]["nome"], pmin=PALAVRAS_CAP[0], pmax=PALAVRAS_CAP[1]) \
        + "\n" + canal.get("estilo", "")
    feedback, rot = "", None
    for volta in range(1, VOLTAS_ROTEIRO + 1):
        pedido = f"Tema desta semana: {tema}\n"
        if feedback:
            pedido += f"A versão anterior foi reprovada. Corrija: {feedback}\n"
        if rot:
            pedido += "Versão anterior (edite esta, mantenha o que está certo):\n" + rot.model_dump_json() + "\n"
        pedido += "Pesquise para confirmar cada fato e cada ano. Conte as palavras de cada capítulo antes de devolver. Devolva no esquema pedido."
        rot = _claude(pedido, RoteiroLongo, sistema, 40, 40, "roteiro do longo")
        erros = validar(rot)
        if not erros:
            erros = _claude(
                "Revise os fatos deste roteiro de vídeo sobre lendas. Pesquise cada ano, nome, povo, lugar e autor citado. Liste em "
                "`erros` só afirmação concreta e falsa, com a correção e o link. Crença contada com 'they say' não é erro; exagero "
                "de humor na voz da criatura também não. Fora fato falso, só entra em `erros` quebra clara da regra do canal: morte "
                "ou sangue DITOS na fala (matou, devorou, morreu) ou divindade, santo ou entidade de religião cultuada hoje citada "
                "pelo nome. Insinuação (alguém some, não volta), pajé, xamã ou curandeiro como personagem do conto, fonte que "
                "discorda de outra fonte, aviso e dúvida sua NÃO são erro: não liste. Roteiro sem erro: `erros` vazio.\n\n"
                + rot.model_dump_json(),
                Revisao, "Você é revisor de fatos de um canal de folclore. Seja exato e curto.", 30, 25, "revisão de fatos").erros
            if not erros:
                return rot
        feedback = "; ".join(erros)[:3000]
        print(f"[longo] roteiro, volta {volta}: reprovado: {feedback[:600]}", flush=True)
    raise ErroFabrica(f"o roteiro do longo não passou em {VOLTAS_ROTEIRO} voltas: {feedback[:300]}")


# ---------- pranchetas ----------
class PranchetaLonga(orbita.Prancheta):
    planos: list[orbita.Plano] = Field(min_length=12, max_length=PLANOS_CAP[1])


def _rot(nome: str, origem: str, aparencia: str, outro: str, falas: list[Fala]) -> SimpleNamespace:
    """O que fabrica/orbita.py lê de um roteiro de Short (dirigir, validar, tempos, props), montado a partir de um capítulo."""
    bat = [SimpleNamespace(fala_pt=f.fala, fala_en=f.fala, numero=f.numero and SimpleNamespace(
        valor=f.numero.valor, rotulo_pt=f.numero.rotulo, rotulo_en=f.numero.rotulo)) for f in falas]
    return SimpleNamespace(lenda=nome, origem_pt=origem, outro=outro, batidas=bat,
                           personagem=SimpleNamespace(model_dump_json=lambda: aparencia))


def segmentos(rot: RoteiroLongo, canal: dict, dia: date) -> list[dict]:
    """O anfitrião (abertura + fecho numa prancheta só, cortada na junção) e um trecho por lenda."""
    cfg, anf = canal["longo"], canal["longo"]["anfitriao"]
    base = lambda lo, hi: EXTRA.format(lo=lo, hi=hi, palavras=PALAVRAS_PLANO)
    k, n = len(rot.abertura), len(rot.abertura) + len(rot.fecho)
    segs = [{"id": "anfitriao", "rot": _rot(anf["nome"], canal["nome"], anf["aparencia"], "nobody", rot.abertura + rot.fecho),
             "voz": canal["voz_edge"], "capitulo": None, "planos": (12, 28), "figura": anf["figura"],
             "extra": base(12, 28) + EXTRA_ANF.format(k=k, k1=k + 1, n=n, aparencia=anf["aparencia"],
                                                      criaturas="; ".join(f"{c.nome}: {c.aparencia}" for c in rot.capitulos))}]
    for i, c in enumerate(rot.capitulos, 1):
        vozes = cfg["vozes_femininas"] if c.feminina else cfg["vozes"]
        segs.append({"id": f"c{i}", "rot": _rot(c.nome, c.origem, c.aparencia, c.outro, c.falas), "voz": vozes[i % len(vozes)],
                     "capitulo": {"n": i, "nome": c.nome, "origem": c.origem}, "planos": PLANOS_CAP, "figura": None,
                     "extra": base(*PLANOS_CAP) + EXTRA_CAP.format(k=i, n=len(rot.capitulos))})
    for i, s in enumerate(segs):  # cada trecho com uma direção (abertura, cor, câmeras, poses) diferente
        s["dr"] = orbita.direcao(dia + timedelta(days=i))
    return segs


def _cara_fixa(pr: orbita.Prancheta, seg: dict) -> orbita.Prancheta:
    if seg["figura"]:  # o anfitrião tem a mesma cara toda semana
        pr.elenco = [orbita.Figura(id="heroi", **seg["figura"]) if f.id == "heroi" else f for f in pr.elenco]
    return pr


def prancheta(seg: dict, arq: Path) -> orbita.Prancheta:
    lim = {"planos": seg["planos"], "palavras": PALAVRAS_PLANO}
    if arq.exists():  # rodada anterior do mesmo dia (veio no artefato): não gasta o Claude de novo
        try:
            pr = PranchetaLonga.model_validate_json(arq.read_text(encoding="utf-8"))
            if not orbita.validar(pr, seg["rot"], None, **lim):
                return _cara_fixa(pr, seg)
        except ValidationError:
            pass
    feedback, pr, reserva = "", None, None
    for n in range(1, TENTATIVAS_PRANCHETA + 1):
        try:
            pr = orbita.dirigir(seg["rot"], feedback, pr, seg["dr"], seg["extra"], PranchetaLonga)
        except ErroFabrica as e:
            print(f"[longo] prancheta {seg['id']}, tentativa {n}: {e}", flush=True)
            continue
        erros = orbita.validar(pr, seg["rot"], seg["dr"], **lim)
        if not erros:
            break
        if not orbita.validar(pr, seg["rot"], None, **lim):
            reserva = pr  # renderiza certo; só falhou nas regras de variedade
        feedback = "; ".join(erros[:14])
        print(f"[longo] prancheta {seg['id']}, tentativa {n}: reprovada: {feedback[:500]}", flush=True)
    else:
        if reserva is None:
            raise ErroFabrica(f"a prancheta do trecho {seg['id']} não passou na validação")
        pr = reserva
    _cara_fixa(pr, seg)
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(pr.model_dump_json(indent=1, exclude_defaults=True), encoding="utf-8")
    return pr


# ---------- voz, render e junção ----------
def _dur(arq: Path) -> float:
    return float(ffprobe_json(arq)["format"]["duration"])


def render_trecho(seg: dict, pr: orbita.Prancheta, canal: dict, pasta: Path) -> dict:
    sub = pasta / seg["id"]
    wav, video, arq_props = sub / "narracao.wav", sub / "video.mp4", sub / "props.json"
    if video.exists() and arq_props.exists():  # já renderizado numa rodada anterior do mesmo dia
        return {"video": video, "props": json.loads(arq_props.read_text(encoding="utf-8"))}
    batidas, palavras, total, motor = lenda.narrar([b.fala_en for b in seg["rot"].batidas], {**canal, "voz_edge": seg["voz"]}, wav)
    props = {"lang": "en", "duracao": round(total, 3), "audio": wav.name, "musica": None, "largo": True, "capitulo": seg["capitulo"],
             "legendas": lenda.legendas(palavras, batidas), "boca": lenda.boca(wav, total)} | orbita.props(pr, seg["rot"], "en", palavras, total, seg["dr"])
    print(f"[longo] {seg['id']}: voz {motor} ({seg['voz']}), {total:.1f} s, {orbita.ritmo(props['planos'])}", flush=True)
    if canal["longo"].get("motor") == "maquete":  # 28/12: a mesma prancheta, desenhada em 3D pelo fframes (fabrica/maquete.py)
        try:
            maquete.renderizar(props, wav, video)
        except ErroFabrica as e:
            print(f"[longo] {seg['id']}: sem o motor maquete neste trecho ({str(e)[:300]}); sigo no 2D", flush=True)
            renderizar(props, wav, video, composicao="OrbitaLongo")
    else:
        renderizar(props, wav, video, composicao="OrbitaLongo")
    return {"video": video, "props": props}


def juntar(trechos: list[dict], corte: float, musica: dict | None, destino: Path) -> None:
    """abertura + capítulos + fecho num arquivo só, com a trilha contínua por baixo e o volume normalizado.
    `trechos[0]` é o anfitrião: até `corte` é a abertura, o resto é o fecho."""
    ent, n = [], len(trechos)
    for t in trechos:
        ent += ["-i", str(t["video"])]
    f = (f"[0:v]split[h1][h2];[0:a]asplit[g1][g2];[h1]trim=0:{corte:.3f},setpts=PTS-STARTPTS[va];[g1]atrim=0:{corte:.3f},asetpts=PTS-STARTPTS[aa];"
         f"[h2]trim={corte:.3f},setpts=PTS-STARTPTS[vz];[g2]atrim={corte:.3f},asetpts=PTS-STARTPTS[az];[va][aa]"
         + "".join(f"[{i}:v][{i}:a]" for i in range(1, n)) + f"[vz][az]concat=n={n + 1}:v=1:a=1[v][voz];")
    if musica:
        arq = PASTA_RENDER / "public" / musica["arquivo"]
        if not arq.exists():
            raise ErroFabrica(f"música {musica['arquivo']} não está em render/public")
        ent += ["-stream_loop", "-1", "-i", str(arq)]
        f += f"[{n}:a]volume={float(musica.get('volume', 0.1))}[m];[voz][m]amix=inputs=2:duration=first:normalize=0[mix];"
    f += f"[{'mix' if musica else 'voz'}]loudnorm=I=-14:TP=-1.5:LRA=11[a]"
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", *ent, "-filter_complex", f, "-map", "[v]", "-map", "[a]", "-r", "30",
                        "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-ar", "48000", "-c:a", "aac",
                        "-b:a", "192k", "-movflags", "+faststart", str(destino)], capture_output=True, text=True)
    if r.returncode != 0:
        raise ErroFabrica("ffmpeg (junção do longo) falhou: " + r.stderr[-400:])


def checar(video: Path, esperado: float) -> tuple[list[str], float | None]:
    """Problemas do arquivo final e o volume medido (LUFS integrado)."""
    erros, info = [], ffprobe_json(video)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    dur = float(info["format"]["duration"])
    if not v or (v["width"], v["height"]) != (1920, 1080):
        erros.append("vídeo não está em 1920x1080")
    if not any(s["codec_type"] == "audio" for s in info["streams"]):
        erros.append("vídeo sem áudio")
    if abs(dur - esperado) > 3:
        erros.append(f"duração {dur:.0f} s diferente da soma dos trechos ({esperado:.0f} s)")
    if not DURACAO[0] <= dur <= DURACAO[1]:
        erros.append(f"duração {dur / 60:.1f} min fora de {DURACAO[0] // 60} a {DURACAO[1] // 60} min")
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", str(video), "-vf", "blackdetect=d=0.7:pix_th=0.06,freezedetect=n=0.001:d=4",
                        "-af", "silencedetect=n=-45dB:d=2.5,ebur128", "-f", "null", "-"], capture_output=True, text=True)
    if "black_start" in r.stderr:
        erros.append("trecho de tela preta")
    if parados := re.findall(r"freeze_duration: ([\d.]+)", r.stderr):
        erros.append(f"imagem parada por {max(float(x) for x in parados):.1f} s")
    if re.search(r"silence_duration", r.stderr):
        erros.append("silêncio de mais de 2,5 s")
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    volume = float(lufs[-1]) if lufs else None
    if volume is not None and not -16.5 <= volume <= -12:
        erros.append(f"volume {volume:.1f} LUFS; o alvo é -14")
    return erros, volume


def capitulos(rot: RoteiroLongo, durs: list[float], corte: float) -> list[tuple[int, str]]:
    """Marcas de capítulo da descrição: (segundo, nome). `durs` = duração de cada trecho, o anfitrião primeiro."""
    t, marcas = corte, [(0, "Intro")]
    for c, d in zip(rot.capitulos, durs[1:]):
        marcas.append((round(t), c.nome))
        t += d
    return marcas + [(round(t), "What they share")]


def capa(pasta: Path, rot: RoteiroLongo, destino: Path) -> bool:
    """Miniatura 1280x720: um plano fechado do capítulo que mais fala as palavras da capa, com o texto à esquerda e a cena
    à direita. Lê os props gravados de cada trecho: dá para refazer sem renderizar o vídeo. Sem ela o vídeo sai igual."""
    alvo = set(re.findall(r"[a-z]{3,}", rot.capa.lower())) - {"the", "and"}
    falam = [sum(w in alvo for f in c.falas for w in re.findall(r"[a-z]+", f.fala.lower())) for c in rot.capitulos]
    sub = pasta / f"c{falam.index(max(falam)) + 1}"
    if not (sub / "props.json").exists():
        return False
    base = json.loads((sub / "props.json").read_text(encoding="utf-8"))
    p = max(base["planos"][1:], key=lambda p: (p["quadro"] == "medio", p["quadro"] == "corpo", any(a["fig"] == "heroi" for a in p["atores"]),
                                               len(p["atores"]) <= 2, -len(p["coisas"])))
    props = {**base, "capitulo": None, "capa": {"texto": rot.capa}}
    arq = destino.with_name("props-capa.json")
    arq.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")
    wav = PASTA_RENDER / "public" / props["audio"]  # o áudio não toca num quadro parado, mas o arquivo precisa existir
    criou = not wav.exists()
    if criou:
        wav.write_bytes((sub / "narracao.wav").read_bytes())
    try:
        r = subprocess.run(["npx", "remotion", "still", "src/index.ts", "OrbitaLongo", str(destino.resolve()), f"--props={arq.resolve()}",
                            f"--frame={int((p['t'] + p['d'] * 0.6) * lenda.FPS)}", "--scale=0.6667", "--image-format=jpeg", "--jpeg-quality=88",
                            "--log=error"], cwd=PASTA_RENDER, capture_output=True, text=True, shell=os.name == "nt")
    finally:
        if criou:
            wav.unlink(missing_ok=True)
    if r.returncode != 0:
        print("[longo] capa não renderizou: " + (r.stderr or r.stdout)[-300:], flush=True)
    return r.returncode == 0 and destino.exists()


# ---------- estado e tema ----------
def _ler() -> dict:
    return json.loads(ARQ.read_text(encoding="utf-8") or "{}") if ARQ.exists() else {}


def registro(slug: str, dia: date) -> dict:
    return _ler().get(slug, {}).get(dia.isoformat(), {})


def atualizar(slug: str, dia: date, **campos) -> dict:
    dados = _ler()
    reg = dados.setdefault(slug, {}).setdefault(dia.isoformat(), {})
    reg.update(campos)
    ARQ.parent.mkdir(parents=True, exist_ok=True)
    ARQ.write_text(json.dumps(dados, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    return reg


def proxima_data(canal: dict, hoje: date) -> date:
    """O próximo dia de longo do canal depois de hoje (yaml longo.dia_semana: 0 = segunda ... 6 = domingo)."""
    return hoje + timedelta(days=(int(canal["longo"]["dia_semana"]) - hoje.weekday() - 1) % 7 + 1)


def escolher_tema(slug: str, dia: date) -> str:
    """O primeiro tema do banco pautas/longos-<canal>.txt que ainda não foi usado em outra data."""
    arq = RAIZ / "pautas" / f"longos-{slug}.txt"
    banco = [l.strip() for l in arq.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")] if arq.exists() else []
    usados = {r.get("tema") for d, r in _ler().get(slug, {}).items() if d != dia.isoformat()}
    livres = [t for t in banco if t not in usados]
    if not livres:
        raise ErroFabrica(f"o banco de temas de longo de {slug} acabou (pautas/longos-{slug}.txt)")
    if len(livres) <= 3:
        alertar(f"{slug}: restam {len(livres)} tema(s) de vídeo longo em pautas/longos-{slug}.txt")
    return livres[0]


# ---------- produção e agendamento ----------
def pasta_longo(slug: str, dia: date) -> Path:
    p = config.SAIDA / "longos" / slug / dia.isoformat()
    p.mkdir(parents=True, exist_ok=True)
    return p


def produzir(slug: str, dia: date, tema: str | None = None) -> dict:
    canal = carregar_canal(slug)
    if not canal.get("longo"):
        raise ErroFabrica(f"{slug}.yaml sem o bloco 'longo'")
    pasta, reg = pasta_longo(slug, dia), registro(slug, dia)
    video, arq_meta, arq_rot = pasta / "video.mp4", pasta / "meta.json", pasta / "roteiro.json"
    if video.exists() and arq_meta.exists():  # meta.json só é gravado depois da checagem: o longo veio pronto no artefato
        meta = json.loads(arq_meta.read_text(encoding="utf-8"))
        if arq_rot.exists():  # um quadro parado, segundos: leva uma correção da capa a um longo pronto e ainda não agendado
            capa(pasta, RoteiroLongo.model_validate_json(arq_rot.read_text(encoding="utf-8")), pasta / "capa.jpg")
        print(f"[longo] {slug} {dia}: já pronto, pulando", flush=True)
        return atualizar(slug, dia, status="pronto", titulo=meta["titulo"], duracao=meta["duracao"], minutos=meta.get("minutos"))
    tema = tema or reg.get("tema") or escolher_tema(slug, dia)
    atualizar(slug, dia, tema=tema, status="produzindo")
    print(f"[longo] {slug} {dia}: tema = {tema}", flush=True)
    t0 = time.time()
    if arq_rot.exists():  # roteiro aprovado numa rodada anterior do mesmo dia
        rot = RoteiroLongo.model_validate_json(arq_rot.read_text(encoding="utf-8"))
    else:
        rot = escrever(canal, tema)
        arq_rot.write_text(rot.model_dump_json(indent=1), encoding="utf-8")
    t1 = time.time()
    segs = segmentos(rot, canal, dia)
    with ThreadPoolExecutor(3) as ex:  # só espera o Claude Code: 3 de cada vez
        pranchetas = list(ex.map(lambda s: prancheta(s, pasta / s["id"] / "prancheta.json"), segs))
    t2 = time.time()
    trechos = [render_trecho(s, pr, canal, pasta) for s, pr in zip(segs, pranchetas)]
    plano_fecho = next(i for i, p in enumerate(pranchetas[0].planos) if p.batida > len(rot.abertura))
    corte = max(0.0, trechos[0]["props"]["planos"][plano_fecho]["t"] - 0.03)
    durs = [_dur(t["video"]) for t in trechos]
    juntar(trechos, corte, canal.get("musica"), video)
    problemas, volume = checar(video, sum(durs))
    if problemas:
        raise ErroFabrica("longo reprovado na checagem: " + "; ".join(problemas))
    tem_capa = capa(pasta, rot, pasta / "capa.jpg")
    for t in trechos:  # o artefato guarda só o vídeo final (prancheta, voz e props de cada trecho ficam)
        t["video"].unlink(missing_ok=True)
    t3 = time.time()
    marcas = capitulos(rot, durs, corte)
    minutos = {"roteiro": round((t1 - t0) / 60, 1), "pranchetas": round((t2 - t1) / 60, 1), "render": round((t3 - t2) / 60, 1)}
    meta = {"longo": True, "titulo": rot.titulo, "palavra_chave": rot.palavra_chave, "tags": rot.tags, "hashtags": rot.hashtags,
            "descricao": rot.descricao.strip() + "\n\n" + "\n".join(f"{s // 60}:{s % 60:02d} {n}" for s, n in marcas),
            "fontes": list(dict.fromkeys(f.strip() for c in rot.capitulos for f in c.fontes if f.strip())), "tema": tema,
            "duracao": round(sum(durs), 1), "volume_lufs": volume, "capitulos": marcas, "capa": tem_capa, "minutos": minutos,
            "planos": sum(len(p.planos) for p in pranchetas)}
    arq_meta.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[longo] {slug} {dia}: pronto, {meta['duracao'] / 60:.1f} min, {volume} LUFS, {meta['planos']} planos, minutos {minutos}, \"{rot.titulo}\"", flush=True)
    return atualizar(slug, dia, status="pronto", titulo=rot.titulo, duracao=meta["duracao"], minutos=minutos)


def publicar(slug: str, dia: date, real: bool) -> dict:
    canal, reg, pasta = carregar_canal(slug), registro(slug, dia), pasta_longo(slug, dia)
    if (reg.get("youtube") or {}).get("ok"):
        print(f"[longo] {slug} {dia}: já agendado", flush=True)
        return reg
    video, arq_meta = pasta / "video.mp4", pasta / "meta.json"
    if reg.get("status") != "pronto" or not video.exists() or not arq_meta.exists():
        raise ErroFabrica(f"{slug} {dia}: o longo não está pronto")
    meta = json.loads(arq_meta.read_text(encoding="utf-8"))
    quando, agora = horario_publicacao(dia, canal["longo"].get("horario", "13:00")), datetime.now(timezone.utc)
    if quando < agora + timedelta(minutes=10):  # rodada atrasada: o horário já passou
        quando = (agora + timedelta(minutes=15)).replace(second=0, microsecond=0)
    pode, motivo = pode_publicar(canal, real)
    if not pode:
        print(f"[ensaio] {slug} longo: enviaria \"{meta['titulo']}\" para {quando.isoformat()} ({motivo})", flush=True)
        return {"ensaio": True, "motivo": motivo}
    from . import publicar_youtube

    res = publicar_youtube.enviar(canal, video, meta, quando)
    reg = atualizar(slug, dia, youtube={"ok": True, **res})
    if res["ficou_sem_agendamento"]:
        alertar(f"{slug}: o longo de {dia} subiu sem horário de publicação; confira no Studio")
    if (pasta / "capa.jpg").exists() and not publicar_youtube.enviar_capa(canal, res["id"], pasta / "capa.jpg"):
        alertar(f"{slug}: o longo de {dia} está agendado, mas a miniatura não subiu (o canal precisa da verificação por telefone "
                "para miniatura personalizada); ela está no artefato da rodada, em capa.jpg")
    print(f"[longo] {slug} {dia}: {res}", flush=True)
    return reg


def semanal(slug: str, dia: date, real: bool, tema: str | None = None, conferencia: bool = False) -> None:
    """Produz e agenda o longo da semana. Se ele não sair, avisa (vira issue no GitHub) antes de devolver o erro."""
    reg = registro(slug, dia)
    if (reg.get("youtube") or {}).get("ok"):
        print(f"[longo] {slug} {dia}: já agendado", flush=True)
        return
    if conferencia:
        alertar(f"{slug}: na conferência, o longo de {dia} não estava agendado ({reg.get('status') or 'sem vídeo'}); refazendo")
    try:
        produzir(slug, dia, tema)
        publicar(slug, dia, real)
    except Exception as e:
        alertar(f"{slug}: o longo da semana ({dia}) não saiu: {str(e)[:300]}")
        raise


def avisar_falta(slug: str, hoje: date) -> bool:
    """Para a conferência diária: na véspera e no dia do longo, avisa se ele não está agendado. Só avisa, não produz."""
    cfg = carregar_canal(slug).get("longo")
    for d in (hoje, hoje + timedelta(days=1)):
        if cfg and d.weekday() == int(cfg["dia_semana"]) and not (registro(slug, d).get("youtube") or {}).get("ok"):
            alertar(f"{slug}: o vídeo longo de {d} não está agendado")
            return True
    return False


def cmd(args) -> int:
    from .config import canais_ativos

    canais = [s for s in canais_ativos() if carregar_canal(s).get("longo")] if args.canal == "todos" else [args.canal]
    falhas, hoje = 0, datetime.now(SP).date()
    for slug in canais:
        try:
            dia = date.fromisoformat(args.data) if args.data else proxima_data(carregar_canal(slug), hoje)
            if args.so_data:
                print(dia.isoformat())
                continue
            semanal(slug, dia, args.real, args.tema or None, args.conferir)
        except ErroFabrica as e:
            falhas += 1
            print(f"[ERRO] longo {slug}: {e}", flush=True)
    return 1 if falhas else 0

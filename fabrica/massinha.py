"""Motor massinha (stop motion): desenha a MESMA prancheta da maquete (orbita_fatos.props) como massa de modelar, 15 poses por segundo.
massinha/desenha.mjs (three.js com WebGL sem tela, só processador) monta cada plano; o som, a legenda e a montagem são os da maquete.
Liga por canal: `motor_25d: motor: massinha`. A massa, a luz e a lente vêm da skill claymation (MIT, massinha/claymation/LICENSE).
Peça fora do catálogo entra por props["encomendas"][nome] = {"massinha": código JS} (massinha/PEDIDO-PECA.md) e só roda em caixa fechada."""
from __future__ import annotations

import functools
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import unicodedata
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from . import maquete, oficina
from .config import RAIZ, ErroFabrica
from .orbita_fatos import CoisaFato, PlanoFato, PranchetaFato

PASTA = RAIZ / "massinha"
POSES = RAIZ / "render" / "src" / "orbita" / "poses.ts"
FPS = 30
FPS_POSE = int(os.environ.get("FABRICA_MASSINHA_FPS", 15))  # poses por segundo; 12 é mais barato e mais "quadro a quadro"
PROCESSOS = int(os.environ.get("FABRICA_MASSINHA_PROCESSOS", 0)) or min(4, os.cpu_count() or 1)


CABOS = ("mangueira", "corda", "canudo")  # vivem entre dois pontos (campo `liga`)
LUGARES = ("boca", "nariz", "cabeca", "costas", "patas")
PONTA = re.compile(r"^(?:a\d|\d(?::(?:" + "|".join(LUGARES) + "))?)$")


def _catalogo() -> tuple[str, ...]:
    """nomes que o motor sabe esculpir (lidos dos arquivos)"""
    o, b, e = ((PASTA / n).read_text(encoding="utf-8") for n in ("objetos.js", "bichos.js", "especiais.js"))
    nomes = set(re.findall(r"^    (\w+): \(", o[o.index("  const O = {"):], re.M)) | set(re.findall(r"^  O\.(\w+) = (?!undefined)", o, re.M)) | set(re.findall(r", (moita|arbusto): \(", o))
    nomes |= set(re.findall(r"(\w+): \{ cor:", b[b.index("RACAS = {"):])) | {"corvo", "filhote", "mae_corvo", "passaro", "galinha", "pato", "pombo", "sapo", "peixe", "abelha", "formiga", "aranha", "cao"}
    return tuple(sorted(nomes | set(CABOS) | set(re.findall(r"^    (\w+): \(", e[e.index("  const E = {"):], re.M))))


OBJETOS_3D = _catalogo()
CENARIOS = tuple(re.findall(r"'(\w+)'", re.search(r"export const CENARIOS = \[(.*?)\]", (PASTA / "cenarios.js").read_text(encoding="utf-8")).group(1)))
NATIVOS = frozenset("cachorro gato vaca coelho cavalo ovelha porco rato esquilo galinha pato pombo passaro corvo filhote mae_corvo sapo peixe abelha formiga aranha".split())
BICHOS = "cachorro, gato, cavalo, vaca, ovelha, porco, coelho, rato, esquilo, galinha, pato, pombo, passaro, corvo, sapo, peixe, abelha, formiga, aranha"
CONTEXTO_JUIZ = (
    "Visual deste canal (motor massinha, escolhido por comparação): stop motion de massa de modelar em 15 poses por segundo, com marcas de mão e "
    "movimento em trancos de propósito; um plano por pedaço de fala (1 a 2 s), o número dito pendurado numa placa de massinha e a legenda embaixo. "
    "A superfície que treme de leve entre as poses é o estilo, não defeito. Cobre se cada plano MOSTRA o que a fala diz, se o objeto do assunto está "
    "no quadro 0, se o rosto de quem fala (gente ou bicho) aparece inteiro e se o fim fecha com o objeto do gancho. Não peça emoji, cartela fixa nem "
    "tipo de cena do visual antigo: em 'correcoes', fale de falas, ordem, objetos, enquadramento e do que cada plano deve mostrar.")
NOTA_PRANCHETA = (
    "\nMOTOR MASSINHA (stop motion): este vídeo é esculpido em massa de modelar. Use em 'coisas' e nas mãos só estes objetos: " + ", ".join(OBJETOS_3D) + ". "
    "Outro nome dá erro. Deixe 'desenhos' vazio. O ganho deste visual é ROSTO e SILHUETA: o bicho do assunto é personagem, grande, de rosto inteiro à vista, e reage. "
    f"Bichos: {BICHOS}. A cara vem em 'rotulo': bravo, manso, desconfia, susto, triste, esnobe ou dorme. 'mov' do bicho: 'bebe' e 'come' (abaixa a cabeça até a 'tigela', o 'copo' ou o 'prato' do "
    "mesmo plano, que o motor põe debaixo do focinho), 'lingua' (língua de fora), 'late', 'grita', 'acena' (abana o rabo ou a asa), 'espia', 'corre', 'foge', 'vem', 'pula', 'fica'. "
    "Objeto: 'surge', 'cai', 'cresce', 'vem', 'vira', 'gira', 'balanca', 'treme', 'cruza_dir', 'cruza_esq'; no 'relogio', 'volta' e 'alarme'. 'placa', 'cartaz', 'caixa' e 'livro' escrevem o 'rotulo' (até 12 letras, sem acento). "
    "O quadro é estreito e o motor enquadra sozinho: não mexa em 'zoom', 'mira_x', 'mira_y' nem 'cam_livre'. Dois personagens: um em x 300 e outro em x 780. No máximo 3 coisas por plano. "
    "Tudo pisa no chão ('prof' 0 a 0.4); só sol, lua, nuvem, estrela, coracao e gota ficam no alto. Ave no alto pousa sozinha na cerca, no fio ou no 'mourao'. "
    "Tamanho: com 'tam' 1 o bicho ou objeto tem um terço da altura do quadro 'corpo'; protagonista de 1.4 a 2, coadjuvante de 0.7 a 1. "
    "Quem segura usa 'mao_dir' ou 'mao_esq' com 'segura_frente', 'oferece' ou 'segura_alto'; quem encosta usa 'toca' ('0:lado', '0:segura', '0:abraca'): o motor chega o ator perto e leva a mão até o objeto. "
    "CONTATO: quando a fala diz que algo entra, sai, prende, abraça, segura ou carrega, os dois se ENCOSTAM na tela. Coisa no bicho: 'preso' ('0:boca', '0:nariz', '0:cabeca', '0:costas', '0:patas'). "
    "Cano, sonda, mangueira, coleira, laço e canudo: 'mangueira', 'corda' ou 'canudo' com 'liga' ('0:nariz>1' vai do nariz do bicho até dentro do balde; '0:nariz>a0>1' passa pela mão do ator), com 'enche' para o conteúdo andar por dentro e 'cresce' para ela entrar; "
    "nunca encomende tubo, corda ou cano. Bicho de quatro patas também faz: 'enjoa' (ânsia, não sai nada), 'abraca' (com a coisa em 'preso' '0:patas'), 'segura' (em pé, com a coisa pequena nas patas da frente, 'preso' '0:patas') e 'cava'. "
    "'balde' nasce VAZIO; o rotulo cheio, leite, sujo, papa ou racao diz o que tem dentro, e 'enche' sobe o nível na palavra. "
    "'cheiro' é nuvem verde de fedor que ondula (use para pum, lixo e bafo; nunca 'nuvem'). "
    "RITMO do vídeo de massinha com a maior nota: 23 planos em 28 s; o apresentador em 1 de cada 3 planos, só quando a fala é com quem assiste, e reagindo (medo, culpa, surpresa), nunca explicando; o bicho sozinho ou com outro bicho em mais da metade. "
    "Cada plano é UM acontecimento: alguém faz algo com alguém (foge, acusa, cava, rouba, cochicha, abraça, cai). O apresentador nunca faz o papel do bicho: quem cava, morde, esconde e esquece é o bicho. "
    "Planos 1 e 2 repartem a frase do gancho, no mesmo cenário e com quadros diferentes; o último volta a esse cenário com o apresentador. "
    "O ASSUNTO é o astro: ao lado do apresentador, o bicho ou o objeto da fala fica da altura dele ou maior; nos 6 primeiros segundos pelo menos um plano é só a cara do assunto, em 'medio' ou 'close'. "
    "QUANDO A FALA DIZ QUE ALGO MUDA (enche, aperta, incha, trava, quebra, estoura), a tela mostra a mudança: 'tam' maior a cada aparição, 'cresce', 'treme', outro 'rotulo' de humor ou uma 2ª peça do estado final. O mesmo objeto igual em 3 planos é erro. "
    "O QUE É PLANTADO VOLTA IGUAL: o objeto que o apresentador mostra no começo (balde, chave, caixa) é o mesmo nome de 'coisas' na recompensa; nunca outro parecido nem embutido numa encomenda. "
    "Quem segura algo no alto segura ao lado do gorro, nunca na frente dos olhos. "
    "Quadro 'medio' e 'close' mostram a cara (de quem fala ou do bicho); 'geral' só para o lugar ou a ação larga. Não repita fundo e quadro em planos seguidos, nem a mesma pose. "
    "Todo número dito na fala entra em 'numero' no plano em que é dito, com até 12 letras (a placa é pendurada no alto). O juiz olha sem som: em cada plano a tela mostra o que a fala diz naquele instante, "
    "a coisa citada muda de estado NA palavra e a mão do apresentador faz alguma coisa. No último plano ele toca o objeto do gancho.\n")


NOTA_ROTEIRO = (
    "Este vídeo é stop motion de massinha: o que segura é ver o bicho (ou a coisa do assunto, com cara) passando por algo. Isso muda a história, não o esquema: siga os tipos de cena e os campos pedidos, com 'palavra_chave' preenchida, e no fim repita uma palavra do gancho. Conte como uma historinha com quem quer o quê, o que dá errado e a virada, mesmo quando a estrutura do dia é lista ou contagem. O 'you' é sempre quem assiste (o menino do vídeo), nunca o bicho: 'you' entra no gancho ou na 2ª frase e no fim, e a história do meio é do bicho. "
    "Cada frase tem de virar uma imagem concreta que dá para esculpir e que ACONTECE na tela (alguém faz, algo cresce, trava, cai, foge); órgão, válvula e processo por dentro do corpo em no máximo 2 frases, sempre com uma comparação que se vê. "
    "O bicho sabe: comer, beber, correr, fugir, gritar, cavar, segurar e abraçar coisas, ter ânsia, espiar, dormir, levar coisa na boca, na cabeça ou nas costas, e ficar bravo, triste, assustado ou desconfiado; a imagem do título e a da virada têm de ser uma dessas ações, com objetos que uma criança reconhece. O bicho do assunto aparece em mais da metade das frases. Não anuncie lista ('three weird things follow', 'watch this'): entre direto na primeira. O objeto plantado no começo volta no fim.")
ETAPA_PRANCHETA = (
    "\n\nETAPA PRANCHETA: nada foi renderizado. Você vê um quadro parado por plano, na ordem, com o trecho da fala. A nota é a chance de o vídeo pronto, com este roteiro e estes planos, segurar o público até o fim, na mesma régua do vídeo pronto. "
    "Não cobre movimento, som nem o texto do roteiro. Em 'problemas' diga o plano e o que falta para a imagem contar o trecho sem som: assunto pequeno ou tapado, coisa que não muda quando a fala diz que muda, objeto trocado entre planos, "
    "planos seguidos com a mesma composição, quadro 0 fraco. Em 'correcoes', diga plano a plano o que mostrar, com objetos simples de esculpir.")


class CoisaMassa(CoisaFato):
    mov: Literal["fica", "surge", "cai", "voa_camera", "gira", "flutua", "cruza_dir", "cruza_esq", "sobe", "cresce", "treme", "balanca", "chove", "vem", "vira", "volta", "alarme",  # type: ignore[assignment]
                 "bebe", "come", "lingua", "late", "grita", "acena", "espia", "corre", "foge", "pula", "boceja", "de_costas", "ataca", "pousa", "mostra", "ergue", "bate", "aponta", "cochicha", "rasante",
                 "acende", "enche", "abre", "decola", "xinga", "aula", "acusa", "grava", "enjoa", "abraca", "segura", "cava"] = Field("fica", description="O que o objeto ou o bicho faz (lista na nota do motor).")
    preso: str = Field("", description="Coisa presa num bicho do mesmo plano, anda com ele: '0:boca' = na boca do 1º item de 'coisas'. Lugares: boca, nariz, cabeca, costas, patas (no chão entre as patas da frente, ou nas mãos se ele 'segura'). Vazio = solta.")
    liga: str = Field("", description="Só para mangueira, corda e canudo: os pontos que ela liga, em ordem: '0:nariz>1' = do nariz do 1º item até dentro do 2º; 'a0' = a mão do 1º ator ('0:nariz>a0>1' passa pela mão dele).")


class PlanoMassa(PlanoFato):
    coisas: list[CoisaMassa] = Field(default=[], max_length=7)  # type: ignore[assignment]


class PranchetaMassa(PranchetaFato):
    planos: list[PlanoMassa] = Field(min_length=12, max_length=34)  # type: ignore[assignment]


class PranchetaMassaEncomenda(PranchetaMassa):
    """a da massinha com `encomendas: true`: os movimentos dela mais o pedido de objeto novo"""
    encomendas: list[oficina.Encomenda] = Field(default=[], max_length=4, description="Objetos novos do assunto, que não existem na lista nem nas peças prontas. Vazio é o normal.")


ESQUEMA, ESQUEMA_ENCOMENDA = PranchetaMassa, PranchetaMassaEncomenda


def catalogo(canal: dict) -> tuple[str, ...]:
    """os objetos da casa e, com `encomendas: true`, as peças de massinha que a oficina já guardou"""
    return OBJETOS_3D if not canal or not oficina.ligada(canal) else tuple(sorted({*OBJETOS_3D, *oficina.estante("massinha")}))


def _palavras(t: str) -> set[str]:
    t = "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))
    return set(re.findall(r"[a-z]{4,}", t.replace("_", " ")))


def _ligacoes(n: int, p) -> list[str]:
    """o que está preso num bicho ou liga dois pontos aponta para algo que existe no plano"""
    e, bicho = [], lambda k: k < len(p.coisas) and p.coisas[k].obj in NATIVOS
    for i, c in enumerate(p.coisas):
        if preso := getattr(c, "preso", ""):
            m = re.fullmatch(r"(\d):(" + "|".join(LUGARES) + ")", preso)
            if not m or not bicho(int(m[1])) or int(m[1]) == i:
                e.append(f"plano {n}: 'preso' de '{c.obj}' é 'K:lugar', com K = posição de um bicho em 'coisas' (0 é o primeiro) e lugar entre {', '.join(LUGARES)}")
        liga = getattr(c, "liga", "")
        if c.obj in CABOS or liga:
            pts = [x.strip() for x in liga.split(">")] if liga else []
            ok = c.obj in CABOS and 2 <= len(pts) <= 3 and all(PONTA.match(x) and (int(x[1]) < len(p.atores) if x[0] == "a" else int(x[0]) < len(p.coisas) and p.coisas[int(x[0])].obj not in CABOS and (":" not in x or bicho(int(x[0])))) for x in pts)
            if not ok:
                e.append(f"plano {n}: '{c.obj}' " + ("precisa de 'liga' com 2 ou 3 pontos do plano, como '0:nariz>1' ou '0:boca>a0'" if c.obj in CABOS else "não usa 'liga' (só mangueira, corda e canudo)"))
    for i, a in enumerate(p.atores):
        for m in (getattr(a, "mao_dir", ""), getattr(a, "mao_esq", "")):
            if m in CABOS:
                e.append(f"plano {n}: '{m}' não vai na mão; ponha em 'coisas' com 'liga' chegando no ator, como '0:nariz>a{i}'")
    return e


def dispensa(erro: str, pr) -> bool:
    """regra herdada da maquete que atrapalha a massinha: lá o apresentador é a cara do canal; aqui o astro é o bicho.
    No vídeo de maior nota ele aparece em 1 de cada 3 planos, e a prancheta gastava tentativas (e uso do Claude) com contas de pose e câmera."""
    if re.search(r"usam a profundidade do cenário|falta alguém andando pelo cenário|câmera 'aproxima' em|poses do dia|câmera do dia", erro):
        return True
    if m := re.search(r"o apresentador some em (\d+) de (\d+)", erro):
        return int(m[1]) <= .72 * int(m[2])
    if m := re.search(r"usa a pose '\w+' em (\d+) planos", erro):
        return int(m[1]) <= 5
    if m := re.match(r"plano (\d+): '(\w+)' (?:fica parado no ar|fica na frente do apresentador|fica pequeno ou escondido|sai cortado na borda)", re.sub(r"\(tam [\d.]+\) em x \d+ ", "", erro)):
        return m[2] in CABOS or any(c.obj == m[2] and c.preso for c in pr.planos[int(m[1]) - 1].coisas if hasattr(c, "preso"))
    return False


def folhas(info: list[dict], pasta: Path) -> tuple[Path, list[str], str] | None:
    """os quadros parados em folhas de 12, para quem monta a prancheta olhar gastando pouco"""
    arqs = [pasta / q["arquivo"] for q in info]
    if not arqs or not all(a.exists() for a in arqs):
        return None
    raiz = pasta.parent / "folhas"  # uma pasta por leitura: a de `parados` é apagada na leitura seguinte
    destino = raiz / str(len(list(raiz.glob("*"))) + 1)
    destino.mkdir(parents=True)
    nomes = []
    for k in range(0, len(arqs), 12):
        lote, nome = arqs[k:k + 12], f"folha-{info[k]['plano']:02d}-a-{info[min(k + 11, len(info) - 1)]['plano']:02d}.jpg"
        ent = [x for a in lote for x in ("-i", str(a))]
        pre = ";".join(f"[{i}:v]scale=270:480,setsar=1[v{i}]" for i in range(len(lote)))
        cols = min(4, len(lote))
        lay = "|".join(f"{(i % cols) * 270}_{(i // cols) * 480}" for i in range(len(lote)))
        fim = f";{''.join(f'[v{i}]' for i in range(len(lote)))}xstack=inputs={len(lote)}:layout={lay}:fill=white" if len(lote) > 1 else ";[v0]null"
        r = subprocess.run(["ffmpeg", "-y", "-v", "error", *ent, "-filter_complex", pre + fim, "-frames:v", "1", str(destino.resolve() / nome)], capture_output=True)
        if r.returncode:
            return None
        nomes.append(nome)
    return destino, nomes, "um quadro parado por plano, na ordem, da esquerda para a direita e de cima para baixo, 4 por linha"


def regras(pr, canal: dict) -> list[str]:
    """regras da prancheta só da massinha: o que o juiz cobrou no 1º ensaio automático e vale para qualquer vídeo"""
    erros, P = [], pr.planos
    for n, p in enumerate(P, 1):
        erros += _ligacoes(n, p)
    soltos = {c.obj for p in P for c in p.coisas} | {m for p in P for a in p.atores for m in (a.mao_esq, a.mao_dir) if m}
    encs = {e.nome: e for e in getattr(pr, "encomendas", [])}
    guardadas = {n: d["descricao"] for n, d in oficina.estante("massinha").items()} if oficina.ligada(canal) else {}
    for n in sorted(soltos & ({*encs, *guardadas})):
        nome, tudo = _palavras(n), _palavras(n) | _palavras(encs[n].descricao if n in encs else guardadas[n])
        if b := sorted(nome & NATIVOS):
            erros.append(f"'{n}': o bicho '{b[0]}' já existe na casa, com rosto e movimento; use '{b[0]}' em 'coisas' e encomende só a outra parte, sem o bicho")
        elif r := sorted(o for o in soltos - {n} if o in OBJETOS_3D and o not in NATIVOS and len(o) > 3 and o in tudo):
            erros.append(f"'{n}' traz '{r[0]}' dentro, e '{r[0]}' também aparece solto: o público vê dois diferentes. Encomende sem ele e ponha '{r[0]}' ao lado")
    vezes: dict[str, list] = {}
    for p in P:
        for c in p.coisas:
            if c.obj in encs or c.obj in guardadas: vezes.setdefault(c.obj, []).append(c)
    for n, l in sorted(vezes.items()):
        if len(l) >= 3 and max(c.tam for c in l) < 1.25 * min(c.tam for c in l) and len({c.mov for c in l}) < 3:
            erros.append(f"'{n}' aparece {len(l)} vezes do mesmo jeito; faça mudar com a fala: 'tam' que cresce a cada aparição (pelo menos 1.3x do menor para o maior), 'cresce', 'treme' ou outra peça para o estado final")
    return erros


# ---------- peça encomendada: o texto passa por uma peneira e a execução é sempre em caixa fechada
_LIVRES = set("kit THREE Group sd op piece clay bead eye Math const let for of return new if else true false null add position rotation scale set setScalar x y z clone forEach map flatMap keys Array fill length push concat slice "
              "seed detail dents lumps flats floor material shine scale paint ao sin cos PI sqrt abs min max pow hypot atan2 floor round sign children visible translateX translateY translateZ rotateX rotateY rotateZ "
              "sphere ellipsoid capsule box cylinder torus cone drop coil spiral union blend carve intersect skin inflate move squash userData castShadow receiveShadow Mesh SphereGeometry CylinderGeometry BoxGeometry TorusGeometry pupil pupilSize white gloss".split())


def peneira(codigo: str) -> list[str]:
    """Recusa pelo texto: só o kit, Math, números e nomes declarados na própria peça. Vazio = passou."""
    erros = []
    if len(codigo) > 9000:
        erros.append(f"{len(codigo)} letras de código; o máximo é 9000")
    sem = re.sub(r"//[^\n]*|/\*.*?\*/", " ", codigo, flags=re.S)
    if not re.match(r"\s*\(\s*kit\s*\)\s*=>", sem):
        erros.append("o código tem de ser uma função (kit) => { ... }")
    if re.search(r"""['"`\\]""", sem):
        erros.append("sem aspas, crases nem barra invertida")
    if re.search(r"[!+~]\s*\[|\[\s*\]\s*\[|=>\s*\w+\s*\[\s*\[", sem) or re.search(r"\b(while|do|function|class|async|await|import|require|eval|Function|this|with|yield|get|constructor|prototype|__proto__)\b", sem):
        erros.append("construção proibida (laço aberto, função nomeada, classe, import ou acesso disfarçado)")
    sem = sem.replace("...", " ")
    corpo = re.sub(r"\b0x[0-9a-fA-F]+\b|\b\d[\d_]*(?:\.\d+)?(?:e-?\d+)?\b|(?<=\.)\d+", " 0 ", sem)
    donos = set()
    for grupo in re.findall(r"(?:const|let)\s+([^;]*?)(?:=(?!>)|\bof\b)", corpo) + re.findall(r"\(([^()]*)\)\s*=>", corpo) + re.findall(r",\s*(\w+)\s*=(?![=>])", corpo):
        donos |= set(re.findall(r"[A-Za-z_$][\w$]*", grupo))
    donos |= set(re.findall(r"(\w+)\s*=>", corpo))
    fora = sorted({n for n in re.findall(r"(?<!\.)\b[A-Za-z_$][\w$]*", corpo) if n not in donos and n not in _LIVRES} | {n for n in re.findall(r"\.\s*([A-Za-z_$][\w$]*)", corpo) if n not in _LIVRES})
    if fora:
        erros.append("nomes que não são do kit: " + ", ".join(fora[:8]))
    return erros


@functools.lru_cache(maxsize=1)
def _fecha() -> bool:
    """esta máquina consegue mesmo fechar a caixa? (root sem permissão de namespace, ou sudo com senha, não consegue)"""
    try:
        return os.name != "nt" and subprocess.run(["bash", str(PASTA / "isolado.sh"), "--testa"], capture_output=True, stdin=subprocess.DEVNULL, timeout=20, env=_amb()).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def _isola() -> list[str]:
    """prefixo que roda em caixa fechada; erro claro se a máquina não deixa. Código de peça nunca roda fora dela"""
    if not _fecha():
        raise ErroFabrica("motor massinha: peça encomendada só roda em caixa fechada (Linux com root, ou sudo sem senha, e unshare); esta máquina não deixa")
    return ["bash", str(PASTA / "isolado.sh")]


def pode_encomendar() -> None:
    _pronto(); _isola()


def conferir_peca(codigo: str) -> dict:
    """{ok, erros, largura, altura, ...}: peneira do texto e montagem isolada, sem rede e sem ambiente"""
    if erros := peneira(codigo):
        return {"ok": False, "erros": erros}
    caixa = _isola()
    with tempfile.TemporaryDirectory(prefix="massinha-") as t:
        (Path(t) / "e.json").write_text(json.dumps({"codigo": codigo}), encoding="utf-8")
        r = subprocess.run([*caixa, t, "peca.mjs", "e.json"], capture_output=True, text=True, env=_amb() | {"LIMITE": "60"})
    if r.returncode in (137, -9):
        return {"ok": False, "erros": ["a peça passou de 60 s para montar: laço sem fim ou detail alto demais"]}
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (json.JSONDecodeError, IndexError):
        return {"ok": False, "erros": ["a peça não rodou: " + r.stderr[-300:]]}


# ---------- encomenda pela oficina (fabrica/oficina.py manda no fluxo: tentativas, estante e reprovação)
SISTEMA_PECA = ("Você é escultor de massinha em código. Escreve UMA função JavaScript curta que monta um objeto com formas simples e gordas. "
                "O que conta: reconhecer o objeto em 1 segundo, na tela do celular, sem ler nada. Antes de escrever, pense nas 3 a 5 massas grandes da silhueta, "
                "calcule as posições e confira que cada peça entra na vizinha e cabe nos próprios limites. Responda só no esquema pedido.")
NOTA_ENCOMENDA = (
    "ENCOMENDA DE OBJETO: se o objeto ou o bicho DO ASSUNTO não existe na lista acima nem nas peças prontas abaixo, declare em 'encomendas' (até 4) e use o nome em 'coisas' ou nas mãos. "
    "Só para o que a fala cita e ninguém reconheceria trocado por outro da lista; cenário, enfeite e o que já existe não se encomenda (demora e pode falhar). Prefira 1 ou 2, e use cada uma em vários planos. "
    "Bicho da lista nunca se encomenda, nem junto com outra coisa (cavalo com mangueira): use o bicho da casa, que tem rosto, humor e movimento, e encomende só a outra parte. Uma encomenda é um objeto só: não descreva dentro dela outro objeto que também aparece solto no vídeo. "
    "A descrição diz o que faz reconhecer; 'tamanho_cm' é o de verdade (dá a proporção), visto de frente. Na cena vale 'tam' como nos outros: tam 1 = um terço da altura do quadro 'corpo', não importa o tamanho real. "
    "Peça de massinha é inteira: deixe 'mexe' vazio; se tem olhos, ela pisca, olha e respira sozinha. Aceita 'mov' fica, surge, cai, vem, vira, gira, treme, balanca, flutua, cresce, sobe, cruza_* e voa_camera; 'rumo' vira a peça (0 = de frente, 90 = de lado); "
    "'toca' só '0:lado', '0:segura' ou '0:abraca'. Não leva 'rotulo' nem 'estrago'. Se o juiz achou uma encomenda feia, declare de novo o mesmo nome com a descrição corrigida.\n")


class CodigoPeca(BaseModel):
    codigo: str = Field(description="Só a função JavaScript (kit) => { ... }, sem cerca de markdown.")


def alvo(enc: oficina.Encomenda) -> tuple[float, float, float]:
    """largura, altura e fundo da peça em massinha: o maior lado do tamanho de verdade vira 1; nada mais fino que .12, senão a massa some"""
    l, f, a = enc.tamanho_cm; k = 1 / max(l, f, a, 1e-6)
    return tuple(round(max(.12, v * k), 2) for v in (l, a, f))  # type: ignore[return-value]


def pedido_peca(enc: oficina.Encomenda, erro: str = "", anterior: str = "") -> str:
    l, a, f = alvo(enc)
    return ((PASTA / "PEDIDO-PECA.md").read_text(encoding="utf-8").strip()
            + f"""

# A encomenda: {enc.nome}

O que tem de aparecer: {enc.descricao}
Tamanho de verdade: {enc.tamanho_cm[0]:g} cm de largura, {enc.tamanho_cm[2]:g} de altura, {enc.tamanho_cm[1]:g} de fundo.
Caixa da peça (o maior lado vira 1; a medida é conferida, com folga de 1/3 em cada lado):
x de {-l / 2:.2f} a {l / 2:.2f}, y de 0 a {a:.2f}, z de {-f / 2:.2f} a {f / 2:.2f} (+z é a frente, virada para a câmera).
""" + (f"\n# Sua versão anterior\n\n{anterior}\n\nELA FOI RECUSADA. Conserte isto e mantenha o que estava bom:\n{erro}\n" if erro else ""))


def confere_medidas(m: dict, enc: oficina.Encomenda) -> list[str]:
    """o que a montagem mediu contra o tamanho pedido; vazio = passou"""
    erros, quer, tem = list(m.get("erros") or []), alvo(enc), [m.get(k, 0) for k in ("largura", "altura", "fundo")]
    if not m.get("pecas"):
        return erros or ["nenhuma peça"]
    if m["pecas"] < 3: erros.append(f"só {m['pecas']} peças; o mínimo é 3")
    if m["cores"] < 2: erros.append("uma cor só: não lê; use de 2 a 6")
    k = max(quer) / max(tem)
    for nome, t, w in zip(("largura (x)", "altura (y)", "fundo (z)"), tem, quer):
        if not w * .66 - .04 <= t * k <= w * 1.5 + .08:
            erros.append(f"{nome} = {t * k:.2f} na proporção; o pedido é {w:.2f} (peça medida: {tem[0]:.2f} de largura, {tem[1]:.2f} de altura, {tem[2]:.2f} de fundo)")
    return erros


def conferir_encomenda(enc: oficina.Encomenda, codigo: str) -> dict:
    """código da IA -> peça aprovada, pronta para guardar em estado/objetos/massinha. Levanta ErroFabrica com o que consertar"""
    m = conferir_peca(codigo)
    if erros := confere_medidas(m, enc):
        raise ErroFabrica("; ".join(erros[:8]))
    return {**enc.model_dump(), "motor": "massinha", "criada": str(date.today()), "medidas": {"pecas": m["pecas"], "tri": m["triangulos"], "largura": m["largura"], "altura": m["altura"], "fundo": m["fundo"]}, "codigo": codigo}


# ---------- desenho
def _amb() -> dict[str, str]:
    """só o que o node precisa: nenhum segredo da fábrica chega ao desenho"""
    return {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "LANG", "TMPDIR", "MASSINHA_MSAA")}


def _pronto() -> None:
    if not shutil.which("node"):
        raise ErroFabrica("motor massinha: falta o Node 22")
    if not (PASTA / "node_modules" / "gl" / "build" / "Release" / "webgl.node").exists():
        raise ErroFabrica("motor massinha: rode massinha/prepara.sh (three e WebGL sem tela)")


def _encomendas(props: dict) -> dict[str, str]:
    e = {n: (c if isinstance(c, str) else c.get("massinha") or c.get("js")) for n, c in (props.get("encomendas") or {}).items()}
    e = {n: c for n, c in e.items() if c}
    for n, c in e.items():
        if ruim := peneira(c):
            raise ErroFabrica(f"motor massinha: a peça encomendada '{n}' não passou: {'; '.join(ruim)}")
    return e


def _desenha(props: dict, trab: Path, tarefas: list[dict], largura: int, altura: int, confere: bool = False, msaa: int | None = None) -> list[dict]:
    """tarefas: [{plano, tempos, saida (relativa a trab)}]. Reparte entre PROCESSOS e devolve a resposta de cada plano, na ordem."""
    _pronto(); trab.mkdir(parents=True, exist_ok=True)
    enc = _encomendas(props); pre = _isola() if enc else []
    n = max(1, min(PROCESSOS, len(tarefas)))
    casas = [trab / f"caixa{k}" if pre else trab for k in range(n)]  # cada caixa fechada tem a pasta dela; o que ela desenha volta no fim
    for c in dict.fromkeys(casas):
        if pre: shutil.rmtree(c, ignore_errors=True)
        c.mkdir(exist_ok=True); shutil.copy(POSES, c / "poses.ts")
        (c / "props.json").write_text(json.dumps({**props, "encomendas": enc}, ensure_ascii=False), encoding="utf-8")
    filas: list[list[dict]] = [[] for _ in range(n)]
    for t in sorted(tarefas, key=lambda t: -len(t["tempos"])):
        min(filas, key=lambda f: sum(len(x["tempos"]) + 1 for x in f)).append(t)
    amb = _amb() | {"LIMITE": "7000"} | ({"MASSINHA_MSAA": str(msaa)} if msaa is not None and "MASSINHA_MSAA" not in os.environ else {})
    abertos = []
    for k, f in enumerate(filas):
        (casas[k] / f"tarefa{k}.json").write_text(json.dumps({"props": "props.json", "poses": "poses.ts", "largura": largura, "altura": altura, "tarefas": f, "confere": confere}), encoding="utf-8")
        cmd = [*pre, str(casas[k]), "desenha.mjs", f"tarefa{k}.json"] if pre else ["node", str(PASTA / "desenha.mjs"), f"tarefa{k}.json"]
        saida = open(trab / f"saida{k}.txt", "w+", encoding="utf-8"); erro = open(trab / f"erro{k}.txt", "w+", encoding="utf-8")
        abertos.append((subprocess.Popen(cmd, cwd=trab, stdout=saida, stderr=erro, env=amb), saida, erro))
    ret, falhas = [], []
    for p, s, e in abertos:
        try:
            cod = p.wait(timeout=7200)
        except subprocess.TimeoutExpired:
            p.kill(); cod = -9
        s.seek(0); e.seek(0); linhas = [json.loads(x) for x in s.read().splitlines() if x.startswith("{")]
        falhas += [f"plano {x['plano'] + 1}: {x['erro']}" for x in linhas if not x["ok"]]
        if cod != 0 and not falhas:
            falhas.append(f"o desenho parou (código {cod}): {e.read()[-300:]}")
        ret += [x for x in linhas if x["ok"]]; s.close(); e.close()
    for c in casas if pre else ():
        for a in [x for x in c.rglob("*.png") if x.is_file() and not x.is_symlink()]:
            d = trab / a.relative_to(c); d.parent.mkdir(parents=True, exist_ok=True); os.replace(a, d)
        shutil.rmtree(c, ignore_errors=True)
    if falhas:
        raise ErroFabrica("motor massinha: " + "; ".join(falhas[:4])[:900])
    return sorted(ret, key=lambda x: x["plano"])


def _frase(q: dict) -> str:
    return f"plano {q['plano']}: {q['o']}"


def conferir(props: dict, pasta: Path) -> list[dict]:
    """Só a conferência, sem desenhar (segundos): pé no apoio, coisa flutuando, mão que não toca, rosto cortado ou tapado, coisa fora do quadro, texto cortado."""
    r = _desenha(props, Path(pasta).resolve() / "massinha", [{"plano": i, "tempos": [], "saida": None} for i in range(len(props["planos"]))], 270, 480, confere=True)
    enc = props.get("encomendas") or {}
    return [q for x in r for q in [*(q for q in x["problemas"] if q["tipo"] != "ajuste"), *_tamanhos(props["planos"][x["plano"]], x["plano"] + 1, x.get("ocupa"), enc)]]


def parados(props: dict, pasta: Path, maximo: int = 16) -> list[dict]:
    """Um quadro parado por plano, como a maquete, em pasta/juiz-prancheta. O que a conferência achou vai em 'conferencia' do plano."""
    P, trab = props["planos"], Path(pasta).resolve() / "massinha"
    escolhidos = sorted({round(k * (len(P) - 1) / max(1, min(maximo, len(P)) - 1)) for k in range(min(maximo, len(P)))})
    shutil.rmtree(trab / "parados", ignore_errors=True)
    saida = Path(pasta).resolve() / "juiz-prancheta"; shutil.rmtree(saida, ignore_errors=True); saida.mkdir(parents=True)
    quando = {i: 0.0 if i == 0 else round(P[i]["d"] * .6 * FPS_POSE) / FPS_POSE for i in escolhidos}
    feitos = {x["plano"]: x for x in _desenha(props, trab, [{"plano": i, "tempos": [quando[i]], "saida": f"parados/{i:02d}.png"} for i in escolhidos], 540, 960, confere=True, msaa=4)}
    info = []
    for i in escolhidos:
        pl, t = P[i], P[i]["t"] + quando[i]
        nome = f"p{i + 1:02d}-{t:05.1f}s.jpg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(trab / "parados" / f"{i:02d}.png"), "-q:v", "3", str(saida / nome)], check=True)
        q = {"arquivo": nome, "plano": i + 1, "t": round(t, 1), "trecho": pl.get("trecho", ""), "quadro": pl.get("quadro", ""), "fundo": pl.get("fundo", ""), "numero": (pl.get("numero") or {}).get("texto", "")}
        if ruins := [x for x in feitos[i]["problemas"] if x["tipo"] != "ajuste"] + _tamanhos(pl, i + 1, feitos[i].get("ocupa"), props.get("encomendas") or {}):
            q["conferencia"] = "; ".join(x["o"] for x in ruins)
            print("[massinha] " + "; ".join(map(_frase, ruins)), flush=True)
        info.append(q)
    return info


LEGENDA = (.752, .812)  # faixa da legenda na altura do quadro (centro em 1500 de 1920)
ASSUNTO_MIN = {"corpo": .5, "medio": .5, "geral": .4}  # o assunto perto de quem apresenta: fração da altura dele (medida no piloto do corvo: .5 a .9)


def _tamanhos(plano: dict, n: int, ocupa: dict | None, encomendas: dict) -> list[dict]:
    """assunto miúdo ao lado do apresentador (ou sozinho) e legenda em cima da cara do bicho: os dois pontos que o juiz mais cobrou no 1º ensaio"""
    o, erros = ocupa or {}, []
    vivas = {c["obj"] for c in plano.get("coisas") or [] if (c["obj"] in NATIVOS or c["obj"] in encomendas) and not c.get("atras") and not c.get("preso") and (c.get("prof") or 0) < .5
             and c.get("mov") not in ("foge", "decola", "cruza_dir", "cruza_esq", "rasante", "voa_camera", "chove", "cresce", "surge", "vem")}
    tams = [(max(c["y1"] - c["y0"], (c["x1"] - c["x0"]) * .5625), c["n"]) for c in o.get("coisas", []) if c["n"] in vivas]
    if tams:
        maior, nome = max(tams); atores = [c["y1"] - c["y0"] for c in o.get("cabecas", [])]
        if atores and plano.get("quadro") in ASSUNTO_MIN and maior < ASSUNTO_MIN[plano["quadro"]] * max(atores):
            erros.append({"plano": n, "tipo": "assunto_pequeno", "o": f"'{nome}' é o assunto e tem só {maior / max(atores):.0%} da altura de quem apresenta; aumente o 'tam' dele em {ASSUNTO_MIN[plano['quadro']] * max(atores) / maior * 1.25:.1f}x ou tire o apresentador do plano"})
        elif not atores and maior < .3:
            erros.append({"plano": n, "tipo": "assunto_pequeno", "o": f"'{nome}' está sozinho e ocupa só {maior:.0%} da altura do quadro; aumente o 'tam' ou use quadro 'medio'"})
    for r in o.get("rostos", []):
        cobre = min(r["y1"], LEGENDA[1]) - max(r["y0"], LEGENDA[0])
        if r["n"] in vivas and cobre > .35 * (r["y1"] - r["y0"]):
            erros.append({"plano": n, "tipo": "legenda_no_rosto", "o": f"a legenda passa em cima dos olhos de '{r['n']}'; aumente o 'tam' dele, traga para mais perto ('prof' menor) ou use quadro 'medio'"})
    return erros


def _marca(props: dict, i: int) -> str:
    """o que muda o desenho do plano i: ele mesmo, o elenco, a boca e o motor. Igual = reaproveita as poses da volta anterior"""
    p = props["planos"][i]
    motor = hashlib.sha256(b"".join(f.read_bytes() for f in sorted(PASTA.glob("*.*js")))).hexdigest()
    boca = (props.get("boca") or [])[int(p["t"] * 30):int((p["t"] + p["d"]) * 30) + 2]
    return hashlib.sha256(json.dumps([motor, i == 0, {k: v for k, v in p.items() if k not in ("trecho", "sons", "legenda_y", "t")}, props.get("elenco"), boca, props.get("encomendas"), bool(props.get("gancho")), FPS_POSE], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def renderizar(props: dict, wav: Path, destino: Path, rascunho: bool = False) -> Path:
    """Devolve o MP4 final (1080x1920, 30 fps, poses em 15, som em -14 LUFS). rascunho: só os 3 primeiros segundos."""
    destino = Path(destino).resolve(); pasta = destino.parent; trab = pasta / "massinha"
    if props.get("largo"):
        raise ErroFabrica("motor massinha: só faz vídeo em pé")
    if rascunho:
        props = {**props, "duracao": min(3.0, props["duracao"])}
        props["planos"] = [{**p, "d": min(p["d"], props["duracao"] - p["t"])} for p in props["planos"] if p["t"] < props["duracao"] - .02]
    P = props["planos"]; pastas = [trab / "poses" / _marca(props, i) for i in range(len(P))]
    for velha in (trab / "poses").glob("*") if (trab / "poses").exists() else ():
        if velha not in pastas:
            shutil.rmtree(velha, ignore_errors=True)
    poses = [max(1, int(-(-p["d"] * FPS_POSE // 1)) + 1) for p in P]
    falta = [i for i in range(len(P)) if len(list(pastas[i].glob("*.png"))) < poses[i]]
    if falta:
        _desenha(props, trab, [{"plano": i, "tempos": [k / FPS_POSE for k in range(poses[i])], "saida": f"poses/{pastas[i].name}/%03d.png"} for i in falta], 1080, 1920)
    (destino.with_name("props.json")).write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")
    shutil.rmtree(trab / "q", ignore_errors=True); (trab / "q").mkdir()
    n = max(1, round(props["duracao"] * FPS))
    for f in range(n):
        t = f / FPS; i = max((k for k, p in enumerate(P) if p["t"] <= t + 1e-3), default=0)
        os.symlink(pastas[i] / f"{min(poses[i] - 1, int((t - P[i]['t'] + 1e-3) * FPS_POSE)):03d}.png", trab / "q" / f"{f:05d}.png")
    (trab / "leg.ass").write_text(maquete.legenda_ass(props, [p.get("legenda_y") or 1500 for p in P]), encoding="utf-8")
    (trab / "fontes").mkdir(exist_ok=True); shutil.copy(maquete.PASTA / "fontes" / "Poppins-Black.ttf", trab / "fontes")
    maquete._som(props, wav, trab / "mix.wav")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", "q/%05d.png", "-i", "mix.wav", "-filter_complex",
                        "[0:v]format=yuv444p,setsar=1,ass=leg.ass:fontsdir=fontes,format=yuv420p[v]", "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "22", "-preset", "medium",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{props['duracao']:.3f}", str(destino)], cwd=trab, capture_output=True, text=True)
    if r.returncode != 0:
        raise ErroFabrica("motor massinha: a montagem falhou: " + r.stderr[-500:])
    shutil.rmtree(trab / "q", ignore_errors=True)
    return destino

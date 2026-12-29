"""Julgar o vídeo pronto: o Claude Code olha quadros de verdade do MP4 e dá nota com as skills de julgamento.

É o passo "julgar e identificar" do ciclo fazer → julgar → identificar → melhorar (até 3 voltas).
O código já reprovou o que tem regra (duração, cortes, tela preta, quadro congelado, volume);
o juiz só entra no que pede olho: o gancho prende? a tela muda o tempo todo? dá vontade de rever?

29/12: o juiz tem versões (fabrica/juiz_regras.json). INSTRUCOES é a v1 e não muda; cada versão nova soma poucas regras
curtas a ela e só entra depois de provar, em vídeos já publicados, que acerta melhor (fabrica/juiz_aprende.py).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
from pathlib import Path

from pydantic import BaseModel, Field, ValidationError

from . import skills
from .config import ErroFabrica

QUADROS = 12
REGRAS = Path(__file__).with_name("juiz_regras.json")
NOTA_APROVA = float(os.environ.get("FABRICA_NOTA_JUIZ", "8.5"))


class Veredito(BaseModel):
    nota: float = Field(ge=0, le=10, description="0 a 10: chance de segurar o público do canal até o fim.")
    problemas: list[str] = Field(description="Cada problema visto, com o segundo e o quadro (ex.: '12 s: texto cobre o objeto').")
    correcoes: str = Field(description="O que mudar no roteiro na próxima volta, em instruções curtas e concretas.")
    erro_de_fato: bool = Field(description="true só se uma fala ou texto afirma algo concreto que é falso.")
    erro_de_fato_qual: str = Field(default="", description="A afirmação falsa e o correto, se houver.")
    parar: float | None = Field(default=None, ge=0, le=10, description="Degrau 1 (0-3 s): para o dedo de quem vê mudo?")
    segurar: float | None = Field(default=None, ge=0, le=10, description="Degrau 2: segura até o fim (ritmo, 1 ideia)?")
    angulo: float | None = Field(default=None, ge=0, le=10, description="Degrau 3: traz um detalhe novo, não o fato batido?")
    loop: float | None = Field(default=None, ge=0, le=10, description="Degrau 4: o fim emenda no começo e dá vontade de rever?")


INSTRUCOES = """Você é o juiz de qualidade de Shorts animados em 2D feitos em código (Remotion).
Recebe quadros reais do vídeo, a lista de cenas com os tempos e o roteiro. Abra cada imagem com Read.
Julgue como o público do canal: gancho dos 3 primeiros segundos, se a tela muda a cada 2 a 3 s, se o
texto na tela se lê no celular sem cobrir o que importa, variedade de planos, se a virada surpreende e
se o final volta ao gancho. Dados reais do canal (19/12/2026): Shorts de 62-74 s perdiam metade do
público; quem sai, sai no começo. A duração alvo vem no pedido (curta; a completa existe só para TikTok com
10 mil+ seguidores); cobre o ritmo dentro dela. Cobre com rigor, nesta ordem:
1) Quadro 0 (o primeiro): já tem movimento e o texto do gancho legível? Tela branca, vazia ou texto ainda
   entrando no quadro 0 é problema grave (o feed mostra esse quadro antes do som).
2) A fala do primeiro segundo já é o fato/pergunta? Abertura morna derruba a nota para no máximo 6.
3) Duração dentro do alvo do canal e nenhuma cena enrolando.
4) Loop: o último quadro e a última frase emendam no primeiro? Cartão de "siga" ou fim parado é problema.
5) Parece molde repetido? Compare só com o que o pedido trouxer (títulos recentes e sequência de cenas do
   último vídeo); se o pedido não trouxer, não julgue este item.
6) Escada de retenção (skill youtube-shorts): dê também as notas 'parar' (0-3 s), 'segurar' (ritmo até o
   fim), 'angulo' (informação nova) e 'loop'. A nota geral não passa de 7 se 'parar' for menor que 7.
7) Regras tiradas de 46 Shorts animados com 60 milhões+ de views (nov/2026), cobre cada uma:
   a) o quadro 0 mostra O OBJETO (ou a mão/o corpo usando o objeto) e não só texto; quem vê mudo tem que saber
      do que é o vídeo; a palavra-chave do título tem que estar dita ou escrita no 1º segundo;
   b) nos 6 s iniciais o assunto não troca: o mesmo objeto segue na tela (89% dos explainers não cortam);
   c) o gancho fala com o espectador ("you/você", "When you...") ou mostra algo que ele faz ou sente;
   d) a promessa do gancho é paga no vídeo: gancho que promete e não entrega é problema grave (isca);
   e) o ângulo é o detalhe que quase ninguém conta, não o fato mais repetido do nicho;
   f) em casos reais (golpes, crimes): contraste entre o plano enorme e a causa banal que derrubou tudo, e uma
      pergunta no meio ("então como pegaram eles?") antes da resposta.
8) Fatos: confira cada afirmação das falas e dos textos. Marque erro_de_fato=true só para afirmação concreta
   e falsa (número, causa, nome, data); exagero de gancho e opinião não contam. Este vídeo não será publicado.
9) Sarrafo novo (22/12, skills youtube-shorts / short-form-video-script / hook-writer: método WATCH e Escada de
   Retenção). Cobre também, com o teto da nota geral entre parênteses:
   a) quadro 0 com O OBJETO EXATO do assunto, grande e reconhecível (lata de refrigerante, não copo; palito de
      fósforo, não só a chama); emoji genérico ou objeto errado (máx. 6); 
   b) gancho em camadas: visual + texto na tela + fala dizem a MESMA coisa forte no 1º segundo; a palavra que
      cria a surpresa está escrita no quadro 0, não cortada no meio da frase (máx. 7);
   c) a fala do gancho é uma frase inteira até ~2,5 s; frase cortada no meio ("Se você riscar fósforo na
      parede,") sem o resultado (máx. 6);
   d) a tela muda a cada 2 s no máximo e nunca fica vazia (fundo + legenda só) nas trocas de cena (máx. 7);
   e) o que a fala diz a tela mostra ao mesmo tempo (fala "fica amarelo" com o bicho verde é problema) (máx. 7);
   f) a virada/resposta chega antes de 70% do vídeo e paga exatamente o que o gancho prometeu (máx. 7);
   g) duração dentro do alvo do canal (máx. 7 se passar);
   h) último quadro e última frase emendam no quadro 0 sem cartão nem fim parado (máx. 7).
   Liste em 'problemas' cada item que falhou com a letra (ex.: '9a 0 s: ...').
Seja duro: 8,5 é o mínimo para publicar sem ressalva; 9+ é o nível dos 46 Shorts de referência; 7 é mediano;
6 é fraco. Só aponte o que viu nos quadros
ou no roteiro; não invente. Em 'correcoes', escreva só o que o roteiro pode mudar (cenas, falas, textos,
tipos de cena, ordem, e o 'icone' de cada cena: diga qual emoji exato usar, ex.: 🥫 para lata), porque o
visual de cada tipo de cena é fixo no código."""


def quadros(video: Path, pasta: Path, duracao: float, n: int = QUADROS) -> list[Path]:
    """Tira n quadros espalhados pelo vídeo (o 1º é o quadro 0, que o feed mostra antes do som)."""
    pasta.mkdir(parents=True, exist_ok=True)
    tempos = [0.0] + [duracao * i / (n - 1) for i in range(1, n - 1)] + [max(0.0, duracao - 0.5)]
    saida = []
    for i, t in enumerate(tempos):
        arq = pasta / f"q{i:02d}-{t:05.1f}s.jpg"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video), "-frames:v", "1",
             "-vf", "scale=540:-2", "-q:v", "4", str(arq)],
            check=True,
        )
        saida.append(arq)
    return saida


def regras() -> dict:
    return json.loads(REGRAS.read_text(encoding="utf-8"))


def versao_ativa() -> str:
    return regras()["ativa"]


def instrucoes(versao: str | None = None, dados: dict | None = None) -> str:
    """Texto do juiz numa versão: a v1 inteira mais as mudanças provadas, na ordem em que entraram."""
    d = dados or regras()
    mud = d["versoes"][versao or d["ativa"]]["mudancas"]
    if not mud:
        return INSTRUCOES
    linhas = "\n".join(f"   {chr(97 + i)}) {m['texto']}" for i, m in enumerate(mud))
    return (INSTRUCOES + "\n10) Aprendido com os resultados dos vídeos publicados (onde conflitar com os itens 1 a 9 ou com as "
            "skills, vale o que está aqui; os itens de fatos e de originalidade não mudam):\n" + linhas)


def montar_pedido(canal: dict, roteiro: dict, cenas: list[dict], imgs: list[str], duracao: float, brief_dados: str = "") -> str:
    resumo_cenas = [
        {"tipo": c["tipo"], "inicio": c["inicio"], "duracao": c["duracao"], "texto": c.get("texto", ""), "fala": c.get("fala", "")}
        for c in cenas
    ]
    return (
        f"Canal: {canal['nome']} ({canal['idioma']}). Estilo: {canal['estilo'].strip()}\n"
        f"Quadros (abra todos): {', '.join(imgs)}\n"
        f"Título: {roteiro.get('titulo', '')}\n"
        f"Palavra-chave: {roteiro.get('palavra_chave', '')} | mecanismo do gancho: {roteiro.get('mecanismo_gancho', '')}\n"
        f"Duração alvo: {canal['duracao_alvo'][0]} a {canal['duracao_alvo'][1]} s (versão {canal.get('versao', 'curta')}); "
        f"este vídeo tem {duracao:.0f} s.\n"
        + (f"{brief_dados}\nUse esses dados: cobre do vídeo o que funcionou no canal e aponte se repete o que não funcionou.\n"
           if brief_dados else "")
        + f"Cenas com tempos (s):\n{json.dumps(resumo_cenas, ensure_ascii=False)}\n"
        "Devolva o veredito no esquema pedido."
    )


def chamar(pedido: str, sistema: str, esquema: type[BaseModel], pasta: Path) -> BaseModel:
    """Uma leitura do Claude Code presa à pasta dos quadros, com resposta no esquema pedido."""
    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        raise ErroFabrica("sem CLAUDE_CODE_OAUTH_TOKEN: juiz indisponível")
    cmd = [
        "claude", "-p", pedido,
        "--output-format", "json",
        "--json-schema", json.dumps(esquema.model_json_schema(), ensure_ascii=False),
        "--append-system-prompt", sistema,
        "--model", os.environ.get("FABRICA_MODELO_JUIZ", os.environ.get("FABRICA_MODELO_CC", "opus")),
        "--max-turns", "20",
        "--tools", "Read",
        # só a pasta dos quadros: roteiro contaminado não leva o juiz a ler arquivo de fora
        "--allowedTools", "Read(./**)",
    ]
    try:
        r = subprocess.run(cmd, cwd=pasta, capture_output=True, text=True, timeout=900, stdin=subprocess.DEVNULL)
    except FileNotFoundError as e:
        raise ErroFabrica("Claude Code não instalado (juiz)") from e
    except subprocess.TimeoutExpired as e:
        raise ErroFabrica("juiz passou de 15 min") from e
    try:
        saida = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise ErroFabrica(f"juiz sem JSON (código {r.returncode}): {(r.stderr or r.stdout)[-300:]}")
    if saida.get("is_error") or saida.get("subtype") not in (None, "success"):
        raise ErroFabrica(f"juiz falhou: {str(saida.get('result') or saida.get('subtype'))[:300]}")
    try:
        return esquema.model_validate(saida.get("structured_output"))
    except ValidationError as e:
        raise ErroFabrica("juiz devolveu veredito fora do esquema") from e


def aplicar_ajuste(nota: float, versao: str | None = None, dados: dict | None = None) -> float:
    """O ajuste de cada versão nunca é positivo: segura a escala para 8,5 não ficar mais fácil que na v1."""
    d = dados or regras()
    aj = min(0.0, d["versoes"][versao or d["ativa"]].get("ajuste", 0.0))
    # sem ajuste, a nota sai crua (8,46 não vira 8,5); com ajuste, arredonda para baixo
    return max(0.0, math.floor((nota + aj) * 10 + 1e-6) / 10) if aj else nota


def digital(video: Path) -> str:
    return hashlib.sha256(video.read_bytes()).hexdigest()[:16]


def julgar(canal: dict, roteiro: dict, cenas: list[dict], video: Path, duracao: float,
           brief_dados: str = "") -> tuple[Veredito, list[str]]:
    """Devolve (veredito, skills usadas). Sem o token do plano, levanta ErroFabrica (quem chama decide)."""
    if not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        raise ErroFabrica("sem CLAUDE_CODE_OAUTH_TOKEN: juiz indisponível")
    pasta = video.parent / "juiz"
    imgs = quadros(video, pasta, duracao)
    pac = skills.carregar(canal, "julgamento")
    pedido = montar_pedido(canal, roteiro, cenas, [p.name for p in imgs], duracao, brief_dados)
    # guarda o pedido exato: as versões novas do juiz releem este vídeo com a mesma entrada (fabrica/juiz_aprende.py)
    guarda = video.parent / "juiz-entradas"
    guarda.mkdir(exist_ok=True)
    (guarda / f"{digital(video)}.json").write_text(json.dumps(
        {"pedido": pedido, "skills": pac.usadas, "duracao": duracao, "versao": versao_ativa()}, ensure_ascii=False), encoding="utf-8")
    ver = chamar(pedido, instrucoes() + ("\n\n" + pac.texto if pac.texto else ""), Veredito, pasta)
    return ver.model_copy(update={"nota": aplicar_ajuste(ver.nota)}), pac.usadas

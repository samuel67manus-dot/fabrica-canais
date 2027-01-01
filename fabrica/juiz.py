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

from . import limite, skills
from .config import ErroFabrica, escrita_nova, regra

QUADROS = 12
REGRAS = Path(__file__).with_name("juiz_regras.json")
NOTA_APROVA = float(os.environ.get("FABRICA_NOTA_JUIZ", "8.5"))


def minimo_para_ir_ao_ar(canal: dict) -> float:
    """Dono, 01/01/2027, sobre os 4 canais novos: "nota 8,5 mas pode ser postado ocm menos". A meta das voltas segue NOTA_APROVA;
    `nota_publica` no yaml é a menor nota que vai ao ar quando a fábrica não chega à meta. Só vale com `so_com_nota`."""
    return min(NOTA_APROVA, float(canal.get("nota_publica") or NOTA_APROVA))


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


class VereditoMaquete(Veredito):
    """O mesmo veredito mais a etapa que causou a nota: só no motor maquete, para refazer só ela."""
    etapa: str = Field(default="", description="Onde está a causa principal da nota: 'roteiro' (fala, gancho, estrutura, fato), "
                       "'prancheta' (o que aparece em cada plano: objeto, pose, cenário, enquadramento, letreiro) ou 'motor' "
                       "(defeito de desenho que nenhuma prancheta resolve). Vazio se a nota aprova.")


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


# 28/12: régua dos canais com motor 3D e das portas de etapa; o texto fica fora do repositório público (config.regra)
CALIBRAGEM = regra("calibragem")


MAQUETE = regra("maquete", "\n\nEste vídeo é do motor MAQUETE: animação 3D em código. Onde as regras acima dizem 2D, emoji ou ícone, leia o objeto 3D da cena.")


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


def instrucoes(versao: str | None = None, dados: dict | None = None, motor: str = "short") -> str:
    """Texto do juiz numa versão: a v1 inteira mais as mudanças provadas, na ordem em que entraram. O motor maquete soma a
    calibragem e as regras dele por cima da versão."""
    if motor == "maquete":
        return instrucoes(versao, dados) + CALIBRAGEM + MAQUETE
    d = dados or regras()
    mud = d["versoes"][versao or d["ativa"]]["mudancas"]
    if not mud:
        return INSTRUCOES
    linhas = "\n".join(f"   {chr(97 + i)}) {m['texto']}" for i, m in enumerate(mud))
    return (INSTRUCOES + "\n10) Aprendido com os resultados dos vídeos publicados (onde conflitar com os itens 1 a 9 ou com as "
            "skills, vale o que está aqui; os itens de fatos e de originalidade não mudam):\n" + linhas)


# 01/01/2027: canais com `escrita_nova: true`. Vai no pedido, não na versão do juiz: a v1 e a candidata seguem como estão.
ESCRITA_NO_JUIZ = (
    "Regra de texto deste canal (vale acima dos itens 4, 9c e 9h e da skill de método): a 1ª frase pode durar até ~5 s se for inteira; "
    "o fim não precisa emendar no começo; não desconte por falta de contador, de fala de reação ou de aviso de fato real. Continuam "
    "sendo problema: frase que não se entende só de ouvido, frases soltas em telegrama, trecho que pode trocar de lugar sem quebrar "
    "a história e fim que só resume ou fica cortado. Nota, imagem e fatos seguem a régua de sempre.\n")


def montar_pedido(canal: dict, roteiro: dict, cenas: list[dict], imgs: list[str], duracao: float, brief_dados: str = "",
                  fontes: bool = False) -> str:
    resumo_cenas = [
        {"tipo": c["tipo"], "inicio": c["inicio"], "duracao": c["duracao"], "texto": c.get("texto", ""), "fala": c.get("fala", "")}
        for c in cenas
    ]
    return (
        f"Canal: {canal['nome']} ({canal['idioma']}). Estilo: {canal['estilo'].strip()}\n"
        f"Quadros (abra todos): {', '.join(imgs)}\n"
        f"Título: {roteiro.get('titulo', '')}\n"
        f"Palavra-chave: {roteiro.get('palavra_chave', '')} | mecanismo do gancho: {roteiro.get('mecanismo_gancho', '')}\n"
        + (f"Fontes do roteiro (para conferir os fatos): {json.dumps(roteiro['fontes'], ensure_ascii=False)}\n"
           if fontes and roteiro.get("fontes") else "")
        + f"Duração alvo: {canal['duracao_alvo'][0]} a {canal['duracao_alvo'][1]} s (versão {canal.get('versao', 'curta')}); "
        f"este vídeo tem {duracao:.0f} s.\n"
        + (f"{brief_dados}\nUse esses dados: cobre do vídeo o que funcionou no canal e aponte se repete o que não funcionou.\n"
           if brief_dados else "")
        + f"Cenas com tempos (s):\n{json.dumps(resumo_cenas, ensure_ascii=False)}\n"
        + (ESCRITA_NO_JUIZ if escrita_nova(canal) else "")
        + "Devolva o veredito no esquema pedido."
    )


def chamar(pedido: str, sistema: str, esquema: type[BaseModel], pasta: Path, local: bool = False, ler: bool = True,
           o_que: str = "juiz", arquivo: Path | None = None) -> BaseModel:
    """Uma leitura do Claude Code presa à pasta dos quadros, com resposta no esquema pedido.
    local=True: no PC do dono o Claude Code já está logado e não usa o token da nuvem. ler=False: só texto, sem ferramenta.
    arquivo: as instruções vão por ele (no Windows a linha de comando tem limite de 32 mil caracteres)."""
    if not local and not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        raise ErroFabrica(f"sem CLAUDE_CODE_OAUTH_TOKEN: {o_que} indisponível")
    if arquivo:
        arquivo.write_text(sistema, encoding="utf-8")
    cmd = [
        "claude", "-p", pedido,
        "--output-format", "json",
        "--json-schema", json.dumps(esquema.model_json_schema(), ensure_ascii=False),
        *(["--append-system-prompt-file", str(arquivo.resolve())] if arquivo else ["--append-system-prompt", sistema]),
        "--model", os.environ.get("FABRICA_MODELO_JUIZ", os.environ.get("FABRICA_MODELO_CC", "opus")),
        "--max-turns", "20" if ler else "3",
    ]
    # só a pasta dos quadros: roteiro contaminado não leva o juiz a ler arquivo de fora
    cmd += ["--tools", "Read", "--allowedTools", "Read(./**)"] if ler else ["--tools", ""]
    if local:  # o PC carrega plugins, skills e conectores do dono (mais de 1 milhão de tokens): o juiz roda limpo, como na nuvem
        cmd += ["--safe-mode", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence"]
    try:
        r = subprocess.run(cmd, cwd=pasta, capture_output=True, text=True, encoding="utf-8", timeout=900, stdin=subprocess.DEVNULL)
    except FileNotFoundError as e:
        raise ErroFabrica(f"Claude Code não instalado ({o_que})") from e
    except subprocess.TimeoutExpired as e:
        raise ErroFabrica(f"{o_que} passou de 15 min") from e
    try:
        saida = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise limite.erro(f"{o_que} sem JSON (código {r.returncode}): {(r.stderr or r.stdout)[-300:]}")
    if saida.get("is_error") or saida.get("subtype") not in (None, "success"):
        raise limite.erro(f"{o_que} falhou: {str(saida.get('result') or saida.get('subtype'))[:300]}")
    limite.respondeu()
    try:
        return esquema.model_validate(saida.get("structured_output"))
    except ValidationError as e:
        raise ErroFabrica(f"{o_que} devolveu veredito fora do esquema") from e


def aplicar_ajuste(nota: float, versao: str | None = None, dados: dict | None = None) -> float:
    """O ajuste de cada versão nunca é positivo: segura a escala para 8,5 não ficar mais fácil que na v1."""
    d = dados or regras()
    aj = min(0.0, d["versoes"][versao or d["ativa"]].get("ajuste", 0.0))
    # sem ajuste, a nota sai crua (8,46 não vira 8,5); com ajuste, arredonda para baixo
    return max(0.0, math.floor((nota + aj) * 10 + 1e-6) / 10) if aj else nota


def digital(video: Path) -> str:
    return hashlib.sha256(video.read_bytes()).hexdigest()[:16]


def julgar(canal: dict, roteiro: dict, cenas: list[dict], video: Path, duracao: float,
           brief_dados: str = "", motor: str = "short", local: bool = False, n_quadros: int = QUADROS) -> tuple[Veredito, list[str]]:
    """Devolve (veredito, skills usadas). Sem o token do plano, levanta ErroFabrica (quem chama decide)."""
    if not local and not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        raise ErroFabrica("sem CLAUDE_CODE_OAUTH_TOKEN: juiz indisponível")
    na_maquete = motor == "maquete"
    pasta = video.parent / "juiz"
    imgs = quadros(video, pasta, duracao, n_quadros)
    pac = skills.carregar(canal, "julgamento")
    pedido = montar_pedido(canal, roteiro, cenas, [p.name for p in imgs], duracao, brief_dados, fontes=na_maquete)
    # guarda o pedido exato: as versões novas do juiz releem este vídeo com a mesma entrada (fabrica/juiz_aprende.py)
    guarda = video.parent / "juiz-entradas"
    guarda.mkdir(exist_ok=True)
    (guarda / f"{digital(video)}.json").write_text(json.dumps(
        {"pedido": pedido, "skills": pac.usadas, "duracao": duracao, "versao": versao_ativa(), **({"motor": motor} if na_maquete else {})},
        ensure_ascii=False), encoding="utf-8")
    extra = {"local": True, "arquivo": video.parent / "juiz-instrucoes.md"} if local else {}
    ver = _insiste(pedido, instrucoes(motor=motor) + ("\n\n" + pac.texto if pac.texto else ""),
                   VereditoMaquete if na_maquete else Veredito, pasta, **extra)
    return ver.model_copy(update={"nota": aplicar_ajuste(ver.nota)}), pac.usadas


def _insiste(*a, **k) -> Veredito:
    """01/01: resposta torta ou demora ganha mais uma chance; limite de uso não, porque a 2ª chamada também voltaria vazia."""
    try:
        return chamar(*a, **k)
    except limite.LimiteClaude:
        raise
    except ErroFabrica as e:
        print(f"[juiz] sem resposta ({e}); pergunto mais uma vez", flush=True)
        return chamar(*a, **k)


def rejulgar(canal: dict, video: Path) -> Veredito:
    """A nota que faltou (fabrica/pendente.py): o mesmo vídeo e o mesmo pedido guardado, sem montar nada de novo."""
    d = json.loads((video.parent / "juiz-entradas" / f"{digital(video)}.json").read_text(encoding="utf-8"))
    motor, pasta = d.get("motor", "short"), video.parent / "juiz"
    quadros(video, pasta, d["duracao"])
    pac, local = skills.carregar(canal, "julgamento"), bool(os.environ.get("FABRICA_JUIZ_LOCAL"))
    extra = {"local": True, "arquivo": video.parent / "juiz-instrucoes.md"} if local else {}
    ver = _insiste(d["pedido"], instrucoes(motor=motor) + ("\n\n" + pac.texto if pac.texto else ""),
                   VereditoMaquete if motor == "maquete" else Veredito, pasta, **extra)
    return ver.model_copy(update={"nota": aplicar_ajuste(ver.nota)})


# ---- Julgamento por etapa (dono, 28/12): o roteiro e a prancheta são julgados antes de renderizar; nota baixa refaz
# só aquela etapa. A nota mínima é a mesma do vídeo (NOTA_APROVA).

class VereditoEtapa(BaseModel):
    nota: float = Field(ge=0, le=10, description="0 a 10: chance de esta etapa, com as outras bem feitas, dar um vídeo que segura até o fim.")
    problemas: list[str] = Field(description="Cada problema, com a cena ou o plano onde acontece.")
    correcoes: str = Field(description="O que mudar nesta etapa, em instruções curtas e concretas.")
    erro_de_fato: bool = Field(default=False, description="true só se uma fala ou texto afirma algo concreto que é falso.")
    erro_de_fato_qual: str = Field(default="", description="A afirmação falsa e o correto, se houver.")


ETAPA_ROTEIRO = regra("etapa_roteiro")

ETAPA_PRANCHETA = regra("etapa_prancheta")


def _chamar(pedido: str, sistema: str, esquema: type[BaseModel], pasta: Path, local: bool, ler: bool, o_que: str) -> BaseModel:
    pasta.mkdir(parents=True, exist_ok=True)
    return chamar(pedido, sistema, esquema, pasta, local, ler, o_que, pasta.parent / f"{pasta.name}-instrucoes.md")


def base_etapas() -> str:
    """Régua das portas de texto (gancho e roteiro): a versão ativa do juiz com a calibragem, sem as regras de imagem."""
    return instrucoes() + CALIBRAGEM


def _com_ajuste(ver: VereditoEtapa) -> VereditoEtapa:
    return ver.model_copy(update={"nota": aplicar_ajuste(ver.nota)})


def _cabecalho(canal: dict, roteiro: dict, duracao: float, brief_dados: str) -> str:
    return (f"Canal: {canal['nome']} ({canal['idioma']}). Estilo: {canal['estilo'].strip()}\n"
            f"Título: {roteiro.get('titulo', '')}\n"
            f"Palavra-chave: {roteiro.get('palavra_chave', '')} | mecanismo do gancho: {roteiro.get('mecanismo_gancho', '')}\n"
            f"Duração alvo: {canal['duracao_alvo'][0]} a {canal['duracao_alvo'][1]} s; a narração tem {duracao:.0f} s.\n"
            + (f"{brief_dados}\n" if brief_dados else ""))


def julgar_roteiro(canal: dict, roteiro: dict, cenas: list[dict], duracao: float, pasta: Path, brief_dados: str = "",
                   local: bool = False) -> VereditoEtapa:
    """Porta 1: só o texto, com os tempos reais da narração. Custa uma chamada sem imagem."""
    resumo = [{"n": i, "tipo": c["tipo"], "inicio": round(c["inicio"], 2), "duracao": round(c["duracao"], 2),
               "fala": c.get("fala", ""), "texto": c.get("texto", "")} for i, c in enumerate(cenas, 1)]
    pedido = (_cabecalho(canal, roteiro, duracao, brief_dados)
              + (f"Fontes (para conferir os fatos): {json.dumps(roteiro['fontes'], ensure_ascii=False)}\n" if roteiro.get("fontes") else "")
              + f"Cenas com tempos (s):\n{json.dumps(resumo, ensure_ascii=False)}\nDevolva o veredito no esquema pedido.")
    pac = skills.carregar(canal, "julgamento")
    return _com_ajuste(_chamar(pedido, base_etapas() + ETAPA_ROTEIRO + ("\n\n" + pac.texto if pac.texto else ""), VereditoEtapa,
                   pasta / "juiz-roteiro", local, False, "juiz do roteiro"))


def julgar_prancheta(canal: dict, roteiro: dict, planos: list[dict], pasta_quadros: Path, duracao: float,
                     brief_dados: str = "", motor: str = "maquete", local: bool = False) -> VereditoEtapa:
    """Porta 2: um quadro parado por plano (`planos`: arquivo, n, t, trecho, quadro, fundo). Sem render do vídeo."""
    pedido = (_cabecalho(canal, roteiro, duracao, brief_dados)
              + f"Quadros parados, um por plano (abra todos):\n{json.dumps(planos, ensure_ascii=False)}\n"
              "Devolva o veredito no esquema pedido.")
    pac = skills.carregar(canal, "julgamento")
    return _com_ajuste(_chamar(pedido, instrucoes(motor=motor) + ETAPA_PRANCHETA + ("\n\n" + pac.texto if pac.texto else ""), VereditoEtapa,
                   pasta_quadros, local, True, "juiz da prancheta"))

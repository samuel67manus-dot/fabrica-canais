"""Oficina de objetos (30/12/2026): quando o assunto do dia não existe no catálogo 3D, a prancheta encomenda a peça e a IA a escreve.
Caminho: prancheta declara (nome, descrição, tamanho) -> pedido à IA pela mesma porta do juiz (Claude Code do plano) -> o código é
conferido e roda numa caixa fechada (maquete/encomenda.py) que só devolve passos em JSON -> a peça é medida -> erro volta para a IA,
até 3 vezes. A aprovada fica em estado/objetos/<nome>.json: a rodada do GitHub já grava estado/ de volta, e o arquivo guarda dados,
não programa (o código vai junto só para leitura; nada o executa de novo). Liga por canal: `encomendas: true` em motor_25d.
No motor massinha o caminho é o mesmo, mas a peça é uma função JavaScript: pedido, peneira e medida ficam em fabrica/massinha.py, a estante em
estado/objetos/massinha/ e o código guardado só roda dentro de massinha/isolado.sh (sem rede, sem segredo, sem ver a fábrica)."""
from __future__ import annotations

import ast
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

from pydantic import BaseModel, Field

from maquete import encomenda as caixa

from .config import ESTADO, RAIZ, ErroFabrica
from .limite import LimiteClaude

ESTANTE = ESTADO / "objetos"
TENTATIVAS, MAX_TRI, MIN_PECAS = 3, 45000, 4
CARA = ("olho", "pupila", "boca", "nariz", "bico", "focinho", "dente", "letra", "texto", "etiqueta", "rotulo", "pinta", "furo")  # enterrada, a peça perde o que a faz reconhecer
_FALHOU: dict[str, str] = {}  # nesta rodada: o que não saiu em 3 tentativas não é pedido de novo


class Encomenda(BaseModel):
    nome: str = Field(pattern=r"^[a-z][a-z0-9]*(_[a-z0-9]+)*$", min_length=3, max_length=24, description="snake_case, sem acento: 'sapo', 'frasco_perfume'.")
    descricao: str = Field(min_length=20, max_length=700, description="O que tem de aparecer para alguém reconhecer em 1 segundo: forma, cores, 3 a 6 detalhes que só esse objeto tem, para que lado olha, texto escrito nele.")
    tamanho_cm: list[float] = Field(min_length=3, max_length=3, description="Tamanho de verdade em cm: [largura, fundo, altura], visto de frente.")
    mexe: str = Field("", max_length=240, description="Partes que mexem e como: 'a tampa abre para trás', 'as patas balançam'. Vazio = nada mexe.")


class _Codigo(BaseModel):
    codigo: str = Field(description="Só a função Python, sem cerca de markdown.")


class PecaPrincipal(ErroFabrica):
    """o objeto do quadro 0 não saiu: a volta é reprovada (nada de caixa de papelão no lugar dele)"""


def ligada(canal: dict) -> bool:
    m = canal.get("motor_25d") or {}
    return m.get("motor") in ("maquete", "massinha") and m.get("encomendas") is True


def _massinha():
    from . import massinha  # ele importa orbita_fatos, que importa este arquivo
    return massinha


def _pasta(motor: str) -> Path:
    """o mesmo nome pode existir nos dois motores: a maquete guarda na raiz da estante, a massinha na pasta dela"""
    return ESTANTE if motor == "maquete" else ESTANTE / motor


def _chave(nome: str, motor: str) -> str:
    return nome if motor == "maquete" else f"{motor}:{nome}"


def falhou(nome: str, motor: str = "maquete") -> bool:
    return _chave(nome, motor) in _FALHOU


def estante(motor: str = "maquete") -> dict[str, dict]:
    """peças aprovadas de outras rodadas, por nome"""
    r, pasta = {}, _pasta(motor)
    for a in sorted(pasta.glob("*.json")) if pasta.exists() else ():
        try:
            d = json.loads(a.read_text(encoding="utf-8"))
            if motor == "massinha":
                if ruim := _massinha().peneira(d["codigo"]): raise ValueError("; ".join(ruim))
                if d["nome"] == a.stem and d["motor"] == motor and d["descricao"]: r[a.stem] = d
                continue
            caixa.confere_peca(d["peca"])
            if d["nome"] == a.stem and len(d["mao"]) == 4: r[a.stem] = d
        except (ValueError, KeyError, TypeError, OverflowError, caixa.Recusa) as e:
            print(f"[oficina] {a.name} ignorado: {e}", flush=True)
    return r


# ---------- o pedido ----------
_BICHO = '''def _coruja(r, c):
    """coruja: corpo de pera, disco claro na cara, tufos e asas que batem"""
    Co, Cl, Bi = mat(c or "#8a5a3c", .9, tex="trico"), mat("#ffe3b8", .9, tex="trico"), mat("#ffb02e", .4, verniz=.6)
    corpo, cr = (0, .02, -.095), (.19, .165, .20)                      # centro e raios: tudo o que encosta no corpo sai daqui
    esfera("corpo", 1, corpo, Co, cr, r); esfera("barriga", 1, (0, -.035, -.10), Cl, (.135, .125, .155), r)
    H = mexe("cabeca", (0, .01, .06), r, eixo="Z", graus=14, ritmo=.4)  # daqui para baixo, posição contada a partir do pescoço
    esfera("cranio", 1, (0, 0, .09), Co, (.185, .16, .14), H)
    for x in (-1, 1):
        esfera("disco", 1, (x * .075, -.095, .10), Cl, (.085, .065, .085), H)
        cil("tufo", .045, .13, (x * .12, 0, .22), Co, (0, x * .45, 0), H, r2=.004)
        A = mexe("asa", casca(corpo, cr, x * 90, 30, -.02), r, eixo="Y", graus=x * 22, ritmo=1.6)
        esfera("pena", 1, (x * .02, 0, -.10), clareia(c or "#8a5a3c", .72), (.035, .11, .13), A)
        for k in (-1, 0, 1): esfera("dedo", 1, (x * .08 + k * .028, -.165, -.274), Bi, (.018, .048, .026), r)
    olhos((0, -.142, .11), .072, .05, H)
    cil("bico", .028, .07, (0, -.175, .06), Bi, (pi / 2 + .5, 0, 0), H, r2=.002)
    for j in range(3):                                                  # penas da barriga, em fileiras coladas na curva
        for k in range(-1, 2): esfera("peninha", .02, casca((0, -.035, -.10), (.135, .125, .155), k * 24, 25 - j * 24), Co, (1, .5, .7), r, 12)
'''


def _exemplos() -> str:
    """duas peças do catálogo, lidas do arquivo (não envelhecem), e um bicho com as ajudas"""
    t = (RAIZ / "maquete" / "objetos.py").read_text(encoding="utf-8"); fs = {n.name: ast.get_source_segment(t, n) for n in ast.parse(t).body if isinstance(n, ast.FunctionDef)}
    return "\n\n".join((fs["_berco"], fs["_tesoura"], _BICHO.strip()))


SISTEMA = ("Você é escultor de brinquedos de vinil em código. Escreve UMA função Python curta que monta um objeto 3D com formas simples. "
           "O que conta: reconhecer o objeto em 1 segundo, na tela do celular, sem ler nada. Antes de escrever, pense nas 3 a 5 massas grandes da silhueta, "
           "calcule as posições e confira que cada peça encosta na vizinha. Responda só no esquema pedido.")


def alvo(enc: Encomenda) -> list[float]:
    """largura, fundo e altura da peça na maquete: o maior lado do tamanho de verdade vira 0,60"""
    k = .6 / max(max(enc.tamanho_cm), 1e-6)
    return [round(max(.012, v * k), 3) for v in enc.tamanho_cm]


def pedido(enc: Encomenda, erro: str = "", anterior: str = "") -> str:
    lx, ly, lz = alvo(enc); f = lambda v: f"{v:.2f}"
    return (f"""ENCOMENDA: {enc.nome}
O que tem de aparecer: {enc.descricao}
Tamanho de verdade: {enc.tamanho_cm[0]:g} cm de largura, {enc.tamanho_cm[1]:g} de fundo, {enc.tamanho_cm[2]:g} de altura.
O que mexe: {enc.mexe or 'nada'}

CAIXA DA PEÇA (o maior lado vira 0.60; a cena aumenta ou diminui depois):
  x de -{f(lx / 2)} a {f(lx / 2)} (direita da tela é +x) | y de -{f(ly / 2)} a {f(ly / 2)} | z de -0.30 (chão) a {f(lz - .3)}
  A FRENTE É -Y: rosto, rótulo e porta ficam do lado do y negativo, virados para a câmera. Z é para cima.
  A peça assenta no chão: pés, base ou barriga encostam em z = -0.30. Encha a caixa: a medida é conferida, com folga de 1/3 em cada lado.

Escreva: def _{enc.nome}(r, c): ...
r = raiz da peça (use como pai). c = cor pedida na cena ou None: a cor principal é mat(c or "#rrggbb", ...).

FORMAS (metros, ângulos em radianos, `pos` é o CENTRO da peça em relação ao pai; o último pai padrão é r):
  caixa(nome, (lx, ly, lz), pos, m, bev=.015, pai=None, rot=(0,0,0))            bev = quina arredondada; use .01 a .04
  cil(nome, r, h, pos, m, rot=(0,0,0), pai=None, seg=28, r2=None)                 em pé no Z; r = raio de baixo, r2 = raio de cima (r2=.002 faz cone). rot=(pi/2,0,0) deita apontando para a frente: a ponta de cima (r2) vai para -Y; rot=(0,pi/2,0) deita apontando para +X
  esfera(nome, r, pos, m, esc=(1,1,1), pai=None, seg=24, rot=(0,0,0))              r * esc = raios. O jeito prático: r=1 e esc=(raio x, raio y, raio z)
  torno(nome, [(raio, z), ...], m, pos=(0,0,0), rot=(0,0,0), pai=None, seg=28)    gira o perfil em torno do Z, DE BAIXO PARA CIMA; comece e acabe com raio 0 para fechar. Garrafa, vaso, sino, copo, cogumelo
  tubo(nome, [(x,y,z), ...], r, m, pai=None, ciclo=False, lados=10, passos=6, fim=1.0)   curva suave pelos pontos; fim = grossura da ponta (.3 afina). Pata, rabo, alça, boca, fio. ciclo=True fecha em anel
  prisma(nome, [(x,z), ...], y0, y1, m, pai=None)                                  recorte chapado com espessura de y0 a y1: folha, estrela, coração, seta
  texto(nome, "ABC", tam, pos, m, rot=(pi/2,0,0), prof=.006, pai=None)             letras em relevo viradas para a frente; tam = altura; cada letra ocupa uns .65 * tam de largura; o y é o da superfície
  malha(nome, vertices, faces, m, pai=None, liso=False)                            último recurso
  vazio(nome, pos, pai=None, rot=(0,0,0))                                          ponto de apoio: junta peças para girar ou repetir juntas
  mexe(nome, pos, pai=None, eixo="X", graus=15, modo="balanca", ritmo=1.0, fase=0)  junta que se mexe em volta de `pos` (o pivô: pescoço, ombro, dobradiça); peças com pai=ela vão junto, com posição contada a partir do pivô.
        modo "balanca" = vai e volta `graus`, `ritmo` vezes por segundo (fase 0 a 1 desencontra) · "abre" = parada até a cena mandar abrir, aí gira `graus` · "gira" = não para
  Só r, vazio e mexe podem ser pai. Toda forma aceita rot=(x,y,z).
MATERIAL: mat("#rrggbb", rug=.6, metal=0, emite=0, alfa=1, tex=None, verniz=None)   cores vivas de brinquedo.
  vinil brilhante: mat(cor, .4, verniz=.7) · metal: mat(cor, .25, 1) · vidro: mat("#bfe4f2", .06, alfa=.2, verniz=1) · aceso: emite=.6
  tex: {', '.join(t for t in caixa.TEX if t not in ('pele', 'sal', 'neve'))} (pelo e lã = trico com rug .9; tecido = pano; madeira = madeira)
AJUDAS:
  casca(centro, (rx, ry, rz), lado, cima, fora=0) = ponto NA PELE de uma esfera esticada; graus: lado 0 = frente, 90 = +x, 180 = costas, -90 = -x; cima 90 = topo. Use sempre que uma peça encosta num corpo redondo (mancha, braço, olho, alça): conta de cabeça deixa a peça enterrada ou voando
  olhos((x, y, z), abre, raio, pai=None, bravo=0) = par de olhos prontos com pupila e brilho, virados para a frente, em x-abre e x+abre (abre=0: um só). O y é o centro do olho: metade para fora da pele
  roda(n, raio, centro, eixo="Z", ini=0, volta=360) = n pontos em círculo ({{eixo}} é o eixo do círculo; "Y" = círculo de frente para a câmera)
  clareia(cor, k) = mesma cor mais clara (1.3) ou escura (.7) · acaso(a, b) = número sorteado, sempre o mesmo · math, pi, W2 (= 2*pi)

COMO FICA BOM:
  1. Silhueta primeiro: 3 a 5 massas grandes que se atravessam uns 30%, com as proporções exageradas do objeto (o que o define fica 20% maior).
  2. Depois os detalhes que só ele tem, GRANDES: nada menor que .012, traço (boca, costura) com raio .007 ou mais. Detalhe fino some no celular.
  3. Nada solto e nada enterrado: cada peça entra .005 a .03 na vizinha e aparece para fora. O detalhe da frente fica com y MENOR (mais negativo) que a superfície onde encosta.
  4. De 12 a 90 formas, 3 a 6 cores com contraste: parte clara contra parte escura, para ler em fundo claro ou escuro. Peça quase preta ou toda de uma cor não lê.
  5. Bicho tem cara: olhos grandes na frente (raio de 1/8 a 1/5 da cabeça), boca e uma expressão. Pernas e braços dobram: tubo com 3 ou 4 pontos (ombro, cotovelo, mão) e pé ou mão na ponta.
  6. Parte repetida (perna, livro, furo) sai de um for, com variação de tamanho e cor quando na vida real variam.
  7. Objeto oco ou com prateleira se monta com paredes finas e o conteúdo à vista; furo se faz com disco ou esfera achatada mais escura, rente à pele (não há corte).
  8. Vidro transparente quase some na cena: ele é só uma casca fina (alfa .2) uns .015 maior que o líquido, e o líquido é grande, opaco e de cor viva, de modo que a silhueta seja dele. Base, ombro, gargalo e tampa são opacos (cristal: mat("#cfeaf7", .08, verniz=1)).
  9. O tapete e a grama comem .015 da base: pé, dedo e base têm pelo menos .035 de altura, senão somem no chão.

REGRAS DO CÓDIGO: uma função só. Sem import, class, while, try, with, print, nem nome com __. Pode: for, if, def, lambda, listas, contas, range, zip, enumerate, min, max, round.
No máximo {caixa.LIMITES['passos']} formas e {MAX_TRI} triângulos (uma esfera tem de 150 a 1600). Nomes das formas em português simples, um por tipo de parte (os olhos se chamam "olho").

EXEMPLOS (duas peças da casa e um bicho):

{_exemplos()}
""" + (f"\nSUA VERSÃO ANTERIOR:\n{anterior}\n\nELA FOI RECUSADA. Conserte isto e mantenha o que estava bom:\n{erro}\n" if erro else "")
            + "\nDevolva a função completa no campo `codigo`.")


# ---------- conferência ----------
def _amb() -> dict[str, str]:
    """ambiente limpo: nenhum segredo da fábrica chega ao processo que toca o código da IA"""
    return {"PATH": os.defpath, "PYTHONIOENCODING": "utf-8", "OPENBLAS_NUM_THREADS": "1", **({"LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"]} if os.environ.get("LD_LIBRARY_PATH") else {})}


def _roda(modo: str, entrada: dict, limite: int) -> dict:
    if os.name == "nt":
        raise ErroFabrica("a oficina de objetos só roda no Linux (a caixa fechada usa limites do sistema)")
    cmd = [sys.executable, *(["-I"] if modo == "--caixa" else []), str(RAIZ / "maquete" / "encomenda.py"), modo]
    with tempfile.TemporaryDirectory() as vazia:
        try:
            r = subprocess.run(cmd, input=json.dumps(entrada), capture_output=True, text=True, encoding="utf-8", errors="replace", env=_amb(), cwd=vazia, timeout=limite)
        except subprocess.TimeoutExpired:
            return {"erro": f"passou de {limite} s: tem laço grande demais"}
    try:
        return json.loads(r.stdout)
    except ValueError:
        return {"erro": "gastou tempo ou memória demais" if r.returncode < 0 or "Memory" in r.stderr else f"não terminou (código {r.returncode}): {r.stderr[-200:]}"}


def confere_medidas(m: dict, enc: Encomenda) -> tuple[list[str], list[float]]:
    """(erros para a IA, ajuste [escala, dx, dy, dz]): desvio pequeno de tamanho e de chão o ajuste resolve sozinho"""
    if m.get("erro"): return [m["erro"]], [1, 0, 0, 0]
    if m.get("pecas", 0) < MIN_PECAS: return [f"só {m.get('pecas', 0)} formas visíveis; o mínimo é {MIN_PECAS}"], [1, 0, 0, 0]
    a, b, quer, erros = m["min"], m["max"], alvo(enc), []; tem = [z - x for x, z in zip(a, b)]; k = max(quer) / max(tem)
    if not .75 <= k <= 1.34: erros.append(f"o maior lado tem {max(tem):.2f}; tem que ter {max(quer):.2f}")
    for q, t, w in zip(("largura (x)", "fundo (y)", "altura (z)"), tem, quer):
        t *= k
        if not w * .66 - .02 <= t <= w * 1.5 + .05: erros.append(f"{q} = {t:.2f} na proporção; o pedido é {w:.2f} (peça medida: x {a[0]:.2f} a {b[0]:.2f}, y {a[1]:.2f} a {b[1]:.2f}, z {a[2]:.2f} a {b[2]:.2f})")
    if a[2] < -.42 or a[2] > -.18: erros.append(f"o ponto mais baixo está em z = {a[2]:.2f}; o chão é z = -0.30")
    x0, y0, x1, y1 = m["apoio"]; f = .10 * max(tem)
    if not (x0 - f <= m["meio"][0] <= x1 + f and y0 - f <= m["meio"][1] <= y1 + f): erros.append(f"ela tomba: só encosta no chão entre x {x0:.2f} e {x1:.2f}, y {y0:.2f} e {y1:.2f}, e o peso está em ({m['meio'][0]:.2f}, {m['meio'][1]:.2f}); ponha pés ou base embaixo do peso")
    if m["tri"] > MAX_TRI: erros.append(f"{m['tri']} triângulos; o teto é {MAX_TRI}: menos formas, ou seg e lados menores")
    if m["cores"] < 2: erros.append("uma cor só: não lê; use de 3 a 6")
    if m["soltas"]: erros.append(f"formas soltas no ar, sem encostar em nada: {', '.join(m['soltas'][:8])}; use casca() ou aproxime")
    if m["sem_frente"]: erros.append("os olhos não aparecem de frente: a frente é -Y e o centro do olho fica na pele da cabeça, não dentro")
    if m["escondidas"] and (m["n_esc"] > .15 * m["pecas"] or any(n.startswith(CARA) for n in m["escondidas"])): erros.append(f"formas enterradas, que ninguém vê de lado nenhum: {', '.join(m['escondidas'][:8])}; traga para fora da superfície ou apague")
    if m["claras"] > .7 * m["pecas"]: erros.append("quase tudo é transparente: a peça some")
    return erros, [round(k, 4), *(round(-k * (a[i] + b[i]) / 2, 4) for i in (0, 1)), round(-.3 - k * a[2], 4)]


def conferir(enc: Encomenda, codigo: str) -> dict:
    """código da IA -> peça aprovada, pronta para guardar. Levanta ErroFabrica com o que consertar."""
    d = _roda("--caixa", {"nome": enc.nome, "codigo": codigo}, 20)
    if d.get("erro"): raise ErroFabrica(d["erro"])
    try:
        peca = caixa.enxuga(caixa.confere_peca(d.get("peca")))  # de novo do lado de cá: a caixa não é de confiança
    except (caixa.Recusa, ValueError, KeyError, TypeError, AttributeError, OverflowError) as e:
        raise ErroFabrica(f"a peça não passou na conferência: {e}") from e
    erros, aj = confere_medidas(_roda("--mede", peca, 90), enc)
    if erros: raise ErroFabrica("; ".join(erros))
    peca["ajuste"] = aj; m = _roda("--mede", peca, 90)
    if m.get("erro"): raise ErroFabrica(m["erro"])
    return {**enc.model_dump(), "criada": str(date.today()), "medidas": {k: m[k] for k in ("pecas", "tri", "min", "max")}, "mao": m["mao"], "peca": peca, "codigo": codigo}


# ---------- fazer e guardar ----------
def _chama(texto: str, sistema: str = SISTEMA, esquema: type[BaseModel] = _Codigo) -> str:
    """a porta que a fábrica já usa: Claude Code do plano, só texto, sem ferramenta"""
    from . import juiz
    with tempfile.TemporaryDirectory() as vazia:
        return juiz.chamar(texto, sistema, esquema, Path(vazia), local=bool(os.environ.get("FABRICA_CLAUDE_LOCAL")), ler=False, o_que="oficina").codigo


def fazer(enc: Encomenda, chama=None, guardar: bool = True, motor: str = "maquete") -> dict:
    """até 3 tentativas; cada recusa volta para a IA com o motivo e o código que ela mandou"""
    erro = antes = ""; pede, prova, porta = pedido, conferir, _chama
    if motor == "massinha":
        M = _massinha(); M.pode_encomendar()  # sem motor ou sem caixa fechada: erro claro antes de gastar a IA
        pede, prova, porta = M.pedido_peca, M.conferir_encomenda, lambda t: _chama(t, M.SISTEMA_PECA, M.CodigoPeca)
    for n in range(1, TENTATIVAS + 1):
        try:
            codigo = re.sub(r"^```\w*\n|\n?```\s*$", "", (chama or porta)(pede(enc, erro, antes)).strip())
        except LimiteClaude:
            raise
        except ErroFabrica as e:  # a porta falhou (sem token, tempo): tentar de novo não gasta o motivo que já existe
            print(f"[oficina] {enc.nome} {n}/{TENTATIVAS}: {e}", flush=True); erro = erro or str(e); continue
        try:
            d = prova(enc, codigo)
        except ErroFabrica as e:
            erro, antes = str(e), codigo; print(f"[oficina] {enc.nome} {n}/{TENTATIVAS} recusada: {erro}", flush=True); continue
        if guardar:
            p = _pasta(motor); p.mkdir(parents=True, exist_ok=True); (p / f"{enc.nome}.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        print(f"[oficina] {enc.nome} pronta: {d['medidas']['pecas']} formas, {d['medidas']['tri']} triângulos", flush=True); return d
    raise ErroFabrica(f"'{enc.nome}' não saiu em {TENTATIVAS} tentativas ({erro[:300]})")


def atender(encs: list[Encomenda], principais: set[str], refaz: bool = False, chama=None, motor: str = "maquete") -> list[str]:
    """Faz o que falta. Devolve os motivos das que não saíram (a prancheta é refeita sem elas); se era o objeto do quadro 0,
    levanta PecaPrincipal. refaz: o juiz reclamou, então descrição mudada refaz a peça que já estava na estante."""
    prontas, ruins = estante(motor), []
    for e in encs:
        tem = prontas.get(e.nome)
        if tem and (not refaz or all(tem.get(k) == v for k, v in e.model_dump().items())): continue
        try:
            if falhou(e.nome, motor): raise ErroFabrica(_FALHOU[_chave(e.nome, motor)])
            fazer(e, chama, motor=motor)
        except LimiteClaude:
            raise
        except ErroFabrica as x:
            if tem: continue  # a de antes continua valendo
            _FALHOU[_chave(e.nome, motor)] = str(x)
            if e.nome in principais: raise PecaPrincipal(f"o objeto principal não pôde ser montado: {x}. Conte o gancho com objetos do catálogo; não encomende '{e.nome}' de novo") from x
            ruins.append(f"a encomenda {x}; refaça a prancheta sem '{e.nome}', com objetos do catálogo")
    return ruins


NOTA = ("ENCOMENDA DE OBJETO: se o objeto DO ASSUNTO não existe na lista acima nem nas peças prontas abaixo, declare em 'encomendas' (até 4) e use o nome em 'coisas' ou nas mãos. "
        "Só para o que a fala cita e ninguém reconheceria trocado por outro da lista; cenário, enfeite e o que já existe não se encomenda (demora e pode falhar). Prefira 1 ou 2, e use cada uma em vários planos. "
        "A descrição diz o que faz reconhecer; 'tamanho_cm' é o de verdade (dá a proporção). Na cena vale 'tam' como nos outros: tam 1 = 60 cm no maior lado, não importa o tamanho real. "
        "Ela aceita 'mov' fica, surge, cai, vem, treme, balanca, flutua, cresce, gira, sobe, cruza_*, voa_camera e, se tem parte que abre, 'abre', 'aberta' e 'fecha'; 'rumo' vira a peça (0 = de frente, 90 = de lado); "
        "'toca' só '0:lado', '0:segura' ou '0:abraca'. Não leva 'rotulo' nem 'estrago': texto dela vai na descrição. Se o juiz achou uma encomenda feia, declare de novo o mesmo nome com a descrição corrigida.\n")


def nota(motor: str = "maquete") -> str:
    l = [f"'{n}' ({d['descricao'][:90].strip()})" for n, d in estante(motor).items()]
    return (NOTA if motor == "maquete" else _massinha().NOTA_ENCOMENDA) + ("Peças prontas de outros vídeos (use pelo nome, sem encomendar): " + "; ".join(l) + ".\n" if l else "")


def para_o_video(nomes: set[str], motor: str = "maquete") -> dict[str, dict]:
    """o que o motor precisa das peças usadas neste vídeo"""
    e = estante(motor)
    if motor == "massinha": return {n: {"massinha": e[n]["codigo"]} for n in sorted(nomes) if n in e}
    return {n: {"peca": e[n]["peca"], "mao": e[n]["mao"]} for n in sorted(nomes) if n in e}


def folha(pecas: list[dict], destino: Path, fundo: str = "ss_laboratorio", quem: dict | None = None) -> Path:
    """Folha de prévia no motor de verdade, uma linha por peça: três quartos, lado, costas e ao lado do apresentador."""
    from . import maquete
    quem = quem or dict(id="host", porte="adulto", jeito="nervoso", pele="#E8B48A", cabelo="capacete", cor_cabelo="#3A2A1E", cor_cabeca="#FFB400", barba="nenhuma", roupa="colete", cor_roupa="#00C8B0", cor_detalhe="#0A1F44")
    planos, base = [], dict(d=.2, luz="dia", camera="parada", efeitos=[], sons=[], numero=None, fundo=fundo)
    for p in pecas:
        planos += [dict(base, quadro="medio", atores=[], coisas=[dict(obj=p["nome"], x=540, y=1000, tam=1.5, prof=0, rumo=g, mov="fica")], cam_livre=[0, 0, .40, 1.02, 10, 0]) for g in (0, 74, 164)]
        planos.append(dict(base, quadro="corpo", atores=[dict(fig="host", x=300, tam=1, mov="fica", prof=0, chaves=[dict(q=0, corpo="aponta", rosto="alegre", vira=.4)])], coisas=[dict(obj=p["nome"], x=790, y=1500, tam=1.0, prof=0, mov="fica")]))
    for i, q in enumerate(planos): q["t"] = round(i * .2, 3)
    props = dict(duracao=round(len(planos) * .2, 3), direcao=dict(paleta="scale"), elenco=[quem], boca=[0] * (len(planos) * 6 + 2), legendas=[], planos=planos, encomendas={p["nome"]: dict(peca=p["peca"], mao=p["mao"]) for p in pecas})
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); maquete._exportar(props, t / "m"); q = t / "q"
        for i in range(len(planos)):
            f = str(round((i * .2 + .1) * maquete.FPS)); r = subprocess.run([maquete._ffmaquete(), str(t / "m" / "cena.glb"), str(t / "m" / "quadros.json"), str(q), f, f, "1"], capture_output=True, text=True, env=maquete._amb())
            if r.returncode != 0: raise ErroFabrica("prévia da oficina falhou: " + (r.stderr or r.stdout)[-300:])
            (q / f"{int(f):05d}.png").rename(t / f"v{i:03d}.png")
        destino.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(t / "v%03d.png"), "-vf", f"scale=360:-2,tile=4x{len(pecas)}", "-frames:v", "1", str(destino)], check=True)
    return destino


if __name__ == "__main__":  # python -m fabrica.oficina folha.png nome [nome...]: folha das peças da estante
    e = estante(); print(folha([e[n] for n in sys.argv[2:]] or list(e.values()), Path(sys.argv[1]).resolve()))

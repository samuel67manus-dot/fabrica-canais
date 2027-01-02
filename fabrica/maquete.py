"""Motor maquete (3D): renderiza a MESMA prancheta do motor 2.5D (orbita_fatos.props) como maquete de vinil.
O maquete/cena.py (Python puro) monta a cena em código e exporta a geometria uma vez; o ffmaquete (fframes, só processador)
desenha os quadros; o ffmpeg junta som, cor e legenda. Sem Blender e sem placa de vídeo: roda no GitHub Actions e no Claude Code na nuvem.
Decisão do dono (27/12/2026): "pode adotar o fframes como motor da fábrica"."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from .config import RAIZ, ErroFabrica

PASTA = RAIZ / "maquete"
PUBLICO = RAIZ / "render" / "public"
TAMANHO = (720, 1280)  # visual antigo: o fframes renderiza aqui e o ffmpeg amplia para 1080x1920
TAMANHO_NOVO = (1080, 1920)  # cenários refeitos com textura (cena.py: NOVO): em tamanho cheio a trama e o azulejo aparecem (1,1 s por quadro em 4 núcleos)
FPS = int(os.environ.get("FABRICA_MAQUETE_FPS", 30))
COR = {"price": "3AC8FF", "scale": "00B4FF", "map": "356BFF", "mind": "8B4FFF", "corte": "428CFF"}  # destaque da legenda (BGR do ASS)
CONTEXTO_JUIZ = (
    "Visual deste canal (motor maquete 3D, direção escolhida pelo dono): o apresentador é um boneco de vinil que atua cada "
    "pedaço da fala dentro de cenários de maquete com luz e câmera de verdade; um plano por pedaço de fala (1 a 2 s), o "
    "número dito aparece em bloco 3D na cena e a legenda de poucas palavras fica embaixo. Cobre se cada plano MOSTRA o que a "
    "fala diz, se o objeto do assunto está no quadro 0 e se o fim fecha com o objeto do gancho. Não peça emoji, cartela fixa nem tipo de "
    "cena do visual antigo: em 'correcoes', fale de falas, ordem, objetos, enquadramento e do que cada plano deve mostrar.")


def _objetos_3d() -> tuple[str, ...]:
    """nomes que maquete/objetos.py sabe montar (lidos do arquivo)"""
    t = (PASTA / "objetos.py").read_text(encoding="utf-8")
    feitos = {n for n in re.findall(r"^def _(\w+)\(r, c", t, re.M)}
    parecidos = re.search(r"PARECIDOS = \{(.*?)\}", t, re.S)
    band = re.search(r"BANDEIRAS = \{(.*?)\}", t, re.S)
    return tuple(sorted(feitos | set(re.findall(r'"(\w+)":', parecidos.group(1) if parecidos else "")) | {"bandeira_" + n for n in re.findall(r'"(\w+)": \(', band.group(1) if band else "")}))


OBJETOS_3D = _objetos_3d()


def catalogo(canal: dict | None = None) -> tuple[str, ...]:
    """o que a prancheta do canal pode usar: os objetos da casa e, com `encomendas: true`, as peças que a oficina já guardou"""
    from . import oficina
    return OBJETOS_3D if not canal or not oficina.ligada(canal) else tuple(sorted({*OBJETOS_3D, *oficina.estante()}))


NOTA_PRANCHETA = (
    "\nMOTOR MAQUETE (3D): este vídeo é renderizado em 3D. Use em 'coisas' e nas mãos só estes objetos: " + ", ".join(OBJETOS_3D) + ". "
    "Outro nome vira uma caixa de papelão. Deixe 'desenhos' vazio (não são desenhados). O quadro é estreito: com dois atores no "
    "mesmo plano use quadro 'corpo' ou 'geral', um em x 300 e outro em x 780. Objeto pousado no chão: use 'prof' (0 a 0.5). "
    "Objeto que o apresentador mostra: ponha na mão dele ('mao_dir' ou 'mao_esq') com corpo 'segura_frente', 'oferece' ou 'segura_alto'. "
    "Todo número ou porcentagem dito na fala entra em 'numero' no plano em que é dito (o motor faz o bloco 3D no alto do quadro); nesse plano "
    "os objetos ficam no chão ou na mão, nunca no alto. O rosto do apresentador tem que ler no celular: ele fica de frente (vira entre -0.4 e 0.4), "
    "com prof até 0.2, e em quadro 'corpo' ou 'medio' na maioria dos planos; 'geral' só para mostrar o cenário ou dois atores. "
    "Não ponha 'fumaca' na frente de um ator. 'manhattan' é Manhattan de verdade em miniatura (2,6 x 3 km, prédios no lugar e na altura reais, com o Empire State); estrago 1 = com um cubo de 1 km pousado: só quando a fala fala de Nova York ou compara tamanho com uma cidade. 'placa_dia' é uma placa grande de madeira com até 10 letras no 'rotulo' (estrago 1 = pernas altas, lê acima do ator; 5 = alta e com neve em cima): uma de cada lado, tam 1.4, prof 0.3, x 215 e 760, diz num olhar o que é cada lado. 'bola_neve': 'cruza_dir' sai de (x, y) e cai do outro lado; 'vem' chega do fundo e estoura em (x, y) na hora 'ate' (com 'leva_na_cabeca' e 'perde_chapeu' na mesma hora). 'urso' (em pé, de gorro): 'sobe' salta de um 'monte_neve' com uma bola na pata, 'ergue', 'ataca' joga na hora 'q', 'acena'. Quando a fala diz que ele chuta, empurra ou pega um objeto, o objeto fica encostado nele "
    "(x a no máximo 200 do x do ator, mesma prof). 'dinheiro' é um maço de notas com '$100' escrito. "
    "Tamanho é de verdade: 'tam' 1 é um objeto de 60 cm ao lado de um boneco de 1,5 m. Para mostrar escala, mude o tamanho na cena: "
    "o maior com tam 4 a 7 e 'atras', o menor com tam 0.5, e o ator com tam 0.4 a 0.6 ao lado do gigante. Coisas que crescem de uma cena "
    "para a outra têm que crescer no tam (milhão 1, bilhão 3, trilhão 7). No 1º plano o objeto do assunto já está inteiro no quadro, "
    "o rosto do apresentador mostra a emoção do gancho, e o número do gancho vem em 'numero'. "
    "País se mostra com a bandeira de verdade ('bandeira_holanda', 'bandeira_belgica'...), nunca com placa 'A'/'B' nem bandeira lisa; fronteira é "
    "'fronteira' no chão (prof 0.1, tam 3 a 5) com uma bandeira de cada lado. 'porta' sozinha não lê: ponha a 'casa' no mesmo plano, encostada. "
    "Em quadro 'close' o ator não segura nada (o objeto tapa o rosto): mostre o objeto em 'medio' ou 'corpo', ao lado dele. "
    "'grafico' sobe e 'grafico_queda' desce: use o que a fala diz. 'Um em quatro' se mostra com 'plateia' (4 pessoas, 1 acesa). "
    "Proporção no tempo (80% antes, 20% depois) se mostra com 'linha_tempo' no chão (prof 0.1, tam 3 a 4), sem nada na frente. "
    "Objeto não fica solto no ar: tudo que não é sol, lua, nuvem, planeta ou estrela leva 'prof'. "
    "Não repita o mesmo fundo e o mesmo enquadramento em dois planos seguidos. "
    "O juiz olha a imagem sem som: em cada plano a tela mostra o substantivo que a fala diz naquele instante (fala 'no farms' = campo vazio, "
    "não uma árvore; fala 'moved doors' = alguém carregando a porta). Quando a fala tem verbo de ação com o objeto (rewind, push, open, carry), "
    "o objeto fica na mão do apresentador ou encostado nele. No máximo uma 'placa' por plano e nunca placa em cima de outra coisa. "
    "A virada se vê na imagem (o objeto muda de tamanho, lado ou dono), não só no letreiro. Um 'numero' nunca entrega a resposta antes de a fala "
    "fazer a pergunta. Não use cenário de outra época ou lugar sem a fala pedir. Não repita a mesma pose do apresentador em planos seguidos, "
    "e no último plano ele toca o objeto do gancho. "
    "Nos cenários ss_ (visual novo) há mais: 'mov' da coisa faz 'abre' (porta escancara), 'fresta' (entreabre), 'pancada' (batem do outro lado), 'vem' (chega perto), "
    "'volta' (o ponteiro dá uma volta) e 'alarme'; 'rotulo' escreve até 16 letras na placa do objeto ('LOCKED', 'TRILLION SECONDS'); 'estrago' 0 a 3 amassa e fura a porta; "
    "'andou' 0 a 1 é quanto da volta o relógio já andou (0 parado no 12); 'toca' do ator encosta a mão no objeto ('0:volante', '0:sino', '0:placa'); numero com 'nega' leva um X e cai. "
    "ATUAÇÃO (captura de ator, em 'acoes' do ator, com a chave 'parado' por baixo): cai, desmaia, voa ('voa'), recua (leva_no_peito, leva_na_cabeca), empurra_forte, puxa, agachado, ajoelha, trota, corre, pula, "
    "debate, soca, joga_as_maos. GESTO NA PALAVRA (q = hora da palavra no plano; ate = quando a pose seguinte entra): olha_relogio (olha o pulso: hora, prazo, espera), "
    "aponta_dir e aponta_esq (vira e estende o braço para o que está daquele lado da tela; deixe um braço de distância), escuta_dir e escuta_esq (presta atenção na porta daquele lado e recua), "
    "solta (junta as mãos e abre os braços: larga, some, vai embora). Só quando a fala diz isso e a mão está livre; um por plano. As duas mãos seguram de verdade com 'toca': '0:abraca', '0:agarra' (volante), '0:segura' (folha da porta), '0:empurra' (relógio), '0:ponteiro', '0:risca' (calendário). 'perde_chapeu' faz o capacete voar. "
    "Mamute: 'vem', 'bufa' (barre de tromba erguida), 'ataca' (corre para a câmera, campo 'de'). Porta: 'aberta', 'estrago' 1 amassada, 2 muito amassada, 3 presas furando, 4 abre para um clarão. 'volta' pinta o rastro do ponteiro. "
    "Número que é o auge do vídeo pode ir na placa do próprio objeto gigante ('rotulo': '31,700 YEARS'). "
    "Uma única cena errada trava a nota do vídeo em 7. As que mais travaram: dois planos seguidos com o mesmo bicho ou ator na mesma pose; pés fora do chão; ator parado ao lado do objeto sem tocar; "
    "bicho ou objeto de costas ou cortado na borda; a surpresa mostrada antes da hora; a mesma cara de susto em mais de 3 planos. "
    "Câmera 'contra' olha de baixo (gigante) e 'cima' olha do alto (trilha, multidão). "
    "Aprendido com o juiz: varie o lado do apresentador, o tamanho e a altura da câmera a cada plano; braços abertos no máximo em 2 planos; o mesmo objeto guarda rótulo, cor e "
    "acessórios até o fim; a ação do último plano ainda não aconteceu em plano nenhum antes dele; o rótulo e o mostrador do relógio nunca ficam atrás do ator nem da placa de número. "
    "REGRAS DE ESTADO (laboratório 29/12, maquete/confere.py cobra as que dá): 1) o que a fala cita muda de estado NA palavra, e o plano é cortado para que essa mudança caia antes de 60% dele; o 'não' de um palpite ganha um plano só seu. "
    "2) O contador mostra o estado que a fala diz agora, nunca o final: 'start', 'walk in' = ponteiro no 12 e mostrador vazio (andou 0); 'walk out', 'opens today' = volta fechada (andou 1). "
    "3) As mãos do apresentador fazem alguma coisa em todo plano: seguram, empurram, riscam, dão corda ('0:corda') ou reagem; braço pendurado não. Ele nunca é menor que 6,5% da altura da tela na cabeça. "
    "4) Um letreiro por plano: com 'numero' na tela, os objetos ficam sem 'rotulo' (a cor já diz qual é). 5) Causa e efeito no mesmo quadro: a porta abre junto com o ponteiro ('abre_junto'). "
    "6) Perigo se lê sem texto: porta trancada tem barras e cadeado ('tranca', estrago 6), não só a placa LOCKED. 7) Ideia abstrata leva gente dentro (bebê e velho nas duas pontas da 'sua vida'), não um diagrama. "
    "8) O apresentador olha para a coisa nova do plano, não para a câmera. 9) Objeto pendurado balança pela alça e mostra em que está preso.\n")


def _ffmaquete() -> str:
    if os.environ.get("FABRICA_FFMAQUETE"):
        return os.environ["FABRICA_FFMAQUETE"]
    for nome in ("ffmaquete", "ffmaquete.exe"):
        p = PASTA / "ff" / "target" / "release" / nome
        if p.exists():
            return str(p)
    raise ErroFabrica("motor maquete: falta compilar maquete/ff (cargo build --release; com AVX2, RUSTFLAGS='-C target-cpu=x86-64-v3') ou definir FABRICA_FFMAQUETE")


PRONTOS = {"mt_sala_mapas", "mt_fronteira", "mt_montanha", "mt_estreito", "ptm_cofre", "ptm_mercado", "ptm_biblioteca", "ptm_rua73", "mb_auditorio", "mb_porta", "mb_corredor", "mb_cerebro", "cdc_cozinha", "cdc_oficina", "cdc_microondas", "cdc_lasanha", "tbf_bairro", "tbf_quintal", "tbf_rua", "tbf_campus", "tbf_ninho"}  # cenários de outros canais já no visual novo (a mesma lista de cena.py)


def _novo(props: dict) -> bool:
    """todos os cenários do vídeo já foram refeitos com textura e luz de três pontos (a mesma regra de NOVO em cena.py)"""
    return bool(props.get("planos")) and all(str(p.get("fundo", "")).startswith(("ss_", "palco_")) or p.get("fundo") in PRONTOS for p in props["planos"])


def _h(t: float) -> str:
    t = max(0.0, t)
    return "%d:%02d:%05.2f" % (t // 3600, t % 3600 // 60, t % 60)


VAO = "  "  # dois espaços: na Poppins Black, com contorno de 9, um espaço só some e as palavras grudam


def alturas_legenda(props: dict, quadros: list[dict]) -> list[int]:
    """Altura da legenda em cada plano: 1500, ou a mais perto disso que não cobre a placa de nome de um relógio."""
    ys, base = [], int(_estilo(props).get("altura", 1500))
    for p in props.get("planos", []):
        a, z = round(p["t"] * FPS), round((p["t"] + p["d"]) * FPS)
        pl = [q["placa"] for q in quadros[a:z] if q.get("placa")]
        # cobertura (em pontos de tela) que a legenda, de 150 de altura, faria nas placas em cada altura possível; ganha a menor, e no empate a mais perto de 1500
        cobre = lambda y: sum((k[2] if len(k) > 2 else 1) * max(0, min(y + 75, k[1] * 1920) - max(y - 75, k[0] * 1920)) for q in pl[::6] for k in q)
        y = min(range(860, 1681, 20), key=lambda y: (round(cobre(y) / max(1, len(pl[::6])) / 6), abs(y - base))) if pl else base
        ys.append(p.get("legenda_y") or y)
    # placa com número que passa pela altura da legenda (a que cai do céu): a fala espera a placa sair da frente
    props["numeros_na_tela"] = {f: [k[:2] for k in q["placa"] if len(k) > 2 and k[2] >= 3] for f, q in enumerate(quadros) if any(len(k) > 2 and k[2] >= 3 for k in q.get("placa") or [])}
    return ys


def _livre(props: dict, a: float, z: float, y: int) -> float:
    """1º instante entre a e z em que a legenda na altura y não tapa um número escrito em cena (espera no máximo 0,4 s)"""
    nums = props.get("numeros_na_tela") or {}
    tapa = lambda t: any(min(y + 75, b * 1920) - max(y - 75, c * 1920) > 12 for c, b in nums.get(round(t * FPS), ()))
    ruins = [k for k in range(int(min(z - a, .4) * FPS) + 1) if tapa(a + k / FPS)]
    return a + (ruins[-1] + 1) / FPS if ruins and a + (ruins[-1] + 1) / FPS < z and not tapa(a + (ruins[-1] + 1) / FPS) else a


def legenda_ass(props: dict, alturas: list[int] | None = None) -> str:
    """Legenda embaixo, até 4 palavras, a palavra falada em cor; e o texto do gancho no topo durante o 1º plano."""
    cor = COR.get((props.get("direcao") or {}).get("paleta"), "3AC8FF")
    if props.get("largo"):
        return _legenda_larga(props, cor)
    if _estilo(props):
        return _legenda_cara(props, alturas)
    o = ("[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n[V4+ Styles]\n"
         "Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,BorderStyle\n"
         "Style: L,Poppins Black,128,&H00FFFFFF,&H00140C0A,&H90000000,0,9,4,5,50,50,0,1\n"
         "Style: H,Poppins Black,104,&H00FFFFFF,&H00140C0A,&H90000000,0,9,4,8,50,50,120,1\n"
         "[Events]\nFormat: Layer,Start,End,Style,Text\n")
    limpa = lambda s: s.replace("{", "(").replace("}", ")").replace("\\", "/").replace("\n", " ")
    if props.get("gancho") and props.get("planos"):
        p0 = props["planos"][0]
        if not p0.get("numero"):
            palavras = limpa(props["gancho"]).upper().split()
            meio = (len(palavras) + 1) // 2 if len(palavras) > 3 else len(palavras)
            texto = VAO.join(palavras[:meio]) + ("\\N{\\c&H" + cor + "&}" + VAO.join(palavras[meio:]) if palavras[meio:] else "")
            o += f"Dialogue: 1,{_h(0)},{_h(max(1.2, p0['d']))},H,{{\\an8\\fscx{min(100, int(1500 / max(1, max(len(' '.join(palavras[:meio])), len(' '.join(palavras[meio:]))))))}}}{texto}\n"
    legs = props.get("legendas", [])
    for n, (ini, fim, texto, tempos) in enumerate(legs):
        if n + 1 < len(legs):
            fim = min(fim, legs[n + 1][0])  # duas falas nunca dividem o mesmo quadro (ficavam uma por cima da outra)
        ws = limpa(texto).upper().split()
        if not ws:
            continue
        if n == 0:
            ini = 0.0  # a 1ª fala já está escrita no quadro 0 (quem vê mudo lê antes de ouvir)
        ts = list(tempos)[:len(ws)] + [ini] * (len(ws) - len(tempos))
        esc = min(100, int(1900 / max(1, len(VAO.join(ws)))))
        for k in range(len(ws)):
            a, z = (ini if k == 0 else ts[k]), (ts[k + 1] if k + 1 < len(ws) else fim)
            if z <= a:
                continue
            tx = VAO.join(("{\\c&H" + cor + "&}" + w + "{\\c&HFFFFFF&}") if j == k else w for j, w in enumerate(ws))
            cortes = [p["t"] for p in props.get("planos", [])] if alturas else []
            meio = [c for c in cortes if a + .02 < c < z - .02]  # o plano troca no meio da palavra: a legenda troca de altura no corte
            pop = f"\\fscx{int(esc * .82)}\\fscy82\\t(0,110,\\fscx{int(esc * 1.04)}\\fscy104)\\t(110,190,\\fscx{esc}\\fscy100)" if k == 0 else f"\\fscx{esc}"
            for i, (e, s) in enumerate(zip([a, *meio], [*meio, z])):
                y = alturas[max(0, sum(1 for c in cortes if c <= e + .021) - 1)] if alturas else 1500
                e = _livre(props, e, s, y)
                if s - e < .02: continue
                o += f"Dialogue: 0,{_h(e)},{_h(s)},L,{{\\pos(540,{y}){pop if i == 0 else f'\\fscx{esc}'}}}{tx}\n"
    return o


def _estilo(props: dict) -> dict:
    """a legenda do canal (motor_25d.cara.legenda); vazio = a de sempre"""
    return (props.get("cara") or {}).get("legenda") or {}


_metricas: dict = {}


def _metrica(arquivo: str) -> tuple:
    """(largura de cada letra em em, subida, descida, altura da maiúscula, nome completo): o que é preciso para pôr fundo atrás de uma palavra"""
    if arquivo not in _metricas:
        from fontTools.ttLib import TTFont
        f = TTFont(str(PASTA / "fontes" / arquivo)); u = f["head"].unitsPerEm; cm, h = f.getBestCmap(), f["hmtx"]
        _metricas[arquivo] = ({chr(c): h[g][0] / u for c, g in cm.items()}, f["OS/2"].usWinAscent / u, f["OS/2"].usWinDescent / u, f["OS/2"].sCapHeight / u, f["name"].getDebugName(4))
    return _metricas[arquivo]


def _bgr(c: str) -> str:
    return (c[5:7] + c[3:5] + c[1:3]).upper()


def _caixa_ass(x0: float, y0: float, x1: float, y1: float, r: float = 0) -> str:
    """retângulo de cantos redondos em desenho do ASS (o ponto 0,0 é o canto da tela)"""
    if r < 1: return f"m {x0:.0f} {y0:.0f} l {x1:.0f} {y0:.0f} {x1:.0f} {y1:.0f} {x0:.0f} {y1:.0f}"
    k = r * .45; p = lambda *v: " ".join(f"{a:.0f}" for a in v)
    return (f"m {p(x0 + r, y0)} l {p(x1 - r, y0)} b {p(x1 - k, y0, x1, y0 + k, x1, y0 + r)} l {p(x1, y1 - r)} b {p(x1, y1 - k, x1 - k, y1, x1 - r, y1)} "
            f"l {p(x0 + r, y1)} b {p(x0 + k, y1, x0, y1 - k, x0, y1 - r)} l {p(x0, y0 + r)} b {p(x0, y0 + k, x0 + k, y0, x0 + r, y0)}")


def _legenda_cara(props: dict, alturas: list[int] | None = None) -> str:
    """Legenda na identidade do canal: letra, caixa, cor, tarja, destaque da palavra falada e jeito de entrar vêm do yaml.
    Tempos, quebra e desvio das placas são os mesmos da legenda de sempre."""
    E = _estilo(props); larg, sobe, desce, cap, nome = _metrica(E["fonte"]); em = E.get("tam", 90); dq = E.get("destaque") or {}; tj = E.get("tarja") or {}
    fs = em * (sobe + desce); vao = " " * int(E.get("vao", 2)); base = int(E.get("altura", 1500)); fio, tinta = E.get("contorno", 0), _bgr(E.get("cor_contorno", "#0a0c14")); brilho = E.get("brilho")
    muda = {"alta": str.upper, "baixa": str.lower}.get(E.get("caixa", "frase"), lambda s: s.capitalize() if s.isupper() and len(s.split()) > 1 else s)
    mede = lambda s, k: sum(larg.get(c, .5) for c in s) * em * k
    o = ("[Script Info]\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n[V4+ Styles]\n"
         "Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,BorderStyle\n"
         f"Style: L,{nome},{fs:.1f},&H00{_bgr(E.get('cor', '#ffffff'))},&H00{tinta},&H80000000,0,{fio},{E.get('sombra', 0)},5,40,40,0,1\n"
         f"Style: D,{nome},20,&H00FFFFFF,&H00000000,&H00000000,0,0,0,7,0,0,0,1\n"
         "[Events]\nFormat: Layer,Start,End,Style,Text\n")
    limpa = lambda s: s.replace("{", "(").replace("}", ")").replace("\\", "/").replace("\n", " ")
    if props.get("gancho") and props.get("planos") and not props["planos"][0].get("numero"):  # o título do gancho, no alto, na mesma letra
        t = muda(limpa(props["gancho"])).split(); m = (len(t) + 1) // 2 if len(t) > 3 else len(t); ls = [vao.join(t[:m])] + ([vao.join(t[m:])] if t[m:] else []); k = min(1, 960 / max(mede(l, .86) for l in ls)) * .86
        o += f"Dialogue: 6,{_h(0)},{_h(max(1.2, props['planos'][0]['d']))},L,{{\\an8\\pos(540,120)\\fscx{k * 100:.0f}\\fscy{k * 100:.0f}\\bord{max(fio, 7)}\\3c&H{tinta if not tj else _bgr(tj['cor'])}&}}{'\\N'.join(ls)}\n"
    legs, cortes = props.get("legendas", []), [p["t"] for p in props.get("planos", [])] if alturas else []
    entra = E.get("entrada", "seca")
    for n, (ini, fim, texto, tempos) in enumerate(legs):
        if n + 1 < len(legs): fim = min(fim, legs[n + 1][0])
        ws = muda(limpa(texto)).split()
        if not ws: continue
        if n == 0: ini = 0.0
        ts = list(tempos)[:len(ws)] + [ini] * (len(ws) - len(tempos)); L = mede(vao.join(ws), 1); k = min(1, (1000 - 2 * tj.get("folga", 24)) / L); L *= k; pc = f"\\fscx{k * 100:.1f}\\fscy{k * 100:.1f}"
        for j in range(len(ws)):
            a, z = (ini if j == 0 else ts[j]), (ts[j + 1] if j + 1 < len(ws) else fim)
            if z <= a: continue
            meio = [c for c in cortes if a + .02 < c < z - .02]
            for i, (e, s) in enumerate(zip([a, *meio], [*meio, z])):
                y = alturas[max(0, sum(1 for c in cortes if c <= e + .021) - 1)] if alturas else base
                e = _livre(props, e, s, y)
                if s - e < .02: continue
                nasce = j == 0 and i == 0 and n > 0; dy = 0  # a 1ª fala já está escrita no quadro 0
                mexe = {"sobe": lambda x, yy: f"\\move({x},{yy + 26},{x},{yy},0,120)", }.get(entra, lambda x, yy: f"\\pos({x},{yy})") if nasce else lambda x, yy: f"\\pos({x},{yy})"
                pisca = {"suave": "\\fad(110,0)", "pisca": "\\alpha&H40&\\t(30,31,\\alpha&HC0&)\\t(70,71,\\alpha&H00&)"}.get(entra, "") if nasce else ""
                linha = y - fs * k / 2 + sobe * em * k; topo, pe = linha - cap * em * k, linha + .05 * em * k; x0 = 540 - L / 2; xa = x0 + mede(vao.join(ws[:j]) + (vao if j else ""), k); xb = xa + mede(ws[j], k)
                def desenha(camada, forma, cor, op="00"): return f"Dialogue: {camada},{_h(e)},{_h(s)},D,{{\\an7{mexe(0, 0)}{pisca}\\p1\\c&H{_bgr(cor)}&\\1a&H{op}&}}{forma}\n"
                if tj:
                    f, v = tj.get("folga", 24), tj.get("altura", 20); q = (x0 - f, topo - v, x0 + L + f, pe + v + (.16 * em * k if E.get("caixa") != "alta" else 0)); r = tj.get("canto", 0)
                    if tj.get("borda"): o += desenha(0, _caixa_ass(q[0] - 6, q[1] - 6, q[2] + 6, q[3] + 6, r + 6 if r else 0), tj["borda"])
                    o += desenha(1, _caixa_ass(*q, r), tj["cor"], tj.get("transparencia", "00"))
                    if tj.get("perigo"):  # pontas listradas de obra, dentro da tarja
                        h, w = q[3] - q[1], 26
                        for x in (q[0] - w, q[2]): o += desenha(1, _caixa_ass(x, q[1], x + w, q[3]), tj["cor"]) + desenha(2, " ".join(f"m {x:.0f} {q[1] + (b + .55) * h / 3:.0f} l {x + w:.0f} {q[1] + b * h / 3:.0f} {x + w:.0f} {q[1] + (b + .45) * h / 3:.0f} {x:.0f} {q[1] + (b + 1) * h / 3:.0f}" for b in range(3)), tj["perigo"])
                if dq.get("fundo"): v = dq.get("altura", 14); o += desenha(3, _caixa_ass(xa - 14, topo - v, xb + 14, pe + v + (.14 * em * k if E.get("caixa") != "alta" else 0), dq.get("canto", 8)), dq["fundo"])
                if dq.get("sublinhado"): o += desenha(3, _caixa_ass(xa - 2, linha + .15 * em * k, xb + 2, linha + .15 * em * k + 9, 4), dq["sublinhado"])
                cor0, cor1 = _bgr(E.get("cor", "#ffffff")), _bgr(dq.get("cor", E.get("cor", "#ffffff"))); fala = lambda c1: vao.join(("{\\c&H" + c1 + "&" + ("\\bord0\\shad0" if dq.get("fundo") else "") + "}" + w + "{\\c&H" + cor0 + "&" + (f"\\bord{fio}\\shad{E.get('sombra', 0)}" if dq.get("fundo") else "") + "}") if q_ == j else w for q_, w in enumerate(ws))
                if brilho:  # néon: um halo escuro que segura a leitura, o halo da cor do tubo e a letra acesa por cima
                    viva = vao.join(("{\\3c&H" + _bgr(dq.get("brilho", brilho)) + "&}" + w + "{\\3c&H" + _bgr(brilho) + "&}") if q_ == j else w for q_, w in enumerate(ws))
                    o += f"Dialogue: 2,{_h(e)},{_h(s)},L,{{{mexe(540, y)}{pisca}{pc}\\bord{fio + 9}\\blur7\\3c&H{tinta}&}}{vao.join(ws)}\n" + f"Dialogue: 4,{_h(e)},{_h(s)},L,{{{mexe(540, y)}{pisca}{pc}\\bord{fio}\\blur4\\3c&H{_bgr(brilho)}&}}{viva}\n"
                    o += f"Dialogue: 5,{_h(e)},{_h(s)},L,{{{mexe(540, y)}{pisca}{pc}\\bord0}}{fala(cor1)}\n"
                else: o += f"Dialogue: 5,{_h(e)},{_h(s)},L,{{{mexe(540, y)}{pisca}{pc}}}{fala(cor1)}\n"
    return o


def filtro_cor(props: dict) -> str:
    """cor final do vídeo novo: contraste, temperatura, sombras e vinheta do canal; sem `cara`, a de sempre"""
    L = (props.get("cara") or {}).get("cor") or {}
    f = f"eq=contrast={L.get('contraste', 1.03)}:saturation={L.get('saturacao', 1.04)}" + (f":gamma={L['gama']}" if L.get("gama") else "")
    if L.get("temperatura"): f += f",colortemperature=temperature={L['temperatura']}:mix={L.get('mistura', 1)}:pl=1"
    if L.get("sombras") or L.get("luzes"): (a, b, c), (d, e, g) = L.get("sombras") or (0, 0, 0), L.get("luzes") or (0, 0, 0); f += f",colorbalance=rs={a}:gs={b}:bs={c}:rh={d}:gh={e}:bh={g}"
    if L.get("preto"): f += f",curves=all='0/{L['preto']} 1/{L.get('branco', 1)}'"
    v = L.get("vinheta", "PI/9"); return f + (f",vignette={v}" if v else "")


def _fontes(props: dict, pasta: Path) -> None:
    pasta.mkdir(exist_ok=True); shutil.copy(PASTA / "fontes" / "Poppins-Black.ttf", pasta)
    if _estilo(props): shutil.copy(PASTA / "fontes" / _estilo(props)["fonte"], pasta)


def _legenda_larga(props: dict, cor: str) -> str:
    """Vídeo longo 16:9: legenda embaixo com a palavra falada em cor e o cartão do capítulo nos 3 primeiros segundos."""
    o = ("[Script Info]\nPlayResX: 1920\nPlayResY: 1080\nWrapStyle: 2\n[V4+ Styles]\n"
         "Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,BorderStyle\n"
         "Style: L,Poppins Black,76,&H00FFFFFF,&H00140C0A,&H90000000,0,7,3,2,120,120,70,1\n"
         "Style: C,Poppins Black,64,&H00FFFFFF,&H00140C0A,&H90000000,0,6,3,7,70,70,60,1\n"
         "[Events]\nFormat: Layer,Start,End,Style,Text\n")
    limpa = lambda s: s.replace("{", "(").replace("}", ")").replace("\\", "/").replace("\n", " ")
    cap = props.get("capitulo")
    if cap:
        o += f"Dialogue: 1,{_h(0.2)},{_h(3.4)},C,{{\\fad(200,300)\\c&H{cor}&}}{cap['n']}. {{\\c&HFFFFFF&}}{limpa(cap['nome']).upper()}\\N{{\\fs40}}{limpa(cap['origem'])}\n"
    legs = props.get("legendas", [])
    for n, (ini, fim, texto, tempos) in enumerate(legs):
        if n + 1 < len(legs):
            fim = min(fim, legs[n + 1][0])
        ws = limpa(texto).split()
        ts = list(tempos)[:len(ws)] + [ini] * (len(ws) - len(tempos))
        for k in range(len(ws)):
            a, z = (ini if k == 0 else ts[k]), (ts[k + 1] if k + 1 < len(ws) else fim)
            if z > a:
                o += f"Dialogue: 0,{_h(a)},{_h(z)},L," + VAO.join(("{\\c&H" + cor + "&}" + w + "{\\c&HFFFFFF&}") if j == k else w for j, w in enumerate(ws)) + "\n"
    return o


def _som(props: dict, wav: Path, saida: Path) -> None:
    """narração + música do canal + efeitos da prancheta (render/public/sfx), no volume de Shorts"""
    entradas, filtros, nomes = ["-i", str(wav)], ["[0:a]aresample=48000,volume=1.0[v0]"], ["[v0]"]
    mus = props.get("musica"); faixa = None
    if mus and mus["arquivo"].startswith("estilo:"):  # trilha própria feita em código, na duração do vídeo (maquete/musica.py)
        from maquete import musica
        import wave
        faixa = saida.parent / "trilha.wav"; y = musica.compoe(mus["arquivo"].split(":", 1)[1], props["duracao"])
        with wave.open(str(faixa), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(musica.SR); w.writeframes((y * 32767).astype("<i2").tobytes())
    elif mus and (PUBLICO / mus["arquivo"]).exists():
        faixa = PUBLICO / mus["arquivo"]
    if faixa:
        entradas += ["-stream_loop", "-1", "-i", str(faixa)]
        filtros.append(f"[1:a]aresample=48000,volume={mus.get('volume', 0.1)}[m]"); nomes.append("[m]")
    n = len(entradas) // 2 if not mus else 2
    n = sum(1 for x in entradas if x == "-i")
    for p in props.get("planos", []):
        for s in (p.get("sons") or []) + ([{"nome": "numero", "q": p["numero"].get("q", 0) if p["numero"].get("ate", 1) < 1 else 0.05}] if p.get("numero") else []):
            arq = PUBLICO / "sfx" / f"{s['nome']}.mp3"
            if not arq.exists():
                continue
            ms = int(max(0, p["t"] + s.get("q", 0) * p["d"]) * 1000)
            entradas += ["-i", str(arq)]
            filtros.append(f"[{n}:a]aresample=48000,volume=0.5,adelay={ms}:all=1[s{n}]"); nomes.append(f"[s{n}]"); n += 1
    filtros.append(f"{''.join(nomes)}amix=inputs={len(nomes)}:normalize=0:duration=longest,atrim=0:{props['duracao']:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", *entradas, "-filter_complex", ";".join(filtros), "-map", "[a]", "-ar", "48000", str(saida)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise ErroFabrica("motor maquete: som falhou: " + r.stderr[-400:])


def _amb() -> dict:
    amb = os.environ.copy()
    if os.environ.get("FABRICA_FF_DLLS"):  # no Windows as DLLs do ffmpeg ficam fora do PATH
        amb["PATH"] = os.environ["FABRICA_FF_DLLS"] + os.pathsep + amb.get("PATH", "")
        amb["LD_LIBRARY_PATH"] = os.environ["FABRICA_FF_DLLS"] + os.pathsep + amb.get("LD_LIBRARY_PATH", "")  # Linux (nuvem)
    return amb


def _exportar(props: dict, trab: Path) -> None:
    """Monta a cena e exporta cena.glb + quadros.json. Mesmos props = não exporta de novo (a porta da
    prancheta já exportou; o render final reaproveita)."""
    txt = json.dumps(props, ensure_ascii=False)
    arq = trab / "props.json"
    if arq.exists() and arq.read_text(encoding="utf-8") == txt and (trab / "cena.glb").exists() and (trab / "quadros.json").exists():
        return
    shutil.rmtree(trab, ignore_errors=True); trab.mkdir(parents=True)
    arq.write_text(txt, encoding="utf-8")
    larg, alt = (1280, 720) if props.get("largo") else TAMANHO_NOVO if _novo(props) else TAMANHO
    r = subprocess.run([sys.executable, str(PASTA / "cena.py"), str(arq), str(trab), str(larg), str(alt)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0 or not (trab / "quadros.json").exists():
        raise ErroFabrica("motor maquete: a montagem da cena falhou: " + (r.stderr or r.stdout)[-600:])


def parados(props: dict, pasta: Path, maximo: int = 16) -> list[dict]:
    """Um quadro parado por plano (até `maximo`, o 1º é o quadro 0), sem legenda e sem som, em pasta/juiz-prancheta.
    Custa a exportação e alguns quadros, não o vídeo inteiro. Devolve [{arquivo, plano, t, trecho, quadro, fundo}]."""
    trab = Path(pasta).resolve() / "maquete"
    _exportar(props, trab)
    total = len(json.loads((trab / "quadros.json").read_text(encoding="utf-8"))["quadros"])
    P = props["planos"]
    escolhidos = sorted({round(k * (len(P) - 1) / max(1, min(maximo, len(P)) - 1)) for k in range(min(maximo, len(P)))})
    bruto = trab / "parados"; shutil.rmtree(bruto, ignore_errors=True)
    saida = Path(pasta).resolve() / "juiz-prancheta"; shutil.rmtree(saida, ignore_errors=True); saida.mkdir(parents=True)
    info = []
    for i in escolhidos:
        pl = P[i]
        f = 0 if i == 0 else min(total - 1, int((pl["t"] + pl["d"] * 0.6) * FPS))
        r = subprocess.run([_ffmaquete(), str(trab / "cena.glb"), str(trab / "quadros.json"), str(bruto), str(f), str(f), "1"],
                           capture_output=True, text=True, env=_amb())
        png = bruto / f"{f:05d}.png"
        if r.returncode != 0 or not png.exists():
            raise ErroFabrica(f"motor maquete: quadro parado {f} falhou (código {r.returncode}): " + (r.stderr or r.stdout)[-300:])
        nome = f"p{i + 1:02d}-{f / FPS:05.1f}s.jpg"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(png), "-vf", (f"format=yuv444p,{filtro_cor(props)}," if (props.get("cara") or {}).get("cor") else "") + "scale=540:-2", "-q:v", "4", str(saida / nome)], check=True)
        info.append({"arquivo": nome, "plano": i + 1, "t": round(f / FPS, 1), "trecho": pl.get("trecho", ""), "quadro": pl.get("quadro", ""),
                     "fundo": pl.get("fundo", ""), "numero": (pl.get("numero") or {}).get("texto", "")})
    shutil.rmtree(bruto, ignore_errors=True)
    return info


def renderizar(props: dict, wav: Path, destino: Path, rascunho: bool = False) -> Path:
    """Devolve o MP4 final (1080x1920, 30 fps, som em -14 LUFS). rascunho: só os 3 primeiros segundos."""
    destino = Path(destino).resolve(); pasta = destino.parent; trab = pasta / "maquete"
    if rascunho:
        props = {**props, "duracao": min(3.0, props["duracao"])}
    _exportar(props, trab)
    shutil.copy(trab / "props.json", destino.with_name("props.json"))
    final = "1920:1080" if props.get("largo") else "1080:1920"
    shutil.rmtree(trab / "q", ignore_errors=True)
    r = subprocess.run([_ffmaquete(), str(trab / "cena.glb"), str(trab / "quadros.json"), str(trab / "q")], capture_output=True, text=True, env=_amb())
    n = len(list((trab / "q").glob("*.png"))) if (trab / "q").exists() else 0
    if r.returncode != 0 or n == 0:
        raise ErroFabrica(f"motor maquete: o fframes falhou (código {r.returncode}): " + (r.stderr or r.stdout)[-500:])
    (trab / "leg.ass").write_text(legenda_ass(props, alturas_legenda(props, json.loads((trab / "quadros.json").read_text(encoding="utf-8"))["quadros"]) if _novo(props) and not props.get("largo") else None), encoding="utf-8")
    _fontes(props, trab / "fontes")
    _som(props, wav, trab / "mix.wav")
    fim = f"scale={final}:flags=lanczos,setsar=1,noise=alls=2:allf=t,ass=leg.ass:fontsdir=fontes,format=yuv420p[v]"
    filtro = (f"[0:v]format=yuv444p,{filtro_cor(props)},{fim}") if _novo(props) else (  # brilho e cor já saem certos do renderizador
              "[0:v]format=yuv444p,eq=saturation=1.08:contrast=1.03,format=gbrp,split[a][b];[b]curves=all='0/0 0.78/0 1/1',gblur=sigma=12[c];"  # eq só em YUV: em gbrp ele troca as cores
              f"[a][c]blend=all_mode=screen:all_opacity=0.18,vignette=PI/7,scale={final}:flags=lanczos,setsar=1,noise=alls=4:allf=t,"
              "ass=leg.ass:fontsdir=fontes,format=yuv420p[v]")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", "q/%05d.png", "-i", "mix.wav", "-filter_complex", filtro,
                        "-map", "[v]", "-map", "1:a", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-threads", "4", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-t", f"{props['duracao']:.3f}", str(destino)], cwd=trab, capture_output=True, text=True)
    if r.returncode != 0:
        raise ErroFabrica("motor maquete: a montagem falhou: " + r.stderr[-500:])
    if not os.environ.get("FABRICA_MAQUETE_GUARDA"):
        shutil.rmtree(trab / "q", ignore_errors=True); (trab / "cena.glb").unlink(missing_ok=True); (trab / "quadros.json").unlink(missing_ok=True)
    return destino

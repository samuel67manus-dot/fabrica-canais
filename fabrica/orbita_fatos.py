"""Motor 2.5D dos canais de fatos (22/12/2026, pedido dele: "crie os motores de animacao sobre os novos canais criados
baseado no novo metodo de animacao 2.5d"). É a receita Órbita das lendas (fabrica/orbita.py, aprovada no Saci v6) levada
para os explainers: cada pedaço da fala vira um plano com o apresentador do canal numa pose forte, objetos que agem e um
cenário pintado com perto, meio e longe. O roteiro continua o mesmo (fabrica/roteiro.py); muda só o visual.

Cada canal tem o seu motor no yaml (bloco `motor_25d`): apresentador fixo, 5 cenários pintados em código
(render/src/canais25d, sigla do canal no nome), cor da legenda e do número, e a direção própria do canal. O Claude Code
dirige (prancheta), o código valida tudo o que tem regra e calcula o segundo de cada plano pela palavra falada.
Se a prancheta não passar, a fábrica usa o visual antigo (Short) com o mesmo roteiro: o dia não fica sem vídeo."""
from __future__ import annotations

import collections
import json
import os
import re
import statistics
import subprocess
import wave
from pathlib import Path
from typing import Literal

import numpy as np
from pydantic import BaseModel, Field, ValidationError

from . import limite, oficina, orbita, skills
from .config import ErroFabrica, exemplo, regra
from .orbita import Ator, Camera, Coisa, Desenho, Efeito, Figura, Som

PLANOS = (14, 30)
PALAVRAS_PLANO = 6
FPS = 30
# objetos prontos: os da lenda + os do dia a dia (render/src/orbita/objetos25d.tsx)
OBJETOS_25D = ("relogio", "ampulheta", "porta", "bandeira", "carrinho", "celular", "camisa", "dinheiro", "moedas", "ouro",
               "predio", "planeta", "regua", "lupa", "globo", "mapa", "pino", "cerebro", "bolo", "mamute", "sofa", "grafico",
               "holofote", "cartao", "trofeu", "lampada_ideia",
               "carro", "caneta", "tampa_caneta", "garrafa", "lata", "copo", "panela_pressao", "fosforo", "isqueiro", "ziper",
               "fita_adesiva", "microondas", "geladeira", "vaso_sanitario", "torneira", "gota", "gelo", "lampada_led", "pao_forma",
               "codigo_barras", "pote_mel", "banana", "coracao", "lua")
SO_3D = ("piramide", "relogio_vida", "calendario", "estouro", "pegada", "floco", "berco", "mamute_velho", "placa", "cofre", "compras", "nota100", "preco", "cao", "livro_1494", "conta_72", "cracha", "cartao3", "bolso", "pistola_preco", "vara_pesca", "lanterna", "etiqueta_fio", "folha_cal", "forno", "lasanha", "magnetron", "onda", "agua", "corte_lasanha", "pontos", "carrossel", "garfo", "leque")  # só o maquete monta
OBJETOS = orbita.OBJETOS + OBJETOS_25D
NO_AR = orbita.NO_AR | {"planeta", "lampada_ideia", "bandeira", "pino", "relogio", "dinheiro", "cartao", "celular", "mapa", "grafico",
                          "gota", "lua", "coracao", "codigo_barras", "estouro", "floco"}
CATALOGO = json.loads((Path(__file__).parent / "cenarios_25d.json").read_text(encoding="utf-8"))


class CoisaFato(Coisa):
    """objeto dos canais de fatos: no 3D ganha nome escrito e dois movimentos"""
    mov: Literal["fica", "surge", "cai", "voa_camera", "gira", "flutua", "cruza_dir", "cruza_esq", "sobe", "cresce",
                 "treme", "balanca", "chove", "abre", "fresta", "pancada", "vem", "volta", "alarme", "ataca", "bufa", "aberta", "fecha", "enche", "encaixa", "arromba", "entra", "esvazia", "bate", "espreme", "tranca", "abre_junto", "corda", "escorrega", "dobra", "vira", "mira", "corre", "tranco", "boceja", "de_costas", "acende", "aponta", "grita", "acena", "cochicha", "espia", "pousa", "foge", "rasante", "mostra", "ergue", "grava", "xinga", "aula", "acusa", "decola", "solta", "preso"] = Field(
        "fica", description="Só no 3D: na 'porta', 'abre' escancara, 'aberta' já começa aberta, 'fecha' bate sozinha em 0,4 s (abertura do vídeo), 'fresta' entreabre, 'tranca' (com estrago 6) já nasce trancada com o cadeado balançando, 'abre_junto' abre na mesma medida em que o ponteiro da 'volta' anda e 'pancada' leva batidas do outro lado; 'vem' traz do fundo até 'prof'; "
        "no 'relogio', 'volta' faz o ponteiro dar uma volta até o 12 'alarme' toca no 12 e 'corda' (com estrago 1) gira a chave de dar corda, com o ponteiro no 12; no 'mamute_velho', 'bufa' sacode a cabeça e 'ataca' corre do fundo até 'prof' e ergue a tromba; 'enche' faz os países entrarem no 'texas' (ou o Texas no 'alasca') de 'de' até 'andou'; 'encaixa' faz a 'belgica' tentar, bater e girar; no 'corvo' ('rotulo' é a cara: bravo, manso, desconfia, susto, triste, esnobe, dorme) e no 'bando' (rotulo fio, cerca, rede, fila ou longe): grita, aponta (a asa vai no 1º ator), acena, cochicha, espia, pousa, foge, rasante, 'enche' (filhote imita na hora q), 'acende' (de 'de' até 'andou' passam a gritar), 'vira' (viram a cabeça); no corvo com cartaz, 'mostra' estende o papel com a asa e 'ergue' levanta com as duas; 'grava' com estrago 8 é o olho de bem perto com o apresentador refletido; 'gaiola' cai (bate no chão na mão de quem segura) e abre (solta os sete).")
    y: int = Field(ge=-200, le=3200)
    rumo: int = Field(0, ge=-180, le=180, description="Só no 'mamute_velho' 3D: para que lado ele olha (0 = câmera).")
    de: float = Field(1.0, ge=0, le=1.5, description="Só com 'ataca': de que prof ele sai correndo.")
    tam: float = Field(1.0, ge=0.15, le=40)
    andou: float | None = Field(None, ge=0, le=1, description="Só no 'relogio' 3D: quanto da volta o ponteiro já deu (0 = 12 em ponto). Use sempre que o relógio conta a história, para ele não marcar hora qualquer.")
    estrago: int = Field(0, ge=0, le=63, description="Na 'porta' 3D: amassados das pancadas, 1 e 2; 3 = duas presas furam a chapa; 6 = barras e cadeado, que caem quando ela abre. No 'relogio', 1 = chave de dar corda. Na 'placa', 1 = riscada com X. Na porta: 4 = porta inteira que abre para um clarão (não mostra o que há fora); 5 = os dois furos das presas, sem as presas.")
    rotulo: str | None = Field(None, max_length=16, description="Só no 3D: nome escrito no objeto ('MILLION' no relógio, '31' no bolo). Mesma coisa = mesma cor e mesmo nome no vídeo inteiro.")


class Acao(BaseModel):
    """movimento de corpo inteiro capturado de ator (só no 3D): por cima da pose, o rosto continua vindo de 'chaves'"""
    nome: Literal["cai", "leva_no_peito", "leva_na_cabeca", "empurra_forte", "senta", "sentado", "rola", "ajoelha", "agachado", "agachado_anda", "mexe", "pega", "corre", "trota",
                  "pula", "aterrissa", "debate", "soca", "danca_solta", "joga_as_maos", "anda_calmo", "conversa",
                  "olha_relogio", "aponta_dir", "aponta_esq", "escuta_dir", "escuta_esq", "solta"] = Field(description="cai = despenca de costas e fica no chão; leva_no_peito e leva_na_cabeca = tranco; debate = braços e pernas no ar.")
    q: float = Field(0, ge=0, le=1, description="quando começa (0 a 1 do plano)")
    ate: float = Field(1, ge=0, le=1, description="quando volta para a pose")
    vel: float = Field(1, ge=.2, le=3)
    ini: float = Field(0, ge=0, le=5, description="segundo do movimento em que começa")
    para: float = Field(9, ge=0, le=9, description="segundo do movimento em que congela (cai com 1.0 = sentado no chão de pernas para o ar)")
    queixo: int = Field(0, ge=-40, le=50, description="graus que a cabeça ergue, para o rosto aparecer quando o corpo se dobra")
    rumo: int = Field(0, ge=-180, le=180, description="para onde o corpo vira: 0 = câmera, 90 = direita, -90 = esquerda, 180 = de costas")
    dx: int = Field(0, ge=-900, le=900, description="quanto o corpo é levado para o lado, em pontos de tela")
    dprof: float = Field(0, ge=-1, le=1)
    voa: int | None = Field(None, ge=0, le=900, description="altura do arco no ar, em pontos de tela")
    dura: float = Field(.5, ge=.1, le=3, description="segundos que o empurrão ou o voo leva")


class AtorFato(Ator):
    tam: float = Field(1.0, ge=0.3, le=2.6)
    x: int = Field(540, ge=-300, le=1380, description="Só no 3D passa da tela (abaixo de 0 ou acima de 1080): o corpo fica fora e só o braço entra para tocar o objeto.")
    rumo: int = Field(0, ge=-180, le=180, description="Só no 3D: para onde o corpo vira (0 = câmera, 90 = direita, 180 = de costas).")
    dispara: int = Field(0, ge=0, le=3600, description="Só no 3D, com mov corre_*, entra_* ou vem (com vem ele vira e foge para a câmera): corrida de verdade (de lado, inclinado, joelhos altos, os dois pés no ar, poeira atrás); o número é quantos pontos de tela ele atravessa no plano (1300 = o quadro inteiro).")
    breca: float | None = Field(None, ge=.1, le=.95, description="Só no 3D, com 'dispara' e entra_*: em que ponto do plano (0 a 1) ele freia derrapando, com o chapéu balançando.")
    veste: float | None = Field(None, ge=0, le=.9, description="Só no 3D, em figura com 'estampa': em que ponto do plano a camiseta feia cai nela; sem o campo ela já está vestida.")
    lampada: float | None = Field(None, ge=0, le=1, description="Só no 3D, em figura com 'estampa': brilho da lâmpada na cabeça no começo do plano; sem o campo não há lâmpada.")
    lampada_fim: float | None = Field(None, ge=0, le=1, description="Brilho da lâmpada no fim do plano.")
    lampada_q: float = Field(.15, ge=0, le=.9, description="Quando o brilho começa a mudar.")
    lampada_dura: float = Field(.6, ge=.05, le=1, description="Quanto do plano a mudança de brilho leva.")
    cabeca: int = Field(0, ge=-110, le=110, description="Só no 3D: graus que a cabeça gira além do corpo (positivo = para a direita da tela quando ele está de frente); com 'rumo' faz o rosto olhar para a câmera por cima do ombro.")
    cabeca_fim: int | None = Field(None, ge=-110, le=110, description="Só no 3D: até onde a cabeça gira durante o plano (parte de 'cabeca').")
    cabeca_q: float = Field(.4, ge=0, le=.95, description="Quando a cabeça começa a virar para 'cabeca_fim'.")
    cabeca_dura: float = Field(.2, ge=.05, le=1, description="Quanto do plano a virada da cabeça leva.")
    lampada_nasce: float | None = Field(None, ge=0, le=.9, description="Só no 3D: em que ponto do plano a lâmpada brota da tomada na nuca e sobe até o alto da cabeça; antes disso não há lâmpada.")
    encolhe: float | None = Field(None, ge=.3, le=1, description="Só no 3D: a que fração do tamanho ele murcha, em trancos, até 80% do plano (vergonha).")
    cobre: float | None = Field(None, ge=0, le=.9, description="Só no 3D, em figura com 'estampa': em que ponto do plano as mãos correm para tapar a camiseta.")
    queixo: int = Field(0, ge=-30, le=40, description="Só no 3D: graus que a cabeça ergue (olhar para cima, para a lâmpada).")
    encosta: int = Field(0, ge=0, le=25, description="Só no 3D: graus que o corpo cai para trás, apoiado na parede ou no armário atrás dele.")
    acoes: list[Acao] = Field(default_factory=list, max_length=4)
    caverna: float | None = Field(None, ge=0, le=.9, description="Só no 3D: máscara de homem das cavernas. 0 = já está usando; acima de 0 = ela está nas mãos e vai para o rosto nesse ponto do plano.")
    testa: float | None = Field(None, ge=0, le=.9, description="Só no 3D, com 'caverna': quando ele levanta a máscara até a testa (0 = já nasce lá), com as duas mãos; o rosto aparece.")
    prof: float = Field(0, ge=0, le=3.5, description="Distância no cenário; acima de 0.9 só no 3D, para quem é visto de longe.")
    dy: int = Field(0, ge=-900, le=3000, description="Sobe (negativo) ou desce o ator em px; no 3D, 655 no quadro 'geral' é o chão visto do ninho.")
    mascara_vem: Literal["alto", "moita"] | None = Field(None, description="Só no 3D, com 'caverna' acima de 0 e as mãos livres: de onde ela vem. 'alto' = as duas mãos já a seguram acima da cabeça e ela desce no rosto; 'moita' = ela espera pousada na moita e as mãos descem, fecham nas laterais e puxam.")
    pega: float = Field(.2, ge=0, le=.9, description="Com mascara_vem 'moita': em que ponto do plano as mãos fecham na máscara.")
    gesto: Literal["si", "orelha", "bochechas", "cobre"] | None = Field(None, description="Só no 3D: 'cobre' = encolhe um tanto a cada grito do bando e acaba com as duas mãos no alto da cabeça; 'si' recua e aponta o próprio peito; 'orelha' inclina o corpo com a mão em concha na orelha; 'bochechas' as duas mãos no rosto.")
    passo: Literal["largo", "foge", "recua"] | None = Field(None, description="Só no 3D: pernas. 'largo' = passada aberta de quem avança; 'foge' = pernas já correndo no lugar, corpo torto de pânico; 'recua' = pulo para trás de susto no começo do plano.")
    labios: bool = Field(False, description="Só no 3D: o indicador da mão direita nos lábios (silêncio).")
    ponta: bool = Field(False, description="Só no 3D: na ponta dos pés (quem se esgueira).")
    toca_ate: float = Field(1.01, ge=0, le=1.01, description="Só no 3D: quando a mão solta o objeto (0 a 1 do plano).")
    aparece: float | None = Field(None, ge=0, le=.9, description="Só no 3D: em que ponto do plano (0 a 1) ele entra em cena de uma vez (o velho que surge do outro lado da marca).")
    perde_chapeu: float | None = Field(None, ge=0, le=1, description="Só no 3D: quando o capacete voa.")
    chapeu_lado: int = Field(1, ge=-1, le=1)
    toca: str | None = Field(None, pattern=r"^\d:(volante|folha|ouvido|lado|sino|placa|abraca|agarra|empurra|segura|risca|ponteiro|tromba|corda|crista|rolo|puxa|beirada|pino|cobre)$", description="Só no 3D: as mãos encostam neste objeto do plano. "
                             "'0:volante' = 1º item de 'coisas', no volante. porta: volante, folha, ouvido; relogio: lado, sino, placa, abraca (os dois braços, corpo encostado), empurra (as duas mãos na borda, com a ação empurra_forte); porta: agarra (as duas mãos no volante), segura (as duas mãos na folha, com a ação empurra_forte); calendario: risca (a mão no último dia); relogio: ponteiro (a mão empurra o ponteiro), corda (as duas mãos na chave; relógio com estrago 1 e mov corda); caixa: lado; mamute_velho: tromba, agarra (as presas). O ator fica ao lado do objeto, na mesma prof.")


class FiguraFato(Figura):
    estampa: bool = Field(False, description="Só no 3D: usa a camiseta feia com o rosto de um cantor de desenho (sem semelhança com ninguém).")
    mechas: bool = Field(False, description="Só no 3D: barba comprida em mechas (velho).")
    mascara: bool = Field(False, description="Só no 3D: máscara de ladrão nos olhos.")
    jaleco: bool = Field(False, description="Só no 3D: jaleco branco aberto, com crachá e canetas, por cima da roupa.")
    oculos: bool = Field(False, description="Só no 3D: óculos redondos.")
    listras: str | None = Field(None, pattern=r"^#[0-9a-fA-F]{6}$", description="Só no 3D: listras na roupa, desta cor.")
    chupeta: bool = Field(False, description="Só no 3D: bebê (porte 'crianca', cabelo 'gorro', tam 0.6).")


class SomFato(Som):
    nome: Literal["pop", "passo", "brilho", "numero", "corte", "assobio", "susto", "fogo", "impacto", "tique", "portal", "queda", "vento", "soco"]


class NumeroFato(BaseModel):
    texto: str = Field(max_length=12, pattern=r"\d|^HALF$|^NEVER CAUGHT$", description="Como aparece na tela, curto: '31,700', '23%', '72'.")
    nega: bool = Field(False, description="Só no 3D: palpite errado; na metade do plano a placa cai de um lado e leva um X vermelho.")
    q: float = Field(0, ge=0, le=.9, description="Só no 3D: em que ponto do plano (0 a 1) a placa desce; é a hora em que a fala diz o número, nunca antes.")
    desce: float = Field(0, ge=-.12, le=.7, description="Só no 3D: quanto a placa desce do alto (negativo = sobe), em alturas de tela (quando o alto é do que ela conta).")
    q_nega: float = Field(.42, ge=.1, le=.95, description="Só no 3D, com 'nega': em que ponto do plano vem o X (a hora do 'não' na fala).")
    ate: float = Field(1, ge=.1, le=1, description="Só no 3D: em que ponto do plano (0 a 1) a placa sobe de volta para fora do quadro. Menor que 1, ela desce do alto na hora 'q' e a câmera do plano não muda.")
    tam: float = Field(1, ge=.5, le=1, description="Só no 3D: encolhe a placa quando a fala também cita algo que está atrás dela (pirâmide, prédio).")
    rotulo: str = Field(max_length=34, description="De onde vem o número, sem entregar a revelação antes da fala.")


CameraFato = Literal["aproxima", "afasta", "parada", "segue_dir", "segue_esq", "orbita", "mergulho", "inclina", "sobe", "desce", "chicote", "mao", "contra", "cima"]  # contra (de baixo) e cima só no 3D


class PlanoFato(BaseModel):
    cena: int = Field(ge=1, description="Número da cena do roteiro (começa em 1).")
    trecho: str = Field(description="Pedaço exato da fala desta cena que toca neste plano.")
    piada: str = Field(description="Em uma linha: o que se VÊ e por que combina com o trecho.")
    fundo: str = Field(description="Um dos cenários do canal (lista no pedido).")
    luz: Literal["noite", "lampiao", "por_do_sol", "dia", "agua"]
    quadro: Literal["geral", "corpo", "medio", "close"]
    camera: CameraFato = "aproxima"  # type: ignore[valid-type]
    zoom: float = Field(1, ge=.5, le=2.5, description="Só no 3D: chega a câmera perto (1.2 = 20% maior no quadro) sem trocar o 'quadro'.")
    mira_x: int = Field(0, ge=-700, le=700, description="Só no 3D: desloca a mira, em pontos de tela (positivo = olha mais para a direita).")
    mira_y: int = Field(0, ge=-900, le=900, description="Só no 3D: desloca a mira na altura (positivo = olha mais para baixo, menos céu).")
    legenda_y: int = Field(0, ge=0, le=1700, description="Só no 3D: altura fixa da legenda neste plano (860 a 1680); 0 = a fábrica escolhe.")
    mira_fundo: float = Field(0, ge=-2, le=4, description="Só no 3D: leva a câmera para o fundo do cenário, em metros (plano rente ao chão na plateia).")
    avanca: float = Field(0, ge=0, le=14, description="Só no 3D: aproximação lenta a mais até o fim do plano (0.4 = 40% maior), na direção de avanca_x e avanca_y. Acima de 2 vira mergulho até um detalhe pequeno.")
    avanca_x: int = Field(0, ge=-700, le=700, description="Para onde a mira anda durante 'avanca', em pontos de tela (positivo = direita).")
    avanca_y: int = Field(0, ge=-900, le=900, description="O mesmo na altura (positivo = para baixo).")
    penumbra: float = Field(0, ge=0, le=.9, description="Só no 3D: escurece a sala (0 = normal); a lâmpada da cabeça passa a iluminar o plano, e quando ela cai a cena cai junto.")
    preenche: float = Field(0, ge=0, le=3, description="Só no 3D: luz de preenchimento só no rosto do 1º ator, quando a sala está escura (1 = lê bem).")
    cam_livre: list[float] = Field(default=[], max_length=6, description="Só no 3D, para poucos planos: câmera posta na mão: [x, fundo, altura do ponto mirado em metros, altura do quadro em metros, graus por cima, graus para o lado]. Ignora zoom, mira e angulo.")
    cam_fim: list[float] = Field(default=[], max_length=6, description="Onde a 'cam_livre' chega no fim do plano, com os mesmos seis números.")
    angulo: int = Field(0, ge=-15, le=50, description="Só no 3D: graus a mais de câmera por cima (mostra a tampa das coisas).")
    ceu: list[Literal["estrelas", "raios", "brilho"]] = []
    moldura: bool = False
    atores: list[AtorFato] = Field(default=[], max_length=4)
    coisas: list[CoisaFato] = Field(default=[], max_length=7)
    efeitos: list[Efeito] = Field(default=[], max_length=4)
    numero: NumeroFato | None = None
    sons: list[SomFato] = Field(default=[], max_length=4)


class PranchetaFato(BaseModel):
    estampa: bool = Field(False, description="Só no 3D: o apresentador usa a camiseta feia no vídeo inteiro.")
    extras: list[FiguraFato] = Field(default=[], max_length=3, description="Figuras além do apresentador (gente do fato), se precisar.")
    desenhos: list[Desenho] = Field(default=[], max_length=8)
    planos: list[PlanoFato] = Field(min_length=12, max_length=34)


class PranchetaEncomenda(PranchetaFato):
    """a prancheta do canal com `encomendas: true`: pode pedir objeto que o catálogo 3D não tem (fabrica/oficina.py)"""
    encomendas: list[oficina.Encomenda] = Field(default=[], max_length=4, description="Objetos novos do assunto, que não existem na lista nem nas peças prontas. Vazio é o normal.")


# O mesmo esquema sem os campos e valores do 3D: é o que os canais do motor 2.5D (Remotion) pedem ao Claude e mandam ao render.
class Numero25D(BaseModel):
    texto: str = Field(max_length=12, pattern=r"\d", description="Como aparece na tela, curto: '31,700', '23%', '72'.")
    rotulo: str = Field(max_length=34, description="De onde vem o número, sem entregar a revelação antes da fala.")


class Plano25D(BaseModel):
    cena: int = Field(ge=1, description="Número da cena do roteiro (começa em 1).")
    trecho: str = Field(description="Pedaço exato da fala desta cena que toca neste plano.")
    piada: str = Field(description="Em uma linha: o que se VÊ e por que combina com o trecho.")
    fundo: str = Field(description="Um dos cenários do canal (lista no pedido).")
    luz: Literal["noite", "lampiao", "por_do_sol", "dia", "agua"]
    quadro: Literal["geral", "corpo", "medio", "close"]
    camera: Camera = "aproxima"  # type: ignore[valid-type]
    ceu: list[Literal["estrelas", "raios", "brilho"]] = []
    moldura: bool = False
    atores: list[Ator] = Field(default=[], max_length=4)
    coisas: list[Coisa] = Field(default=[], max_length=7)
    efeitos: list[Efeito] = Field(default=[], max_length=4)
    numero: Numero25D | None = None
    sons: list[Som] = Field(default=[], max_length=3)


class Prancheta25D(BaseModel):
    extras: list[Figura] = Field(default=[], max_length=3, description="Figuras além do apresentador (gente do fato), se precisar.")
    desenhos: list[Desenho] = Field(default=[], max_length=8)
    planos: list[Plano25D] = Field(min_length=12, max_length=34)


def em_3d(canal: dict) -> bool:
    return (canal.get("motor_25d") or {}).get("motor") in ("maquete", "massinha")


def motor_3d(canal: dict):
    """o módulo que desenha a prancheta deste canal: massinha (stop motion) ou maquete (vinil)"""
    if (canal.get("motor_25d") or {}).get("motor") == "massinha":
        from . import massinha as motor  # aqui dentro: os motores importam este módulo, e só carrega quem o canal usa
    else:
        from . import maquete as motor
    return motor


# ---------- perfil do canal ----------
def perfil(canal: dict) -> dict:
    m = canal.get("motor_25d") or {}
    if not m:
        raise ErroFabrica(f"{canal.get('slug')}: sem bloco motor_25d no yaml")
    return m


def apresentador(canal: dict) -> Figura:
    return Figura.model_validate({**perfil(canal)["apresentador"], "id": "host"})


def cenarios(canal: dict) -> dict[str, str]:
    return {n: CATALOGO[n] for n in perfil(canal)["cenarios"] if n in CATALOGO}


# 01/01/2027: palco sob medida (maquete/palcos.py). Os vídeos de 8 ou mais usam um lugar só, claro, feito para a história; os ensaios que
# pararam em 7,0 pulavam entre 4 cenários prontos que não tinham a ver com ela. O nome descreve o palco e o motor monta.
CHAO = ("neve", "gelo", "grama", "areia", "asfalto", "terra", "madeira", "azul", "amarelo", "laranja", "verde", "roxo", "rosa", "branco")
LINHA = ("sem", "vermelha", "branca", "amarela", "preta")
HORIZONTE = ("montanhas", "ilhas", "cidade", "campo", "dunas", "mar", "floresta", "parede", "liso")
_PALCO = re.compile(rf"palco_(?:{'|'.join(CHAO)})_(?:{'|'.join(CHAO)})_(?:{'|'.join(LINHA)})_(?:{'|'.join(HORIZONTE)})")
NOTA_PALCO = (f"PALCO SOB MEDIDA (prefira): monte o lugar da história pelo nome 'palco_<chão da esquerda>_<chão da direita>_<linha>_<horizonte>'. Chão: {', '.join(CHAO)}. Linha que corre no meio, da câmera "
              f"ao horizonte: {', '.join(LINHA)}. Horizonte: {', '.join(HORIZONTE)} ('parede' = dentro de casa). Ex.: 'palco_neve_gelo_vermelha_ilhas', 'palco_madeira_madeira_sem_parede'. "
              "Escolha um e use em quase todos os planos: o que varia é o enquadramento ('quadro', 'zoom', 'angulo', 'mira_x', 'mira_y'), o objeto e a ação. Dois chãos só quando a história tem dois lados. "
              "Céu vazio é defeito: em quadro 'geral' ou 'corpo' sem placa de número, use zoom 1.1 a 1.3 e mira_y 100 a 160.")


def tem_palco(canal: dict) -> bool:
    return bool(canal.get("etapas")) and em_3d(canal) and _motor(canal) == "maquete"


# 01/01: de 27 a 31/12 o Corte abriu 5 vezes na oficina e o Tiny 4 vezes no quintal, sempre com o apresentador à esquerda e o
# objeto à direita. No feed e na grade do canal pareciam o mesmo vídeo.
LADOS = ("esquerda", "direita")


CREDITOS = {"manhattan": "Map: OpenCities (opencities.dev), © OpenStreetMap contributors, data under the ODbL. Empire State Building model: sqcgl, CC BY 4.0."}


def creditos(pr) -> list[str]:
    """crédito obrigatório de dado de terceiro usado na prancheta; vai na descrição do vídeo"""
    return [t for o, t in CREDITOS.items() if pr and any(c.obj == o for p in pr.planos for c in getattr(p, "coisas", ()))]


def direcao(dia) -> dict:
    """Variedade do dia (câmeras, poses, passagem, estilo do número) com a roda das lendas; cor e cenário são do canal."""
    d = orbita.direcao(dia)
    return {k: d[k] for k in ("transicao", "numero", "cameras", "poses")} | {"lado": LADOS[dia.toordinal() % 2]}


def _texto_direcao(dr: dict) -> str:
    return (f"DIREÇÃO DE HOJE (obrigatória; é ela que faz este short não parecer com o de ontem):\n"
            f"- Câmeras do dia, use cada uma 2 a 4 vezes: {', '.join(dr['cameras'])}.\n"
            f"- Poses do dia, use pelo menos 3 no apresentador: {', '.join(dr['poses'])}.\n"
            + (f"- Quadro 0: o apresentador fica à {dr['lado']} e o objeto do outro lado.\n" if dr.get("lado") else "")
            + (f"- Não abra em {' nem em '.join(dr['evita'])}: os últimos vídeos já abriram aí. Escolha outro cenário onde o objeto faça sentido.\n"
               if dr.get("evita") else ""))


# ---------- validação ----------
_nucleo = orbita._nucleo


def _alavancas(canal: dict) -> tuple[int, float]:
    """(palavras por plano, alvo de profundidade): o ajuste automático (fabrica/ajuste.py) mexe nelas via canal.visual."""
    vis = canal.get("visual") or {}
    return int(round(float(vis.get("palavras_plano", PALAVRAS_PLANO)))), float(vis.get("prof_alvo", 0.35))


def _profundidade(P: list[PlanoFato], alvo: float = 0.35) -> list[str]:
    erros = []
    abertos = [p for p in P if p.quadro != "close" and not p.numero]
    fundos = sum(1 for p in abertos if any(a.prof >= 0.2 or a.mov in ("vem", "vai") for a in p.atores) or any((c.prof or 0) >= 0.2 for c in p.coisas))
    if abertos and fundos < alvo * len(abertos):
        erros.append(f"só {fundos} de {len(abertos)} planos abertos usam a profundidade do cenário; o alvo é {alvo:.0%}: alguém ou algo com prof de 0.3 a 0.7, 'vem' ou 'vai'")
    if not any(a.mov in ("vem", "vai") for p in P for a in p.atores):
        erros.append("falta alguém andando pelo cenário em direção à câmera ou para longe ('vem' ou 'vai') em pelo menos 1 plano")
    for n, p in enumerate(P, 1):
        chao = 1400 if p.quadro in ("geral", "corpo") else 1500
        for c in p.coisas:
            if (c.prof is None and not c.atras and c.mov in ("fica", "cai", "surge") and c.obj not in NO_AR and c.y + 190 * c.tam < chao
                    and not p.numero and c.tam < 2.2):
                erros.append(f"plano {n}: '{c.obj}' fica parado no ar; ponha na mão (mao_dir), no chão (prof), grande no centro (tam 2.2+) ou em movimento")
    return erros


def validar(pr: PranchetaFato, canal: dict, cenas: list[dict], dr: dict | None = None) -> list[str]:
    erros: list[str] = []
    P = pr.planos
    figs = {"host"} | {f.id for f in pr.extras}
    des = {d.id for d in pr.desenhos}
    fundos_ok = cenarios(canal) | ({p.fundo: CATALOGO.get(p.fundo, "palco sob medida, de dia") for p in P if _PALCO.fullmatch(p.fundo)} if tem_palco(canal) else {})
    no_3d = em_3d(canal)
    if no_3d:
        objs_3d = motor_3d(canal).catalogo(canal)
        encs = {e.nome for e in getattr(pr, "encomendas", [])} if oficina.ligada(canal) else set()
        erros += _encomendas(pr, encs, objs_3d, _motor(canal)) if oficina.ligada(canal) else []
    if [p.cena for p in P] != sorted(p.cena for p in P):
        erros.append("os planos têm que seguir a ordem das cenas")
    for i, c in enumerate(cenas, 1):
        junto = " ".join(p.trecho for p in P if p.cena == i)
        if _nucleo(junto) != _nucleo(c["fala"]):
            erros.append(f"cena {i}: os trechos juntos dão \"{junto}\", mas a fala é \"{c['fala']}\"")
    if any(p.cena > len(cenas) for p in P):
        erros.append(f"o roteiro tem {len(cenas)} cenas; há plano com cena maior")
    pp, alvo_prof = _alavancas(canal)
    lo, hi = PLANOS[0], max(PLANOS[1], round(PLANOS[1] * PALAVRAS_PLANO / max(pp, 1)))  # menos palavras por plano = mais planos
    if not lo <= len(P) <= hi:
        erros.append(f"{len(P)} planos; o alvo é {lo} a {hi}")
    for n, p in enumerate(P, 1):
        if not _nucleo(p.trecho):
            erros.append(f"plano {n}: trecho vazio")
        if len(_nucleo(p.trecho)) > pp + 1:
            erros.append(f"plano {n}: mais de {pp} palavras; divida em dois planos")
        if p.fundo not in fundos_ok:
            erros.append(f"plano {n}: cenário '{p.fundo}' não é do canal; use {', '.join(fundos_ok)}")
        elif p.luz == "dia" and "noite" in fundos_ok[p.fundo]:
            erros.append(f"plano {n}: luz 'dia' num cenário de noite ('{p.fundo}')")
        for a in p.atores:
            if a.fig not in figs:
                erros.append(f"plano {n}: figura '{a.fig}' não existe; o apresentador é 'host' e os outros vêm em 'extras'")
            if a.chaves[0].q != 0 or [k.q for k in a.chaves] != sorted({k.q for k in a.chaves}):
                erros.append(f"plano {n}: as chaves de '{a.fig}' começam em q=0 e crescem")
            if a.dy < -40 and a.mov != "flutua" and not orbita._apoiado(a, p):  # type: ignore[arg-type]
                erros.append(f"plano {n}: '{a.fig}' está no ar (dy {a.dy}) sem apoio; use dy 0, 'salto', 'flutua' ou algo embaixo")
        for o in [c.obj for c in p.coisas] + [m for a in p.atores for m in (a.mao_esq, a.mao_dir) if m]:
            if no_3d and o not in objs_3d and o not in encs:  # no 3D não há desenho livre: só o que maquete/objetos.py monta
                erros.append(f"plano {n}: objeto '{o}' não existe no 3D; use um destes: {', '.join(objs_3d)}")
            elif not no_3d and o not in des and o not in OBJETOS:
                erros.append(f"plano {n}: objeto '{o}' não existe; use a lista ou desenhe em 'desenhos'")
        if not no_3d and (any(c.mov in ("abre", "fresta", "pancada", "vem", "volta", "alarme", "ataca", "bufa", "aberta") or c.rotulo or c.estrago or c.andou is not None for c in p.coisas) or p.camera in ("contra", "cima") or any(a.toca or a.acoes for a in p.atores)):
            erros.append(f"plano {n}: 'abre', 'vem' e 'rotulo' só existem no motor 3D")
        if not p.atores and not p.coisas and not p.numero:
            erros.append(f"plano {n}: vazio, sem ator nem objeto")
        if p.numero and any(a.dy <= 0 and p.quadro != "geral" for a in p.atores):
            erros.append(f"plano {n}: número e rosto no mesmo lugar; tire o ator ou use quadro 'geral'")
        if n > 1 and (p.fundo, p.quadro) == (P[n - 2].fundo, P[n - 2].quadro):
            erros.append(f"planos {n - 1} e {n}: mesmo fundo e mesmo quadro; troque um dos dois")
    for d in pr.desenhos:
        for k, pc in enumerate(d.pecas, 1):
            if ruim := orbita._caminho_ruim(pc.d):
                erros.append(f"desenho '{d.id}', peça {k}: {ruim}")
    if P[0].fundo != P[-1].fundo or not all(any(a.fig == "host" for a in p.atores) for p in (P[0], P[-1])):
        erros.append("o 1º e o último plano têm que ter o apresentador e o mesmo fundo (o fim emenda no começo)")
    for n, p in enumerate(P, 1):
        host = next((a for a in p.atores if a.fig == "host" and not a.caido), None)
        if not host or p.quadro == "close":
            continue
        for k, c in enumerate(p.coisas):
            if host.toca and (int(host.toca[0]) == k or host.toca.endswith("crista")):  # encostado de propósito
                continue
            if c.atras or c.mov in ("cruza_dir", "cruza_esq", "voa_camera", "chove") or c.obj in ("fumaca", "cheiro", "pegada") or (c.prof or 0) > host.prof + 0.05:
                continue
            if abs(c.x - host.x) < 90 + 110 * c.tam and c.tam >= 1.1 and c.y + 150 * c.tam > 700:
                erros.append(f"plano {n}: '{c.obj}' fica na frente do apresentador e cobre o rosto ou o corpo; afaste em x (dupla em 320 e 770), ponha mais longe (prof) ou 'atras'")
        for a in p.atores:
            if a is not host and not a.caido and a.prof <= host.prof and abs(a.x - host.x) < 220 * a.tam:
                erros.append(f"plano {n}: '{a.fig}' fica na frente do apresentador; afaste em x (dupla em 320 e 770) ou ponha um deles mais longe (prof)")
    # objeto grande colado na borda sai cortado (o juiz cobrou mamute e cronômetro pela metade)
    for n, p in enumerate(P, 1):
        for c in p.coisas:
            if c.prof is None and 1.2 <= c.tam < 4 and c.mov not in ("cruza_dir", "cruza_esq", "voa_camera", "chove") \
                    and (c.x - 140 * c.tam < -40 or c.x + 140 * c.tam > 1120):
                erros.append(f"plano {n}: '{c.obj}' (tam {c.tam}) em x {c.x} sai cortado na borda; traga para perto do centro "
                             f"(entre {int(100 + 140 * c.tam)} e {int(980 - 140 * c.tam)}) ou diminua")
    # 28/12: com o teto de 4 a frase do gancho saía partida em dois planos e o juiz cobrou ('halves' / 'your $100')
    teto1 = 6 if no_3d else 4
    if len(_nucleo(P[0].trecho)) > teto1:
        erros.append(f"plano 1: no máximo {teto1} palavras; o quadro 0 troca rápido para o 2º plano (o juiz cobra plano 1 longo)")
    if no_3d and cenas and len(_nucleo(cenas[0]["fala"])) <= 6 and sum(1 for q in P if q.cena == 1) > 1:
        erros.append("plano 1: a frase do gancho inteira fica num plano só (cena 1 = 1 plano); o juiz cobra frase partida")
    if no_3d and len({q.fundo for q in P if q.cena <= 2}) > 1:
        erros.append("os planos das cenas 1 e 2 ficam no mesmo cenário, com o objeto do gancho na tela: nos 6 s iniciais "
                     "muda só o quadro (geral, corpo, medio, close), não o lugar")
    if P[0].camera in ("chicote", "afasta"):
        erros.append("plano 1: câmera 'chicote' ou 'afasta' borra ou esconde o quadro 0; use outra")
    if not P[0].coisas:
        erros.append("plano 1: o quadro 0 mostra O OBJETO do assunto, grande (coisas com tam 1.6 ou mais), ao lado do apresentador")
    # 25/12: quadro 0 foi a queixa de 7 em 7 vídeos julgados (objeto tapado, cortado, pequeno ou entrando depois)
    perto = [c for c in P[0].coisas if not (no_3d and (c.prof or 0) >= 0.6)]  # no 3D o que está no fundo é cenário (a porta da sala)
    if perto:
        maior = max(perto, key=lambda c: c.tam)
        h0 = next((a for a in P[0].atores if a.fig == 'host'), None)
        if maior.tam < 1.6 or maior.atras or maior.q > 0 or maior.mov in ('surge', 'cai', 'cruza_dir', 'cruza_esq', 'voa_camera', 'chove'):
            erros.append(f"plano 1: '{maior.obj}' tem que estar inteiro na tela desde o quadro 0: tam 1.6 ou mais, q 0, sem 'atras' e sem entrar depois (surge, cai, cruza)")
        if h0 and not (h0.toca or '').endswith('crista') and abs(maior.x - h0.x) < 90 + 110 * maior.tam:
            erros.append(f"plano 1: o apresentador e '{maior.obj}' se tapam no quadro 0; ponha um em cada lado (dupla em 320 e 770)")
        for c in perto:
            if c is not maior and (c.tam < 1.0 or abs(c.x - maior.x) < 110 * (c.tam + maior.tam)):
                erros.append(f"plano 1: '{c.obj}' fica pequeno ou escondido atrás de '{maior.obj}' no quadro 0; aumente e afaste, ponha na mão do apresentador (mao_dir) ou tire")
        if len(P[0].coisas) > 3:
            erros.append('plano 1: no máximo 3 objetos no quadro 0; quem vê mudo tem 1 segundo para entender')
    if len({p.fundo for p in P}) < 4:
        erros.append("menos de 4 cenários diferentes")
    if len({p.quadro for p in P}) < 3:
        erros.append("use pelo menos 3 quadros diferentes (geral, corpo, medio, close)")
    numeros = [n for n, p in enumerate(P, 1) if p.numero]
    if not numeros and any(c.get("numero") for c in cenas):
        erros.append("o roteiro tem número: ponha o número dito na tela, num plano só dele ('numero')")
    com_troca = sum(1 for p in P if any(len(a.chaves) > 1 for a in p.atores) or any(c.mov not in ("fica", "flutua") for c in p.coisas))
    if com_troca < 0.6 * len(P):
        erros.append(f"só {com_troca} de {len(P)} planos têm troca de pose ou objeto agindo; o alvo é 60%")
    sem_host = [n for n, p in enumerate(P, 1) if not any(a.fig == "host" for a in p.atores)]
    if len(sem_host) > 0.45 * len(P):
        erros.append(f"o apresentador some em {len(sem_host)} de {len(P)} planos; ele é a cara do canal: no máximo 45% sem ele")
    if dr and not no_3d:
        if P[0].fundo in dr.get("evita", ()):
            erros.append(f"plano 1: os últimos vídeos já abriram em '{P[0].fundo}'; abra (e feche) em outro cenário do canal")
        h1 = next((a for a in P[0].atores if a.fig == "host"), None)
        if h1 and dr.get("lado") and (h1.x < 540) != (dr["lado"] == "esquerda"):
            erros.append(f"plano 1: hoje o apresentador fica à {dr['lado']} (x {'320' if dr['lado'] == 'esquerda' else '770'}) e o objeto do outro lado")
    if dr:
        poses = collections.Counter(k.corpo for p in P for a in p.atores if a.fig == "host" for k in {k.corpo: k for k in a.chaves}.values() if not (k.corpo == "parado" and (a.acoes or a.toca)))  # "parado" com ação por cima é só a base do rosto
        erros += [f"o apresentador usa a pose '{n}' em {q} planos; o máximo é {orbita.MAX_POSE}" for n, q in poses.items() if q > orbita.MAX_POSE]
        if len(set(poses) & set(dr["poses"])) < 3:
            erros.append(f"use pelo menos 3 das poses do dia no apresentador ({', '.join(dr['poses'])})")
        cams = collections.Counter(p.camera for p in P)
        if cams.get("aproxima", 0) > 0.4 * len(P):
            erros.append(f"câmera 'aproxima' em {cams['aproxima']} de {len(P)} planos; o máximo é 40%")
        if faltam := [c for c in dr["cameras"] if not cams.get(c)]:
            erros.append(f"faltou usar a câmera do dia: {', '.join(faltam)}")
        erros += _profundidade(P, alvo_prof)
    return erros


def _motor(canal: dict) -> str:
    return (canal.get("motor_25d") or {}).get("motor") or "maquete"


def _encomendas(pr: PranchetaFato, encs: set[str], catalogo: tuple[str, ...], motor: str = "maquete") -> list[str]:
    """regras das peças novas e das guardadas: nome livre, usada em cena, sem letreiro, mão só onde dá para pegar"""
    casa = motor_3d({"motor_25d": {"motor": motor}}).OBJETOS_3D
    erros, nossas = [], encs | (set(catalogo) - set(casa)); usados = {c.obj for p in pr.planos for c in p.coisas} | {m for p in pr.planos for a in p.atores for m in (a.mao_esq, a.mao_dir) if m}
    if len(encs) < len(getattr(pr, "encomendas", [])):
        erros.append("duas encomendas com o mesmo nome")
    for n in sorted(encs):
        if n in casa:
            erros.append(f"encomenda '{n}': esse objeto já existe no catálogo; use-o sem encomendar")
        if oficina.falhou(n, motor):
            erros.append(f"encomenda '{n}': já tentamos e não saiu; use objetos do catálogo")
        if n not in usados:
            erros.append(f"encomenda '{n}' não aparece em nenhum plano; use-a ou apague")
    for e in getattr(pr, "encomendas", []):
        if not all(0 < v <= 1e7 for v in e.tamanho_cm) or max(e.tamanho_cm) > 60 * min(e.tamanho_cm):
            erros.append(f"encomenda '{e.nome}': tamanho_cm {e.tamanho_cm} não serve; largura, fundo e altura em cm, nenhum menor que 1/60 do maior")
    for n, p in enumerate(pr.planos, 1):
        for c in p.coisas:
            if c.obj in nossas and (c.rotulo or c.estrago or c.andou is not None):
                erros.append(f"plano {n}: '{c.obj}' é peça encomendada: não leva 'rotulo', 'estrago' nem 'andou'")
        for a in p.atores:
            if a.toca and a.toca[0].isdigit() and int(a.toca[0]) < len(p.coisas) and p.coisas[int(a.toca[0])].obj in nossas and a.toca[2:] not in ("lado", "segura", "abraca"):
                erros.append(f"plano {n}: em '{p.coisas[int(a.toca[0])].obj}' a mão só pega com 'lado', 'segura' ou 'abraca'")
    return erros


# ---------- roteiro -> prancheta ----------
def _pedido(canal: dict, rot: dict, cenas: list[dict], dr: dict | None) -> str:
    m = perfil(canal)
    linhas = []
    for i, c in enumerate(cenas, 1):
        extra = [f"tela: {c.get('texto')}"] if c.get("texto") else []
        if c.get("numero"):
            extra.append(f"NÚMERO: {json.dumps(c['numero'], ensure_ascii=False)}")
        if c.get("icone"):
            extra.append(f"objeto: {c['icone']}")
        linhas.append(f"{i}. ({c.get('tipo', '')}) {c['fala']}" + (f"   [{'; '.join(extra)}]" if extra else ""))
    cat = "\n".join(f"- {n}: {t}" for n, t in cenarios(canal).items()) + ("\n" + NOTA_PALCO if tem_palco(canal) else "")
    ap = apresentador(canal)
    return (f"Canal: {canal['nome']} ({canal['idioma']}). Estilo: {canal['estilo'].strip()}\n"
            f"Título do vídeo: {rot.get('titulo', '')}\nPalavra-chave (o OBJETO do quadro 0): {rot.get('palavra_chave', '')}\n"
            "Quadro 0 (plano 1): esse objeto inteiro e grande (tam 1.6+, q 0, sem 'atras', sem surgir depois), o apresentador ao lado sem tapar "
            "(um em 320, outro em 770), no máximo 3 objetos, e a cena já mostra o que o texto do gancho diz (texto 'escuro' pede luz 'noite').\n\n"
            f"Apresentador fixo do canal (id 'host'; não muda de roupa): {m.get('quem', '')} "
            f"Figura: {ap.model_dump_json(exclude={'id'})}\n\n"
            f"Direção do canal: {m.get('direcao', '').strip()}\n\n"
            f"Fala, uma cena por linha (corte cada uma em trechos de 1 a {_alavancas(canal)[0]} palavras):\n" + "\n".join(linhas) + "\n\n"
            f"Cenários do canal (use só estes nomes):\n{cat}\n\nObjetos prontos: {', '.join(OBJETOS)}. ('carrinho' é carrinho de supermercado e 'carro' é automóvel; moto ou outro veículo se desenha em 'desenhos'. 'garrafa' e 'lata' são de refrigerante, 'copo' é de vidro com água, 'lampada_led' é lâmpada de casa apagada, 'lampada' é a de gênio.)\n"
            + (_nota_maquete() if m.get("motor") == "maquete" else motor_3d(canal).NOTA_PRANCHETA if em_3d(canal) else "") + (oficina.nota(_motor(canal)) if oficina.ligada(canal) else "")
            + ("\n" + _texto_direcao(dr) if dr else ""))


def _nota_maquete() -> str:
    from . import maquete
    return maquete.NOTA_PRANCHETA


# 01/01/2027: regra de forma da receita 2.5D. Os vídeos de maquete com 8,1 a 8,5 descumprem quase todas (um lugar só que muda, mesmo
# quadro seguido, número ao lado do rosto, fim que não emenda). No canal com `etapas`, viram conselho: quem decide é o juiz dos quadros.
CONSELHOS = ("mesmo fundo e mesmo quadro", "menos de 4 cenários", "o 1º e o último plano", "plano 1: no máximo", "número e rosto no mesmo lugar", "usa a pose '",
             "câmera 'aproxima' em", "faltou usar a câmera", "pelo menos 3 das poses", "usam a profundidade", "falta alguém andando", "os planos das cenas 1 e 2",
             "têm troca de pose", "o apresentador some", "; o alvo é", "palavras; divida em dois planos", "está no ar (dy", "tem que estar inteiro na tela",
             "se tapam no quadro 0", "sai cortado na borda", "fica na frente do apresentador", "fica pequeno ou escondido", "pelo menos 3 quadros diferentes",
             "fica parado no ar")


def _so_conselho(canal: dict, erro: str) -> bool:
    return bool(canal.get("etapas")) and em_3d(canal) and any(c in erro for c in CONSELHOS)


IMAGEM = regra("imagem")  # 01/01/2027: o que o juiz cobrou nos vídeos feitos à mão; texto fora deste repositório


def _modelo(canal: dict) -> str:
    ex = exemplo(canal["slug"]) if em_3d(canal) else {}
    if not ex:
        return ""
    return (f"\nPRANCHETA QUE O JUIZ APROVOU (canal {ex['canal']}, nota {ex['nota']}). Dirija neste nível: um lugar que muda com a história em vez de trocar de lugar "
            "à toa, objeto com cara e vontade própria, uma ação clara por plano que mostra exatamente o que a fala diz, rosto sempre livre, objeto do assunto inteiro e "
            "grande no quadro 0. Onde uma regra de forma acima contrariar este exemplo (número de cenários, quadro repetido, número ao lado do rosto, fim que emenda), vale "
            "o exemplo. Não copie a história, as piadas nem os personagens dele.\n" + json.dumps(ex["prancheta"], ensure_ascii=False, separators=(",", ":")) + "\n")


def dirigir(canal: dict, rot: dict, cenas: list[dict], feedback: str = "", anterior: PranchetaFato | None = None,
            dr: dict | None = None) -> PranchetaFato:
    pac = skills.carregar({"skills": {"roteiro": ["fatos-25d"] + (["fotografia-e-atuacao"] if canal.get("etapas") and os.environ.get("FABRICA_SKILLS") else [])}}, "roteiro")
    if pac.faltando:
        raise ErroFabrica("falta skills/fatos-25d/SKILL.md")
    pedido = _pedido(canal, rot, cenas, dr) + _modelo(canal) + (IMAGEM if tem_palco(canal) else "")
    if anterior:
        pedido += "\nPrancheta anterior (edite esta, mantenha o que está certo):\n" + anterior.model_dump_json(exclude_defaults=True) + "\n"
    if feedback:
        pedido += f"\nEla foi reprovada. Corrija tudo isto: {feedback}\n"
    pedido += "\nMonte a prancheta completa no esquema pedido."
    esquema = getattr(motor_3d(canal), "ESQUEMA_ENCOMENDA", PranchetaEncomenda) if oficina.ligada(canal) else getattr(motor_3d(canal), "ESQUEMA", PranchetaFato) if em_3d(canal) else Prancheta25D
    cmd = ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(esquema.model_json_schema(), ensure_ascii=False),
           "--append-system-prompt", pac.texto, "--model", os.environ.get("FABRICA_MODELO_CC", "opus"), "--max-turns", "6", "--tools", ""]
    if os.name == "nt":  # PC do dono: roda limpo, sem os plugins e conectores dele (como na nuvem)
        cmd += ["--safe-mode", "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence"]
    try:
        r = subprocess.run(cmd, input=pedido, capture_output=True, text=True, timeout=1200, encoding="utf-8")
    except FileNotFoundError as e:
        raise ErroFabrica("Claude Code não instalado") from e
    except subprocess.TimeoutExpired as e:
        raise ErroFabrica("Claude Code passou de 20 min (prancheta 2.5D)") from e
    try:
        saida = json.loads(r.stdout)
    except json.JSONDecodeError:
        raise limite.erro(f"Claude Code sem JSON (código {r.returncode}): {(r.stderr or r.stdout)[-300:]}")
    if saida.get("is_error") or saida.get("subtype") not in (None, "success"):
        raise limite.erro(f"Claude Code falhou: {str(saida.get('result') or saida.get('subtype'))[:300]}")
    try:
        pr = esquema.model_validate(saida.get("structured_output"))
        return pr if isinstance(pr, PranchetaFato) else PranchetaFato.model_validate(pr.model_dump())
    except ValidationError as e:
        raise ErroFabrica(f"prancheta 2.5D fora do esquema: {e.errors()[0]['loc']} {e.errors()[0]['msg']}") from e


def montar(canal: dict, rot: dict, cenas: list[dict], feedback: str = "", anterior: PranchetaFato | None = None,
           dr: dict | None = None, tentativas: int = 4) -> PranchetaFato:
    """Pede a prancheta e devolve só a que passa na validação; cada erro volta como correção. Encomenda que não saiu também volta:
    a prancheta é refeita sem ela, com uma tentativa a mais. PecaPrincipal (objeto do quadro 0) sobe para a volta."""
    refaz, n = bool(feedback and anterior), 0  # o juiz mandou voltar: peça redescrita é refeita
    while (n := n + 1) <= tentativas:
        try:
            pr = dirigir(canal, rot, cenas, feedback, anterior, dr)
        except limite.LimiteClaude:
            raise
        except ErroFabrica as e:
            print(f"[prancheta 2.5D {n}] {e}", flush=True)
            continue
        erros = [e for e in validar(pr, canal, cenas, dr) if not _so_conselho(canal, e)]
        if not erros and getattr(pr, "encomendas", None):
            p1 = pr.planos[0]
            erros = oficina.atender(pr.encomendas, {c.obj for c in p1.coisas} | {m for a in p1.atores for m in (a.mao_esq, a.mao_dir) if m}, refaz, motor=_motor(canal))
            tentativas += 1 if erros and tentativas < 6 else 0
        if not erros:
            return pr
        feedback, anterior = "; ".join(erros[:14]), pr
        print(f"[prancheta 2.5D {n}] reprovada: {feedback}", flush=True)
    raise ErroFabrica("a prancheta 2.5D não passou na validação")


# ---------- retoque: quem dirige olha os quadros ----------
# 01/01/2027: nos ensaios a prancheta era reescrita inteira só com o texto do juiz, sem ninguém ver a imagem: a nota ia de 6,4 a 7,0 e voltava
# a 6,6, e cada reescrita encomendava objetos de novo. À mão, olhando os quadros e mudando só o plano ruim, o mesmo motor passou de 8.
class PlanoTrocado(BaseModel):
    n: int = Field(ge=1, description="Número do plano na prancheta (o pNN do nome do arquivo).")
    motivo: str = Field(max_length=300, description="O que você viu de errado NA IMAGEM e o que muda.")
    plano: PlanoFato


class Retoque(BaseModel):
    trocas: list[PlanoTrocado] = Field(min_length=1, max_length=12, description="Só os planos que mudam, inteiros.")
    encomendas: list[oficina.Encomenda] = Field(default=[], max_length=2, description="Só se a imagem mostrar que falta ou está errado um objeto do assunto. Vazio é o normal.")


OLHAR = """Você dirige e fotografa Shorts em 3D. Você VÊ o resultado: abra com Read todos os quadros citados e mais o primeiro e o último.
Para cada plano com defeito, diga a si mesmo o que a imagem mostra de fato e conserte mexendo no mínimo: posição (x, y, prof), tamanho, zoom, mira, ângulo, pose, objeto.
Medidas: a tela tem 1080 de largura e 1920 de altura em pontos; x 540 é o meio; zoom e tam multiplicam; mira_y positivo sobe a câmera de alvo para baixo (menos céu); angulo positivo olha de cima.
Ordem do que importa: 1) no quadro 0 o objeto do título é a maior coisa da tela, inteiro, nítido e com a surpresa visível; 2) cada plano mostra a ação da fala, com o objeto dela na mão ou na frente;
3) nada tapa rosto nem objeto principal; 4) sem metade do quadro vazia; 5) contato de verdade entre mão, pé e coisa.
Objeto pequeno: aumente tam ou zoom de uma vez (30% a 80%), não de pouquinho. Objeto que não lê de jeito nenhum: troque a ideia do plano por outra que o motor mostra bem.
Devolva só os planos que mudam, inteiros, com o mesmo 'cena' e o mesmo 'trecho'. Plano que o juiz não citou e que está bom na imagem não muda."""


def retocar(canal: dict, rot: dict, cenas: list[dict], pr: PranchetaFato, problemas: str, pasta: Path, dr: dict | None = None,
            tentativas: int = 3, chama=None) -> PranchetaFato:
    """Conserta a prancheta olhando os quadros parados em `pasta` (pNN-...jpg). Devolve a prancheta inteira com só os planos ruins trocados."""
    from . import juiz
    pac = skills.carregar({"skills": {"roteiro": ["fatos-25d"] + (["fotografia-e-atuacao"] if os.environ.get("FABRICA_SKILLS") else [])}}, "roteiro")
    citados = {int(x) for x in re.findall(r"\b[pP](?:lanos?\s+)?(\d{1,2})\b", problemas)} or {k + 1 for k in range(len(pr.planos))}
    quadros_ = sorted(f.name for f in Path(pasta).glob("p*.jpg"))
    resumo = [{"n": k + 1, **({"plano": p.model_dump(exclude_defaults=True)} if k + 1 in citados | {1, len(pr.planos)} else {"trecho": p.trecho, "fundo": p.fundo, "quadro": p.quadro})}
              for k, p in enumerate(pr.planos)]
    resto = pr.model_dump(exclude_defaults=True, include={"extras", "desenhos", "encomendas"})
    base = (_pedido(canal, rot, cenas, dr) + f"\nQuadros parados desta prancheta (um por plano, abra os citados): {json.dumps(quadros_)}\n"
            f"O juiz viu estes quadros e cobrou:\n{problemas}\n\nFiguras e objetos já feitos: {json.dumps(resto, ensure_ascii=False)}\n"
            f"Prancheta (planos citados inteiros, os outros resumidos):\n{json.dumps(resumo, ensure_ascii=False)}\n")
    erros: list[str] = []
    for n in range(1, tentativas + 1):
        pedido = base + (f"\nA sua última versão foi recusada pela conferência: {'; '.join(erros[:10])}\n" if erros else "") + "\nDevolva só as trocas no esquema pedido."
        r = (chama or juiz.chamar)(pedido, OLHAR + (IMAGEM if tem_palco(canal) else "") + "\n\n" + pac.texto, Retoque, Path(pasta), o_que="retoque da prancheta", arquivo=Path(pasta).parent / "retoque-instrucoes.md")
        novo = pr.model_copy(deep=True)
        erros = [f"não existe plano {t.n}" for t in r.trocas if t.n > len(novo.planos)]
        for t in r.trocas:
            if t.n <= len(novo.planos):
                t.plano.cena, t.plano.trecho = novo.planos[t.n - 1].cena, novo.planos[t.n - 1].trecho  # a fala não muda no retoque
                novo.planos[t.n - 1] = t.plano
        if r.encomendas and oficina.ligada(canal):
            velhas = [e for e in getattr(novo, "encomendas", None) or [] if e.nome not in {x.nome for x in r.encomendas}]
            novo = PranchetaEncomenda.model_validate({**novo.model_dump(), "encomendas": [e.model_dump() for e in (velhas + r.encomendas)[-4:]]})
        erros += [e for e in validar(novo, canal, cenas, dr) if not _so_conselho(canal, e)]
        if not erros and r.encomendas and oficina.ligada(canal):
            erros = oficina.atender(r.encomendas, set(), True, motor=_motor(canal))
        if not erros:
            print(f"[retoque] {len(r.trocas)} plano(s): " + " | ".join(f"p{t.n:02d} {t.motivo[:110]}" for t in r.trocas), flush=True)
            return novo
        print(f"[retoque {n}] recusado: {'; '.join(erros)[:400]}", flush=True)
    raise ErroFabrica("o retoque da prancheta não passou na conferência: " + "; ".join(erros)[:300])


# ---------- tempos, legenda, boca e props ----------
def palavras_por_cena(cenas: list[dict], palavras: list[dict]) -> list[list[tuple[float, float, str]]]:
    """Uma entrada por palavra do roteiro (com a pontuação dele), com o tempo que a voz deu. Se a contagem não bater,
    reparte o tempo da fala da cena pelo tamanho das palavras."""
    saida = []
    for c in cenas:
        ini, fim = c["inicio"], c["inicio"] + c["duracao"]
        toks = [p for p in palavras if ini - 0.01 <= p["t"] < fim - 0.005]
        ws = c["fala"].split()
        reais = [w for w in ws if _nucleo(w)]
        if toks and len(toks) == len(reais):
            it = iter(toks)
            tempos = [(p["t"], p["d"]) for p in it]
            k, lista = 0, []
            for w in ws:
                if _nucleo(w):
                    lista.append((tempos[k][0], tempos[k][1], w)); k += 1
                elif lista:  # travessão solto: cola na palavra anterior
                    t, d, x = lista[-1]; lista[-1] = (t, d, f"{x} {w}")
            saida.append(lista)
            continue
        a = toks[0]["t"] if toks else ini
        z = (toks[-1]["t"] + toks[-1]["d"]) if toks else max(ini + 0.3, fim - 0.18)
        pesos = [len(w) + 1 for w in ws]
        passo, lista, feito = (z - a) / max(1, sum(pesos)), [], 0
        for w, p in zip(ws, pesos):
            lista.append((round(a + feito * passo, 3), round(p * passo * 0.92, 3), w))
            feito += p
        saida.append(lista)
    return saida


def tempos(pr: PranchetaFato, cenas: list[dict], por_cena: list[list[tuple]], total: float) -> list[tuple[float, float]]:
    ini = []
    for i, c in enumerate(cenas, 1):
        ws = [w for w in por_cena[i - 1] if _nucleo(w[2])]
        feito = 0
        for p in (p for p in pr.planos if p.cena == i):
            ini.append(ws[min(feito, len(ws) - 1)][0] if ws else c["inicio"])
            feito += len(_nucleo(p.trecho))
    ini[0] = 0.0
    fim = ini[1:] + [total]
    return [(round(a, 3), round(max(0.2, z - a), 3)) for a, z in zip(ini, fim)]


def legendas(por_cena: list[list[tuple]]) -> list:
    """Linhas no formato da LegendaV6: [início, fim, texto, [tempo de cada palavra]]."""
    linhas = []
    for lista in por_cena:
        atual: list = []
        for t, d, w in lista:
            atual.append((t, d, w))
            if len(atual) >= 4 or len(" ".join(x[2] for x in atual)) >= 18 or re.search(r"[.,!?…;:]$", w):
                linhas.append(atual); atual = []
        if atual:
            linhas.append(atual)
    saida = []
    for j, ln in enumerate(linhas):
        a = ln[0][0]
        z = linhas[j + 1][0][0] if j + 1 < len(linhas) else ln[-1][0] + ln[-1][1] + 0.4
        z = min(z, ln[-1][0] + ln[-1][1] + 0.6)
        saida.append([round(a, 3), round(z, 3), " ".join(w for *_, w in ln), [round(w[0], 3) for w in ln]])
    return saida


def boca(wav: Path, total: float) -> list[float]:
    """Abertura da boca por quadro (30 fps) pelo volume da voz."""
    with wave.open(str(wav)) as w:
        taxa, n = w.getframerate(), w.getnframes()
        a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768.0
    jan, quadros = taxa // FPS, int(total * FPS) + 2
    rms = np.array([np.sqrt(np.mean(a[i * jan:(i + 1) * jan] ** 2)) if i * jan < len(a) else 0.0 for i in range(quadros)])
    ref = np.percentile(rms[rms > 0], 95) if (rms > 0).any() else 1.0
    v = np.clip(rms / max(ref, 1e-6), 0, 1) ** 0.8
    v[v < 0.12] = 0
    return [round(float(x), 3) for x in v]


def props(pr: PranchetaFato, canal: dict, rot: dict, cenas: list[dict], palavras: list[dict], total: float, wav: Path,
          dr: dict | None = None) -> dict:
    m = perfil(canal)
    pc = palavras_por_cena(cenas, palavras)
    planos = []
    for p, (t, d) in zip(pr.planos, tempos(pr, cenas, pc, total)):
        if em_3d(canal):
            x, num = p.model_dump(exclude={"cena", "piada", "numero"}), p.numero
        else:
            q = Plano25D.model_validate(p.model_dump())
            x, num = q.model_dump(exclude={"cena", "trecho", "piada", "numero"}), q.numero
        x |= {"t": t, "d": d, "numero": num.model_dump() if num else None}
        planos.append(x)
    mus = canal.get("musica")
    gancho = (cenas[0].get("texto") or "").strip() if m.get("texto_gancho", True) else ""
    pecas = oficina.para_o_video({c.obj for p in pr.planos for c in p.coisas} | {x for p in pr.planos for a in p.atores for x in (a.mao_esq, a.mao_dir) if x}, _motor(canal)) if oficina.ligada(canal) else {}
    if falta := {e.nome for e in getattr(pr, "encomendas", [])} - set(pecas):
        raise ErroFabrica(f"encomenda sem peça pronta: {', '.join(sorted(falta))}")  # nunca vira caixa de papelão
    return ({"encomendas": pecas} if pecas else {}) | ({"cara": m["cara"]} if m.get("cara") and m.get("motor") == "maquete" else {}) | {"duracao": round(total, 3), "audio": wav.name, "musica": {"arquivo": mus["arquivo"], "volume": mus.get("volume", 0.1)} if mus else None,
            "legendas": legendas(pc), "boca": boca(wav, total),
            "elenco": [apresentador(canal).model_dump() | ({"estampa": True} if pr.estampa else {})] + [(f if em_3d(canal) else Figura.model_validate(f.model_dump())).model_dump() for f in pr.extras], "desenhos": [d.model_dump() for d in pr.desenhos],
            "direcao": {"paleta": m["paleta"], "transicao": (dr or {}).get("transicao", "corte"), "numero": m.get("numero", "carimbo")},
            "ambiente": None, "gancho": gancho or None, "planos": planos}


def ritmo(planos: list[dict]) -> str:
    ds = [p["d"] for p in planos]
    return f"{len(ds)} planos, mediana {statistics.median(ds):.2f} s, maior {max(ds):.2f} s"


def cenas_juiz(pr: PranchetaFato, planos: list[dict]) -> list[dict]:
    return [{"tipo": f"{p.fundo}/{p.quadro}", "inicio": x["t"], "duracao": x["d"], "texto": p.piada, "fala": p.trecho}
            for p, x in zip(pr.planos, planos)]


CONTEXTO_JUIZ = (
    "Visual deste canal (motor 2.5D, estilo aprovado pelo dono): um apresentador desenhado em código atua cada pedaço da fala "
    "dentro de cenários pintados com profundidade; um plano por pedaço de fala (1 a 2 s), pose que troca rápido e assenta, "
    "legenda de 1 ou 2 palavras no centro, o título do gancho no topo só no 1º plano e o número dito em tela cheia. "
    "Isso é o estilo, não defeito: cobre se cada plano MOSTRA o que a fala diz, se o objeto do assunto está no quadro 0 e "
    "se o fim emenda no começo. Não peça emoji, cartela fixa nem tipo de cena do visual antigo: em 'correcoes', fale de "
    "falas, ordem, objetos e do que cada plano deve mostrar.")

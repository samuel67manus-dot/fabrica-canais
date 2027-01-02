"""Manhattan de verdade em miniatura: 2,6 x 3 km do centro, cada prédio na posição e na altura reais (01/01/2027).
Os dados são do OpenCities (opencities.dev), © colaboradores do OpenStreetMap, licença ODbL 1.0 (manhattan.LICENCA.txt); o Empire State é um
modelo de sqcgl, CC BY 4.0. Vídeo comercial pode; o crédito é obrigatório e vai na descrição (orbita_fatos.creditos)."""
from pathlib import Path

import numpy as np

from kit import caixa, malha, mat, texto, vazio

ESCALA = .0005  # 1 km = meia unidade
CUBO = (-1150, -150, -150, 850)  # onde o cubo de 1 km pousa, em metros (x0, x1, y0, y1)
CORES = ("#b9b2dc", "#a59bd0", "#8f9bd6", "#c6b6d8", "#7f8cc9", "#cfc9e8", "#3a4a7a", "#ffe9b8")  # a última é o Empire State, o marco que se reconhece


def manhattan(r, c, extra=0):
    """extra 1 = com o cubo de 1 km pousado do lado do Empire State; c pinta o cubo"""
    a = np.load(Path(__file__).with_name("manhattan.npz")); v, f, q = a["v"], a["f"], a["q"]; z = -.25
    if extra & 1:
        m = v[f][..., :2].mean(1); fica = ~((m[:, 0] > CUBO[0] - 8) & (m[:, 0] < CUBO[1] + 8) & (m[:, 1] > CUBO[2] - 8) & (m[:, 1] < CUBO[3] + 8)); f, q = f[fica], q[fica]
    malha("predios", v * ESCALA + [0, 0, z], f, [mat(k, .8, tex="liso") for k in CORES], r, qual=q)
    caixa("base", (1.34, 1.54, .07), (0, 0, z - .036), mat("#2b2350", .5), .012, r); caixa("asfalto", (1.3, 1.5, .004), (0, 0, z - .001), mat("#4d5366", .9, tex="liso"), 0, r)
    if extra & 1:
        k = vazio("cubo", ((CUBO[0] + CUBO[1]) / 2 * ESCALA, (CUBO[2] + CUBO[3]) / 2 * ESCALA, z + .25), r); caixa("km", (.5, .5, .5), (0, 0, 0), mat(c or "#ffb400", .45, verniz=.6), .012, k)
        texto("t", "1 KM", .17, (0, -.255, 0), mat("#2b2350", .5), prof=.006, pai=k)

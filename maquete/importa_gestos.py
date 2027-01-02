"""Lê BVH da Ajian Motion (MIT, github.com/Ajian-Motion/ajian-motion, 2d329f2) e grava maquete/gestos.json, na mesma ordem do movimentos.json.
Só dado: nenhum código de lá roda. O pé plantado continua plantado no corpo do boneco. Uso: importa_gestos.py <pasta Motions/BVH>"""
import json, pathlib, sys
import numpy as np

# nosso nome: (arquivo, segundo em que entra, velocidade, graus que a cabeça ergue para o chapéu não tapar o rosto)
QUAIS = {"olha_relogio": ("daily/TimeCheck", .45, 2, 24), "aponta_dir": ("town/GiveDirections", .6, 1.35, 0), "escuta_esq": ("town/KnockAndListen", 1.7, 1, 0), "solta": ("town/BirdStory", 2.1, 1.6, 0)}
T = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])  # Y para cima, de frente para +Z -> maquete (Z para cima, de frente para -Y)


def quat(m):
    w, x, y, z = (np.sqrt(max(0, 1 + a * m[0, 0] + b * m[1, 1] + c * m[2, 2])) / 2 for a, b, c in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)))
    return np.array([np.copysign(x, m[2, 1] - m[1, 2]), np.copysign(y, m[0, 2] - m[2, 0]), np.copysign(z, m[1, 0] - m[0, 1]), w])


def rot(e, g):
    c, s = np.cos(np.radians(g)), np.sin(np.radians(g))
    return np.array({"X": [[1, 0, 0], [0, c, -s], [0, s, c]], "Y": [[c, 0, s], [0, 1, 0], [-s, 0, c]], "Z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[e])


def le(f):
    J, pilha, L, i, cur = [], [], f.read_text(encoding="utf-8").split("\n"), 0, None
    while not L[i].startswith("MOTION"):
        w = L[i].split(); k = w[0] if w else ""
        if k in ("ROOT", "JOINT"): J.append({"n": w[1], "p": pilha[-1] if pilha else -1}); cur = len(J) - 1
        elif k == "End": cur = None
        elif k == "{": pilha.append(-2 if cur is None else cur)
        elif k == "}": pilha.pop()
        elif k == "OFFSET" and pilha[-1] >= 0: J[pilha[-1]]["o"] = np.array([float(x) for x in w[1:4]])
        elif k == "CHANNELS": J[pilha[-1]]["c"] = w[2:]
        i += 1
    return J, float(L[i + 2].split()[-1]), np.array([[float(x) for x in l.split()] for l in L[i + 3:] if l.strip()])


def quadro(J, l):
    R, P, k = [], [], 0
    for j in J:
        m, t = np.eye(3), j["o"].copy()
        for c in j["c"]:
            if c.endswith("position"): t["XYZ".index(c[0])] = l[k]
            else: m = m @ rot(c[0], l[k])
            k += 1
        P.append(t if j["p"] < 0 else P[j["p"]] + R[j["p"]] @ t); R.append(m if j["p"] < 0 else R[j["p"]] @ m)
    return P, R


def gesto(f, ini, vel, queixo):
    J, dt, D = le(f); ix = {j["n"]: i for i, j in enumerate(J)}; o = lambda n: np.linalg.norm(J[ix[n]]["o"]); perna, braco, q = o("leftLowerLeg") + o("leftFoot"), o("leftLowerArm") + o("leftHand"), []
    for i in range(int(((len(D) - 1) * dt - ini) / vel * 30) + 1):
        P, R = quadro(J, D[min(len(D) - 1, int(round((ini + i / 30 * vel) / dt)))]); p, g = (lambda n: T @ P[ix[n]]), (lambda n: T @ R[ix[n]] @ T.T)
        h = p("hips") / 90.4
        if i == 0: h0 = h * [1, 1, 0]
        h = h - h0; C = g("chest"); l = [*h, *quat(C), *quat(g("head") @ rot("X", -queixo))]; F = [p(s + "Foot") * .4 / perna for s in ("left", "right")]
        E = [h * .46 + C @ np.array([x * .085, 0, -.02]) for x in (-1, 1)]; Q = [(p(s + "Foot") - p(s + "UpperLeg")) / perna for s in ("left", "right")]
        if i == 0: F0, E0 = F, [e + v * .4 for e, v in zip(E, Q)]
        for k, s in enumerate(("left", "right")):  # o lado "left" deles fica à esquerda da tela
            a, c, m, c0, jo = (p(s + n) for n in ("UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg")); to = (E0[k] + F[k] - F0[k] - E[k]) / .4
            l += [*((m - a) / braco), *((c - a) / braco), *to, *((jo - c0) / perna + (to - Q[k]) * .5), *quat(g(s + "Foot"))]
        q.append([round(float(v), 3) for v in l])
    return q


if __name__ == "__main__":
    B = pathlib.Path(sys.argv[1]); sai = {"_fonte": "Ajian Motion 6.5.1 (2d329f2), dados de movimento MIT, ver gestos.LICENCA.txt"}
    for meu, (arq, *v) in QUAIS.items(): sai[meu] = gesto(B / (arq + ".bvh"), *v); print(meu, len(sai[meu]), "quadros")
    (pathlib.Path(__file__).parent / "gestos.json").write_text(json.dumps(sai, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8")

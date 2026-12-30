"""Lê a Universal Animation Library de Quaternius (CC0 1.0) em glTF e grava maquete/movimentos.json: só os alvos que o boneco usa
(quadril, tronco, cabeça, punhos, cotovelos, tornozelos e joelhos), a 30 por segundo, já em proporção. Uso: importa_movimentos.py <arquivo.gltf>"""
import json, pathlib, sys
import numpy as np

QUAIS = {"Death01": "cai", "Hit_Chest": "leva_no_peito", "Hit_Head": "leva_na_cabeca", "Push_Loop": "empurra_forte", "Sitting_Enter": "senta", "Sitting_Idle_Loop": "sentado", "Roll": "rola",
         "Fixing_Kneeling": "ajoelha", "Crouch_Idle_Loop": "agachado", "Crouch_Fwd_Loop": "agachado_anda", "Interact": "mexe", "PickUp_Table": "pega", "Sprint_Loop": "corre", "Jog_Fwd_Loop": "trota",
         "Jump_Start": "pula", "Jump_Land": "aterrissa", "Swim_Idle_Loop": "debate", "Punch_Cross": "soca", "Dance_Loop": "danca_solta", "Spell_Simple_Enter": "joga_as_maos", "Walk_Formal_Loop": "anda_calmo", "Idle_Talking_Loop": "conversa"}
f = pathlib.Path(sys.argv[1]); J = json.loads(f.read_text(encoding="utf-8")); B = (f.parent / J["buffers"][0]["uri"]).read_bytes(); N = J["nodes"]
pai = {c: i for i, n in enumerate(N) for c in n.get("children", [])}; ix = {n.get("name"): i for i, n in enumerate(N)}


def dado(i):
    a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; k = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]; assert a["componentType"] == 5126
    return np.frombuffer(B, "<f4", a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k).astype(float)


def mat(q):
    x, y, z, w = q / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def quat(m):
    w = np.sqrt(max(0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2; x = np.sqrt(max(0, 1 + m[0, 0] - m[1, 1] - m[2, 2])) / 2; y = np.sqrt(max(0, 1 - m[0, 0] + m[1, 1] - m[2, 2])) / 2; z = np.sqrt(max(0, 1 - m[0, 0] - m[1, 1] + m[2, 2])) / 2
    return np.array([np.copysign(x, m[2, 1] - m[1, 2]), np.copysign(y, m[0, 2] - m[2, 0]), np.copysign(z, m[1, 0] - m[0, 1]), w])


def mundo(anim, t):
    """matriz do mundo de cada nó no instante t"""
    loc = {}
    for c in anim["channels"]:
        s = anim["samplers"][c["sampler"]]; T, V = dado(s["input"])[:, 0], dado(s["output"]); k = int(np.clip(np.searchsorted(T, t) - 1, 0, max(0, len(T) - 2))); p = c["target"]["path"]
        if len(T) == 1: v = V[0]
        else:
            u = float(np.clip((t - T[k]) / (T[k + 1] - T[k]), 0, 1)); a, b = V[k], V[k + 1]
            if s.get("interpolation") == "STEP": u = 0
            if p == "rotation" and a @ b < 0: b = -b
            v = a + (b - a) * u
        loc[c["target"]["node"], p] = v
    M = {}
    def de(i):
        if i not in M:
            n = N[i]; m = np.eye(4); m[:3, :3] = mat(np.array(loc.get((i, "rotation"), n.get("rotation", [0, 0, 0, 1])), float)) * np.array(loc.get((i, "scale"), n.get("scale", [1, 1, 1])), float); m[:3, 3] = loc.get((i, "translation"), n.get("translation", [0, 0, 0]))
            M[i] = de(pai[i]) @ m if i in pai else m
        return M[i]
    return {k: de(i) for k, i in ix.items() if k and k.startswith("DEF-")}


T = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])  # glTF (Y para cima, de frente para +Z) -> maquete (Z para cima, de frente para -Y)
P = lambda M, n: T @ M["DEF-" + n][:3, 3]
nome = {a["name"]: a for a in J["animations"]}; R0 = mundo(nome["A_TPose"], 0); cm = lambda a, b: np.linalg.norm(P(R0, a) - P(R0, b))
perna, braco, alto = cm("thigh.L", "shin.L") + cm("shin.L", "foot.L"), cm("upper_arm.L", "forearm.L") + cm("forearm.L", "hand.L"), P(R0, "hips")[2]
giro = lambda M, n: T @ (M["DEF-" + n][:3, :3] @ np.linalg.inv(R0["DEF-" + n][:3, :3])) @ T.T
sai = {"_fonte": "Universal Animation Library (Standard), Quaternius, CC0 1.0, quaternius.com", "_ordem": "quadril(3) tronco(q4) cabeca(q4) e por lado, esquerda da tela primeiro: punho(3) cotovelo(3) tornozelo(3) joelho(3) pe(q4)"}
for orig, meu in QUAIS.items():
    a = nome[orig]; dur = max(J["accessors"][s["input"]]["max"][0] for s in a["samplers"]); q = []
    for i in range(int(round(dur * 30)) + 1):
        M = mundo(a, i / 30); h = P(M, "hips"); tr = giro(M, "spine.002"); tr = tr / np.linalg.norm(tr, axis=0); cb = giro(M, "head"); cb = cb / np.linalg.norm(cb, axis=0); l = [*(h / alto), *quat(tr), *quat(cb)]
        for s in "RL":  # a direita dele fica à esquerda da tela
            o, c, m, q0, jo, to = (P(M, n + "." + s) for n in ("upper_arm", "forearm", "hand", "thigh", "shin", "foot")); pe = giro(M, "foot." + s); pe = pe / np.linalg.norm(pe, axis=0)
            l += [*((m - o) / braco), *((c - o) / braco), *((to - q0) / perna), *((jo - q0) / perna), *quat(pe)]
        q.append([round(float(v), 3) for v in l])
    sai[meu] = q
s = pathlib.Path(__file__).parent / "movimentos.json"; s.write_text(json.dumps(sai, separators=(",", ":"), ensure_ascii=False), encoding="utf-8"); print(s, round(s.stat().st_size / 1e3), "kB", {k: len(v) for k, v in sai.items() if k[0] != "_"}); print("perna", perna, "braço", braco, "quadril", alto)

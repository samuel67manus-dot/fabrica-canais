"""Trilha curta própria, feita em código (sem licença de terceiros). Um estilo por canal, para nenhum soar igual ao outro.
uso: python -m maquete.musica <estilo> <segundos> <saida.wav>"""
import sys
import numpy as np

SR = 48000
ESTILOS = {  # bpm, acordes (midi), escala do motivo, timbre do motivo, balanço, tique de relógio
    "misterio": dict(bpm=112, acordes=[(45, 57, 60, 64), (45, 57, 60, 63), (41, 53, 57, 60), (40, 52, 56, 59)], motivo=[0, 3, 7, 6, 7, 3, 0, None, 0, 3, 8, 7, 3, 2, 0, None], timbre="pizz", balanco=.12, tique=.5),
    "aventura": dict(bpm=124, acordes=[(43, 55, 59, 62), (40, 52, 55, 59), (45, 57, 60, 64), (38, 50, 54, 57)], motivo=[0, None, 4, 7, None, 7, 9, 7, 4, None, 2, 4, None, 2, 0, None], timbre="marimba", balanco=0, tique=.12),
    "retro": dict(bpm=104, acordes=[(48, 60, 64, 67), (45, 57, 60, 64), (50, 62, 65, 69), (43, 55, 59, 65)], motivo=[0, 4, None, 7, 9, None, 7, 4, 5, None, 4, 2, None, 0, None, None], timbre="orgao", balanco=.2, tique=.2),
    "sonho": dict(bpm=96, acordes=[(41, 53, 57, 60, 64), (38, 50, 53, 57, 60), (43, 55, 59, 62, 65), (45, 57, 60, 64, 67)], motivo=[7, None, 4, None, 2, None, 4, None, 9, None, 7, None, 4, 2, None, None], timbre="sino", balanco=0, tique=0),
}
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


def nota(m, d, timbre, g=1.0):
    t = np.arange(int(d * SR)) / SR; f = hz(m); s = np.sin
    if timbre == "pizz": y = (s(2 * np.pi * f * t) + .45 * s(4 * np.pi * f * t) * np.exp(-t * 9) + .22 * s(6 * np.pi * f * t) * np.exp(-t * 16)) * np.exp(-t * 8.5)
    elif timbre == "marimba": y = (s(2 * np.pi * f * t) + .35 * s(2 * np.pi * 3.93 * f * t) * np.exp(-t * 22)) * np.exp(-t * 6.5)
    elif timbre == "orgao": y = (s(2 * np.pi * f * t) + .5 * s(4 * np.pi * f * t) + .25 * s(8 * np.pi * f * t)) * np.exp(-t * 4) * .7
    elif timbre == "sino": y = (s(2 * np.pi * f * t) + .5 * s(2 * np.pi * 2.76 * f * t) * np.exp(-t * 5) + .25 * s(2 * np.pi * 5.4 * f * t) * np.exp(-t * 11)) * np.exp(-t * 2.6)
    else: y = (s(2 * np.pi * f * t) + .3 * s(4 * np.pi * f * t)) * np.exp(-t * 3.2)  # baixo
    return g * y * np.minimum(1, t * 400)


def compoe(estilo, dur, virada=.7):
    """a tensão cresce até a `virada` (fração do vídeo): baixo e tique primeiro, motivo depois, silêncio curto e volta cheia"""
    e = ESTILOS[estilo]; n = int(dur * SR); L, R = np.zeros(n + SR * 3), np.zeros(n + SR * 3); q = 60 / e["bpm"]; passo = q / 2; rd = np.random.default_rng(sum(map(ord, estilo)))
    def soma(y, t, pan=0.0):
        i = int(t * SR)
        if 0 <= i < n: L[i:i + len(y)] += y[:len(L) - i] * (1 - max(0, pan)); R[i:i + len(y)] += y[:len(R) - i] * (1 + min(0, pan))
    for k in range(int(dur / passo) + 1):
        t = k * passo + (e["balanco"] * passo if k % 2 else 0); u = t / dur; ac = e["acordes"][(k // 16) % len(e["acordes"])]; raiz = ac[1]; cheio = .55 + .45 * min(1, u / virada)
        if virada - .035 < u < virada: continue  # respiro antes da virada
        if k % 4 == 0: soma(nota(ac[0], .7, "baixo", .55 * cheio), t)
        if k % 8 == 6: soma(nota(ac[0] + 7, .4, "baixo", .35 * cheio), t)
        if k % 4 == 2:
            for j, m in enumerate(ac[1:]): soma(nota(m, .5, "pizz" if e["timbre"] != "sino" else "sino", .13 * cheio), t, (-.4, .4, -.2, .2)[j % 4])
        g = e["motivo"][k % 16]
        if g is not None and (k // 16) % 4 != 0 or (g is not None and u > virada): soma(nota(raiz + 12 + g, .9, e["timbre"], .3 * cheio), t, .25)
        if e["tique"]: c = np.exp(-np.arange(int(.03 * SR)) / SR * 260) * np.sin(2 * np.pi * (2600 if k % 2 == 0 else 1900) * np.arange(int(.03 * SR)) / SR); soma(c * e["tique"] * .22, t, -.2 if k % 2 else .2)
        if u > .25 and k % 2 == 1: c = rd.standard_normal(int(.05 * SR)); c = np.diff(c, prepend=0) * np.exp(-np.arange(len(c)) / SR * 90); soma(c * .035 * cheio, t)
        if u >= virada and k % 4 == 0: tt = np.arange(int(.25 * SR)) / SR; soma(.6 * np.sin(2 * np.pi * (45 * tt + 14 * (1 - np.exp(-tt * 28)))) * np.exp(-tt * 13), t)
    y = np.stack([L[:n], R[:n]], 1); eco = int(.19 * SR); y[eco:] += y[:-eco] * .18
    t = np.arange(n) / SR; y *= (np.minimum(1, t / .05) * np.minimum(1, (dur - t) / .35))[:, None]
    return (y / (np.abs(y).max() + 1e-9) * .7).astype(np.float32)


if __name__ == "__main__":
    import wave
    y = compoe(sys.argv[1], float(sys.argv[2]))
    with wave.open(sys.argv[3], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())

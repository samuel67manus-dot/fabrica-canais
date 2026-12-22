"""Trilha de fundo própria (sem licença de terceiros): pad em lá menor, Am-F-C-G, 72 bpm, pulso suave."""
import sys, numpy as np, soundfile as sf
dur, saida = float(sys.argv[1]), sys.argv[2]
SR = 24000; t = np.arange(int(dur * SR)) / SR
def nota(m): return 440 * 2 ** ((m - 69) / 12)
acordes = [[57, 60, 64], [53, 57, 60], [48, 52, 55, 60], [55, 59, 62]]  # Am F C G
compasso = 4 * 60 / 72  # 4 tempos
y = np.zeros_like(t)
for k in range(int(dur / compasso) + 1):
    ini = k * compasso; ac = acordes[k % 4]
    m = (t >= ini) & (t < ini + compasso + 1.5)
    tt = t[m] - ini
    env = np.minimum(1, tt / 1.2) * np.exp(-np.maximum(0, tt - compasso) * 2)
    for n in ac:
        f = nota(n)
        y[m] += env * (0.5 * np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(2 * np.pi * f * 2.003 * tt) + 0.12 * np.sin(2 * np.pi * f * 0.5 * tt))
    # pulso grave a cada tempo
    for b in range(4):
        tb = ini + b * 60 / 72; mb = (t >= tb) & (t < tb + 0.5)
        y[mb] += 0.5 * np.sin(2 * np.pi * nota(ac[0] - 12) * (t[mb] - tb)) * np.exp(-(t[mb] - tb) * 7)
# fade in/out e normaliza
y *= np.minimum(1, t / 3) * np.minimum(1, (dur - t) / 3)
y = y / (np.abs(y).max() + 1e-9) * 0.5
sf.write(saida, y.astype(np.float32), SR)

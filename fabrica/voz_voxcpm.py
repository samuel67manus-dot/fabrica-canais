"""Voz "H" em português (VoxCPM2, OpenBMB): grátis, roda no processador, 48 kHz. Ele escolheu de ouvido em 01/01 ("gostei da voz H").

Só entra no canal que tem `voz_nova` no yaml; sem essa linha nada muda. Desligar: pôr um # na frente da linha.
    voz_nova: {motor: voxcpm, voz: H}
A voz vem de fabrica/vozes/H.npy, feita de áudio 100% sintético (nenhuma pessoa foi imitada), por isso é a mesma em todo vídeo.
Licença: código e modelo Apache-2.0. Whisper small (MIT) confere cada fala e dá o tempo das palavras da legenda.
É lenta (perto de 10 s por segundo de fala): cada fala pronta fica guardada e as voltas seguintes só narram o que mudou.
Falhou ou passou do tempo: o vídeo inteiro sai na voz de sempre, e as próximas voltas da rodada nem tentam."""
from __future__ import annotations

import difflib
import hashlib
import json
import os
import re
import subprocess
import time
import unicodedata
import urllib.request
from pathlib import Path

import numpy as np

from .config import ErroFabrica
from .fala_pt import para_fala

TAXA = 48000
LIMITE_S = int(os.environ.get("FABRICA_VOXCPM_LIMITE", "1500"))      # uma narração: 35 s de fala levam perto de 6 min
TETO_S = int(os.environ.get("FABRICA_VOXCPM_TETO", "4200"))          # soma da rodada inteira
MINIMO = 0.90     # parecido com o texto, letra a letra, para a fala passar de primeira
ACEITAVEL = 0.75  # abaixo disso, depois das tentativas, a narração inteira volta para a voz de sempre
HF = "https://huggingface.co"
# arquivos presos a uma versão, com a soma conferida
MODELO = ("openbmb/VoxCPM2", "7936080b41163874f38610f46f438e2c0757f9fd", {
    "model.safetensors": "f7f964cfa9da23653baec6e6f7750719977ad944ed9f95fe52fe3a620506891d",
    "audiovae.pth": "94b5d51e107e0507d4acc976cfdadb64edd6fd06d1f751dadbf2fd1594274bf1",
    "config.json": "", "tokenizer.json": "", "tokenizer_config.json": "", "special_tokens_map.json": ""})
WHISPER = ("Systran/faster-whisper-small", "536b0662742c02347bc0e980a01041f333bce120", {
    "model.bin": "3e305921506d8872816023e4c273e75d2419fb89b24da97b4fe7bce14170d671",
    "config.json": "", "tokenizer.json": "", "vocabulary.txt": ""})
ATRASO = 0.08
_gasto = 0.0
_fora = ""


def ligada(canal: dict) -> bool:
    return (canal.get("voz_nova") or {}).get("motor") == "voxcpm"


def _pasta() -> Path:
    return Path(os.environ.get("FABRICA_VOXCPM") or Path.home() / ".cache" / "fabrica-voxcpm")


def _python() -> str:
    return os.environ.get("FABRICA_VOXCPM_PY") or str(_pasta() / "venv" / "bin" / "python")


def baixar() -> Path:
    """Baixa o que falta (perto de 5 GB) e confere a soma dos arquivos grandes. Preparo da máquina, nunca no meio de um vídeo."""
    for (repo, versao, arquivos), nome in ((MODELO, "modelo"), (WHISPER, "whisper")):
        d = _pasta() / nome
        d.mkdir(parents=True, exist_ok=True)
        for a, soma in arquivos.items():
            if (d / a).exists():
                continue
            h, tmp = hashlib.sha256(), d / (a + ".parte")
            with urllib.request.urlopen(f"{HF}/{repo}/resolve/{versao}/{a}", timeout=120) as r, open(tmp, "wb") as f:
                while bloco := r.read(1 << 22):
                    h.update(bloco)
                    f.write(bloco)
            if soma and h.hexdigest() != soma:
                tmp.unlink()
                raise ErroFabrica(f"voz VoxCPM2: {a} não confere com o esperado")
            tmp.replace(d / a)
    return _pasta()


def _limpa(texto: str) -> str:
    """Só letras, sem acento, com número por extenso: o Whisper escreve "32.768", o roteiro falado diz "trinta e dois mil"."""
    t = unicodedata.normalize("NFD", para_fala(texto).lower().replace("pra ", "para "))
    return re.sub(r"[^a-z]", "", t)


def ouvido_bate(texto: str, ouvido: str) -> float:
    a, b = _limpa(texto), _limpa(ouvido)
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() if a and b else 0.0


def aprovada(nota: float) -> bool:
    return nota >= MINIMO


def tempos(texto: str, ouvidas: list, audio: np.ndarray) -> list[dict]:
    """Tempo de cada palavra do roteiro a partir das palavras que o Whisper ouviu. As duas listas são casadas letra a letra, então
    "32.768" e "trinta e dois mil..." caem no mesmo lugar; o que não casou é dividido entre os vizinhos.
    O Whisper marca o começo cedo demais (perto de 0,08 s, e dentro da pausa quando há uma): corrigido aqui. Medido contra os
    fonemas do Kokoro em 13 frases: erro médio de 0,04 s, máximo de 0,3 s."""
    dur = len(audio) / TAXA
    ws = texto.split()
    if not ws or not ouvidas:
        return []
    def letras(pals):
        s, dono = "", []
        for i, p in enumerate(pals):
            n = _limpa(p) or "x"
            s, dono = s + n, dono + [(i, k, len(n)) for k in range(len(n))]
        return s, dono
    a, da = letras(ws)
    b, db = letras([o[0] for o in ouvidas])
    marca = np.full(len(a) + 1, np.nan)
    for i, j, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(n):
            o, q, tam = db[j + k]
            ini, fim = ouvidas[o][1], ouvidas[o][2]
            marca[i + k] = ini + (fim - ini) * q / tam
    certo = ~np.isnan(marca)
    if certo.sum() < 0.6 * len(a):
        return []
    marca[-1] = max(o[2] for o in ouvidas)
    certo[-1] = True
    if not certo[0]:
        marca[0], certo[0] = ouvidas[0][1], True
    x = np.arange(len(marca))
    marca = np.maximum.accumulate(np.interp(x, x[certo], marca[certo]))
    saida = []
    for i, w in enumerate(ws):
        idx = [k for k, d in enumerate(da) if d[0] == i]
        t0, t1 = float(marca[idx[0]]), float(marca[idx[-1] + 1])
        saida.append([max(0.0, t0), min(dur, t1), w])
    jan = TAXA // 100
    rms = np.sqrt(np.mean(audio[: len(audio) // jan * jan].reshape(-1, jan) ** 2, axis=1)) if len(audio) >= jan else np.ones(1)
    mudo = rms < 0.06 * (np.percentile(rms, 95) or 1)
    for i, s in enumerate(saida):
        k = k0 = int((s[0] + (ATRASO if i else 0.0)) * 100)
        while k < len(mudo) and mudo[k]:
            k += 1
        s[0] = min(k / 100 if 4 <= k - k0 and k < len(mudo) else k0 / 100, max(s[0], s[1] - 0.06))
    for i, s in enumerate(saida[:-1]):   # a palavra acaba onde o som acaba, não depois da pausa da pontuação
        k = min(len(mudo), int(saida[i + 1][0] * 100))
        while k > int(s[0] * 100) + 6 and mudo[k - 1]:
            k -= 1
        s[1] = min(saida[i + 1][0], k / 100)
    return [{"t": round(t0, 3), "d": round(max(0.06, t1 - t0), 3), "w": w} for t0, t1, w in saida]


def _aparar(a: np.ndarray) -> tuple[np.ndarray, float]:
    """Tira o silêncio das pontas e suaviza a borda para não dar estalo. Devolve também quanto saiu do começo."""
    on = np.flatnonzero(np.abs(a) > 0.012)
    if not len(on):
        return a[:0], 0.0
    i0 = max(0, on[0] - int(0.03 * TAXA))
    a = a[i0: on[-1] + int(0.05 * TAXA)].copy()
    n = min(int(0.008 * TAXA), len(a) // 2)
    if n:
        a[:n] *= np.linspace(0, 1, n)
        a[-n:] *= np.linspace(1, 0, n)
    return a, i0 / TAXA


def _rodar(pedido: Path, voz: Path, prazo: float) -> None:
    r = subprocess.run([_python(), str(Path(__file__).with_name("voxcpm_trabalho.py")), str(_pasta() / "modelo"), str(_pasta() / "whisper"),
                        str(voz), str(pedido)], timeout=prazo, stdout=None, stderr=subprocess.PIPE, text=True)
    if r.returncode:
        raise ErroFabrica(f"voz VoxCPM2 parou: {(r.stderr or '').strip()[-300:]}")


def falar(falas: list[str], canal: dict) -> list[tuple[np.ndarray, list[dict]]]:
    """Todas as falas do vídeo, na ordem: (áudio a 48 kHz, tempo das palavras)."""
    global _gasto, _fora
    if _fora:
        raise ErroFabrica(_fora)
    nome = str(canal["voz_nova"].get("voz", "H"))
    voz = Path(__file__).with_name("vozes") / f"{nome}.npy"
    try:
        if not re.fullmatch(r"\w+", nome) or not voz.exists():
            raise ErroFabrica(f"voz VoxCPM2 desconhecida: {nome}")
        guardadas = _pasta() / "falas"
        guardadas.mkdir(parents=True, exist_ok=True)
        lidas = [para_fala(f) for f in falas]
        arqs = [guardadas / (hashlib.sha256(f"{MODELO[1]}|{hashlib.sha256(voz.read_bytes()).hexdigest()}|{t}".encode()).hexdigest()[:24] + ".wav")
                for t in lidas]
        prontas = lambda a: a.exists() and a.with_suffix(".json").exists()
        faltam = {a: t for a, t in zip(arqs, lidas) if not prontas(a)}
        if faltam:
            inicio, resta = time.time(), min(LIMITE_S, TETO_S - _gasto)
            if resta < 60:
                raise ErroFabrica("voz VoxCPM2: o tempo de narração desta rodada acabou")
            pedido = guardadas / f"pedido-{os.getpid()}.json"
            pedido.write_text(json.dumps([{"texto": t, "saida": str(a), "prazo": inicio + 0.6 * resta} for a, t in faltam.items()],
                                         ensure_ascii=False), encoding="utf-8")
            try:
                _rodar(pedido, voz, resta)
            except subprocess.TimeoutExpired:
                raise ErroFabrica(f"voz VoxCPM2 passou de {resta:.0f} s") from None
            finally:
                _gasto += time.time() - inicio
                pedido.unlink(missing_ok=True)
            print(f"[voz] VoxCPM2: {len(faltam)} de {len(falas)} falas novas em {time.time() - inicio:.0f} s", flush=True)
        import soundfile as sf

        saida = []
        for fala, lida, arq in zip(falas, lidas, arqs):
            if not prontas(arq):
                raise ErroFabrica(f"voz VoxCPM2: fala sem áudio (\"{fala[:40]}\")")
            dados = json.loads(arq.with_suffix(".json").read_text(encoding="utf-8"))
            a, taxa = sf.read(str(arq), dtype="float32")
            a, tirou = _aparar(a)
            n = len(re.sub(r"\W", "", lida))
            if taxa != TAXA or dados["nota"] < ACEITAVEL or not n / 30 <= len(a) / TAXA <= n / 6 + 1.5:
                raise ErroFabrica(f"voz VoxCPM2: fala estranha (\"{fala[:40]}\", conferência {dados['nota']:.2f}, {len(a) / TAXA:.1f} s)")
            ouvidas = [(w, max(0.0, i - tirou), max(0.0, f - tirou)) for w, i, f in dados["ouvidas"]]
            saida.append((a, tempos(fala, ouvidas, a)))
        return saida
    except Exception as e:
        _fora = str(e) or repr(e)   # uma falha na rodada basta: as próximas voltas vão direto para a voz de sempre
        raise


if __name__ == "__main__":
    print(baixar())

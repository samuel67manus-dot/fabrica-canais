"""Narração com Kokoro (grátis, roda na CPU) + tempos de cada palavra para as legendas."""
from __future__ import annotations

import os
import re
import subprocess
import wave
from collections import namedtuple
from pathlib import Path

import numpy as np

TAXA = 24000
PAUSA = 0.18  # segundos entre cenas
INICIO = 0.05  # silêncio antes da 1ª palavra
CAUDA = 0.3    # silêncio depois da última (o render congela no quadro 0 nos últimos 6 quadros)


def _palavras(texto: str) -> list[str]:
    return [w for w in re.split(r"\s+", texto.strip()) if w]


def _tempos_proporcionais(texto: str, inicio: float, dur: float) -> list[dict]:
    ws = _palavras(texto)
    pesos = [max(2, len(re.sub(r"\W", "", w))) + 1 for w in ws]
    total = sum(pesos) or 1
    t, out = inicio, []
    for w, p in zip(ws, pesos):
        d = dur * p / total
        out.append({"t": round(t, 3), "d": round(d * 0.92, 3), "w": w})
        t += d
    return out


def _onnx_com_tempos(pasta: Path) -> Path:
    """30/12: o Kokoro calcula a duração de cada fonema mas o arquivo ONNX não a devolve. Aqui ela vira uma saída a mais (o áudio não muda).
    Sem o pacote onnx, usa o arquivo original e a legenda volta à divisão por letras (erro de até 0,7 s dentro da fala)."""
    base, novo = pasta / "kokoro-v1.0.onnx", pasta / "kokoro-v1.0-tempos.onnx"
    if novo.exists() and novo.stat().st_size > 0.95 * base.stat().st_size:
        return novo
    try:
        import onnx
        from onnx import TensorProto, helper

        m = onnx.load(str(base))
        dur = next(n.output[0] for n in m.graph.node if n.name == "/encoder/Clip")
        m.graph.node.append(helper.make_node("Cast", [dur], ["duration"], name="duracao_dos_fonemas", to=TensorProto.INT64))
        m.graph.output.append(helper.make_tensor_value_info("duration", TensorProto.INT64, None))
        tmp = novo.with_suffix(".parte")
        onnx.save(m, str(tmp))
        tmp.replace(novo)
        return novo
    except Exception as e:  # sem onnx, disco cheio ou outro modelo: segue sem os tempos
        print(f"voz: sem tempo por palavra ({e})")
        return base


Fone = namedtuple("Fone", "phoneme start end")


def _fones_do_kokoro(r, amostras: int, desloca: float, vocab: dict | None = None) -> list[Fone]:
    """O Kokoro com PyTorch devolve a duração de cada fonema em qualquer idioma (pred_dur, com um silêncio em cada ponta)."""
    try:
        dur, fon = [float(x) for x in getattr(r, "pred_dur", None)], r.phonemes
        if vocab:
            fon = [f for f in fon if vocab.get(f) is not None]  # o modelo pula o fonema que não conhece: ele não tem duração
        if len(dur) != len(fon) + 2 or sum(dur) <= 0:
            return []
        borda = np.cumsum([0.0] + dur) * (amostras / TAXA / sum(dur)) + desloca
        return [Fone(f, float(borda[i + 1]), float(borda[i + 2])) for i, f in enumerate(fon)]
    except (TypeError, AttributeError, ValueError):
        return []


def _tempos_dos_fones(texto: str, fones) -> list[dict] | None:
    """Junta os fonemas em palavras. Onde a voz fala mais ou menos grupos do que o texto tem ("1494", "of the"), cada trecho entre
    pontuações é acertado pelo som e dividido por letras só dentro dele."""
    if not fones:
        return None
    marcas = ".,!?;:\u2014\u2026"
    grupos, atual = [], []
    for f in fones:  # grupo = (inicio, fim, termina em pontuação)
        if f.phoneme.isspace():
            if atual:
                grupos.append(atual)
            atual = []
        else:
            atual.append(f)
    if atual:
        grupos.append(atual)
    itens = []
    for g in grupos:
        som = [f for f in g if f.phoneme not in marcas and f.phoneme not in "\"'()\u201c\u201d"]
        if som:
            itens.append((som[0].start, som[-1].end, any(f.phoneme in marcas for f in g)))
        elif itens:
            itens[-1] = (itens[-1][0], itens[-1][1], True)
    ws = _palavras(texto)
    if not itens or not ws:
        return None
    if len(itens) == len(ws):
        return [{"t": a, "d": b - a, "w": w} for (a, b, _), w in zip(itens, ws)]

    def trechos(xs, fim):
        out, cur = [], []
        for x in xs:
            cur.append(x)
            if fim(x):
                out.append(cur)
                cur = []
        return out + ([cur] if cur else [])

    tw, ti = trechos(ws, lambda w: bool(re.search(r"[.,!?;:\u2014\u2026]['\")\u201d]*$", w))), trechos(itens, lambda i: i[2])
    if len(tw) != len(ti):
        tw, ti = [ws], [itens]
    out = []
    for a, b in zip(tw, ti):
        if len(a) == len(b):
            out += [{"t": x[0], "d": x[1] - x[0], "w": w} for x, w in zip(b, a)]
        else:
            out += _tempos_proporcionais(" ".join(a), b[0][0], b[-1][1] - b[0][0])
    return out


class Voz:
    def __init__(self, lang_code: str, voz: str, velocidade: float = 1.0):
        self.voz, self.vel = voz, velocidade
        self.modo = os.environ.get("FABRICA_VOZ", "kokoro")
        self.pipe = None
        self.exato = self.modo == "onnx"  # tempo da palavra pela duração dos fonemas: só nos canais com motor 3D, até ser provado nos canais no ar
        if self.modo == "kokoro":
            from kokoro import KPipeline  # import pesado: só quando vai usar

            self.pipe = KPipeline(lang_code=lang_code, repo_id="hexgrad/Kokoro-82M")
        elif self.modo == "onnx":  # o mesmo Kokoro e as mesmas vozes sem PyTorch: Claude Code na nuvem (ferramentas/nuvem.sh baixa os 2 arquivos)
            from kokoro_onnx import Kokoro

            pasta = Path(os.environ.get("FABRICA_KOKORO_ONNX") or Path.home() / "kokoro-onnx")
            self.pipe = Kokoro(str(_onnx_com_tempos(pasta)), str(pasta / "voices-v1.0.bin"))
            self.idioma = {"a": "en-us", "b": "en-gb", "p": "pt-br", "e": "es", "f": "fr-fr", "i": "it"}.get(lang_code, "en-us")

    def falar(self, texto: str) -> tuple[np.ndarray, list[dict] | None]:
        """Devolve áudio float32 a 24 kHz e, se o Kokoro der, os tempos de cada palavra (relativos)."""
        if self.modo == "teste":  # tom suave para testes sem baixar o modelo
            dur = max(0.8, len(_palavras(texto)) / 2.7)
            t = np.arange(int(dur * TAXA)) / TAXA
            return (0.08 * np.sin(2 * np.pi * 220 * t)).astype(np.float32), None
        if self.modo == "onnx":
            audio, _, fones = self.pipe.create_timed(texto, voice=self.voz, speed=self.vel, lang=self.idioma, sentence_pause=0.0, clause_pause=0.0)
            return np.asarray(audio, dtype=np.float32), _tempos_dos_fones(texto, fones)  # None = divide pela fala
        partes, tempos, deslocamento, fones = [], [], 0.0, []
        for r in self.pipe(texto, voice=self.voz, speed=self.vel):
            audio = r.audio.detach().cpu().numpy() if hasattr(r.audio, "detach") else np.asarray(r.audio)
            try:  # tempos por palavra só existem no inglês; nos outros idiomas, divisão proporcional
                for tk in getattr(r, "tokens", None) or []:
                    ini, fim = getattr(tk, "start_ts", None), getattr(tk, "end_ts", None)
                    if ini is None or fim is None or not re.search(r"\w", tk.text):
                        continue
                    tempos.append({"t": deslocamento + ini, "d": fim - ini, "w": tk.text})
            except (AttributeError, TypeError):
                tempos = []
            fones += _fones_do_kokoro(r, len(audio), deslocamento, getattr(getattr(self.pipe, "model", None), "vocab", None))
            partes.append(audio.astype(np.float32))
            deslocamento += len(audio) / TAXA
        if not partes:
            raise RuntimeError("Kokoro não gerou áudio")
        audio = np.concatenate(partes)
        # tempos incompletos (ex.: tokens sem horário) estragam a legenda: usa a divisão proporcional
        if tempos and len(tempos) < 0.8 * len(_palavras(texto)):
            tempos = []
        return audio, (tempos or (_tempos_dos_fones(texto, fones) if self.exato else None))  # português: o tempo sai da duração dos fonemas (30/12)


def narrar(cenas: list[dict], canal: dict, destino: Path) -> tuple[list[dict], list[dict], float]:
    """Gera um único WAV com todas as falas. Devolve (cenas com inicio/duracao, palavras, duração total)."""
    from . import voz_supertonic

    if voz_supertonic.ligada(canal) and os.environ.get("FABRICA_VOZ") != "teste":  # 31/12: voz nova em português, só com `voz_nova` no yaml
        try:
            prontas = [voz_supertonic.falar(c["fala"], canal) for c in cenas]
            return _montar(cenas, lambda i, _: prontas[i], voz_supertonic.TAXA, destino)
        except Exception as e:  # sem pacote, sem modelo ou áudio estranho: o vídeo inteiro sai na voz de sempre
            print(f"[voz] Supertonic indisponível ({e}); uso {canal['voz']}", flush=True)
    voz = Voz(canal["lang_code"], canal["voz"], canal.get("velocidade", 1.0))
    voz.exato = getattr(voz, "exato", False) or (canal.get("motor_25d") or {}).get("motor") in ("maquete", "massinha")
    return _montar(cenas, lambda _, fala: voz.falar(fala), TAXA, destino)


def _montar(cenas: list[dict], falar, taxa: int, destino: Path) -> tuple[list[dict], list[dict], float]:
    """Junta as falas num WAV só, com as pausas da fábrica. `falar(i, texto)` devolve (áudio, tempos) na taxa dada."""
    blocos, palavras, saida_cenas = [], [], []
    t = INICIO  # 19/12: quase sem respiro: a voz do gancho entra no 1º segundo e o loop não fica mudo
    blocos.append(np.zeros(int(t * taxa), dtype=np.float32))
    for i, c in enumerate(cenas):
        audio, tempos = falar(i, c["fala"])
        dur = len(audio) / taxa
        if tempos:
            palavras += [{"t": round(t + p["t"], 3), "d": round(max(0.08, p["d"]), 3), "w": p["w"]} for p in tempos]
        else:
            palavras += _tempos_proporcionais(c["fala"], t, dur)
        pausa = PAUSA if i < len(cenas) - 1 else 0.0  # sem pausa depois da última fala (emenda no gancho)
        saida_cenas.append({**c, "inicio": round(t, 3), "duracao": round(dur + pausa, 3)})
        blocos += [audio, np.zeros(int(pausa * taxa), dtype=np.float32)]
        t += dur + pausa
    final = np.concatenate(blocos)
    pico = float(np.max(np.abs(final))) or 1.0
    final = np.clip(final / pico * 0.89, -1, 1)
    destino.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(destino), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(taxa)
        w.writeframes((final * 32767).astype(np.int16).tobytes())
    total = len(final) / taxa + CAUDA  # a cauda curta é onde o vídeo congela no quadro 0 (loop)
    # a última cena segura até o fim (respiro para o loop)
    if saida_cenas:
        saida_cenas[-1]["duracao"] = round(total - saida_cenas[-1]["inicio"], 3)
    return saida_cenas, palavras, round(total, 3)


def duracao_wav(caminho: Path) -> float:
    with wave.open(str(caminho)) as w:
        return w.getnframes() / w.getframerate()


def ffprobe_json(caminho: Path) -> dict:
    import json

    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(caminho)],
        capture_output=True, text=True, check=True,
    )
    return json.loads(r.stdout)

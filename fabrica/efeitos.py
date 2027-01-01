"""Efeitos sonoros novos (01/01/2027, ouvidos e aprovados pelo dono): cada som acompanha uma coisa que acontece na tela e
baixa enquanto há fala. Os arquivos de render/public/efeitos foram feitos com o earshot (github Leonxlnx/earshot, MIT) e
conferidos um a um; a fábrica não precisa dele instalado.

Liga por canal, em canais/<slug>.yaml: `som: novo`. Para voltar ao som antigo, apague a linha.
O passo troca só o áudio do vídeo já pronto (a imagem é copiada) e nunca derruba o dia: se algo falhar, fica o som antigo."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np

from .config import RAIZ, ErroFabrica

PUBLICO = RAIZ / "render" / "public"
PASTA = PUBLICO / "efeitos"
SR = 48000
CEDE, CEDE_AMB = 4.0, 3.0      # quanto o efeito e o ambiente baixam durante a fala (dB)
MAXIMO = 60                    # sons por vídeo de até 1 min
FOLGA = 6.0                    # a fala fica pelo menos isto acima do resto em 9 de cada 10 palavras


@lru_cache(maxsize=1)
def lista() -> dict:
    return json.loads((PASTA / "lista.json").read_text(encoding="utf-8"))


def ligado(canal: dict) -> bool:
    return canal.get("som") == "novo"


# ---------- momentos: o que acontece na tela e quando, tirado da prancheta (o tempo nunca vem do modelo) ----------
CHAO = {"cai": .26}            # motor 2D (render/src/orbita): segundos entre a coisa surgir e bater no chão; quem cruza a tela passa pelo meio na metade do trajeto
CHAO_ATOR = {"cai": .17}


def fala_do_plano(props: dict, p: dict) -> str:
    """a prancheta 3D traz o trecho falado; na 2D ele sai das legendas que começam dentro do plano"""
    return p.get("trecho") or " ".join(l[2] for l in props.get("legendas") or [] if p["t"] - .05 <= l[0] < p["t"] + p["d"] - .05)


def momentos(props: dict) -> list[dict]:
    fora = []; em2d = not any(p.get("trecho") for p in props.get("planos", []))
    for i, p in enumerate(props.get("planos", [])):
        t, d = p["t"], p["d"]
        def poe(q, oque): fora.append({"t": round(t + max(0.0, min(.97, q)) * d, 3), "plano": i, "oque": oque})
        poe(0, "a cena começa")
        for c in p.get("coisas") or []:
            nome = c["obj"] + (f" ({c['rotulo']})" if c.get("rotulo") else ""); q, mov = c.get("q", 0), c.get("mov")
            if q > .03 and not (em2d and mov in CHAO): poe(q, f"{nome} aparece")
            if mov in (None, "fica", "parado"): continue
            if not em2d: poe(q + .08, f"{nome}: {mov}")
            elif mov in CHAO: poe(q + CHAO[mov] / d, f"{nome}: {mov} e chega ao lugar")
            elif mov.startswith("cruza"): poe(q + .5 * max(0, c.get("ate", 1) - q), f"{nome}: {mov}, no meio da tela")
            else: poe(q, f"{nome}: {mov}")
        for a in p.get("atores") or []:
            if a.get("acao") or a.get("pose"): poe(a.get("q", 0) + .08, f"{a.get('id') or a.get('quem', 'alguém')}: {a.get('acao') or a.get('pose')}")
            elif em2d and a.get("mov") in CHAO_ATOR: poe(CHAO_ATOR[a["mov"]] / d, f"{a.get('fig', 'alguém')}: cai e chega ao lugar")
        for e in p.get("efeitos") or []: poe(e.get("q", 0), f"efeito visual {e.get('tipo')}")
        for s in p.get("sons") or []: poe(s.get("q", 0), f"som antigo: {s['nome']}")
        if p.get("numero"): poe(.12 / d if em2d else p["numero"].get("q", .05) or .05, f"número {p['numero'].get('texto', '')} aparece")
    juntos = []
    for m in sorted(fora, key=lambda m: m["t"]):
        if juntos and m["t"] - juntos[-1]["t"] < .07 and m["plano"] == juntos[-1]["plano"]: juntos[-1]["oque"] += "; " + m["oque"]
        else: juntos.append(dict(m))
    return [{"n": n, **m} for n, m in enumerate(juntos)]


def pedido(props: dict) -> str:
    L = lista(); pontos = "\n".join(f"- {n}: {s['desc']}" for n, s in L.items() if not s.get("leito")); amb = "\n".join(f"- {n}: {s['desc']}" for n, s in L.items() if s.get("leito"))
    linhas = []
    for i, p in enumerate(props["planos"]):
        linhas.append(f"PLANO {i} ({p['d']:.1f} s), lugar {p['fundo']}, {p.get('luz', 'dia')}. Fala: \"{fala_do_plano(props, p)}\"")
        linhas += [f"  momento {m['n']}: {m['oque']}" for m in momentos(props) if m["plano"] == i]
    return ("Você põe os efeitos sonoros de um vídeo curto animado. Escolha sons só desta lista.\n\nSONS:\n" + pontos + "\n\nAMBIENTES (fundo contínuo, baixo):\n" + amb +
            "\n\nREGRAS\n- Cada som existe porque algo na tela o faz naquele momento: a coisa que bate, cai, anda, abre, aparece. Nada de som decorativo.\n"
            "- Se nenhum som da lista combina de verdade, deixe o momento mudo. Silêncio é melhor que som errado.\n"
            "- De 1 a 3 sons por plano; não repita o mesmo som em planos seguidos, a não ser passos.\n"
            "- 'som antigo' mostra onde a fábrica já punha som: é uma pista do momento, não do som.\n"
            "- Ambiente: no máximo um por plano, só quando o lugar pede (rua, chuva, floresta, noite). Plano sem ambiente fica vazio.\n"
            "- forca: -4 se for detalhe, 0 normal, 3 se for a batida principal do plano.\n\nVÍDEO\n" + "\n".join(linhas) + "\n\nResponda no esquema pedido.")


def esquema(props: dict) -> dict:
    L = lista(); pontos = [n for n, s in L.items() if not s.get("leito")]; amb = [n for n, s in L.items() if s.get("leito")]
    return {"type": "object", "additionalProperties": False, "required": ["sons", "ambientes"], "properties": {
        "sons": {"type": "array", "maxItems": MAXIMO, "items": {"type": "object", "additionalProperties": False, "required": ["momento", "som", "forca"], "properties": {
            "momento": {"type": "integer", "minimum": 0}, "som": {"type": "string", "enum": pontos}, "forca": {"type": "integer", "minimum": -6, "maximum": 3}}}},
        "ambientes": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["plano", "som"], "properties": {
            "plano": {"type": "integer", "minimum": 0}, "som": {"type": "string", "enum": amb}}}}}}


def escolher(props: dict) -> dict:
    """Uma chamada curta ao Claude: só nomes e números voltam. Os tempos vêm dos momentos."""
    cmd = ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(esquema(props), ensure_ascii=False), "--model", os.environ.get("FABRICA_MODELO_SOM", "sonnet"), "--max-turns", "3", "--tools", ""]
    r = subprocess.run(cmd, input=pedido(props), capture_output=True, text=True, timeout=240, encoding="utf-8")
    try: s = json.loads(r.stdout)
    except json.JSONDecodeError: raise ErroFabrica("a escolha dos sons não voltou")
    if s.get("is_error") or not isinstance(s.get("structured_output"), dict): raise ErroFabrica(f"a escolha dos sons falhou: {str(s.get('result') or s.get('subtype'))[:160]}")
    u = s.get("usage") or {}
    return {**s["structured_output"], "uso": {"usd": round(s.get("total_cost_usd") or 0, 4), "saida": u.get("output_tokens")}}


def pistas(props: dict, e: dict) -> list[dict]:
    """do que foi escolhido para a lista de sons com tempo; o que não fecha é descartado, sem derrubar o resto"""
    L = lista(); M = momentos(props); fora = []; vez: dict[str, int] = {}; planos = props["planos"]; usados = set()
    for s in e.get("sons", []):
        if s["som"] not in L or not 0 <= s["momento"] < len(M) or (s["momento"], s["som"]) in usados: continue
        usados.add((s["momento"], s["som"])); a = L[s["som"]]; k = vez.get(s["som"], 0); vez[s["som"]] = k + 1
        fora.append({"t": M[s["momento"]]["t"], "som": s["som"], "arq": a["arqs"][k % len(a["arqs"])], "db": a["db"] + max(-6, min(3, s.get("forca", 0)))})
    amb = {a["plano"]: a["som"] for a in e.get("ambientes", []) if 0 <= a["plano"] < len(planos) and a["som"] in L}
    i = 0
    while i < len(planos):  # planos seguidos no mesmo lugar: um ambiente só, sem emenda
        j = i
        while j + 1 < len(planos) and amb.get(j + 1) == amb.get(i): j += 1
        if amb.get(i): fora.append({"t": planos[i]["t"], "ate": planos[j]["t"] + planos[j]["d"], "som": amb[i], "arq": L[amb[i]]["arqs"][0], "db": L[amb[i]]["db"]})
        i = j + 1
    return sorted(fora, key=lambda x: x["t"])


# ---------- mistura ----------
def _le(arq: Path) -> np.ndarray:
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(arq), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True)
    if r.returncode or not r.stdout: raise ErroFabrica(f"som ilegível: {Path(arq).name}")
    return np.frombuffer(r.stdout, "<f4").reshape(-1, 2).astype(float)


def _k(y: np.ndarray) -> np.ndarray:
    """ponderação K (ITU-R BS.1770) no domínio da frequência"""
    n = 1 << int(np.ceil(np.log2(len(y) + SR // 2))); z = np.exp(-2j * np.pi * np.fft.rfftfreq(n))
    h = (1.53512485958697 - 2.69169618940638 * z + 1.19839281085285 * z**2) / (1 - 1.69065929318241 * z + .73248077421585 * z**2)
    h = h * (1 - 2 * z + z**2) / (1 - 1.99004745483398 * z + .99007225036621 * z**2)
    return np.fft.irfft(np.fft.rfft(y, n, axis=0) * h[:, None], n, axis=0)[:len(y)]


def _env(y: np.ndarray, w: float = .1) -> np.ndarray:
    c = np.concatenate([[0], np.cumsum((_k(y)**2).sum(1))]); n = int(w * SR); i = np.arange(0, max(1, len(y) - n), SR // 100)
    return (c[np.minimum(i + n, len(y))] - c[i]) / n


_db = lambda p: 10 * np.log10(p + 1e-12)


def _volume(arq: Path) -> float:
    r = subprocess.run(["ffmpeg", "-nostdin", "-nostats", "-i", str(arq), "-map", "0:a", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    if not m: raise ErroFabrica("não medi o volume")
    return float(m[-1])


def _musica(props: dict, n: int, trab: Path) -> np.ndarray:
    m = props.get("musica"); T = n / SR
    if not m: return np.zeros((n, 2))
    if m["arquivo"].startswith("estilo:"):
        from maquete import musica
        y = musica.compoe(m["arquivo"].split(":", 1)[1], T)
        with wave.open(str(trab / "trilha.wav"), "wb") as w:
            w.setnchannels(2); w.setsampwidth(2); w.setframerate(musica.SR); w.writeframes((y * 32767).astype("<i2").tobytes())
        y = _le(trab / "trilha.wav"); g = np.ones(n)
    else:  # a mesma curva do Remotion (Orbita.tsx)
        y = _le(PUBLICO / m["arquivo"]); t = np.arange(n) / SR; g = np.interp(t, [0, .3, max(.4, T - 1), max(.5, T)], [.4, 1, 1, .4])
    for a, b in props.get("silencio") or []: g[int(a * SR):int(b * SR)] = 0
    while len(y) < n: y = np.vstack([y, y])
    return y[:n] * g[:, None] * m.get("volume", .1)


def folga(voz: np.ndarray, resto: np.ndarray, legendas: list) -> np.ndarray:
    """por palavra falada: quantos dB a voz fica acima de música e efeitos"""
    a, b = _env(voz, .2), _env(resto, .2); W = sorted(x for l in legendas for x in l[3]); o = []
    for t, prox in zip(W, W[1:] + [W[-1] + .4] if W else []):
        u = int(t * 100); v = max(u + 1, int(min(prox, t + .4) * 100))
        if u < len(a): j = u + int(np.argmax(a[u:v])); o.append(_db(a[j]) - _db(b[min(j, len(b) - 1)]))
    return np.array(o or [99.0])


def misturar(props: dict, wav: Path, video: Path, sons: list[dict], destino: Path) -> dict:
    """troca o áudio de video por voz + música + efeitos novos, no mesmo volume final. A imagem é copiada, não recodificada."""
    n = int(props["duracao"] * SR)
    with tempfile.TemporaryDirectory() as td:
        trab = Path(td); V = _le(wav); V = np.vstack([V, np.zeros((max(0, n - len(V)), 2))])[:n]; M = _musica(props, n, trab)
        ev = _env(V); nv = _db(np.median(ev[ev > ev.max() * .01])); F, A = np.zeros((n, 2)), np.zeros((n, 2)); cache: dict[str, np.ndarray] = {}
        for s in sons:
            arq, sinc = s["arq"]; y = cache[arq] if arq in cache else cache.setdefault(arq, _le(PASTA / arq))
            if "ate" in s:
                k = min(n, int(s["ate"] * SR)) - int(s["t"] * SR)
                if k < SR // 5: continue
                z = np.vstack([y] * (k // len(y) + 1))[:k].copy(); r = int(.08 * SR); z[:r] *= np.linspace(0, 1, r)[:, None]; z[-r:] *= np.linspace(1, 0, r)[:, None]
                i = int(s["t"] * SR); A[i:i + k] += z * 10**((nv + s["db"] - _db(np.median(_env(y, .4)))) / 20); continue
            z = y * 10**((nv + 2 + s["db"] - _db(_env(y).max())) / 20); i = int((s["t"] - sinc) * SR)
            if i < 0: z, i = z[-i:], 0
            z = z[:max(0, n - i)]; F[i:i + len(z)] += z
        fala = np.interp(np.arange(n), np.arange(len(ev)) * SR / 100 + .05 * SR, np.clip((_db(ev) - (nv - 18)) / 12, 0, 1)); k = int(.06 * SR); fala = np.convolve(fala, np.ones(k) / k, "same")
        E = F * 10**(-CEDE * fala / 20)[:, None] + A * 10**(-CEDE_AMB * fala / 20)[:, None]
        for _ in range(4):  # voz clara é condição: se os efeitos pesam, baixam juntos
            f = folga(V, M + E, props["legendas"])
            if np.percentile(f, 10) >= FOLGA: break
            E *= 10**(-2.5 / 20)
        alvo, X, g = _volume(video), V + M + E, 10**(-(22 + nv) / 20)
        for _ in range(5):
            (trab / "m.f32").write_bytes((X * g).clip(-8, 8).astype("<f4").tobytes())
            r = subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(trab / "m.f32"), "-af",
                                "aresample=192000,alimiter=limit=0.80:attack=3:release=60:level=disabled,aresample=48000", str(trab / "m.wav")], capture_output=True, text=True)
            if r.returncode: raise ErroFabrica("mistura falhou: " + r.stderr[-200:])
            dif = alvo - _volume(trab / "m.wav")
            if abs(dif) <= .1: break
            g *= 10**(dif / 20)
        r = subprocess.run(["ffmpeg", "-nostdin", "-y", "-v", "error", "-i", str(video), "-i", str(trab / "m.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                            "-movflags", "+faststart", "-t", f"{props['duracao']:.3f}", str(destino)], capture_output=True, text=True)
        if r.returncode: raise ErroFabrica("a troca do áudio falhou: " + r.stderr[-200:])
    return {"sons": len(sons), "folga_mediana": round(float(np.median(f)), 1), "folga_p10": round(float(np.percentile(f, 10)), 1), "volume": [alvo, _volume(destino)]}


def _imagem(v: Path) -> str:
    return subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", str(v), "-map", "0:v", "-c", "copy", "-f", "md5", "-"], capture_output=True, text=True).stdout.strip()


def aplicar(canal: dict, pasta: Path, video: Path, escolha: dict | None = None) -> dict | None:
    """Troca o som do vídeo pronto (pasta: melhor-props.json e melhor-som.wav). Nunca lança erro: sem o som novo, o vídeo sai com o antigo."""
    if not ligado(canal): return None
    novo = Path(video).with_name("som-novo.mp4"); t0 = time.time()
    try:
        props = json.loads((Path(pasta) / "melhor-props.json").read_text(encoding="utf-8")); wav = Path(pasta) / "melhor-som.wav"
        if not props.get("planos"): raise ErroFabrica("este visual não tem planos com tempo")
        e = escolha or escolher(props); sons = pistas(props, e)
        if len(sons) < 3: raise ErroFabrica(f"só {len(sons)} sons escolhidos")
        r = misturar(props, wav, Path(video), sons, novo)
        if abs(r["volume"][0] - r["volume"][1]) > .7: raise ErroFabrica(f"volume saiu {r['volume'][1]} em vez de {r['volume'][0]}")
        if r["folga_p10"] < 3: raise ErroFabrica(f"a fala ficou só {r['folga_p10']} dB acima do resto")
        if _imagem(novo) != _imagem(Path(video)): raise ErroFabrica("a imagem mudou")
        # o pedido que o juiz leu é achado pela digital do arquivo (fabrica/juiz.py): a imagem é a mesma, então vale para o vídeo com o som novo
        digital = lambda a: hashlib.sha256(Path(a).read_bytes()).hexdigest()[:16]; guarda = Path(video).parent / "juiz-entradas"  # noqa: E731
        if (guarda / f"{digital(video)}.json").exists(): shutil.copy(guarda / f"{digital(video)}.json", guarda / f"{digital(novo)}.json")
        os.replace(novo, video); r |= {"uso": e.get("uso"), "segundos": round(time.time() - t0, 1)}
        print("[som] efeitos novos:", json.dumps(r, ensure_ascii=False), flush=True); return r
    except Exception as x:  # noqa: BLE001  o som é extra: nunca custa o vídeo do dia
        novo.unlink(missing_ok=True); print(f"[som] fica o som antigo: {str(x)[:300]}", flush=True); return {"erro": str(x)[:200]}

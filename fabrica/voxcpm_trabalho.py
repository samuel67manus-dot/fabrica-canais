"""Roda no Python separado da voz VoxCPM2 (ambiente próprio, processo próprio: a memória volta inteira quando ele termina).
uso: python voxcpm_trabalho.py <pasta do modelo> <pasta do whisper> <voz.npy> <pedido.json>
pedido: [{"texto", "saida", "prazo"}] -> grava um WAV por fala e, ao lado, um .json com o que foi ouvido e o tempo de cada palavra."""
import json
import os
import sys
import time
import warnings
from pathlib import Path

PASSOS, FORCA, TAXA = 10, 2.0, 48000   # os mesmos da amostra H que ele aprovou (01/01)
TENTATIVAS = 3


def precisao() -> str:
    """bfloat16 usa metade da memória, mas só é rápido em processador que sabe fazer essa conta."""
    try:
        cpu = Path("/proc/cpuinfo").read_text()
    except OSError:
        cpu = ""
    return "bfloat16" if "avx512_bf16" in cpu or "amx_bf16" in cpu else "float32"


def main(modelo: str, whisper: str, voz: str, pedido: str) -> None:
    warnings.filterwarnings("ignore")
    os.environ["HF_HUB_OFFLINE"] = "1"   # daqui em diante nada é baixado
    try:   # se a memória da máquina acabar, quem cai é a voz (e a fábrica usa a de sempre), não a rodada
        Path("/proc/self/oom_score_adj").write_text("1000")
    except OSError:
        pass
    import librosa
    import numpy as np
    import soundfile as sf
    import torch

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from fabrica.voz_voxcpm import aprovada, ouvido_bate
    import voxcpm.model.voxcpm2 as v2
    from faster_whisper import WhisperModel
    from voxcpm import VoxCPM

    t0 = time.time()
    tipo = os.environ.get("FABRICA_VOXCPM_TIPO") or precisao()
    v2.pick_runtime_dtype = lambda *_: tipo
    torch.set_num_threads(os.cpu_count() or 4)
    m = VoxCPM(modelo, enable_denoiser=False, optimize=False, device="cpu").tts_model
    guia = {"ref_audio_feat": torch.from_numpy(np.load(voz)), "mode": "reference"}
    ouvinte = WhisperModel(whisper, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
    print(f"[voxcpm] pronto em {time.time() - t0:.0f} s ({tipo})", flush=True)
    for p in json.loads(Path(pedido).read_text(encoding="utf-8")):
        t0, melhor = time.time(), None
        for n in range(TENTATIVAS):
            torch.manual_seed(7 + n)   # a mesma fala sai sempre igual
            a = next(m._generate_with_prompt_cache(
                target_text=p["texto"], prompt_cache=guia, min_len=2, max_len=4096, inference_timesteps=PASSOS, cfg_value=FORCA,
                retry_badcase=True, retry_badcase_max_times=3, retry_badcase_ratio_threshold=6.0, streaming=False))[0]
            a = a.squeeze(0).float().numpy()
            pico = float(np.abs(a).max()) if len(a) else 0.0
            a16 = librosa.resample(a, orig_sr=TAXA, target_sr=16000)
            ouvidas = [(w.word, float(w.start), float(w.end)) for s in ouvinte.transcribe(
                a16, language="pt", beam_size=5, word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words or []]
            nota = ouvido_bate(p["texto"], "".join(w for w, _, _ in ouvidas)) if pico > 0.02 and np.isfinite(a).all() else 0.0
            if melhor is None or nota > melhor[0]:
                melhor = (nota, a, ouvidas, n + 1)
            if aprovada(nota) or time.time() > p["prazo"]:
                break
        nota, a, ouvidas, n = melhor
        sf.write(p["saida"], a, TAXA, subtype="PCM_16")
        Path(p["saida"]).with_suffix(".json").write_text(json.dumps(
            {"nota": nota, "ouvidas": ouvidas, "tentativa": n, "segundos": round(time.time() - t0, 1)}, ensure_ascii=False), encoding="utf-8")
        print(f"[voxcpm] {len(a) / TAXA:.1f} s de fala em {time.time() - t0:.0f} s, conferência {nota:.2f} (tentativa {n})", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])

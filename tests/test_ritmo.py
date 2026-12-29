import json
import subprocess

import numpy as np

from fabrica import ritmo


def _video(p, filtro, dur=4):
    p.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", filtro, "-t", str(dur), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(p)], check=True)


def test_parado_e_mexendo(tmp_path):
    _video(tmp_path / "p.mp4", "color=c=blue:s=270x480:r=30")
    _video(tmp_path / "m.mp4", "testsrc2=s=270x480:r=30,scroll=v=0.05")
    p, m = ritmo.medir_video(tmp_path / "p.mp4"), ritmo.medir_video(tmp_path / "m.mp4")
    assert p["parado_pct"] > 90 and p["maior_parado_s"] > 3 and m["parado_pct"] == 0 and m["muda_mediana_pct"] > 20


def test_medir_nao_repete_e_vira_par_so_com_o_video_que_foi_ao_ar(tmp_path, monkeypatch):
    monkeypatch.setattr(ritmo, "ESTADO", tmp_path / "e"); monkeypatch.setattr(ritmo, "ARQ", tmp_path / "e" / "ritmo.jsonl")
    v = tmp_path / "s" / "canal-x" / "2026-12-29" / "video.mp4"
    _video(v, "color=c=blue:s=270x480:r=30"); (v.parent / "meta.json").write_text(json.dumps({"titulo": "O zíper abre"}))
    ruim = tmp_path / "s" / "canal-y" / "2026-12-29" / "video.mp4"; ruim.parent.mkdir(parents=True); ruim.write_bytes(b"x")
    assert ritmo.medir(tmp_path / "s") == 1 and ritmo.medir(tmp_path / "s") == 0
    foto = {"id": "a", "titulo": "O zíper abre #shorts", "views": 50, "pct": 50.0, "avd_s": 2}
    (tmp_path / "e" / "fotos-canal-x.jsonl").write_text(json.dumps(foto) + "\n")
    assert [p["pct"] for p in ritmo.pares()] == [50.0]
    (tmp_path / "e" / "fotos-canal-x.jsonl").write_text(json.dumps({**foto, "avd_s": 15}) + "\n")   # a retenção é de um vídeo mais longo
    assert ritmo.pares() == []


def test_veredito():
    s = np.random.default_rng(1)
    def faz(n, liga):
        return [{"canal": "ab"[i % 2], "duracao": 35 + i % 9, "parado_pct": (q := float(s.uniform(0, 60))), "pct": 40 + 20 * (i % 2) - liga * q + float(s.normal(0, 4))} for i in range(n)]
    assert ritmo.veredito(faz(19, .5))[0] == "esperar"
    assert ritmo.veredito(faz(24, .5))[0] == "separa"
    assert ritmo.veredito(faz(24, 0))[0] == "descartar" and ritmo.veredito(faz(24, -.5))[0] == "descartar"

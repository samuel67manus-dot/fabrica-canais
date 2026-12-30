"""Prova dos motores 3D no GitHub, sem canal, sem publicar nada: tempo de render de um trecho (12 s; PROVA_SEGUNDOS muda) em cada motor e, se pedido,
uma encomenda de verdade ao Claude em cada um. uso: python ferramentas/prova_motores.py <pasta> [maquete|massinha|encomenda ...]"""
import json
import os
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
os.environ.setdefault("FABRICA_VOZ", "teste")
from fabrica import config, maquete, massinha, oficina, orbita_fatos as o  # noqa: E402
from fabrica.voz import narrar  # noqa: E402

FUNDOS = ["tbf_quintal", "tbf_rua", "tbf_campus", "tbf_ninho", "tbf_bairro", "tbf_quarto", "tbf_cozinha", "tbf_bancada", "tbf_ceu"]
PECAS = [("polvo_azul", "Polvo azul de pé sobre os tentáculos, cabeça grande e lisa, dois olhos brancos enormes na frente, oito tentáculos curvos com ventosas claras embaixo, boca pequena.", [40, 40, 45])]


def props_maquete(pasta: Path):
    canal = config.carregar_canal("scale-shock"); dados = RAIZ / "tests" / "dados"
    rot = json.loads((dados / "piloto-scale-shock-3d.json").read_text(encoding="utf-8"))["roteiro"]
    cenas, palavras, total = narrar(rot["cenas"], canal, pasta / "narracao.wav")
    pr = o.PranchetaFato.model_validate(json.loads((dados / "prancheta-25d-scale-shock.json").read_text(encoding="utf-8")))
    return o.props(pr, canal, rot, cenas, palavras, total, pasta / "narracao.wav", o.direcao(date(2026, 12, 29)))


def props_massinha(pasta: Path):
    canal = config.carregar_canal("tiny-big-facts"); host = {"id": "host", **canal["motor_25d"]["apresentador"]}
    _, _, total = narrar([{"fala": "um dois três quatro cinco seis sete oito nove dez " * 2}] * 6, canal, pasta / "narracao.wav")
    n = 24; d = total / n
    planos = [{"t": round(i * d, 3), "d": round(d, 3), "fundo": FUNDOS[i % 9], "quadro": ("geral", "medio", "corpo")[i % 3], "luz": "dia", "camera": "aproxima", "efeitos": [],
               "atores": [{"fig": "host", "x": 330, "mov": "fica", "chaves": [{"q": 0, "corpo": "aponta", "rosto": "susto"}]}],
               "coisas": [{"obj": ("cachorro", "corvo")[i % 2], "x": 760, "y": 1500, "prof": .1, "tam": 1.2}]} for i in range(n)]
    return {"duracao": total, "direcao": {"paleta": "tiny"}, "elenco": [host], "boca": [0] * (int(total * 30) + 2), "legendas": [], "planos": planos}


def corta(pr: dict, s: float) -> dict:
    s = min(s, pr["duracao"])
    return {**pr, "duracao": s, "planos": [{**p, "d": min(p["d"], s - p["t"])} for p in pr["planos"] if p["t"] < s - .05]}


def main() -> int:
    pasta = Path(sys.argv[1]).resolve(); pasta.mkdir(parents=True, exist_ok=True); quais = sys.argv[2:] or ["maquete", "massinha"]; linhas, falhas = [], 0
    for nome, motor, monta in (("maquete", maquete, props_maquete), ("massinha", massinha, props_massinha)):
        if nome not in quais:
            continue
        p = pasta / nome; p.mkdir(exist_ok=True)
        try:
            pr = corta(monta(p), float(os.environ.get("PROVA_SEGUNDOS", "12"))); ini = time.time(); motor.renderizar(pr, p / "narracao.wav", p / "video.mp4"); s = time.time() - ini
            linhas.append(f"{nome}: vídeo de {pr['duracao']:.1f} s em {s / 60:.1f} min, {s / pr['duracao']:.0f} s por segundo de vídeo ({os.cpu_count()} núcleos), {(p / 'video.mp4').stat().st_size / 1e6:.1f} MB")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(p / "video.mp4"), "-vf", "fps=0.5,scale=216:384,tile=8x3", "-frames:v", "1", str(pasta / f"{nome}.jpg")], check=True)
        except Exception as e:  # a prova conta o que falhou e segue para o próximo motor
            falhas += 1; linhas.append(f"{nome}: FALHOU: {str(e)[:900]}")
    if "encomenda" in quais:
        for motor in ("maquete", "massinha"):
            for nome, desc, cm in PECAS:
                ini = time.time()
                try:
                    oficina.fazer(oficina.Encomenda(nome=nome, descricao=desc, tamanho_cm=cm), guardar=False, motor=motor)
                    linhas.append(f"encomenda {nome} na {motor}: aprovada em {time.time() - ini:.0f} s")
                except Exception as e:
                    falhas += 1; linhas.append(f"encomenda {nome} na {motor}: FALHOU em {time.time() - ini:.0f} s: {str(e)[:900]}")
    (pasta / "relatorio.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8"); print("\n".join(linhas), flush=True)
    return falhas


if __name__ == "__main__":
    sys.exit(main())

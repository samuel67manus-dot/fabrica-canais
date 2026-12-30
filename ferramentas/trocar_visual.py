"""Troca o visual de um canal no yaml dele, em um passo, e volta do mesmo jeito. Só mexe em 2 linhas de `motor_25d`; não publica nada.
uso: python ferramentas/trocar_visual.py <canal> massinha|maquete|atual   (depois: git commit e git push; vale na próxima rodada)"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
VISUAIS = ("massinha", "maquete", "atual")


def trocar(texto: str, visual: str) -> str:
    if visual not in VISUAIS:
        raise SystemExit(f"visual desconhecido: {visual} (use {', '.join(VISUAIS)})")
    m = re.search(r"^motor_25d:.*\n(?:(?:[ ].*|[ ]*)\n)*", texto, re.M)
    if not m or not re.search(r"^  ligado: true\b.*\n", m[0], re.M):
        raise SystemExit("este canal não tem motor_25d ligado")
    bloco = re.sub(r"^  (?:motor|encomendas):.*\n", "", m[0], flags=re.M)
    if visual != "atual":
        bloco = re.sub(r"^(  ligado: true\b.*\n)", rf"\1  motor: {visual}\n  encomendas: true\n", bloco, count=1, flags=re.M)
    return texto[:m.start()] + bloco + texto[m.end():]


if __name__ == "__main__":
    if len(sys.argv) != 3 or not re.fullmatch(r"[a-z0-9-]{2,40}", sys.argv[1]):
        raise SystemExit(__doc__)
    arq = RAIZ / "canais" / f"{sys.argv[1]}.yaml"
    antes = arq.read_text(encoding="utf-8"); depois = trocar(antes, sys.argv[2])
    arq.write_text(depois, encoding="utf-8", newline="\n")
    print(f"{sys.argv[1]}: visual {sys.argv[2]}" + ("" if antes != depois else " (já estava assim)"))

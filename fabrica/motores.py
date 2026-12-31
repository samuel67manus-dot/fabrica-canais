"""Que motores 3D uma rodada precisa preparar. Os canais no visual 2.5D não pagam a preparação (tempo de máquina e downloads).
uso: python -m fabrica.motores <todos|novos|slug[,slug]> [itens do lote]  ->  linhas 'maquete=sim', 'massinha=nao' e 'supertonic=nao' para o GITHUB_OUTPUT"""
import re
import sys

from .config import canais_cadastrados, carregar_canal, todos_canais


def usados(canal: str, itens: str = "") -> set[str]:
    slugs = {"todos": todos_canais, "novos": lambda: todos_canais("novos")}.get(canal, lambda: [c.strip() for c in canal.split(",")])()
    slugs = set(slugs) | set(re.findall(r"([a-z0-9-]+)@\d{4}-", itens or ""))
    achados = set()
    for s in slugs & set(canais_cadastrados()):
        c = carregar_canal(s)
        achados |= {(c.get("motor_25d") or {}).get("motor"), (c.get("longo") or {}).get("motor") if isinstance(c.get("longo"), dict) else None}
        if (c.get("voz_nova") or {}).get("motor") == "supertonic":  # 31/12: voz nova em português (fabrica/voz_supertonic.py)
            achados.add("supertonic")
    return achados & {"maquete", "massinha", "supertonic"}


if __name__ == "__main__":
    u = usados(*(sys.argv[1:3] or ["todos"]))
    print("\n".join(f"{m}={'sim' if m in u else 'nao'}" for m in ("maquete", "massinha", "supertonic")))

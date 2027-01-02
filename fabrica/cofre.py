"""Regras do dono que não podem ficar abertas neste repositório público (01/01/2027).

O pacote cifrado `regras.bin` mora aqui; a senha é o FABRICA_SEGREDO, que só existe nos segredos do GitHub (32 caracteres ou
mais, aleatório). A rodada dos canais novos abre o pacote numa pasta fora do repositório, usa e some com a máquina. Os canais
no ar não abrem: a régua e as regras deles não mudam.

  python -m fabrica.cofre abrir PASTA         abre e escreve FABRICA_REGRAS, FABRICA_SKILLS e FABRICA_EXEMPLOS no GITHUB_ENV
  python -m fabrica.cofre fechar PASTA SAIDA  cifra regras/, skills/ e exemplos/ da pasta (só na rodada regras.yml)
  python -m fabrica.cofre fecha1 | abre1 ARQ SAIDA   o mesmo com um arquivo só
  python -m fabrica.cofre conferir PASTA...   apaga da saída qualquer arquivo de texto que tenha copiado um trecho das regras
"""
from __future__ import annotations

import io
import math
import os
import subprocess
import sys
import tarfile
import zlib
from collections import Counter
from pathlib import Path

from .config import RAIZ, ErroFabrica

PACOTE = RAIZ / "regras.bin"
VOLTAS = "2000000"      # PBKDF2: cada tentativa de adivinhar a senha custa caro
TRECHO = 60             # uma linha das regras com este tamanho, igual, num arquivo que vai ao público, é vazamento
TEXTO = {".json", ".jsonl", ".md", ".txt", ".srt", ".vtt", ".csv", ".log", ".tsx", ".yaml"}


def senha_forte(s: str) -> bool:
    """Senha de gente não serve para um arquivo público: exige tamanho e variedade de chave sorteada."""
    n = len(s)
    return n >= 32 and " " not in s and -sum(c / n * math.log2(c / n) for c in Counter(s).values()) * n >= 100


def _openssl(dados: bytes, *modo: str) -> bytes:
    if not senha_forte(os.environ.get("FABRICA_SEGREDO", "").strip()):
        raise ErroFabrica("FABRICA_SEGREDO ausente ou fraco para cifrar as regras")
    r = subprocess.run(["openssl", "enc", *modo, "-aes-256-cbc", "-pbkdf2", "-iter", VOLTAS, "-md", "sha256", "-pass", "env:COFRE"],
                       input=dados, capture_output=True, env={**os.environ, "COFRE": os.environ["FABRICA_SEGREDO"].strip()})
    if r.returncode:
        raise ErroFabrica("as regras cifradas não abriram com esta senha")
    return r.stdout


def fechar(pasta: Path, saida: Path) -> None:
    m = io.BytesIO()
    with tarfile.open(fileobj=m, mode="w:gz") as t:
        for p in sorted([*pasta.glob("regras/*.txt"), *pasta.glob("skills/*/SKILL.md"), *pasta.glob("exemplos/*.json")]):
            t.add(p, p.relative_to(pasta).as_posix())
    saida.write_bytes(_openssl(m.getvalue(), "-salt"))


def abrir(pasta: Path) -> list[str]:
    dados = _openssl(PACOTE.read_bytes(), "-d")
    try:  # 02/01/2027: 1 em cada 256 senhas erradas passa pelo openssl e devolve lixo; o teste disso parou uma rodada
        with tarfile.open(fileobj=io.BytesIO(dados), mode="r:gz") as t:
            t.extractall(pasta, filter="data")
    except (tarfile.TarError, OSError, EOFError, zlib.error) as e:
        raise ErroFabrica("as regras cifradas não abriram com esta senha") from e
    return sorted(p.relative_to(pasta).as_posix() for p in pasta.rglob("*") if p.is_file())


def linhas(pasta: Path) -> set[str]:
    return {t for p in pasta.rglob("*") if p.is_file() and p.suffix != ".json" for l in p.read_text(encoding="utf-8").splitlines() if len(t := l.strip()) >= TRECHO}


def conferir(regras: Path, alvos: list[Path]) -> list[Path]:
    """Devolve (e apaga) os arquivos de texto que copiaram uma linha das regras que não está aberta no repositório."""
    abertas = "\n".join(p.read_text(encoding="utf-8") for p in [*(RAIZ / "skills").rglob("*.md"), *(RAIZ / "fabrica").glob("*.py")])
    procuro, fora = {l for l in linhas(regras) if l not in abertas}, []
    for alvo in alvos:
        for p in (alvo.rglob("*") if alvo.is_dir() else [alvo]):
            if p.is_file() and p.suffix in TEXTO:
                t = p.read_text(encoding="utf-8", errors="ignore")
                if any(l in t or l.replace('"', '\\"') in t for l in procuro):
                    fora.append(p); p.unlink()
    return fora


if __name__ == "__main__":
    cmd, pasta = sys.argv[1], Path(sys.argv[2])
    if cmd == "abrir":
        pasta.mkdir(parents=True, exist_ok=True)
        print("[cofre] regras abertas:", len(abrir(pasta)), "arquivos")
        with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as f:
            f.write(f"FABRICA_REGRAS={pasta / 'regras'}\nFABRICA_SKILLS={pasta / 'skills'}\nFABRICA_EXEMPLOS={pasta / 'exemplos'}\n")
    elif cmd == "fechar":
        fechar(pasta, Path(sys.argv[3])); print("[cofre] fechado:", Path(sys.argv[3]).stat().st_size, "bytes")
    elif cmd in ("fecha1", "abre1"):   # um arquivo só (exemplos da colagem: vídeos que ainda não estrearam)
        Path(sys.argv[3]).write_bytes(_openssl(pasta.read_bytes(), "-salt" if cmd == "fecha1" else "-d")); print("[cofre]", cmd, Path(sys.argv[3]).stat().st_size, "bytes")
    elif cmd == "conferir":
        f = conferir(pasta, [Path(a) for a in sys.argv[3:]])
        print("[cofre] nenhum trecho das regras na saída" if not f else f"[cofre] {len(f)} arquivo(s) com trecho das regras, apagados: " + ", ".join(p.name for p in f))

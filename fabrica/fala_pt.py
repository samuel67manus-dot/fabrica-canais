"""Texto do roteiro -> texto que a voz lê em português do Brasil.

31/12: a voz Supertonic erra número escrito com algarismo ("1925" sai enrolado) e as outras leem "32.768 tremidas" no
masculino. Aqui número, unidade, símbolo e sigla viram palavra só para a fala; legenda e tela seguem com o texto original."""
from __future__ import annotations

import re

_U = "zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis dezessete dezoito dezenove".split()
_D = ["", "", "vinte", "trinta", "quarenta", "cinquenta", "sessenta", "setenta", "oitenta", "noventa"]
_C = ["", "cento", "duzentos", "trezentos", "quatrocentos", "quinhentos", "seiscentos", "setecentos", "oitocentos", "novecentos"]
_LETRA = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", ("á bê cê dê é éfe gê agá í jota cá éle ême êne ó pê quê érre ésse tê ú vê dábliu xis "
                                                "ípsilon zê").split()))
# unidade: (singular, plural, feminina)
_UNID = {"%": ("por cento", "por cento", False), "°C": ("grau", "graus", False), "ºC": ("grau", "graus", False),
         "°": ("grau", "graus", False), "km/h": ("quilômetro por hora", "quilômetros por hora", False),
         "m/s": ("metro por segundo", "metros por segundo", False), "km": ("quilômetro", "quilômetros", False),
         "kg": ("quilo", "quilos", False), "cm": ("centímetro", "centímetros", False), "mm": ("milímetro", "milímetros", False),
         "ml": ("mililitro", "mililitros", False), "mL": ("mililitro", "mililitros", False), "dB": ("decibel", "decibéis", False),
         "Hz": ("hertz", "hertz", False), "m": ("metro", "metros", False), "g": ("grama", "gramas", False),
         "L": ("litro", "litros", False), "t": ("tonelada", "toneladas", True)}
_ORD = {1: "primeir", 2: "segund", 3: "terceir", 4: "quart", 5: "quint", 6: "sext", 7: "sétim", 8: "oitav", 9: "non", 10: "décim"}
# terminam em "a", mas são masculinas
_MASC = {"dia", "dias", "planeta", "planetas", "grama", "gramas", "quilograma", "problema", "problemas", "sistema", "sistemas",
         "mapa", "mapas", "cinema", "cinemas", "programa", "programas", "sofá", "sofás", "para", "na", "da", "a", "as", "nas", "das",
         "toda", "poeta", "poetas", "atleta", "atletas", "pirata", "piratas", "tema", "temas", "cometa", "cometas"}
_FEM = {"vezes", "vez", "mulheres", "mulher", "luzes", "vozes", "noites", "noite", "partes", "parte", "cores", "cor", "flores",
        "árvores", "árvore", "mães", "raízes", "marés", "nuvens", "viagens", "imagens", "peles", "pontes", "torres", "mortes",
        "fontes", "redes", "cidades", "metades", "mãos", "nações", "regiões", "gerações", "versões", "explosões", "chaves"}


def _ate_999(n: int, fem: bool) -> str:
    if n == 100:
        return "cem"
    partes = []
    if n >= 100:
        c = _C[n // 100]
        partes.append(c[:-2] + "as" if fem and n >= 200 else c)
        n %= 100
    if n >= 20:
        partes.append(_D[n // 10])
        n %= 10
    if n or not partes:
        partes.append({1: "uma", 2: "duas"}.get(n, _U[n]) if fem else _U[n])
    return " e ".join(partes)


def inteiro(n: int, fem: bool = False) -> str:
    if n < 1000:
        return _ate_999(n, fem)
    grupos = []
    for valor, um, varios in ((10**9, "bilhão", "bilhões"), (10**6, "milhão", "milhões")):
        if n >= valor:
            q, n = divmod(n, valor)
            grupos.append((q, f"{inteiro(q)} {um if q == 1 else varios}"))
    if n >= 1000:
        q, n = divmod(n, 1000)
        grupos.append((q, "mil" if q == 1 else _ate_999(q, fem) + " mil"))
    texto = " ".join(t for _, t in grupos)
    if n:  # "mil e quinhentos", "mil novecentos e vinte e cinco"
        texto += (" e " if n < 100 or n % 100 == 0 else " ") + _ate_999(n, fem)
    return texto


def _feminina(depois: str) -> bool:
    """A palavra contada é feminina? ("32.768 tremidas", "duas vezes"). Pula "mil", "milhões" e "de"."""
    m = re.match(r"\s+(?:(?:mil|milhão|milhões|bilhão|bilhões|de)\s+)*([a-zà-ú]+)", depois)
    if not m or re.match(r"\s+(?:milh|bilh)", depois):  # milhão e bilhão são masculinos
        return False
    p = m.group(1)
    return p in _FEM or (p not in _MASC and bool(re.search(r"(?:a|as|ade|ades|ção|ções|gem|gens)$", p)))


_NUM = r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?"


def _numero(txt: str, fem: bool) -> str:
    cheio, _, dec = txt.replace(".", "").partition(",")
    if len(cheio) > 12:
        return " ".join(_U[int(c)] for c in cheio)
    saida = inteiro(int(cheio), fem)
    if dec:
        zeros = len(dec) - len(dec.lstrip("0"))
        resto = dec.lstrip("0")
        saida += " vírgula " + " ".join(["zero"] * zeros + ([inteiro(int(resto), fem)] if resto else []))
    return saida


def _reais(m: re.Match) -> str:
    grande = (m[2] or "").strip()
    if grande:
        return f"{_numero(m[1], False)} {grande} {'reais' if grande == 'mil' else 'de reais'}"
    cheio, _, cent = m[1].replace(".", "").partition(",")
    r, c = int(cheio), int(cent.ljust(2, "0")[:2]) if cent else 0
    partes = [f"{inteiro(r)} {'real' if r == 1 else 'reais'}"] if r or not c else []
    if c:
        partes.append(f"{inteiro(c)} {'centavo' if c == 1 else 'centavos'}" if not partes else inteiro(c))
    return " e ".join(partes)


def para_fala(texto: str) -> str:
    t = texto.replace("\u202f", " ").replace("\u00a0", " ")
    t = re.sub(rf"R\$\s?({_NUM})(\s+(?:milhão|milhões|bilhão|bilhões|mil)\b)?", _reais, t)
    t = re.sub(r"\b(\d{1,2})h(\d{2})?\b", lambda m: inteiro(int(m[1]), True) + (f" e {inteiro(int(m[2]))}" if m[2] and int(m[2])
               else " hora" if int(m[1]) == 1 else " horas"), t)
    t = re.sub(r"\b(10|[1-9])([ºª])(?!C)", lambda m: _ORD[int(m[1])] + ("a" if m[2] == "ª" else "o"), t)
    unid = "|".join(re.escape(u) for u in sorted(_UNID, key=len, reverse=True))
    t = re.sub(rf"(?<![\w.,])(-?)({_NUM})\s?({unid})(?![\wÀ-ú/])",
               lambda m: ("menos " if m[1] else "") + _numero(m[2], _UNID[m[3]][2]) + " " + _UNID[m[3]][0 if m[2] == "1" else 1], t)
    t = re.sub(rf"(?<![\wÀ-ú.,])(?:{_NUM})(?![\wÀ-ú])", lambda m: _numero(m[0], _feminina(t[m.end():])), t)
    t = re.sub(r"\b(\d)([A-Z])\b", lambda m: _U[int(m[1])] + " " + _LETRA[m[2]], t)  # 3M, 4K
    # sigla sem vogal no meio é soletrada (TV, DNA fica por exceção); com vogal, a voz lê como palavra (NASA)
    t = re.sub(r"\b[A-Z]{2,4}\b", lambda m: " ".join(_LETRA[c] for c in m[0])
               if not re.search(r"[AEIOU]", m[0]) or m[0] in ("DNA", "RNA", "USB", "CPF", "EUA", "IA") else m[0], t)
    t = re.sub(r"\bdá bliu\b", "dábliu", t).replace("…", "...").replace("&", " e ")
    return re.sub(r"\s{2,}", " ", t).strip()

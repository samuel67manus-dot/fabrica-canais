"""Etapa gancho (dono, 28/12: mais etapas julgadas, refazer só a que reprova). Antes do roteiro, o escritor propõe
aberturas e o juiz dá nota a cada uma, só com texto: o roteiro nasce de um gancho já aprovado."""
from pathlib import Path

from pydantic import BaseModel, Field

from . import juiz, roteiro, skills
from .config import ErroFabrica, regra

CANDIDATOS = 8
RODADAS = 3


class Gancho(BaseModel):
    fala: str = Field(description="A 1ª frase dita, inteira, dentro do limite de palavras.")
    texto: str = Field(description="Texto de tela do quadro 0: 1 a 5 palavras, até 28 letras, com as palavras fortes da fala.")
    objeto: str = Field(description="O objeto exato que aparece grande no quadro 0 (ex.: 'camiseta', 'cronômetro').")
    mecanismo: str = Field(description="Um de: " + ", ".join(roteiro.MECANISMOS))
    promessa: str = Field(description="Em uma linha: o que o vídeo fica devendo depois desta frase.")


class Ganchos(BaseModel):
    palavra_chave: str = Field(description="Nome do assunto como se busca, 1 a 3 palavras; aparece na fala ou no texto de todos.")
    ganchos: list[Gancho]


class NotaGancho(BaseModel):
    n: int = Field(description="Número do candidato, começando em 1.")
    nota: float = Field(ge=0, le=10)
    problema: str = Field(description="O que impede a nota máxima, em uma frase.")


class VereditoGanchos(BaseModel):
    notas: list[NotaGancho]
    correcoes: str = Field(description="O que a próxima leva de ganchos precisa ter, em instruções curtas.")


ESCRITOR = regra("gancho_escritor")

JUIZ = regra("gancho_juiz")


def escolher(canal: dict, pauta: str, contexto: str, pasta: Path, local: bool = False, log=print) -> tuple[Gancho, float, str] | None:
    """Devolve (gancho, nota, palavra_chave) do melhor candidato, ou None se o escritor ou o juiz estiverem fora do ar."""
    limite = max(4, roteiro.orcamento(canal)["gancho"])
    base = (f"Canal: {canal['nome']} ({canal['idioma']}). Estilo: {canal['estilo'].strip()}\nPauta: {pauta}\n"
            + (f"Dados do canal:\n{contexto}\n" if contexto else "")
            + f"Limite da fala: {limite} palavras (número com cifra conta como 1 palavra).\n")
    pac_e, pac_j = skills.carregar(canal, "roteiro"), skills.carregar(canal, "julgamento")
    melhor, feedback = None, ""
    for rodada in range(1, RODADAS + 1):
        try:
            prop = juiz._chamar(base + f"Escreva {CANDIDATOS} aberturas diferentes, no idioma do canal." + feedback,
                                ESCRITOR + (roteiro.PALCO and "\n\nA abertura já traz o palco, o objeto e o gesto do vídeo inteiro:\n" + roteiro.PALCO) + ("\n\n" + pac_e.texto if pac_e.texto else ""), Ganchos, pasta / "gancho-escritor", local, False,
                                "escritor de ganchos")
            cands = [g for g in prop.ganchos if 0 < roteiro._palavras(g.fala) <= limite and g.fala.strip()[-1:] in ".!?"]
            if not cands:
                feedback = f"\nA leva anterior passou do limite de {limite} palavras ou veio sem ponto final. Refaça."
                continue
            lista = [{"n": i, "fala": g.fala, "texto": g.texto, "objeto": g.objeto} for i, g in enumerate(cands, 1)]
            ver = juiz._chamar(base + f"Palavra-chave: {prop.palavra_chave}\nCandidatos:\n{lista}\nDevolva a nota de cada um.",
                               juiz.base_etapas() + JUIZ + ("\n\n" + pac_j.texto if pac_j.texto else ""), VereditoGanchos,
                               pasta / "gancho-juiz", local, False, "juiz de ganchos")
        except ErroFabrica as e:
            log(f"[etapa gancho] indisponível ({e}); o roteiro escolhe o gancho")
            return melhor
        notas = sorted((x for x in ver.notas if 1 <= x.n <= len(cands)), key=lambda x: -x.nota)
        if not notas:
            continue
        top = notas[0]
        log(f"[etapa gancho {rodada}/{RODADAS}] melhor {top.nota}/10: \"{cands[top.n - 1].fala}\" | tela: {cands[top.n - 1].texto} "
            f"| objeto: {cands[top.n - 1].objeto} ({top.problema})")
        if melhor is None or top.nota > melhor[1]:
            melhor = (cands[top.n - 1], top.nota, prop.palavra_chave)
        if top.nota >= juiz.NOTA_APROVA:
            break
        feedback = ("\nA leva anterior foi reprovada pelo juiz (mínimo " + str(juiz.NOTA_APROVA) + "). Os três melhores e o defeito de cada:\n"
                    + "\n".join(f"- {x.nota}: \"{cands[x.n - 1].fala}\" ({x.problema})" for x in notas[:3])
                    + f"\nO que o juiz pede: {ver.correcoes}\nEscreva {CANDIDATOS} novas, sem repetir as reprovadas.")
    return melhor


def como_contexto(g: Gancho, nota: float, chave: str) -> str:
    return (f"\nGANCHO JÁ JULGADO (nota {nota} do juiz na etapa gancho): a cena 1 usa exatamente a fala \"{g.fala}\" e o texto de tela "
            f"\"{g.texto}\", com o objeto '{g.objeto}' no quadro 0; palavra_chave '{chave}', mecanismo_gancho '{g.mecanismo}'. "
            f"Promessa a pagar: {g.promessa} Não troque as palavras da fala do gancho; construa o resto do vídeo para pagar essa promessa.")

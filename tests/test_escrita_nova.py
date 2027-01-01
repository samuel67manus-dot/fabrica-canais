"""Jeito novo de escrever (01/01/2027): só liga com a chave no yaml e o texto do dono; sem um dos dois, nada muda."""
import json

from fabrica import juiz, roteiro
from fabrica.config import carregar_canal, escrita_nova

TEXTO = "Conte como se fosse para um amigo."


def _liga(monkeypatch, tmp_path):
    arq = tmp_path / "escrita.txt"
    arq.write_text(TEXTO, encoding="utf-8")
    monkeypatch.setenv("FABRICA_ESCRITA", str(arq))


def _rot(falas):
    c = [dict(tipo="gancho" if not i else "final" if i == len(falas) - 1 else "revelacao", fala=f, texto="") for i, f in enumerate(falas)]
    return roteiro.Roteiro.model_construct(cenas=[roteiro.CenaRoteiro.model_construct(**x) for x in c])


def test_sem_texto_fica_igual(monkeypatch):
    monkeypatch.delenv("FABRICA_ESCRITA", raising=False)
    monkeypatch.delenv("FABRICA_REGRAS", raising=False)
    for slug in ("corte-das-coisas", "tiny-big-facts"):
        canal = carregar_canal(slug)
        velho = {k: v for k, v in canal.items() if k != "escrita_nova"}
        if escrita_nova(canal):   # máquina do dono, com regras_privadas/
            continue
        assert roteiro.orcamento(canal) == roteiro.orcamento(velho)
        assert roteiro._sistema(canal) == roteiro._sistema(velho)
        assert roteiro._pedido(canal, "p", "", "") == roteiro._pedido(velho, "p", "", "")


def test_ligado_troca_gancho_e_fim(monkeypatch, tmp_path):
    _liga(monkeypatch, tmp_path)
    canal = carregar_canal("tiny-big-facts")
    velho = {k: v for k, v in canal.items() if k != "escrita_nova"}
    assert roteiro.orcamento(canal)["gancho"] == 14 and roteiro.orcamento(velho)["gancho"] == 7
    s = roteiro._sistema(canal)
    assert s.endswith(TEXTO) and "3) LOOP" not in s and roteiro.FINAL_LOOP not in s and "volta ao gancho" not in s
    assert "3) LOOP" in roteiro._sistema(velho)
    args = ({"titulo": "t"}, [], [], 35.0)
    assert juiz.ESCRITA_NO_JUIZ in juiz.montar_pedido(canal, *args) and juiz.ESCRITA_NO_JUIZ not in juiz.montar_pedido(velho, *args)
    assert roteiro._chave_cache(canal, "p", "") != roteiro._chave_cache(velho, "p", "")


def test_so_os_canais_com_a_chave(monkeypatch, tmp_path):
    _liga(monkeypatch, tmp_path)
    assert not escrita_nova(carregar_canal("map-twist")) and not escrita_nova(carregar_canal("lenda-viva"))


def test_telegrama_e_barrado():
    picado = _rot(["If you grab this beetle, ouch.", "Its butt fires back.", "Toads swallow it.", "Then boom."])
    assert roteiro.validar_ligacao(picado) and roteiro.erro_leve(roteiro.validar_ligacao(picado)[0])
    ligado = _rot(["Grab this beetle and it shoots boiling spray at your hand, from its butt.",
                   "Toads swallow it anyway, and then something goes bang in the belly.",
                   "Those tiny pauses cool the beetle down. Your hand doesn't get any."])
    assert roteiro.validar_ligacao(ligado) == []

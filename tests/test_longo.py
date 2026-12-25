"""Vídeo longo semanal (fabrica/longo.py): roteiro, prancheta por capítulo, junção, estado, alerta e agendamento.
Sem rede e sem Claude Code; a junção usa o ffmpeg de verdade com clipes de 2 segundos."""
import json
import subprocess
from datetime import date
from pathlib import Path

import pytest
import yaml

from fabrica import config, longo, orbita, publicar_youtube

SLUG = "living-legend-tales"
RAIZ = Path(__file__).resolve().parent.parent


def _roteiro() -> dict:
    fala = lambda n=None: {"fala": "In 1560 a priest wrote my name down in a letter" if n else "I walk the forest at night and nobody ever finds me",
                           "numero": {"valor": n, "rotulo": "first written record"} if n else None}
    cap = lambda i: {"nome": f"Creature {i}", "origem": "Tupi folklore, Brazil", "aparencia": "small, red hair, backward feet", "outro": "hunter",
                     "feminina": i % 2 == 0, "falas": [fala(1560)] + [fala() for _ in range(21)], "fontes": [f"https://a.example/{i}", f"https://b.example/{i}"]}
    return {"tema": "Brazilian folklore creatures", "titulo": "6 Brazilian Folklore Creatures, Explained by the Creatures Themselves",
            "palavra_chave": "brazilian folklore creatures", "descricao": "Six Brazilian folklore creatures tell their own legends.", "capa": "THEY TALK BACK",
            "tags": ["folklore"], "hashtags": ["folklore", "brazil", "mythology"], "abertura": [fala() for _ in range(4)],
            "capitulos": [cap(i) for i in range(1, 7)], "fecho": [fala() for _ in range(3)]}


@pytest.fixture
def estado_tmp(monkeypatch, tmp_path):
    monkeypatch.setattr(longo, "ARQ", tmp_path / "longos.json")
    return tmp_path


def test_roteiro_bom_passa_e_ruim_diz_o_que_corrigir():
    d = _roteiro()
    assert longo.validar(longo.RoteiroLongo.model_validate(d)) == []
    d["capitulos"][0]["falas"] = d["capitulos"][0]["falas"][:12]          # capítulo curto demais
    d["capitulos"][1]["falas"][0]["fala"] = "A priest wrote my name down in a letter long ago"  # número sem algarismo
    d["capitulos"][2]["fontes"] = ["https://a.example/3"]
    d["capitulos"][3]["falas"][5]["fala"] = "They say a devil taught me how to whistle at night"
    d["capitulos"].pop()
    erros = " | ".join(longo.validar(longo.RoteiroLongo.model_validate(d)))
    for trecho in ("5 capítulos", "capítulo 1 (Creature 1) com", "não está dito com algarismos", "menos de 2 fontes", "religião viva (devil)"):
        assert trecho in erros


def _prancheta(rot) -> dict:
    """Dois planos por fala, no molde de tests/test_fabrica.py (_prancheta_ok), com a fala só em inglês."""
    fundos, quadros = ["morro", "vila", "rio", "mata", "estrada", "varanda"], ["corpo", "close", "medio"]
    chaves = [dict(q=0, corpo="cintura", rosto="fala"), dict(q=0.5, corpo="vitoria", rosto="gargalha")]
    planos = []
    for i, b in enumerate(rot.batidas, 1):
        w = b.fala_en.split()
        for k in range(2):
            n, t = len(planos), " ".join(w[len(w) * k // 2:len(w) * (k + 1) // 2])
            num = b.numero is not None and k == 0
            planos.append(dict(batida=i, trecho_pt=t, trecho_en=t, piada="x", fundo=fundos[n % 6], luz="noite", quadro="geral" if num else quadros[n % 3],
                               atores=[dict(fig="heroi", chaves=chaves)], numero=dict(texto="1560", rotulo_pt="record", rotulo_en="record") if num else None))
    planos[-1]["fundo"] = "morro"
    fig = dict(id="heroi", porte="crianca", pele="#8A5230", cabelo="fogo", cor_cabelo="#D32F2A", cor_cabeca="#E0312C", roupa="folhas", cor_roupa="#2E7D32", cor_detalhe="#D9962E")
    return dict(elenco=[fig], planos=planos)


def test_capitulo_vira_prancheta_longa_e_o_anfitriao_tem_cara_fixa(tmp_path):
    rot, canal = longo.RoteiroLongo.model_validate(_roteiro()), config.carregar_canal(SLUG)
    segs = longo.segmentos(rot, canal, date(2026, 12, 26))
    assert [s["id"] for s in segs] == ["anfitriao", "c1", "c2", "c3", "c4", "c5", "c6"]
    assert len(segs[0]["rot"].batidas) == 7 and segs[0]["voz"] == canal["voz_edge"] and "batidas 5 a 7" in segs[0]["extra"]
    assert segs[2]["voz"] in canal["longo"]["vozes_femininas"] and segs[1]["voz"] in canal["longo"]["vozes"]
    assert len({json.dumps(s["dr"], sort_keys=True) for s in segs}) > 1          # cada trecho com uma direção diferente
    cap = segs[1]
    d = _prancheta(cap["rot"])
    pr = longo.PranchetaLonga.model_validate(d)                                  # 44 planos: não cabe no esquema do Short
    assert orbita.validar(pr, cap["rot"], None, planos=longo.PLANOS_CAP, palavras=longo.PALAVRAS_PLANO) == []
    assert any("44 planos" in e for e in orbita.validar(pr, cap["rot"]))          # o Short continua com o limite dele
    arq = tmp_path / "c1" / "prancheta.json"
    arq.parent.mkdir()
    arq.write_text(json.dumps(d), encoding="utf-8")
    assert len(longo.prancheta(cap, arq).planos) == 44                           # prancheta já aprovada: não chama o Claude
    pal, t = [], 0.2
    for b in cap["rot"].batidas:
        for w in b.fala_en.split():
            pal.append((round(t, 3), 0.3, w))
            t += 0.4
    planos = orbita.props(pr, cap["rot"], "en", pal, t, cap["dr"])["planos"]
    assert planos[0]["numero"]["rotulo"] == "record" and abs(planos[-1]["t"] + planos[-1]["d"] - t) < 0.01
    # o anfitrião: prancheta em cache, mas o herói sai sempre com a figura do yaml
    h = _prancheta(segs[0]["rot"])
    arq_h = tmp_path / "anfitriao.json"
    arq_h.write_text(json.dumps(h), encoding="utf-8")
    assert orbita.validar(longo.PranchetaLonga.model_validate(h), segs[0]["rot"], None, planos=segs[0]["planos"], palavras=longo.PALAVRAS_PLANO) == []
    assert longo.prancheta(segs[0], arq_h).elenco[0].barba == "longa"


def _clipe(arq: Path, cor: str, seg: float = 2.0) -> Path:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color={cor}:s=320x180:r=30:d={seg}", "-f", "lavfi", "-i",
                    f"sine=frequency=440:duration={seg}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(arq)], check=True)
    return arq


def test_juntar_corta_o_anfitriao_em_abertura_e_fecho(tmp_path):
    trechos = [{"video": _clipe(tmp_path / f"{n}.mp4", cor)} for n, cor in (("anf", "red"), ("c1", "green"), ("c2", "blue"))]
    final = tmp_path / "video.mp4"
    longo.juntar(trechos, 0.5, None, final)
    assert abs(longo._dur(final) - 6.0) < 0.3
    quadro = lambda t: subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(final), "-frames:v", "1", "-vf", "scale=1:1", "-f", "rawvideo",
                                       "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    r0, g, r1 = quadro(0.2), quadro(1.5), quadro(5.5)                            # abertura, capítulo 1, fecho
    assert r0[0] > 150 and g[1] > 80 and g[0] < 80 and r1[0] > 150
    problemas, volume = longo.checar(final, 6.0)
    assert any("1920x1080" in p for p in problemas) and any("fora de 8 a 12 min" in p for p in problemas) and volume is not None
    rot = longo.RoteiroLongo.model_validate(_roteiro())
    marcas = longo.capitulos(rot, [30.0, 90.0, 80.0, 85.0, 90.0, 95.0, 88.0], 18.4)
    assert marcas[0] == (0, "Intro") and marcas[1] == (18, "Creature 1") and marcas[2] == (108, "Creature 2") and marcas[-1][1] == "What they share"


def test_dia_tema_e_estado(estado_tmp):
    canal = config.carregar_canal(SLUG)
    assert canal["longo"]["dia_semana"] == 5
    assert longo.proxima_data(canal, date(2026, 12, 24)) == date(2026, 12, 26)   # quinta -> sábado
    assert longo.proxima_data(canal, date(2026, 12, 26)) == date(2027, 1, 2)     # no próprio sábado: o da semana seguinte
    t1 = longo.escolher_tema(SLUG, date(2026, 12, 26))
    longo.atualizar(SLUG, date(2026, 12, 26), tema=t1, status="pronto")
    assert longo.escolher_tema(SLUG, date(2026, 12, 26)) == t1                   # refazer o mesmo dia mantém o tema
    assert longo.escolher_tema(SLUG, date(2027, 1, 2)) != t1
    assert longo.registro(SLUG, date(2026, 12, 26))["status"] == "pronto"


def test_longo_que_nao_sai_vira_alerta(estado_tmp, monkeypatch):
    monkeypatch.setattr(longo, "produzir", lambda *a, **k: (_ for _ in ()).throw(config.ErroFabrica("render falhou")))
    with pytest.raises(config.ErroFabrica):
        longo.semanal(SLUG, date(2026, 12, 26), real=True, conferencia=True)
    alertas = (config.SAIDA / "alertas.txt").read_text(encoding="utf-8")
    assert "não estava agendado (sem vídeo)" in alertas and "não saiu: render falhou" in alertas
    (config.SAIDA / "alertas.txt").unlink()
    assert longo.avisar_falta(SLUG, date(2026, 12, 25)) and longo.avisar_falta(SLUG, date(2026, 12, 26))   # véspera e dia
    assert not longo.avisar_falta(SLUG, date(2026, 12, 23))
    longo.atualizar(SLUG, date(2026, 12, 26), youtube={"ok": True})
    assert not longo.avisar_falta(SLUG, date(2026, 12, 25))
    assert not longo.avisar_falta("tiny-big-facts", date(2026, 12, 25))          # canal sem longo


def test_publicar_sem_real_e_ensaio_e_metadados_do_longo(estado_tmp, monkeypatch):
    dia, canal = date(2026, 12, 26), config.carregar_canal(SLUG)
    pasta = longo.pasta_longo(SLUG, dia)
    meta = {"longo": True, "titulo": "6 Brazilian Folklore Creatures", "descricao": "Six creatures.\n\n0:00 Intro\n0:18 Saci", "tags": ["saci"],
            "hashtags": ["folklore"], "palavra_chave": "brazilian folklore creatures", "fontes": [f"https://a.example/{i}" for i in range(12)]}
    with pytest.raises(config.ErroFabrica):
        longo.publicar(SLUG, dia, real=True)                                     # sem vídeo pronto
    (pasta / "video.mp4").write_bytes(b"x")
    (pasta / "meta.json").write_text(json.dumps(meta | {"duracao": 599.5}), encoding="utf-8")
    longo.atualizar(SLUG, dia, status="produzindo")                              # outra rodada gravou um estado velho por cima
    assert longo.produzir(SLUG, dia)["status"] == "pronto"                       # vídeo e meta do artefato bastam: não refaz nada
    assert longo.publicar(SLUG, dia, real=False)["ensaio"] is True
    assert "youtube" not in longo.registro(SLUG, dia)
    corpo = publicar_youtube.corpo(canal, meta, config.horario_publicacao(dia, canal["longo"]["horario"]))
    desc = corpo["snippet"]["description"]
    assert corpo["status"]["publishAt"] == "2026-12-26T16:00:00.000Z" and "0:18 Saci" in desc and "https://a.example/11" in desc
    assert canal["musica"]["credito"] in desc and corpo["snippet"]["tags"][0] == "brazilian folklore creatures"
    enviados = []
    monkeypatch.setenv("PUBLICAR", "sim")
    monkeypatch.setattr(publicar_youtube, "enviar", lambda c, v, m, q: enviados.append(q) or {"id": "abc", "url": "https://youtube.com/watch?v=abc",
                        "agendado_para": "2026-12-26T16:00:00Z", "ficou_sem_agendamento": False})
    monkeypatch.setattr(publicar_youtube, "enviar_capa", lambda *a: False)
    (pasta / "capa.jpg").write_bytes(b"x")
    assert longo.publicar(SLUG, dia, real=True)["youtube"]["id"] == "abc" and len(enviados) == 1
    assert "miniatura não subiu" in (config.SAIDA / "alertas.txt").read_text(encoding="utf-8")
    longo.publicar(SLUG, dia, real=True)
    assert len(enviados) == 1                                                    # já agendado: não envia duas vezes


def test_workflow_semanal_tem_agenda_estado_e_alerta():
    wf = yaml.safe_load((RAIZ / ".github" / "workflows" / "longo.yml").read_text(encoding="utf-8"))
    assert [c["cron"] for c in wf[True]["schedule"]] == ["17 5 * * 4", "17 5 * * 5"]
    job = wf["jobs"]["semanal"]
    nomes = [s.get("name", "") for s in job["steps"]]
    assert job["timeout-minutes"] <= 355 and job["permissions"] == {"contents": "write", "actions": "read", "issues": "write"}
    for passo in ("Testes antes de tudo", "Produzir e agendar o longo", "Gravar estado no repositório", "Avisar por issue (falha ou alerta da rodada)"):
        assert passo in nomes
    assert "alertas.txt" in job["steps"][-1]["if"] and "piloto" in wf["jobs"]

"""Motor maquete (3D no fframes): o que dá para conferir sem o renderizador."""
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

import yaml

from fabrica import maquete

RAIZ = Path(__file__).resolve().parent.parent


def _canais_maquete():
    for arq in sorted((RAIZ / "canais").glob("*.yaml")):
        c = yaml.safe_load(arq.read_text(encoding="utf-8"))
        if (c.get("motor_25d") or {}).get("motor") == "maquete":
            yield arq.stem, c["motor_25d"]


def test_cada_cenario_dos_canais_existe_em_3d():
    feitos = set(re.findall(r"^def ((?:ptm|ss|mt|mb|tbf|cdc|cg)_\w+)\(", (RAIZ / "maquete" / "cenarios.py").read_text(encoding="utf-8"), re.M))
    canais = dict(_canais_maquete())
    assert canais, "nenhum canal com motor: maquete"
    for slug, m in canais.items():
        falta = [c for c in m["cenarios"] if c not in feitos]
        assert not falta, f"{slug}: cenário sem versão 3D: {falta}"


def test_lista_de_objetos_vai_para_a_prancheta():
    assert len(maquete.OBJETOS_3D) >= 40
    assert "relogio" in maquete.OBJETOS_3D and "relogio" in maquete.NOTA_PRANCHETA


def test_legenda_destaca_a_palavra_e_poe_o_gancho():
    props = {
        "direcao": {"paleta": "price"}, "duracao": 2.0, "gancho": "RULE OF 72",
        "planos": [{"t": 0, "d": 2.0}],
        "legendas": [[0.0, 1.0, "money doubles", [0.0, 0.5]]],
    }
    ass = maquete.legenda_ass(props)
    assert "[Events]" in ass and "Dialogue:" in ass
    assert "{\\c&H3AC8FF&}MONEY" in ass and "RULE  OF" in ass  # espaço dobrado: as palavras não grudam


def test_exporta_a_cena_sem_blender(tmp_path):
    """a cena sai em Python puro: nomes únicos (o renderizador acha o nó pelo nome) e todo nó animado está no GLB"""
    fig = {"id": "ana", "pele": "#c98b5e", "cor_roupa": "#2f6f8f", "cor_detalhe": "#ffb400", "cor_cabelo": "#2a1a10", "cor_cabeca": "#ffb400",
           "roupa": "camisa", "cabelo": "capacete", "porte": "adulto", "jeito": "malandro"}
    props = {"duracao": 0.5, "direcao": {"paleta": "scale"}, "elenco": [fig], "boca": [0, 1] * 8, "legendas": [], "planos": [
        {"t": 0, "d": 0.5, "fundo": "ss_laboratorio", "quadro": "corpo", "luz": "dia", "camera": "aproxima", "numero": {"texto": "80%", "rotulo": "of all"},
         "atores": [{"fig": "ana", "x": 540, "mov": "fica", "chaves": [{"q": 0, "corpo": "neutro", "rosto": "fala"}]}], "coisas": [{"obj": "relogio", "x": 800, "y": 1500, "prof": .1}], "efeitos": []}]}
    (tmp_path / "p.json").write_text(json.dumps(props), encoding="utf-8")
    r = subprocess.run([sys.executable, str(maquete.PASTA / "cena.py"), str(tmp_path / "p.json"), str(tmp_path / "s"), "270", "480"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    b = (tmp_path / "s" / "cena.glb").read_bytes()
    assert b[:4] == b"glTF" and struct.unpack("<I", b[8:12])[0] == len(b)
    j = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])
    nomes = [n["name"] for n in j["nodes"]]
    assert len(nomes) == len(set(nomes))
    q = json.loads((tmp_path / "s" / "quadros.json").read_text(encoding="utf-8"))
    assert set(q["nos"]) <= set(nomes) and q["fps"] == maquete.FPS and len(q["quadros"]) == round(0.5 * maquete.FPS)
    assert all({"POSITION", "NORMAL"} <= set(p["attributes"]) for m in j["meshes"] for p in m["primitives"])


def test_cenario_novo_sai_em_tamanho_cheio():
    assert maquete._novo({"planos": [{"fundo": "ss_salar"}, {"fundo": "ss_gelo"}]})
    assert not maquete._novo({"planos": [{"fundo": "ss_salar"}, {"fundo": "mt_vila"}]}) and not maquete._novo({})


def test_confere_geometria_do_rosto_e_do_solido():
    """confere.py: ponto dentro de caixa conta como dentro; parede entre a câmera e o ponto conta como tapado"""
    import numpy as np
    from maquete import confere as c
    V = np.array([(x, y, z) for x in (-1., 1.) for y in (-1., 1.) for z in (-1., 1.)])
    T = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])
    assert c._dentro(np.array([(0., 0., 0.)]), V, T) == 1 and c._dentro(np.array([(3., 0., 0.)]), V, T) == 0
    assert c._tapados(np.array((0., 0., 9.)), np.array([(0.1, 0.2, -5.), (5., 5., 0.)]), V, T, .01).tolist() == [True, False]


def test_sobrancelha_de_bravo_desce_para_o_nariz():
    """29/12: o sinal estava trocado e 'bravo' saía triste (e 'triste' saía bravo)"""
    t = (RAIZ / "maquete" / "boneco.py").read_text(encoding="utf-8")
    assert 'math.radians(-x * n["raiva"] * 28)' in t


def test_confere_regras_de_estado_da_prancheta():
    """rodada 2: contador que contradiz a fala, mudança tarde demais, letreiro empilhado e apresentador passivo"""
    from maquete import confere as c
    p = lambda fala, coisas, **a: {"legendas": [[0, 2, fala]], "planos": [dict(t=0, d=2, coisas=coisas, **a)]}
    tipos = lambda x: [r["tipo"] for r in c.regras(x)]
    assert tipos(p("start it in the ice age", [dict(obj="relogio", mov="volta")])) == ["contador"]
    assert tipos(p("start it in the ice age", [dict(obj="relogio", mov="corda", andou=0)])) == []
    assert tipos(p("Start it at the pyramids? Still 27 left", [dict(obj="relogio", andou=.143)])) == []
    assert tipos(p("your door opens", [dict(obj="porta", mov="abre", q=.62)])) == ["tarde"] and tipos(p("your door opens", [dict(obj="porta", mov="abre_junto")])) == []
    assert tipos(p("a hundred", [dict(obj="relogio", rotulo="TRILLION", andou=0)], numero=dict(texto="100", nega=True, q_nega=.76))) == ["tarde", "placas"]
    host = dict(chaves=[dict(q=0, corpo="pensa")]); cena = dict(coisas=[dict(obj="relogio")])
    assert c._passivo(cena, host, 0, True) and c._passivo(cena, host, .8, False) and not c._passivo(cena, host, 0, False)
    assert not c._passivo(cena, dict(host, acoes=[dict(nome="cai", q=.1)]), 0, True) and c._passivo(cena, dict(host, acoes=[dict(nome="senta", q=.1)]), 0, True)


def test_novidades_da_maquete_nao_mudam_os_canais_no_ar():
    """30/12, junção com o main: régua do juiz, regras de roteiro e esquema da prancheta novos só com `etapas: true`."""
    from fabrica import config, juiz, orbita_fatos, roteiro
    for slug in ("tiny-big-facts", "corte-das-coisas"):
        c = config.carregar_canal(slug)
        assert not roteiro.regras_novas(c) and (slug == "tiny-big-facts" or not orbita_fatos.em_3d(c))  # o Tiny troca de visual pelo yaml
        assert "rodar em loop" in roteiro._sistema(c) and "PADRÃO 8,5" not in roteiro._pedido(c, "p", "", "")
        assert roteiro.orcamento(c)["gancho"] == int(2.6 * roteiro.palavras_por_segundo(c))
    for slug in ("map-twist", "mind-bugs", "price-time-machine", "scale-shock"):
        c = config.carregar_canal(slug)
        assert orbita_fatos.em_3d(c) and c["so_com_nota"]
        if not roteiro.PADRAO_85:  # repositório público: sem regras_privadas/ o canal novo segue as regras de sempre
            assert not roteiro.regras_novas(c) and "rodar em loop" in roteiro._sistema(c); continue
        assert roteiro.regras_novas(c)
        assert "um soco" in roteiro._sistema(c) and "PADRÃO 8,5" in roteiro._pedido(c, "p", "", "")
    esquema = str(orbita_fatos.Prancheta25D.model_json_schema())
    assert "acoes" not in esquema and "Só no 3D" not in esquema
    dados = {"ativa": "v2", "versoes": {"v2": {"mudancas": [{"texto": "REGRA NOVA"}]}}}
    m = juiz.instrucoes(None, dados, motor="maquete")
    assert m.startswith(juiz.instrucoes(None, dados)) and "REGRA NOVA" in m and juiz.CALIBRAGEM in m
    assert not juiz.CALIBRAGEM or juiz.CALIBRAGEM not in juiz.instrucoes(None, dados)


def test_amostra_3d_nao_vira_canal_e_o_canal_no_ar_segue_igual():
    """30/12: canais/corte-das-coisas-3d.yaml é cópia para provar o visual; nenhuma rodada, painel ou relatório pode produzir para ela."""
    import re as _re
    from fabrica import config, orbita_fatos
    amostras = {p.stem for p in (RAIZ / "canais").glob("*.yaml") if _re.search(r"^amostra:\s*true", p.read_text(encoding="utf-8"), _re.M)}
    for s in amostras:
        c = config.carregar_canal(s)
        assert c["publicar"] is False and c["ativo"] is False and not config.pode_publicar(c, True)[0]
        assert not c["youtube"].get("channel_id") and not c["tiktok"].get("handle")
        assert s not in config.canais_cadastrados() and s not in config.canais_ativos() and s not in config.todos_canais() + config.todos_canais("novos")
    vivo = config.carregar_canal("corte-das-coisas")
    assert "corte-das-coisas" in config.todos_canais() and not orbita_fatos.em_3d(vivo) and "cdc_microondas" not in orbita_fatos.cenarios(vivo)


def test_confere_acusa_objeto_fora_da_mao_surgimento_e_plano_sem_rosto(tmp_path):
    """30/12, Price Time Machine: a lanterna fora da mão, o carrinho que surge no meio e a rua vazia passaram pela conferência e custaram um render cada"""
    import numpy as np
    from maquete import confere as c
    quad = np.array([(-1., -1., 0.), (1., -1., 0.), (1., 1., 0.), (-1., 1., 0.)]); T = np.array([(0, 1, 2), (0, 2, 3)])
    assert abs(c._dist(np.array((0., 0., .5)), quad, T) - .5) < 1e-9 and abs(c._dist(np.array((3., 0., 0.)), quad, T) - 2) < 1e-9
    assert c._trechos([False] + [True] * 5 + [False, True], 2, 30) == [(1, 5)]
    fig = {"id": "ana", "pele": "#c98b5e", "cor_roupa": "#2f6f8f", "cor_detalhe": "#ffb400", "cor_cabelo": "#2a1a10", "cor_cabeca": "#ffb400", "roupa": "camisa", "cabelo": "careca", "porte": "adulto", "jeito": "malandro"}
    ator = lambda **a: {"fig": "ana", "x": 540, "mov": "fica", "chaves": [{"q": 0, "corpo": "parado", "rosto": "fala"}], **a}
    plano = lambda t, atores, coisas: {"t": t, "d": .8, "fundo": "ptm_cofre", "quadro": "geral", "luz": "dia", "camera": "parada", "atores": atores, "coisas": coisas, "efeitos": []}
    props = {"duracao": 3.2, "direcao": {"paleta": "price"}, "elenco": [fig], "boca": [0] * 96, "legendas": [], "planos": [
        plano(0, [ator(x=500, mao_esq="lanterna")], []), plano(.8, [ator(x=300)], [{"obj": "relogio", "x": 760, "y": 1500, "prof": .1, "tam": 1.4, "q": .5}]),
        plano(1.6, [ator(mov="corre_dir", dispara=2400)], []), plano(2.4, [ator(x=300)], [{"obj": "relogio", "x": 760, "y": 1500, "prof": .1, "tam": 1.4, "q": .5, "mov": "surge"}])]}
    (tmp_path / "p.json").write_text(json.dumps(props), encoding="utf-8")
    r = subprocess.run([sys.executable, str(maquete.PASTA / "cena.py"), str(tmp_path / "p.json"), str(tmp_path / "s"), "270", "480"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    cena = c.Cena(tmp_path / "s"); tipos = lambda: sorted({(a["plano"], a["tipo"]) for a in c.cenas_soltas(cena, props)})
    assert tipos() == [(2, "surge"), (3, "sem_rosto")]
    i = cena.q["nos"].index("o_lanterna")
    for q in cena.q["quadros"][:24]:  # a lanterna sai 15 cm da mão e o boneco sobe meio metro
        for v in q["n"]:
            if v[0] == i: v[2] += .15
    assert (1, "solto") in tipos()
    k = cena.q["nos"].index("b_ana")
    for q in cena.q["quadros"][:24]:
        for v in q["n"]:
            if v[0] == k: v[2] += .5
    assert (1, "no_ar") in tipos()
    assert (1, "sem_chao") in {(x["plano"], x["tipo"]) for x in c.sem_chao(cena, props)}  # sem nada encostado debaixo dos pés


def test_confere_acusa_quem_esta_parado_sem_chao(tmp_path):
    """30/12, Tiny Big Facts: o mascarado visto do ninho (deslocado com 'dy', que no_ar pula) parecia voar entre os telhados, e o corvo é objeto, que no_ar não olha"""
    from maquete import confere as c
    fig = {"id": "ana", "pele": "#c98b5e", "cor_roupa": "#2f6f8f", "cor_detalhe": "#ffb400", "cor_cabelo": "#2a1a10", "cor_cabeca": "#ffb400", "roupa": "camisa", "cabelo": "careca", "porte": "adulto", "jeito": "malandro"}
    ana = lambda dy: {"fig": "ana", "x": 700, "mov": "fica", "dy": dy, "chaves": [{"q": 0, "corpo": "parado", "rosto": "fala"}]}
    plano = lambda t, dy, y: {"t": t, "d": .8, "fundo": "tbf_quintal", "quadro": "geral", "luz": "dia", "camera": "parada", "atores": [ana(dy)], "coisas": [{"obj": "corvo", "x": 330, "y": y, "prof": 0, "tam": 1, "rotulo": "bravo", "mov": "fica"}], "efeitos": []}
    props = {"duracao": 1.6, "direcao": {"paleta": "mind"}, "elenco": [fig], "boca": [0] * 48, "legendas": [], "planos": [plano(0, 0, 1400), plano(.8, -300, 1000)]}
    (tmp_path / "p.json").write_text(json.dumps(props), encoding="utf-8")
    r = subprocess.run([sys.executable, str(maquete.PASTA / "cena.py"), str(tmp_path / "p.json"), str(tmp_path / "s"), "270", "480"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    assert {(x["plano"], x["quem"]) for x in c.sem_chao(c.Cena(tmp_path / "s"), props)} == {(2, "ana"), (2, "corvo")}


def test_tempo_de_cada_palavra_vem_dos_fonemas():
    from fabrica import voz

    F = voz.Fone
    # "Mom. Go now": pausa longa depois do ponto; a divisão por letras poria "Go" cedo demais
    fones = [F("m", .1, .2), F("ɑ", .2, .3), F("m", .3, .4), F(".", .4, 1.2), F(" ", 1.2, 1.25), F("ɡ", 1.25, 1.35), F("O", 1.35, 1.5), F(" ", 1.5, 1.55), F("n", 1.55, 1.7), F("W", 1.7, 1.9)]
    t = voz._tempos_dos_fones("Mom. Go now", fones)
    assert [round(x["t"], 2) for x in t] == [.1, 1.25, 1.55] and t[0]["w"] == "Mom."
    # número que vira várias palavras na voz: o trecho é acertado pelas pontas e nada passa do fim
    t = voz._tempos_dos_fones("Mom. 1494", fones)
    assert round(t[1]["t"], 2) == 1.25 and t[1]["t"] + t[1]["d"] <= 1.91
    assert voz._tempos_dos_fones("oi", []) is None

    class R:
        phonemes, pred_dur = "ab", [2, 4, 4, 2]
    assert [round(f.start, 3) for f in voz._fones_do_kokoro(R, 24000, 1.0)] == [1.167, 1.5]
    R.phonemes = "a?b"  # fonema fora do vocabulário não tem duração
    assert [f.phoneme for f in voz._fones_do_kokoro(R, 24000, 1.0, {"a": 1, "b": 2})] == ["a", "b"] and voz._fones_do_kokoro(R, 24000, 1.0) == []
    R.pred_dur = [1]
    assert voz._fones_do_kokoro(R, 24000, 0) == []


def test_tronco_vira_para_o_objeto_e_o_braco_nao_atravessa_o_peito():
    """30/12: com 'rumo' as mãos iam para o lugar errado e, com o objeto ao lado, os dois braços saíam do meio do peito"""
    codigo = """
import sys; sys.path.insert(0, 'maquete')
import numpy as np, boneco as B, confere as C
from kit import V
fig = dict(id='t', pele='#c98a5a', cor_roupa='#19b59a', cor_detalhe='#1b2440', cor_cabelo='#201510', cor_cabeca='#ffb020', porte='adulto', roupa='colete', cabelo='capacete', jeito='malandro')
b = B.Boneco(fig); n, ar = B.atua(b.perna, [dict(corpo='parado', rosto='serio', vira=-.2)], 2, 1, b.J, 0)
M = lambda o: np.array([l[:] for l in o.matrix_basis.l]); P = lambda m, v: (M(b.raiz) @ np.append(tuple(v), 1))[:3]
def ve(rumo, alvos):
    maos = b.poe(dict(n), ar, (0, 0, 0), rumo, 1, 0, 1, toca=[V(a) for a in alvos] + [True])
    return C.braco_torto(M(b.raiz) @ M(b.quad), [[P(0, m.a.location), P(0, m.b.location)] for m in b.br]), max((V(a) - m).length for a, m in zip(alvos, maos)), b.quad.rotation_euler[2]
E = b.E
for giro in (0, 24, 48):
    for lado in (-1, 1):
        rumo = giro * lado; d, longe, _ = ve(rumo, [(lado * .42 * E, -.14 * E, .72 * E), (lado * .42 * E, .04 * E, .72 * E)][::-lado]); assert d is None, (rumo, lado, d); assert longe < .11 * E, (rumo, lado, longe)
giro0 = ve(0, [(-.12 * E, -.3 * E, .7 * E), (.12 * E, -.3 * E, .7 * E)])[2]; assert abs(giro0 - B.math.radians(n['v'] * 24)) < 1e-6  # na frente do peito nada muda
assert C.braco_torto(np.eye(4), [((-.15, 0, 0), (.04, -.1, 0)), ((.15, 0, 0), (.2, 0, 0))])  # a conferência acusa o defeito antigo
print('ok')
"""
    r = subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ, capture_output=True, text=True)
    assert r.stdout.strip().endswith("ok"), r.stderr[-1500:]


def test_modelos_de_fora_abrem_com_material_do_motor():
    codigo = ("import sys; sys.path.insert(0, 'maquete'); import kit as K\n"
              "for a, n in (('carrinho', 17), ('preco', 7), ('cracha', 5)):\n"
              "    r = K.modelo(a, K.vazio('r', (0, 0, 0), None)); assert len(r) == n, (a, len(r))\n"
              "    assert all(max(o.dimensions) < .8 and o.mats[0]['tex'] != 'liso' for o in r.values()), a")
    subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ, check=True)


# ---------- cara do canal (motor_25d.cara) ----------
COM_CARA = ("map-twist", "mind-bugs", "price-time-machine", "scale-shock")


def _cara(slug):
    import yaml
    from fabrica.config import RAIZ
    return yaml.safe_load((RAIZ / "canais" / f"{slug}.yaml").read_text(encoding="utf-8"))["motor_25d"]["cara"]


def test_cada_canal_tem_letra_placa_e_cor_so_dele():
    """nenhum par de canais do motor divide letra, forma da placa, gola ou cor final; e a fonte de cada um está no repo com a licença"""
    caras = [_cara(c) for c in COM_CARA]
    for pega in (lambda c: c["legenda"]["fonte"], lambda c: c["placa"]["forma"], lambda c: c["boneco"]["gola"], lambda c: str(c["cor"]), lambda c: str(c["boneco"]["cabeca"])):
        assert len({pega(c) for c in caras}) == len(caras)
    for c in caras:
        assert (maquete.PASTA / "fontes" / c["legenda"]["fonte"]).exists() and (maquete.PASTA / "fontes" / c["letra_3d"]).exists()
        assert "SIL OPEN FONT LICENSE" in (maquete.PASTA / "fontes" / f"OFL-{c['legenda']['fonte'].split('-')[0].removesuffix('LF')}.txt").read_text(encoding="utf-8").upper()


def test_legenda_da_cara_guarda_tempos_e_sem_cara_nada_muda():
    import re
    base = {"direcao": {"paleta": "price"}, "duracao": 3.0, "gancho": "RULE OF 72", "planos": [{"t": 0, "d": 1.4}, {"t": 1.4, "d": 1.6}],
            "legendas": [[0.0, 1.2, "Money doubles, slowly", [0.0, 0.4, 0.8]], [1.2, 2.6, "in nine years.", [1.2, 1.6, 2.0]]]}
    velha = maquete.legenda_ass(base); assert velha == maquete.legenda_ass({**base, "cara": {}}) and "Poppins Black" in velha
    assert maquete.filtro_cor(base) == "eq=contrast=1.03:saturation=1.04,vignette=PI/9"  # o de sempre
    horas = lambda t: {tuple(l.split(",")[1:3]) for l in t.splitlines() if l.startswith("Dialogue")}
    for c in COM_CARA:
        nova = maquete.legenda_ass({**base, "cara": _cara(c)})
        assert "Poppins" not in nova and horas(nova) == horas(velha), c
        falas = [re.sub(r"\{[^}]*\}", "", l.split(",", 4)[4]).split() for l in nova.splitlines() if ",L,{" in l]
        assert any([w.lower() for w in f] == ["in", "nine", "years."] for f in falas), c


def test_cara_muda_a_cena_e_a_letra_sai_inteira(tmp_path):
    """as quatro caras montam a cena; a placa muda de forma e nenhuma letra do canal vira borrão (traços cruzados contam como cheios)"""
    fig = {"id": "host", "pele": "#c98b5e", "cor_roupa": "#2f6f8f", "cor_detalhe": "#ffb400", "cor_cabelo": "#2a1a10", "cor_cabeca": "#ffb400", "roupa": "colete", "cabelo": "capacete", "porte": "adulto", "jeito": "malandro"}
    props = {"duracao": 0.1, "direcao": {"paleta": "scale"}, "elenco": [fig], "boca": [0, 1] * 8, "legendas": [], "planos": [
        {"t": 0, "d": 0.1, "fundo": "ss_laboratorio", "quadro": "corpo", "luz": "dia", "camera": "aproxima", "numero": {"texto": "4X", "rotulo": "bigger"},
         "atores": [{"fig": "host", "x": 540, "mov": "fica", "chaves": [{"q": 0, "corpo": "neutro", "rosto": "fala"}]}], "coisas": [], "efeitos": []}]}
    marca = {"map-twist": "tab_f", "mind-bugs": "neon", "price-time-machine": "ilhos", "scale-shock": "fita"}
    for c in COM_CARA:
        (tmp_path / "p.json").write_text(json.dumps({**props, "cara": _cara(c)}), encoding="utf-8")
        r = subprocess.run([sys.executable, str(maquete.PASTA / "cena.py"), str(tmp_path / "p.json"), str(tmp_path / c), "270", "480"], capture_output=True, text=True)
        assert r.returncode == 0, c + r.stderr[-800:]
        b = (tmp_path / c / "cena.glb").read_bytes(); nomes = {n["name"] for n in json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])["nodes"]}
        assert marca[c] in nomes and "num_f" not in nomes and "b_host_bochecha" not in nomes, c
    codigo = ("import sys; sys.path.insert(0, sys.argv[1]); import kit, numpy as np\n"
              "for f in sys.argv[2:]:\n kit.troca_letra(f); kit._tampas.clear(); kit._fonte = None\n"
              " for ch in 'XKE4PAB80':\n  cs, _ = kit._contornos(ch); T = kit._tampa(cs, True); a, b = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; cheia = .5 * np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum(); certa = sum(kit._area(c) for c in cs)\n"
              "  assert abs(cheia - certa) < .02 * certa, (f, ch, cheia, certa)\n")
    r = subprocess.run([sys.executable, "-c", codigo, str(maquete.PASTA), *(_cara(c)["letra_3d"] for c in COM_CARA)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-600:]


def test_so_prepara_o_motor_3d_que_a_rodada_usa(monkeypatch):
    from fabrica import motores
    sem = "corte-das-coisas,lenda-viva,living-legend-tales,os-sem-manual"   # o Tiny pode estar na massinha (ferramentas/trocar_visual.py)
    assert motores.usados(sem) <= {"voxcpm"} and motores.usados("todos") <= {"massinha", "voxcpm"} and motores.usados("novos") == {"maquete"}
    assert motores.usados(sem, "map-twist@2027-01-02=pauta") - {"voxcpm"} == {"maquete"} and motores.usados("nao-existe") == set()
    original = motores.carregar_canal
    monkeypatch.setattr(motores, "carregar_canal", lambda s: {**original(s), "motor_25d": {"motor": "massinha"}} if s == "tiny-big-facts" else original(s))
    assert motores.usados("todos") - {"voxcpm"} == {"massinha"}   # voxcpm é a voz do Corte, não motor de imagem


def test_tempo_exato_da_palavra_so_nos_canais_3d(monkeypatch, tmp_path):
    """o canal no ar em português continua com a divisão por letras até o tempo novo ser provado nele"""
    from fabrica import config, voz
    vistos = {}
    class Falsa:
        exato = False
        def __init__(self, *a): pass
        def falar(self, texto): vistos["exato"] = self.exato; return voz.np.zeros(voz.TAXA, dtype=voz.np.float32), None
    monkeypatch.setattr(voz, "Voz", Falsa); monkeypatch.setenv("FABRICA_VOZ", "teste")   # na rodada do Corte a voz H já está instalada e entrava aqui no lugar da falsa
    tiny = (config.carregar_canal("tiny-big-facts")["motor_25d"].get("motor") == "massinha")
    for slug, quer in (("corte-das-coisas", False), ("tiny-big-facts", tiny), ("map-twist", True)):
        voz.narrar([{"fala": "um dois"}], config.carregar_canal(slug), tmp_path / "v.wav"); assert vistos["exato"] is quer


def test_palco_sob_medida_monta_e_so_vale_no_canal_com_etapas():
    """01/01/2027: o lugar da história pelo nome; as listas da fábrica e do motor têm que ser as mesmas."""
    import sys
    from fabrica import config, maquete as mq, orbita_fatos as o
    sys.path.insert(0, str(mq.RAIZ / "maquete") if hasattr(mq, "RAIZ") else "maquete")
    import kit, palcos
    assert (tuple(palcos.CHAO), tuple(palcos.LINHA), palcos.FUNDO) == (o.CHAO, o.LINHA, o.HORIZONTE)
    assert palcos.palco("palco_neve_gelo_vermelha_ilhas")(kit.vazio("t"))["fora"] and not palcos.palco("palco_madeira_madeira_sem_parede")(kit.vazio("t"))["fora"]
    assert palcos.palco("palco_neve_lava_sem_mar") is None and palcos.palco("mt_ilha") is None
    assert o.tem_palco(config.carregar_canal("map-twist")) and not o.tem_palco(config.carregar_canal("corte-das-coisas"))


def test_manhattan_monta_e_leva_o_credito_para_a_descricao():
    """a cidade tem licença que pede crédito: se entra no vídeo, a descrição sai com ele"""
    import types
    from datetime import datetime, timezone

    from fabrica import orbita_fatos, publicar_youtube
    cod = ("import sys; sys.path.insert(0, 'maquete'); import objetos, kit; r = kit.vazio('r'); objetos.faz('manhattan', None, r, None, 1); "
           "print(len(kit.objs) if hasattr(kit, 'objs') else 1)")
    x = subprocess.run([sys.executable, "-c", cod], cwd=RAIZ, capture_output=True, text=True); assert x.returncode == 0, x.stderr[-400:]
    assert "manhattan" in maquete.OBJETOS_3D
    pr = types.SimpleNamespace(planos=[types.SimpleNamespace(coisas=[types.SimpleNamespace(obj="manhattan")])])
    meta = {"titulo": "t", "descricao": "d", "hashtags": [], "tags": [], "creditos": orbita_fatos.creditos(pr)}
    d = publicar_youtube.corpo({"idioma": "en", "youtube": {}}, meta, datetime(2027, 1, 9, tzinfo=timezone.utc))["snippet"]["description"]
    assert "OpenStreetMap contributors" in d and "sqcgl" in d
    assert orbita_fatos.creditos(None) == []


def test_gestos_na_palavra_existem_no_motor_com_o_pe_plantado_e_os_dois_lados():
    """02/01/2027: os nomes que a prancheta pode pedir têm que existir no motor; o gesto parado no lugar não pode patinar"""
    from fabrica import orbita_fatos as o
    cod = ("import sys, json; sys.path.insert(0, 'maquete'); import boneco as B; from kit import V, Matrix\n"
           "pe = lambda f, i: V(tuple(v * .46 for v in f[:3])) + B._q(f[3:7]).to_matrix() @ V(((i * 2 - 1) * .085, 0, -.02)) + V(f[17 + 16 * i:20 + 16 * i]) * .4\n"
           "anda = {n: max((pe(f, i) - pe(B.MOV[n][0], i)).length for f in B.MOV[n] for i in (0, 1)) for n in ('olha_relogio', 'aponta_dir', 'aponta_esq', 'escuta_dir', 'escuta_esq', 'solta')}\n"
           "print(json.dumps([sorted(B.MOV), anda]))")
    x = subprocess.run([sys.executable, "-c", cod], cwd=RAIZ, capture_output=True, text=True); assert x.returncode == 0, x.stderr[-400:]
    nomes, anda = json.loads(x.stdout)
    assert set(o.Acao.model_json_schema()["properties"]["nome"]["enum"]) <= set(nomes)
    assert max(anda.values()) < .01, anda
    assert all(n in maquete.NOTA_PRANCHETA for n in anda) and "olha_relogio" not in str(o.Prancheta25D.model_json_schema())

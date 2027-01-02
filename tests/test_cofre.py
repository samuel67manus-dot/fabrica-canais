"""01/01/2027: as regras do dono vão cifradas para a rodada dos canais novos e não vazam na saída."""
import secrets
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from fabrica import cofre, config, skills  # noqa: E402

SEGREDA = "A regra secreta do dono tem bem mais de sessenta letras nesta linha de teste, para contar."


@pytest.fixture()
def dono(tmp_path, monkeypatch):
    monkeypatch.setattr(cofre, "VOLTAS", "10"); monkeypatch.setattr(cofre, "PACOTE", tmp_path / "regras.bin")
    monkeypatch.setenv("FABRICA_SEGREDO", secrets.token_urlsafe(36))
    p = tmp_path / "a"; (p / "regras").mkdir(parents=True); (p / "skills/metodo-viral-maquete").mkdir(parents=True)
    (p / "regras/calibragem.txt").write_text(SEGREDA, encoding="utf-8")
    (p / "skills/metodo-viral-maquete/SKILL.md").write_text("---\nname: x\n---\nSKILL DO DONO", encoding="utf-8")
    return p


@pytest.mark.skipif(not shutil.which("openssl"), reason="sem openssl")
def test_vai_e_volta_e_so_abre_com_a_senha(dono, tmp_path, monkeypatch):
    cofre.fechar(dono, cofre.PACOTE)
    assert SEGREDA.encode() not in cofre.PACOTE.read_bytes()
    assert cofre.abrir(tmp_path / "b") == ["regras/calibragem.txt", "skills/metodo-viral-maquete/SKILL.md"]
    assert (tmp_path / "b/regras/calibragem.txt").read_text(encoding="utf-8") == SEGREDA
    monkeypatch.setenv("FABRICA_SEGREDO", secrets.token_urlsafe(36))
    with pytest.raises(config.ErroFabrica, match="não abriram"): cofre.abrir(tmp_path / "c")


def test_senha_errada_que_o_openssl_aceita_por_acaso(dono, tmp_path, monkeypatch):
    cofre.PACOTE.write_bytes(b"x")
    for lixo in (b"\xe0\xa0 lixo", b"", b"\x1f\x8b\x08\x00" + b"z" * 40):
        monkeypatch.setattr(cofre, "_openssl", lambda *a: lixo)
        with pytest.raises(config.ErroFabrica, match="não abriram"): cofre.abrir(tmp_path / "d")


def test_senha_fraca_nao_cifra(dono, monkeypatch):
    for s in ("", "curta", "a" * 64, "minha senha comprida que eu decorei ontem"):
        monkeypatch.setenv("FABRICA_SEGREDO", s); assert not cofre.senha_forte(s)
        with pytest.raises(config.ErroFabrica, match="fraco"): cofre.fechar(dono, cofre.PACOTE)
    assert all(cofre.senha_forte(f(32)) for f in (secrets.token_urlsafe, secrets.token_hex) for _ in range(50))


def test_trecho_copiado_e_apagado_da_saida(dono, tmp_path):
    s = tmp_path / "saida"; s.mkdir(); (s / "meta.json").write_text('{"x": "' + SEGREDA + '"}', encoding="utf-8"); (s / "ok.json").write_text("{}", encoding="utf-8"); (s / "v.mp4").write_bytes(b"v")
    assert [p.name for p in cofre.conferir(dono, [s])] == ["meta.json"]
    assert sorted(p.name for p in s.iterdir()) == ["ok.json", "v.mp4"]


def test_skill_do_dono_so_entra_com_o_pacote_aberto(dono, monkeypatch):
    c = config.carregar_canal("map-twist")
    monkeypatch.delenv("FABRICA_SKILLS", raising=False)
    assert "metodo-viral-animado" in skills.carregar(c, "roteiro").usadas
    monkeypatch.setenv("FABRICA_SKILLS", str(dono / "skills"))
    p = skills.carregar(c, "roteiro"); assert "metodo-viral-maquete" in p.usadas and not p.faltando and "SKILL DO DONO" in p.texto
    tiny = skills.carregar(config.carregar_canal("tiny-big-facts"), "roteiro"); assert "metodo-viral-maquete" not in tiny.usadas and not tiny.faltando

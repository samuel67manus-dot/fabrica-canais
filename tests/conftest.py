import pytest


@pytest.fixture(autouse=True)
def _sem_rede_para_emoji_animado(monkeypatch):
    # o render baixa o emoji animado do Noto; nos testes, nada de rede
    monkeypatch.setenv("FABRICA_SEM_LOTTIE", "1")


@pytest.fixture(autouse=True)
def _alertas_fora_da_saida(monkeypatch, tmp_path):
    # 24/12: os testes rodam antes da fábrica no mesmo checkout; um alerta de teste em saida/ abriria issue de verdade
    monkeypatch.setattr("fabrica.config.SAIDA", tmp_path)


@pytest.fixture(autouse=True)
def _sem_claude_code_de_verdade(monkeypatch):
    # 24/12: no Actions o token existe. Um teste de pauta chamava o Claude Code a cada rodada e as sugestões iam
    # para o banco de pautas de verdade. O teste que precisa do token põe um falso.
    monkeypatch.delenv("CLAUDE_CODE_OAUTH_TOKEN", raising=False)


@pytest.fixture(autouse=True)
def _limite_zerado(monkeypatch):
    # 01/01/2027: cada rodada é um processo; nos testes, o aviso de limite de um não pode valer para o outro
    from fabrica import limite
    monkeypatch.setattr(limite, "_acabou", False)
    monkeypatch.setattr(limite, "_lido", None)

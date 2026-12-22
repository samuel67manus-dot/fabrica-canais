import pytest


@pytest.fixture(autouse=True)
def _sem_rede_para_emoji_animado(monkeypatch):
    # o render baixa o emoji animado do Noto; nos testes, nada de rede
    monkeypatch.setenv("FABRICA_SEM_LOTTIE", "1")

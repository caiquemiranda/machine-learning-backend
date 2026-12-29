import os

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    """Inicia a API com SQLite e com os modelos em uma pasta temporária."""
    pasta = tmp_path_factory.mktemp("app")
    os.environ["DATABASE_URL"] = f"sqlite:///{(pasta / 'teste.db').as_posix()}"
    os.environ["SECRET_KEY"] = "chave-usada-somente-nos-testes"
    os.environ["ADMIN_PASSWORD"] = "senha-usada-somente-nos-testes"

    import model

    model.MODEL_DIR = str(pasta)
    from main import app

    with TestClient(app, raise_server_exceptions=False) as cliente:
        yield cliente

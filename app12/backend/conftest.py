import os

import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def client(tmp_path_factory):
    """Inicia a API em uma pasta temporária, com SQLite no lugar do PostgreSQL."""
    pasta = tmp_path_factory.mktemp("app")
    original = os.getcwd()
    os.environ["DATABASE_URL"] = f"sqlite:///{(pasta / 'teste.db').as_posix()}"
    os.chdir(pasta)
    try:
        from main import app

        with TestClient(app, raise_server_exceptions=False) as cliente:
            yield cliente
    finally:
        os.chdir(original)

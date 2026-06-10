import pytest
from fastapi.testclient import TestClient

from app import app
from app.menager import ws_manager


@pytest.fixture
def client():
    # o ws_manager é um singleton global; zera antes e depois de cada teste
    # para que nomes/conexões de um teste não vazem para o próximo.
    ws_manager.connections.clear()
    with TestClient(app) as c:
        yield c
    ws_manager.connections.clear()

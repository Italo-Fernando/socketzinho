import pytest

from app.menager import ConnectionManager


class FakeWebSocket:
    """Dublê de WebSocket: registra o que foi enviado e pode simular
    uma conexão morta (que lança ao tentar enviar)."""

    def __init__(self, dead=False):
        self.dead = dead
        self.accepted = False
        self.sent = []

    async def accept(self):
        self.accepted = True

    async def send_text(self, message):
        if self.dead:
            raise RuntimeError('conexão morta')
        self.sent.append(message)


@pytest.fixture
def manager():
    # Instância nova por teste — não usa o singleton global, então cada
    # teste fica isolado independente da ordem de execução.
    return ConnectionManager()


def test_register_grava_nome_e_conta(manager):
    ws = FakeWebSocket()
    manager.register(ws, 'alice')
    assert manager.count() == 1
    assert manager.connections[ws] == 'alice'


def test_is_taken_reconhece_nome_registrado(manager):
    manager.register(FakeWebSocket(), 'alice')
    assert manager.is_taken('alice') is True
    assert manager.is_taken('bob') is False


def test_count_em_manager_vazio(manager):
    assert manager.count() == 0


def test_disconnect_remove_conexao(manager):
    ws = FakeWebSocket()
    manager.register(ws, 'alice')
    manager.disconnect(ws)
    assert manager.count() == 0


def test_disconnect_de_conexao_ausente_nao_quebra(manager):
    # pop com default None: remover algo que nunca esteve lá é no-op.
    manager.disconnect(FakeWebSocket())
    assert manager.count() == 0


async def test_connect_aceita_e_registra(manager):
    ws = FakeWebSocket()
    await manager.connect(ws, 'alice')
    assert ws.accepted is True
    assert manager.is_taken('alice') is True


async def test_broadcast_envia_para_todas(manager):
    a, b = FakeWebSocket(), FakeWebSocket()
    manager.register(a, 'alice')
    manager.register(b, 'bob')

    await manager.broadcast('oi')

    assert a.sent == ['oi']
    assert b.sent == ['oi']


async def test_broadcast_remove_conexao_morta(manager):
    viva = FakeWebSocket()
    morta = FakeWebSocket(dead=True)
    manager.register(viva, 'alice')
    manager.register(morta, 'bob')

    await manager.broadcast('oi')

    # a viva recebeu; a morta foi descartada sem interromper o envio.
    assert viva.sent == ['oi']
    assert manager.count() == 1
    assert viva in manager.connections
    assert morta not in manager.connections

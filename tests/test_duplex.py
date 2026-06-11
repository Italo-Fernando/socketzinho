import json
from http import HTTPStatus

import pytest
from fastapi import WebSocketDisconnect


def test_redirect_endpoint(client):
    resp = client.get('/', follow_redirects=False)
    assert resp.status_code == HTTPStatus.TEMPORARY_REDIRECT
    assert resp.headers['location'] == '/duplex'


def recv(ws):
    """Recebe uma mensagem do socket e devolve o JSON já parseado."""
    return json.loads(ws.receive_text())


def recv_until(ws, type_):
    """Lê mensagens até encontrar uma do tipo desejado (ignora as demais)."""
    while True:
        msg = recv(ws)
        if msg['type'] == type_:
            return msg


def test_get_duplex_page(client):
    resp = client.get('/duplex')
    assert resp.status_code == HTTPStatus.OK
    assert 'duplex chat' in resp.text


def test_welcome_on_connect(client):
    with client.websocket_connect('/ws/duplex/alice') as ws:
        welcome = recv(ws)
        assert welcome['type'] == 'welcome'
        assert welcome['user'] == 'alice'
        assert welcome['online'] == 1


def test_join_is_broadcast_on_connect(client):
    with client.websocket_connect('/ws/duplex/alice') as ws:
        recv(ws)  # welcome
        join = recv(ws)
        assert join['type'] == 'join'
        assert join['user'] == 'alice'
        assert join['online'] == 1


def test_own_message_is_echoed_back(client):
    with client.websocket_connect('/ws/duplex/alice') as ws:
        recv(ws)  # welcome
        recv(ws)  # join (próprio)
        ws.send_text(json.dumps({'type': 'message', 'user': 'alice', 'text': 'ola'}))
        assert recv(ws) == {'type': 'message', 'user': 'alice', 'text': 'ola'}


def test_server_overrides_forged_user(client):
    # mesmo que o cliente minta no campo "user", o servidor usa o nome
    # autoritativo registrado na conexão.
    with client.websocket_connect('/ws/duplex/alice') as ws:
        recv(ws)  # welcome
        recv(ws)  # join
        ws.send_text(json.dumps({'type': 'message', 'user': 'hacker', 'text': 'oi'}))
        msg = recv(ws)
        assert msg['user'] == 'alice'
        assert msg['text'] == 'oi'


def test_message_is_broadcast_to_others(client):
    with client.websocket_connect('/ws/duplex/alice') as alice:
        recv(alice)  # welcome
        recv(alice)  # join (alice)
        with client.websocket_connect('/ws/duplex/bob') as bob:
            recv(bob)  # welcome
            recv(bob)  # join (bob)
            recv_until(alice, 'join')  # alice vê a entrada do bob

            bob.send_text(json.dumps({'type': 'message', 'user': 'bob', 'text': 'oi'}))
            expected = {'type': 'message', 'user': 'bob', 'text': 'oi'}
            assert recv(alice) == expected
            assert recv(bob) == expected


def test_online_count_increments(client):
    with client.websocket_connect('/ws/duplex/alice') as alice:
        assert recv(alice)['online'] == 1
        with client.websocket_connect('/ws/duplex/bob') as bob:
            assert recv(bob)['online'] == 2


def test_leave_is_broadcast_on_disconnect(client):
    with client.websocket_connect('/ws/duplex/alice') as alice:
        recv(alice)  # welcome
        recv(alice)  # join (alice)
        with client.websocket_connect('/ws/duplex/bob') as bob:
            recv(bob)  # welcome
            recv(bob)  # join (bob)
            recv_until(alice, 'join')  # entrada do bob

        leave = recv_until(alice, 'leave')
        assert leave['user'] == 'bob'
        assert leave['online'] == 1


def test_duplicate_name_is_rejected(client):
    with client.websocket_connect('/ws/duplex/alice'):
        with client.websocket_connect('/ws/duplex/alice') as second:
            assert recv(second) == {'type': 'error', 'reason': 'name_taken'}
            with pytest.raises(WebSocketDisconnect):
                second.receive_text()


def test_name_is_freed_after_disconnect(client):
    with client.websocket_connect('/ws/duplex/alice') as ws:
        recv(ws)  # welcome

    with client.websocket_connect('/ws/duplex/alice') as again:
        assert recv(again)['type'] == 'welcome'


def test_invalid_json_is_ignored(client):
    # JSON quebrado não derruba a conexão: o servidor ignora e segue
    # processando as próximas mensagens normalmente.
    with client.websocket_connect('/ws/duplex/alice') as ws:
        recv(ws)  # welcome
        recv(ws)  # join
        ws.send_text('isto não é json')
        ws.send_text(json.dumps({'type': 'message', 'user': 'alice', 'text': 'ok'}))
        assert recv(ws) == {'type': 'message', 'user': 'alice', 'text': 'ok'}


def test_non_dict_payload_is_ignored(client):
    # JSON válido mas que não é um objeto (ex.: lista) também é ignorado.
    with client.websocket_connect('/ws/duplex/alice') as ws:
        recv(ws)  # welcome
        recv(ws)  # join
        ws.send_text(json.dumps([1, 2, 3]))
        ws.send_text(json.dumps({'type': 'message', 'user': 'alice', 'text': 'ok'}))
        assert recv(ws) == {'type': 'message', 'user': 'alice', 'text': 'ok'}


def test_different_names_coexist(client):
    with client.websocket_connect('/ws/duplex/alice') as alice:
        assert recv(alice)['user'] == 'alice'
        with client.websocket_connect('/ws/duplex/bob') as bob:
            assert recv(bob)['user'] == 'bob'

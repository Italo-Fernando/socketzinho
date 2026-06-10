import json

from browser import bind, document, html, websocket, window

nome = None
ws = None
state = 'login'  # 'login' | 'connecting' | 'chat'


def scroll_down():
    chat = document['chat']
    chat.scrollTop = chat.scrollHeight - chat.clientHeight


def print_line(text, cls='line info'):
    row = html.DIV(Class='row')
    row <= html.DIV(text, Class=cls)
    document['chat'] <= row
    scroll_down()


def add_message(data):
    mine = data['user'] == nome
    label = 'you' if mine else data['user']

    line = html.DIV(Class='line')
    line <= html.SPAN(
        f'{label}@socketzinho:~$ ', Class='prompt mine' if mine else 'prompt other'
    )
    line <= html.SPAN(data['text'], Class='msg')

    row = html.DIV(Class='row mine' if mine else 'row other')
    row <= line
    document['chat'] <= row
    scroll_down()


def add_system(text):
    row = html.DIV(Class='row system')
    row <= html.DIV(f'[+] {text}', Class='line system')
    document['chat'] <= row
    scroll_down()


@bind('#text', 'keydown')
def on_key(evt):
    if evt.key != 'Enter':
        return
    evt.preventDefault()
    value = document['text'].value.strip()
    if state == 'login':
        do_login(value)
    elif state == 'chat':
        send_text(value)


def send_text(text):
    if not text:
        return
    ws.send(json.dumps({'type': 'message', 'user': nome, 'text': text}))
    document['text'].value = ''


def do_login(name):
    if not name:
        return
    document['text'].value = ''
    connect(name)


def connect(name):
    global nome, ws, state
    nome = name
    state = 'connecting'
    document['inputprompt'].textContent = 'connecting... '
    proto = 'wss' if window.location.protocol == 'https:' else 'ws'
    ws = websocket.WebSocket(f'{proto}://{window.location.host}/ws/duplex/{name}')
    ws.bind('message', on_message)


def update_online(data):
    if 'online' in data:
        document['online'].textContent = f'{data["online"]} online'


def on_message(event):
    global state
    data = json.loads(event.data)
    update_online(data)
    if data['type'] == 'welcome':
        state = 'chat'
        document['inputprompt'].textContent = f'{nome}@socketzinho:~$ '
        print_line(f'Conectado como {nome}. Digite uma mensagem e pressione Enter.')
    elif data['type'] == 'error':
        if data['reason'] == 'name_taken':
            print_line(
                f'erro: o nome "{nome}" já está em uso. escolha outro.',
                'line error',
            )
            reset_login()
    elif data['type'] == 'join':
        add_system(f'{data["user"]} entrou')
    elif data['type'] == 'leave':
        add_system(f'{data["user"]} saiu')
    else:
        add_message(data)


def reset_login():
    global state
    state = 'login'
    document['inputprompt'].textContent = 'login as: '
    document['text'].focus()


# boot
print_line('socketzinho v1.0 — duplex chat anônimo')
print_line('digite um nickname para entrar na sala.')
reset_login()

from browser import websocket, window, document, prompt, html, bind
import json

nome = None
ws = None

@bind('#send', 'click')
def send_message(evt):
    text = document['text'].value.strip()
    if not text:
        return
    ws.send(json.dumps({'type': 'message', 'user': nome, 'text': text}))
    document['text'].value = ''

@bind('#text', 'keydown')
def on_key(evt):
    if evt.key == 'Enter':
        evt.preventDefault()
        send_message(evt)

def on_open(event):
    ws.send(json.dumps({'type': 'join', 'user': nome}))

def scroll_down():
    chat = document['chat']
    chat.scrollTop = chat.scrollHeight - chat.clientHeight

def add_message(data):
    mine = data['user'] == nome
    label = 'you' if mine else data['user']

    line = html.DIV(Class='line')
    line <= html.SPAN(f'{label}@socketzinho:~$ ',
                      Class='prompt mine' if mine else 'prompt other')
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

def on_message(event):
    data = json.loads(event.data)
    if data['type'] == 'error':
        if data['reason'] == 'name_taken':
            window.alert(f'O nome "{nome}" já está em uso. Escolha outro.')
            ask_name()
        return
    if data['type'] == 'join':
        add_system(f"{data['user']} entrou")
    else:
        add_message(data)

def connect(name):
    global nome, ws
    nome = name
    document['inputprompt'].textContent = f'{name}@socketzinho:~$ '
    ws = websocket.WebSocket(f'ws://{window.location.host}/ws/duplex/{name}')
    ws.bind('message', on_message)
    ws.bind('open', on_open)

def ask_name():
    name = prompt('Digite seu nickname:')
    name = name.strip() if name else ''
    if not name:
        ask_name()
        return
    connect(name)

ask_name()

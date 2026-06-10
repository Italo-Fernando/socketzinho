from browser import websocket,window, document, prompt , html, bind

@bind('#send','click')
def send_message(evt):
    ws.send(f'{nome}: {document['text'].value}')
    document['text'].value = ''

def on_open(event):
    ws.send(f'{nome} entrou')

def on_message(event):
    messages = document['chat']
    messages <= html.P(event.data)
    messages.scrollTop = (messages.scrollHeight - messages.clientHeight)


nome = prompt('Digite seu nickname:')
ws = websocket.WebSocket(f'ws://{window.location.host}/ws/duplex/{nome}')


ws.bind('message',on_message)
ws.bind('open',on_open)
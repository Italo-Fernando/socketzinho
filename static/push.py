from browser import websocket,window, document

def on_connection(event):
    print('Trace on')

def on_message(event):
    print(event.data)
    document['message'].textContent = event.data

ws = websocket.WebSocket(f'ws://{window.location.host}/ws/push')
ws.bind('open',on_connection)
ws.bind('message',on_message)
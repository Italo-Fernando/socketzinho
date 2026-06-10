class ConnectionManager:
    def __init__(self):
        self.connections = {}

    async def connect(self, websocket, name=None):
        await websocket.accept()
        self.register(websocket, name)

    def register(self, websocket, name=None):
        self.connections[websocket] = name

    def is_taken(self, name):
        return name in self.connections.values()

    def count(self):
        return len(self.connections)

    async def broadcast(self, message):
        # Envia para cada conexão isoladamente: se uma estiver morta,
        # a remove e segue, sem interromper o envio para as demais.
        dead = []
        for conn in list(self.connections):
            try:
                await conn.send_text(message)
            except Exception:
                dead.append(conn)
        for conn in dead:
            self.connections.pop(conn, None)

    def disconnect(self, websocket):
        self.connections.pop(websocket, None)


ws_manager = ConnectionManager()

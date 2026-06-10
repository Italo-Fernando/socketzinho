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

    async def broadcast(self, message):
        for conn in self.connections:
            await conn.send_text(message)

    def disconnect(self, websocket):
        self.connections.pop(websocket, None)


ws_manager = ConnectionManager()

import json
from fastapi import APIRouter,Request, WebSocket, WebSocketDisconnect
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from .menager import ws_manager
from pydantic import BaseModel

class Message(BaseModel):
    message: str

full_router = APIRouter()
templates = Jinja2Templates(directory="templates")

@full_router.get("/duplex", response_class=HTMLResponse)
def route(request: Request):
    return templates.TemplateResponse(request, "duplex.html")


@full_router.websocket('/ws/duplex/{user}')
async def push_endpoint(websocket : WebSocket, user: str):
    await websocket.accept()
    if ws_manager.is_taken(user):
        await websocket.send_text(json.dumps({'type': 'error', 'reason': 'name_taken'}))
        await websocket.close()
        return

    ws_manager.register(websocket, user)
    await websocket.send_text(json.dumps(
        {'type': 'welcome', 'user': user, 'online': ws_manager.count()}))
    await ws_manager.broadcast(json.dumps(
        {'type': 'join', 'user': user, 'online': ws_manager.count()}))

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                data = json.loads(raw)
            except (ValueError, TypeError):
                continue
            if not isinstance(data, dict):
                continue
            # Nome autoritativo: ignora o que o cliente disser ser, usando
            # o nick já validado/registrado na conexão.
            data['user'] = user
            await ws_manager.broadcast(json.dumps(data))
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
        await ws_manager.broadcast(json.dumps(
            {'type': 'leave', 'user': user, 'online': ws_manager.count()}))

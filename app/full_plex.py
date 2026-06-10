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
async def push_endpoint(websocket : WebSocket):
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await ws_manager.broadcast(data)
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
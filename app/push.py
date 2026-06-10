from fastapi import APIRouter, Request, WebSocket
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from .menager import ws_manager


class Message(BaseModel):
    message: str


pushy_router = APIRouter()
templates = Jinja2Templates(directory='templates')


@pushy_router.get('/push', response_class=HTMLResponse)
def route(request: Request):
    return templates.TemplateResponse(request, 'push.html')


@pushy_router.post('/push')
async def route_b(message: Message, response_model=Message):
    await ws_manager.broadcast(message.message)
    return {'message': 'ok'}


@pushy_router.websocket('/ws/push')
async def push_endpoint(websocket: WebSocket):
    await ws_manager.connect(websocket)
    while True:
        data = await websocket.receive_text()
        await ws_manager.broadcast(data)

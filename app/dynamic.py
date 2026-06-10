from fastapi import APIRouter,Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

class Message(BaseModel):
    message: str

dynamic_router = APIRouter()
templates = Jinja2Templates(directory="templates")

@dynamic_router.get("/dynamic", response_class=HTMLResponse)
def route(request: Request):
    return templates.TemplateResponse(request, "dynamic.html")

@dynamic_router.get("/dynamic/dado")
def route_b(request: Request,response_model = Message):
    from random import randint
    
    return {'message': f'{randint(0,100)}'}

@dynamic_router.get("/polling")
def route_c(request: Request,response_model = Message):

    return templates.TemplateResponse(request, "polling.html")
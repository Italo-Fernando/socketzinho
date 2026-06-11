from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

# Rotas desativadas por ora — o foco atual é o chat duplex.
# from .static import static_router
# from .dynamic import dynamic_router
# from .push import pushy_router
from .full_plex import full_router

app = FastAPI()

app.mount(
    '/static',
    StaticFiles(directory='static'),
    name='static',
)

app.mount(
    '/assets',
    StaticFiles(directory='assets'),
    name='assets',
)


@app.get('/')
async def redirect_function():
    endpoint = '/duplex'
    return RedirectResponse(url=endpoint)


# app.include_router(static_router)
# app.include_router(dynamic_router)
# app.include_router(pushy_router)
app.include_router(full_router)

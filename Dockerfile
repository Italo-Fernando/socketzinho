FROM python:3.14-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    POETRY_VERSION=2.3.3 \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1

WORKDIR /app

RUN pip install --no-cache-dir "poetry==${POETRY_VERSION}"

# Instala apenas as dependências de produção primeiro, para que essa
# camada fique em cache enquanto só o código da aplicação mudar.
COPY pyproject.toml poetry.lock ./
RUN poetry install --only main --no-root

# Código da aplicação.
COPY app/ ./app/
COPY templates/ ./templates/
COPY static/ ./static/
COPY assets/ ./assets/

EXPOSE 8000

# Forma shell para que ${PORT} (injetado pelo Render) seja expandido.
# Em local/Docker puro cai no 8000 por padrão.
CMD uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}

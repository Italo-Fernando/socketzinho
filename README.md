<p align="center">
  <img src="assets/logo.png" alt="socketzinho" width="200">
</p>

<h1 align="center">socketzinho</h1>

<p align="center">
  Um chat anônimo de terminal — o resultado prático do meu estudo sobre WebSockets.
</p>

---

## Sobre o projeto

`socketzinho` é um **chat anônimo** com cara de terminal: você entra escolhendo
um apelido (sem cadastro, sem senha, sem identidade) e conversa em tempo real
com quem mais estiver online. Nada é persistido — quando a conexão cai, a
presença some.

Mais do que o chat em si, este repositório é um **diário de estudo**. Ele
percorre as formas de comunicação cliente↔servidor na web, da mais simples à
mais sofisticada, até chegar no objetivo final: a comunicação **full-duplex**
via WebSocket. Cada etapa abaixo existe como uma rota/demo dentro do projeto.

O cliente é escrito em **[Brython](https://brython.info/)** (Python rodando no
navegador), e o servidor em **[FastAPI](https://fastapi.tiangolo.com/)** —
então é Python ponta a ponta.

---

## A jornada: das requisições HTTP ao WebSocket

### 1. HTTP — o modelo requisição/resposta

O alicerce da web. O cliente **pergunta**, o servidor **responde**, e a conexão
se encerra. O servidor nunca fala primeiro.

- **Estático** (`/static`): o servidor devolve uma página pronta. Simples e
  sem estado — ótimo para conteúdo que não muda.
- **Dinâmico** (`/dynamic`, `/dynamic/dado`): a resposta é montada na hora (no
  projeto, um número aleatório). Continua sendo requisição/resposta, mas o
  conteúdo é gerado a cada chamada.

> **Limitação:** o servidor não tem como avisar o cliente que algo novo
> aconteceu. Para "ficar sabendo", o cliente precisa perguntar de novo.

### 2. Polling — perguntando "tem novidade?" sem parar

Para simular tempo real sobre HTTP, o cliente fica **repetindo a requisição** em
intervalos fixos (`/polling`). No projeto, a página chama `/dynamic/dado` a cada
2 segundos via AJAX:

```python
def make_request():
    ajax.get('/dynamic/dado', oncomplete=on_complete)
    timer.set_timeout(make_request, 2000)  # pergunta de novo daqui a 2s
```

> **Limitação:** desperdício. A maioria das requisições volta sem novidade, e
> ainda assim há latência (a novidade só chega no próximo "ciclo"). Não escala
> bem para um chat de verdade.

### 3. WebSocket — o canal que fica aberto

O WebSocket começa como uma requisição HTTP comum que faz um **upgrade**: a
conexão passa a ser **persistente e bidirecional**. A partir daí, cliente e
servidor mandam mensagens a qualquer momento, sem reabrir conexão.

- **Push** (`/push`, `/ws/push`): primeiro contato com o protocolo. O servidor
  **empurra** mensagens para o cliente assim que elas existem — fim do polling,
  fim da latência artificial. Comunicação de mão única (servidor → cliente).
- **Full-duplex** (`/duplex`, `/ws/duplex/{user}`): o objetivo final. Os dois
  lados falam **ao mesmo tempo**. É aqui que mora o chat: cada mensagem enviada
  é retransmitida (broadcast) para todos os conectados, em tempo real.

> É a diferença entre trocar cartas (HTTP), ligar de minuto em minuto pra
> perguntar se chegou carta (polling), e estar numa ligação telefônica aberta
> (WebSocket).

---

## O chat (`/duplex`)

O foco atual do projeto. Funcionamento:

- Você se conecta em `/ws/duplex/{apelido}` escolhendo um nome.
- **Apelidos são únicos** entre os conectados: se o nome já estiver em uso, o
  servidor recusa a conexão (`name_taken`).
- Ao entrar/sair, todos recebem um aviso de `join`/`leave` e a **contagem de
  online** é atualizada.
- O servidor é **autoritativo quanto ao nome**: mesmo que o cliente tente forjar
  o campo `user` numa mensagem, o servidor sobrescreve com o apelido registrado
  na conexão. Anônimo, mas não falsificável.
- Mensagens malformadas (JSON inválido ou que não seja um objeto) são ignoradas
  sem derrubar a conexão.

O estado de conexões vive em um `ConnectionManager` ([app/menager.py](app/menager.py))
que faz o broadcast resiliente — se uma conexão estiver morta na hora do envio,
ela é descartada sem interromper o envio para as demais.

---

## Stack

| Camada      | Tecnologia                          |
|-------------|-------------------------------------|
| Servidor    | FastAPI + Uvicorn                   |
| Cliente     | Brython (Python no navegador)       |
| Templates   | Jinja2                              |
| Lint/Format | Ruff + typos                        |
| Testes      | pytest, pytest-asyncio, pytest-cov  |
| Tasks       | taskipy                             |
| Container   | Docker (Python 3.14-slim)           |

---

## Como rodar

Requer **Python 3.14+** e [Poetry](https://python-poetry.org/).

```bash
# instalar dependências
poetry install

# subir o servidor (http://localhost:8000/duplex)
poetry run task run
```

### Com Docker

```bash
docker build -t socketzinho .
docker run -p 8000:8000 socketzinho
```

---

## Desenvolvimento

As tarefas comuns estão no `taskipy`:

```bash
poetry run task lint     # typos + ruff check
poetry run task format   # ruff check --fix + ruff format
poetry run task test     # lint + pytest com cobertura
```

Os testes rodam em **ordem aleatória** (`pytest-random-order`) de propósito:
como o `ConnectionManager` é um singleton global, embaralhar a ordem expõe
qualquer dependência acidental de estado entre testes.

---

<p align="center">
  Feito enquanto eu aprendia como WebSockets funcionam. 🧦
</p>

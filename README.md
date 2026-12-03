# Encurlink

Encurtador de links com contagem de cliques. Projeto de estudo e portfólio.

## Tecnologias

- Python e Flask
- SQLite
- HTML, CSS e JavaScript (Vanilla)

## Funcionalidades

- Gera um código curto de 6 caracteres ou usa um apelido escolhido.
- Redireciona o link curto para o endereço original.
- Conta os cliques e lista os últimos 20 links.
- Gera o QR code do link curto, com download em PNG (biblioteca de Kazuhiko Arase, incluída em `static/`).
- Valida o endereço e impede apelidos repetidos.

## Como executar

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Acesse http://127.0.0.1:5000. O banco `encurlink.db` é criado automaticamente.

## API

| Método | Rota | Descrição |
| --- | --- | --- |
| GET | `/api/links` | Lista os últimos 20 links |
| POST | `/api/links` | Cria um link: `{"url": "...", "alias": "opcional"}` |
| GET | `/<codigo>` | Redireciona e conta o clique |

## Limitações

- Não há login: a lista de links é visível para qualquer visitante.
- Não há limite de requisições.
- O GitHub Pages não roda Python; a publicação exige um serviço com suporte a Flask.

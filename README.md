# Encurlink 🔗

Encurtador de links com contagem de cliques e QR code, feito com Python, Flask e SQLite. Layout pensado primeiro para o celular.

<p align="center">
  <img src="docs/preview.png" alt="Tela do Encurlink no celular, com um link curto e seu QR code" width="360">
</p>

## Funcionalidades

- Gera um código curto de 6 caracteres ou usa um apelido escolhido.
- Redireciona o link curto para o endereço original.
- Conta os cliques e lista os últimos 20 links.
- Gera o QR code do link curto, com download em PNG.
- Valida o endereço e impede apelidos repetidos.

## Tecnologias

- Python e Flask
- SQLite
- HTML, CSS e JavaScript (Vanilla)
- Testes com `unittest` e GitHub Actions

## Como executar

```bash
git clone https://github.com/markbossuet/encurlink.git
cd encurlink
python -m venv .venv           # Mac/Linux: python3
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
flask --app app run --port 5001
```

Acesse http://127.0.0.1:5001. O banco `encurlink.db` é criado automaticamente.

### No GitHub Codespaces

Clique em **Code → Codespaces → Create codespace on main**, aguarde a instalação e rode:

```bash
flask --app app run --port 5001
```

## Testes

```bash
python -m unittest -v
```

## API

| Método | Rota | Descrição |
| --- | --- | --- |
| GET | `/api/links` | Lista os últimos 20 links |
| POST | `/api/links` | Cria um link: `{"url": "...", "alias": "opcional"}` |
| GET | `/<codigo>` | Redireciona e conta o clique |

## Estrutura

```text
encurlink/
├── app.py              # rotas, validação e banco de dados
├── templates/          # páginas HTML
├── static/             # CSS, JavaScript e gerador de QR code
├── tests/              # testes automatizados
├── docs/               # captura de tela
└── requirements.txt
```

## Limitações e próximos passos

- [ ] Login, para cada pessoa ver só os próprios links (hoje a lista é pública)
- [ ] Limite de requisições
- [ ] Excluir e editar links
- [ ] Publicar em uma hospedagem com suporte a Python (o GitHub Pages não executa Flask)

## Sobre o desenvolvimento

Projeto de estudo e portfólio, criado com apoio de Inteligência Artificial na geração do código.

## Créditos e licença

Distribuído sob a licença MIT (ver `LICENSE`). O gerador de QR code é de Kazuhiko Arase (MIT), na versão distribuída pelo pacote `qrcode-terminal` (ver `static/qrcode.LICENSE.txt`).

## Autor

**Marcos Marques Pereira (Mark Bossuet)** · [github.com/markbossuet](https://github.com/markbossuet)

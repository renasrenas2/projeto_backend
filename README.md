# 📚 Projeto Back End — API de Biblioteca

Repositório com tudo o que foi desenvolvido na disciplina de **Desenvolvimento Back End**: da primeira rota em Flask até uma API de biblioteca organizada com **Blueprints**, banco de dados **SQLite** e **cadastro de usuários com senha criptografada (hash)**.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-black?logo=flask)
![SQLite](https://img.shields.io/badge/SQLite-3-003B57?logo=sqlite&logoColor=white)

---

## 🗂️ Estrutura do repositório

```
projeto_backend/
├── README.md
├── requirements.txt          # dependências do projeto
├── .gitignore
│
├── biblioteca/               # ⭐ PROJETO FINAL (Blueprints + SQLite)
│   ├── app.py                # aplicação principal: registra os Blueprints e erros
│   ├── database.py           # conexão com o banco e criação das tabelas
│   ├── banco.py              # popula o banco com autores e livros de exemplo
│   └── routes/
│       ├── __init__.py
│       ├── autores.py        # Blueprint de autores
│       ├── livros.py         # Blueprint de livros
│       └── auth.py           # Blueprint de cadastro de usuários (hash de senha)
│
└── versoes/                  # evolução da disciplina, na ordem em que foi construída
    ├── app_inicial.py        # 1º projeto Flask: rotas simples e parâmetros na URL
    ├── post.py               # primeira rota POST recebendo JSON
    ├── API.py                # API de livros em memória (lista) com CRUD
    ├── API_SQL.py            # mesma API, agora com banco SQLite
    ├── API2_0.py             # API 2.0: autores + livros, relacionamento e buscas
    └── APIAuCat.py           # CRUD completo de autores e livros (exemplo do professor)
```

---

## 🚀 Como executar o projeto final

> Pré-requisito: Python 3.10 ou superior instalado.

```bash
# 1. Clonar o repositório
git clone https://github.com/renasrenas2/projeto_backend.git
cd projeto_backend

# 2. Criar e ativar o ambiente virtual
python -m venv venv
venv\Scripts\activate          # Windows (CMD/PowerShell)
source venv/Scripts/activate   # Windows (Git Bash)
source venv/bin/activate       # Linux / macOS

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Entrar na pasta do projeto, criar o banco e popular com dados de exemplo
cd biblioteca
python banco.py

# 5. Iniciar a API
python app.py
```

A API fica disponível em **http://127.0.0.1:5000**.

Para testar as rotas, use a extensão **Thunder Client** (VS Code), o Postman ou o `curl`.

---

## 🔌 Rotas da API (`biblioteca/`)

| Método | Rota | Descrição | Respostas |
|--------|------|-----------|-----------|
| GET | `/` | Informações da API | `200` |
| GET | `/status` | Verifica se a API está no ar (envia o cabeçalho `API: Versao4.0`) | `200` |
| GET | `/autores` | Lista todos os autores | `200` |
| GET | `/livros` | Lista os livros | `200` |
| GET | `/livros/<id>` | Busca um livro pelo id | `200`, `404` |
| POST | `/cadastro` | Cadastra um usuário | `201`, `400`, `409` |

**Exemplo — cadastro de usuário (`POST /cadastro`):**

```json
{
  "nome": "Maria",
  "email": "maria@email.com",
  "senha": "123456"
}
```

---

## 🧠 Como cada parte funciona

### `database.py` — banco de dados
Centraliza a conexão com o SQLite (`conectar_banco()`) e cria as três tabelas (`criar_tabelas()`):

- **autores** — `id`, `nome`, `nacionalidade`
- **livros** — `id`, `titulo`, `ano`, `autorid` (chave estrangeira para `autores`)
- **usuarios** — `id`, `nome`, `email` (único), `senha` (hash), `perfil`

Usa `row_factory = sqlite3.Row` para acessar as colunas pelo nome e ativa `PRAGMA foreign_keys` para o SQLite respeitar as chaves estrangeiras.

### `banco.py` — dados iniciais
Cria as tabelas e insere autores e livros de exemplo. Usa `INSERT ... WHERE NOT EXISTS`, então pode ser executado várias vezes sem duplicar registros.

### `app.py` — aplicação principal
Cria o app Flask, **registra os Blueprints** (`autores_bp`, `livros_bp`, `auth_bp`) e define:
- um `errorhandler(404)` que devolve JSON em vez da página HTML padrão do Flask;
- as rotas `/` e `/status`.

### `routes/` — Blueprints
Cada Blueprint agrupa as rotas de um assunto em um módulo independente. Isso evita um `app.py` gigante e facilita o trabalho em equipe e a manutenção.

- `autores.py` → listagem de autores
- `livros.py` → listagem e busca por id (usa `abort(404)` quando o livro não existe)
- `auth.py` → cadastro de usuários. A senha **nunca é salva em texto puro**: é transformada em hash com `generate_password_hash` (Werkzeug), que é um valor de uma via, adequado para armazenamento e impossível de reverter.

---

## 🌐 Códigos HTTP utilizados

| Código | Significado | Quando usar |
|--------|-------------|-------------|
| `200` | OK | Consulta ou atualização concluída com conteúdo na resposta |
| `201` | Created | Novo recurso criado (ex.: POST de cadastro) |
| `204` | No Content | Sucesso sem corpo de resposta (ex.: DELETE) |
| `400` | Bad Request | Dados ausentes ou inválidos enviados pelo cliente |
| `401` | Unauthorized | Falta autenticação (ex.: token JWT ausente) |
| `403` | Forbidden | Autenticado, mas sem permissão |
| `404` | Not Found | Recurso ou rota inexistente |
| `405` | Method Not Allowed | A rota existe, mas não aceita o método usado |
| `409` | Conflict | Conflito com registro existente (ex.: e-mail duplicado) |
| `500` | Internal Server Error | Falha inesperada no servidor |

---

## 🕰️ Evolução do projeto (`versoes/`)

| Arquivo | O que foi aprendido |
|---------|---------------------|
| `app_inicial.py` | Primeira aplicação Flask, rotas e parâmetros dinâmicos na URL |
| `post.py` | Receber dados JSON com `request.get_json()` em uma rota POST |
| `API.py` | CRUD completo com os métodos GET, POST, PUT e DELETE usando uma lista em memória |
| `API_SQL.py` | Persistência dos livros em banco SQLite |
| `API2_0.py` | Dois recursos (autores e livros) com relacionamento, busca por nome e contagem |
| `APIAuCat.py` | CRUD completo e organizado de autores e livros (material do professor) |

Para rodar qualquer versão: `cd versoes` e `python NOME_DO_ARQUIVO.py`.

---

## 🛠️ Tecnologias

- **Python 3**
- **Flask** — framework web
- **SQLite** — banco de dados (módulo `sqlite3` da biblioteca padrão)
- **Werkzeug** — hash de senhas
- **Git / GitHub** — versionamento

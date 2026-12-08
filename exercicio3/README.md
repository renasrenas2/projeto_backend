# 🔐 Exercício Prático 3: API Biblioteca com Blueprints, Erros HTTP e JWT

Evolução da API Biblioteca aplicando o conteúdo das Aulas 7, 8 e 9:

- **Blueprints (Aula 7):** rotas separadas em módulos (`routes/autores.py`, `routes/livros.py`, `routes/auth.py`)
- **Tratamento de erros e respostas HTTP (Aula 8):** códigos 200/201/400/401/403/404/409, `try/except/finally` com `rollback`, error handlers em JSON e cabeçalho `X-API-Versao`
- **Autenticação e autorização com JWT (Aula 9):** cadastro com senha em hash, login que gera token, rotas de escrita protegidas

## 🗂️ Estrutura

```
exercicio3/
└── biblioteca_api/
    ├── app.py            # cria o app, configura o JWT, registra Blueprints, error handlers e after_request
    ├── database.py       # conectar_banco() centralizada + criação das tabelas + dados de exemplo
    ├── biblioteca.db     # gerado automaticamente (não vai para o GitHub, está no .gitignore)
    └── routes/
        ├── __init__.py   # transforma a pasta em pacote Python
        ├── autores.py    # CRUD de autores
        ├── livros.py     # CRUD de livros
        └── auth.py       # /cadastro, /login, /meu-acesso, /administracao
```

## 🚀 Como executar

```bash
# na raiz do repositório, com o venv ativado
pip install -r requirements.txt

cd exercicio3/biblioteca_api
python database.py      # cria as tabelas e insere 3 autores e 3 livros de exemplo
python app.py           # API em http://127.0.0.1:5000
```

## 🔌 Rotas

| Método | Rota | Acesso | Respostas |
|---|---|---|---|
| POST | `/cadastro` | Público | 201, 400, 409 |
| POST | `/login` | Público | 200 (com token), 400, 401 |
| GET | `/meu-acesso` | Autenticado | 200, 401 |
| GET | `/administracao` | Autenticado + perfil `admin` | 200, 401, 403 |
| GET | `/autores` · `/autores/<id>` | Público | 200, 404 |
| POST | `/autores` | Autenticado | 201, 400, 401 |
| PUT | `/autores/<id>` | Autenticado | 200, 400, 401, 404 |
| DELETE | `/autores/<id>` | Autenticado | 200, 401, 404, 409 (autor com livros) |
| GET | `/livros` · `/livros/<id>` | Público | 200, 404 |
| POST | `/livros` | Autenticado | 201, 400, 401 |
| PUT | `/livros/<id>` | Autenticado | 200, 400, 401, 404 |
| DELETE | `/livros/<id>` | Autenticado | 200, 401, 404 |

Todas as respostas trazem o cabeçalho `X-API-Versao: 1.0`.

### Como enviar o token (Thunder Client / Postman)
Faça o login, copie o valor de `"token"` e, na requisição protegida, vá em **Auth → Bearer** e cole o token. Também dá para enviar o cabeçalho manualmente:

```
Authorization: Bearer SEU_TOKEN_AQUI
```

### Como acessar a área de administradores (`/administracao`)

A rota exige token válido **e** perfil `admin`. Com perfil `usuario` a resposta é **403 Forbidden**.
O `/cadastro` aceita o campo opcional `perfil` (`"usuario"`, que é o padrão, ou `"admin"`). Há duas formas de ter um admin:

**1. Cadastrar um usuário já como admin**

```json
// POST /cadastro
{ "nome": "Admin", "email": "admin@email.com", "senha": "123456", "perfil": "admin" }
```

Depois faça o `POST /login` com esse e-mail e use o novo token em `GET /administracao`. A resposta é **200**.

**2. Promover um usuário existente** (em outro terminal, dentro de `exercicio3/biblioteca_api`)

```bash
python -c "import sqlite3; c=sqlite3.connect('biblioteca.db'); c.execute(\"UPDATE usuarios SET perfil='admin' WHERE email='joao@email.com'\"); c.commit()"
```

O token antigo continua valendo, porque a rota consulta o perfil no banco a cada requisição.

> ⚠️ Permitir que qualquer pessoa se cadastre como admin serve só para fins didáticos. Em um sistema real, apenas um administrador poderia promover outro usuário.

## 🧪 Roteiro de testes

Bodies usados:

```json
// POST /cadastro
{ "nome": "João Silva", "email": "joao@email.com", "senha": "123456" }

// POST /login
{ "email": "joao@email.com", "senha": "123456" }

// POST /livros
{ "titulo": "Memórias Póstumas", "ano": 1881, "autor_id": 1 }
```

| Nº | Requisição | Esperado | Obtido |
|---|---|---|---|
| 1 | POST /cadastro com dados válidos | 201 Created | ✅ 201 |
| 2 | POST /cadastro repetindo e-mail | 409 Conflict | ✅ 409 |
| 3 | POST /login com senha correta | 200 OK e token | ✅ 200 + token |
| 4 | POST /login com senha incorreta | 401 Unauthorized | ✅ 401 |
| 5 | GET /meu-acesso sem token | Acesso recusado | ✅ 401 |
| 6 | GET /meu-acesso com token válido | 200 OK | ✅ 200 |
| 7 | POST /livros sem token | Acesso recusado | ✅ 401 |
| 8 | POST /livros com token e dados válidos | 201 Created | ✅ 201 |
| 9 | GET /livros/999 (ID inexistente) | 404 Not Found | ✅ 404 |
| 10 | DELETE /livros/<id> com token | 204 ou 200 | ✅ 200 |
| 11 | GET /administracao com token de usuário comum | 403 Forbidden | ✅ 403 |
| 12 | GET /administracao com token de admin | 200 OK | ✅ 200 |

## 🧠 O que é JWT, em resumo

**JWT (JSON Web Token)** é um "crachá digital". No login, a API confere e-mail e senha e, se estiverem certos, entrega um token assinado com a chave secreta (`JWT_SECRET_KEY`). Daí em diante o cliente manda esse token em cada requisição e a API não precisa pedir a senha de novo: basta conferir a assinatura do token.

O token tem 3 partes separadas por ponto: `header.payload.assinatura`

- **header:** o algoritmo usado (HS256)
- **payload:** os dados, por exemplo `sub` (o id do usuário, vindo de `identity=`), `exp` (quando expira) e `perfil`
- **assinatura:** garante que ninguém alterou o token. Se mudar uma letra, ele fica inválido

⚠️ O payload é só codificado (Base64), **não é criptografado**: qualquer pessoa consegue ler. Por isso nunca se coloca senha dentro do token.

- **401 Unauthorized:** sem token, token inválido ou expirado (não sei quem você é)
- **403 Forbidden:** sei quem você é, mas você não tem permissão (ex.: usuário comum em `/administracao`)

## 🔒 Regras de segurança aplicadas

- A senha é salva só como hash (`generate_password_hash`) e conferida com `check_password_hash`. Nenhuma resposta devolve a senha.
- O e-mail é `UNIQUE` no banco, e a duplicidade vira **409**.
- Todas as consultas usam placeholders `?` (protege contra SQL Injection).
- Os erros de banco fazem `rollback()`, e a conexão é fechada no `finally`. As mensagens de erro são genéricas, sem detalhes internos.
- A chave JWT é lida da variável de ambiente `JWT_SECRET_KEY`. O valor fixo no código é só para o exercício local.

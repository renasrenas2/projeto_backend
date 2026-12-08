import os

from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from werkzeug.exceptions import HTTPException

from database import criar_tabelas
from routes.autores import autores_bp
from routes.livros import livros_bp
from routes.auth import auth_bp

app = Flask(__name__)

# ==========================================================
# CONFIGURAÇÃO DO JWT
# ==========================================================
# Em produção a chave vem de uma variável de ambiente.
# O valor fixo abaixo é só para rodar o exercício localmente.
app.config["JWT_SECRET_KEY"] = os.environ.get(
    "JWT_SECRET_KEY", "chave-secreta-desenvolvimento-exercicio3"
)
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 3600  # token vale 1 hora (em segundos)

jwt = JWTManager(app)


# Respostas padronizadas quando o token tem problema (todas 401 = acesso recusado)
@jwt.unauthorized_loader
def token_ausente(motivo):
    return jsonify({"erro": "Acesso recusado: token não enviado."}), 401


@jwt.invalid_token_loader
def token_invalido(motivo):
    return jsonify({"erro": "Acesso recusado: token inválido."}), 401


@jwt.expired_token_loader
def token_expirado(jwt_header, jwt_payload):
    return jsonify({"erro": "Acesso recusado: token expirado. Faça login novamente."}), 401


# ==========================================================
# REGISTRO DOS BLUEPRINTS
# ==========================================================
app.register_blueprint(autores_bp)
app.register_blueprint(livros_bp)
app.register_blueprint(auth_bp)


# ==========================================================
# ERROR HANDLERS - erros sempre em JSON
# ==========================================================
@app.errorhandler(HTTPException)
def erro_http(erro):
    # Pega 400, 404, 405... e devolve JSON no lugar da página HTML do Flask
    return jsonify({
        "erro": erro.name,          # ex.: "Not Found"
        "status": erro.code,        # ex.: 404
        "mensagem": erro.description
    }), erro.code


@app.errorhandler(Exception)
def erro_interno(erro):
    # Qualquer erro inesperado: não mostramos detalhes internos ao cliente
    app.logger.exception(erro)
    return jsonify({
        "erro": "Internal Server Error",
        "status": 500,
        "mensagem": "Ocorreu um erro inesperado no servidor."
    }), 500


# ==========================================================
# CABEÇALHO EM TODAS AS RESPOSTAS
# ==========================================================
@app.after_request
def adicionar_cabecalho(resposta):
    resposta.headers["X-API-Versao"] = "1.0"
    return resposta


@app.route("/", methods=["GET"])
def inicio():
    return jsonify({"mensagem": "API Biblioteca", "versao": "1.0"}), 200


# Garante que as tabelas existam ao iniciar a aplicação
criar_tabelas()

if __name__ == "__main__":
    app.run(debug=True)

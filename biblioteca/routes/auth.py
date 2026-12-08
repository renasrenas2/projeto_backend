import sqlite3

from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash

from database import conectar_banco

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/cadastro", methods=["POST"])  # cadastrar usuário
def cadastrar_usuario():
    dados = request.get_json(silent=True)

    if not dados:
        return jsonify({"Aviso": "Envie os dados"}), 400

    nome = dados.get("nome")
    email = dados.get("email")
    senha = dados.get("senha")

    if not nome or not email or not senha:
        return jsonify({"Aviso": "Todos os campos são obrigatórios"}), 400

    # A senha nunca é salva em texto puro: guardamos apenas o hash
    senha_hash = generate_password_hash(senha)

    conexao = conectar_banco()

    try:
        conexao.execute("""
            INSERT INTO usuarios (nome, email, senha)
            VALUES (?, ?, ?)
        """, (nome, email, senha_hash))
        conexao.commit()
    except sqlite3.IntegrityError:
        # E-mail já cadastrado (restrição UNIQUE)
        return jsonify({"Aviso": "E-mail já cadastrado"}), 409
    finally:
        conexao.close()

    return jsonify({"Aviso": "Usuário cadastrado com sucesso"}), 201

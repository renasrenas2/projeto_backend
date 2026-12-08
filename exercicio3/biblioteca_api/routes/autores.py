import sqlite3

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required

from database import conectar_banco

autores_bp = Blueprint("autores", __name__)


def validar_autor(dados):
    """Devolve uma mensagem de erro, ou None se os dados estiverem ok."""
    if not dados:
        return "Envie os dados em formato JSON."

    nome = dados.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        return "O campo nome é obrigatório."

    return None


# ----------------------------------------------------------
# GET /autores  (público) - lista autores
# ----------------------------------------------------------
@autores_bp.route("/autores", methods=["GET"])
def listar_autores():
    conexao = conectar_banco()
    try:
        autores = conexao.execute("SELECT * FROM autores ORDER BY id").fetchall()
    finally:
        conexao.close()

    return jsonify([dict(autor) for autor in autores]), 200


# ----------------------------------------------------------
# GET /autores/<id>  (público) - busca um autor
# ----------------------------------------------------------
@autores_bp.route("/autores/<int:id>", methods=["GET"])
def buscar_autor(id):
    conexao = conectar_banco()
    try:
        autor = conexao.execute("SELECT * FROM autores WHERE id = ?", (id,)).fetchone()
    finally:
        conexao.close()

    if autor is None:
        return jsonify({"erro": "Autor não encontrado."}), 404

    return jsonify(dict(autor)), 200


# ----------------------------------------------------------
# POST /autores  (autenticado) - cadastra autor
# ----------------------------------------------------------
@autores_bp.route("/autores", methods=["POST"])
@jwt_required()
def cadastrar_autor():
    dados = request.get_json(silent=True)

    erro = validar_autor(dados)
    if erro:
        return jsonify({"erro": erro}), 400

    nome = dados["nome"].strip()
    nacionalidade = dados.get("nacionalidade")

    conexao = conectar_banco()
    try:
        cursor = conexao.execute(
            "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)",
            (nome, nacionalidade)
        )
        conexao.commit()
        novo_id = cursor.lastrowid
    except sqlite3.Error:
        conexao.rollback()
        return jsonify({"erro": "Não foi possível cadastrar o autor."}), 500
    finally:
        conexao.close()

    return jsonify({
        "mensagem": "Autor cadastrado com sucesso!",
        "autor": {"id": novo_id, "nome": nome, "nacionalidade": nacionalidade}
    }), 201


# ----------------------------------------------------------
# PUT /autores/<id>  (autenticado) - atualiza autor
# ----------------------------------------------------------
@autores_bp.route("/autores/<int:id>", methods=["PUT"])
@jwt_required()
def atualizar_autor(id):
    dados = request.get_json(silent=True)

    erro = validar_autor(dados)
    if erro:
        return jsonify({"erro": erro}), 400

    nome = dados["nome"].strip()
    nacionalidade = dados.get("nacionalidade")

    conexao = conectar_banco()
    try:
        resultado = conexao.execute(
            "UPDATE autores SET nome = ?, nacionalidade = ? WHERE id = ?",
            (nome, nacionalidade, id)
        )
        conexao.commit()
    except sqlite3.Error:
        conexao.rollback()
        return jsonify({"erro": "Não foi possível atualizar o autor."}), 500
    finally:
        conexao.close()

    # rowcount = quantas linhas o UPDATE alterou. 0 = id não existe
    if resultado.rowcount == 0:
        return jsonify({"erro": "Autor não encontrado."}), 404

    return jsonify({
        "mensagem": "Autor atualizado com sucesso!",
        "autor": {"id": id, "nome": nome, "nacionalidade": nacionalidade}
    }), 200


# ----------------------------------------------------------
# DELETE /autores/<id>  (autenticado) - exclui autor
# ----------------------------------------------------------
@autores_bp.route("/autores/<int:id>", methods=["DELETE"])
@jwt_required()
def excluir_autor(id):
    conexao = conectar_banco()
    try:
        resultado = conexao.execute("DELETE FROM autores WHERE id = ?", (id,))
        conexao.commit()
    except sqlite3.IntegrityError:
        # A FOREIGN KEY impede apagar um autor que ainda tem livros
        conexao.rollback()
        return jsonify({"erro": "Não é possível excluir: o autor possui livros cadastrados."}), 409
    except sqlite3.Error:
        conexao.rollback()
        return jsonify({"erro": "Não foi possível excluir o autor."}), 500
    finally:
        conexao.close()

    if resultado.rowcount == 0:
        return jsonify({"erro": "Autor não encontrado."}), 404

    return jsonify({"mensagem": "Autor excluído com sucesso!"}), 200

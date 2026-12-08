import sqlite3

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required

from database import conectar_banco

livros_bp = Blueprint("livros", __name__)


def validar_livro(dados, conexao):
    """Confere os dados do livro. Devolve uma mensagem de erro, ou None se estiver tudo ok."""
    if not dados:
        return "Envie os dados em formato JSON."

    titulo = dados.get("titulo")
    ano = dados.get("ano")
    autor_id = dados.get("autor_id")

    # Título não pode faltar nem ser só espaços
    if not isinstance(titulo, str) or not titulo.strip():
        return "O campo titulo é obrigatório e não pode ficar vazio."

    # Ano é opcional, mas se vier precisa ser número inteiro
    if ano is not None and (not isinstance(ano, int) or isinstance(ano, bool)):
        return "O campo ano deve ser um número inteiro."

    if autor_id is None or not isinstance(autor_id, int) or isinstance(autor_id, bool):
        return "O campo autor_id é obrigatório e deve ser um número inteiro."

    # O autor precisa existir na tabela autores
    autor = conexao.execute("SELECT id FROM autores WHERE id = ?", (autor_id,)).fetchone()
    if autor is None:
        return "autor_id informado não existe."

    return None


# ----------------------------------------------------------
# GET /livros  (público) - lista livros com o nome do autor
# ----------------------------------------------------------
@livros_bp.route("/livros", methods=["GET"])
def listar_livros():
    conexao = conectar_banco()
    try:
        livros = conexao.execute("""
            SELECT livros.id, livros.titulo, livros.ano, livros.autor_id,
                   autores.nome AS autor
            FROM livros
            LEFT JOIN autores ON livros.autor_id = autores.id
            ORDER BY livros.id
        """).fetchall()
    finally:
        conexao.close()

    return jsonify([dict(livro) for livro in livros]), 200


# ----------------------------------------------------------
# GET /livros/<id>  (público) - busca um livro
# ----------------------------------------------------------
@livros_bp.route("/livros/<int:id>", methods=["GET"])
def buscar_livro(id):
    conexao = conectar_banco()
    try:
        livro = conexao.execute("""
            SELECT livros.id, livros.titulo, livros.ano, livros.autor_id,
                   autores.nome AS autor
            FROM livros
            LEFT JOIN autores ON livros.autor_id = autores.id
            WHERE livros.id = ?
        """, (id,)).fetchone()
    finally:
        conexao.close()

    if livro is None:
        return jsonify({"erro": "Livro não encontrado."}), 404

    return jsonify(dict(livro)), 200


# ----------------------------------------------------------
# POST /livros  (autenticado) - cadastra livro
# ----------------------------------------------------------
@livros_bp.route("/livros", methods=["POST"])
@jwt_required()
def cadastrar_livro():
    dados = request.get_json(silent=True)

    conexao = conectar_banco()
    try:
        erro = validar_livro(dados, conexao)
        if erro:
            return jsonify({"erro": erro}), 400

        titulo = dados["titulo"].strip()
        ano = dados.get("ano")
        autor_id = dados["autor_id"]

        cursor = conexao.execute(
            "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)",
            (titulo, ano, autor_id)
        )
        conexao.commit()
        novo_id = cursor.lastrowid
    except sqlite3.Error:
        conexao.rollback()  # desfaz o que ficou pela metade
        return jsonify({"erro": "Não foi possível cadastrar o livro."}), 500
    finally:
        conexao.close()     # roda SEMPRE: com sucesso, com erro ou com return

    return jsonify({
        "mensagem": "Livro cadastrado com sucesso!",
        "livro": {"id": novo_id, "titulo": titulo, "ano": ano, "autor_id": autor_id}
    }), 201


# ----------------------------------------------------------
# PUT /livros/<id>  (autenticado) - atualiza livro
# ----------------------------------------------------------
@livros_bp.route("/livros/<int:id>", methods=["PUT"])
@jwt_required()
def atualizar_livro(id):
    dados = request.get_json(silent=True)

    conexao = conectar_banco()
    try:
        # Primeiro confere se o livro existe (404), depois valida os dados (400)
        existe = conexao.execute("SELECT id FROM livros WHERE id = ?", (id,)).fetchone()
        if existe is None:
            return jsonify({"erro": "Livro não encontrado."}), 404

        erro = validar_livro(dados, conexao)
        if erro:
            return jsonify({"erro": erro}), 400

        titulo = dados["titulo"].strip()
        ano = dados.get("ano")
        autor_id = dados["autor_id"]

        conexao.execute(
            "UPDATE livros SET titulo = ?, ano = ?, autor_id = ? WHERE id = ?",
            (titulo, ano, autor_id, id)
        )
        conexao.commit()
    except sqlite3.Error:
        conexao.rollback()
        return jsonify({"erro": "Não foi possível atualizar o livro."}), 500
    finally:
        conexao.close()

    return jsonify({
        "mensagem": "Livro atualizado com sucesso!",
        "livro": {"id": id, "titulo": titulo, "ano": ano, "autor_id": autor_id}
    }), 200


# ----------------------------------------------------------
# DELETE /livros/<id>  (autenticado) - exclui livro
# ----------------------------------------------------------
@livros_bp.route("/livros/<int:id>", methods=["DELETE"])
@jwt_required()
def excluir_livro(id):
    conexao = conectar_banco()
    try:
        resultado = conexao.execute("DELETE FROM livros WHERE id = ?", (id,))
        conexao.commit()
    except sqlite3.Error:
        conexao.rollback()
        return jsonify({"erro": "Não foi possível excluir o livro."}), 500
    finally:
        conexao.close()

    if resultado.rowcount == 0:
        return jsonify({"erro": "Livro não encontrado."}), 404

    return jsonify({"mensagem": "Livro excluído com sucesso!"}), 200

import sqlite3

from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

from database import conectar_banco

auth_bp = Blueprint("auth", __name__)

PERFIS_VALIDOS = ("usuario", "admin")


# ----------------------------------------------------------
# POST /cadastro  (público) - cadastra usuário com senha em hash
# ----------------------------------------------------------
@auth_bp.route("/cadastro", methods=["POST"])
def cadastrar_usuario():
    dados = request.get_json(silent=True)  # silent=True: JSON inválido vira None em vez de erro

    if not dados:
        return jsonify({"erro": "Envie os dados em formato JSON."}), 400

    nome = dados.get("nome")
    email = dados.get("email")
    senha = dados.get("senha")
    perfil = dados.get("perfil", "usuario")

    if not nome or not email or not senha:
        return jsonify({"erro": "Os campos nome, email e senha são obrigatórios."}), 400

    if perfil not in PERFIS_VALIDOS:
        return jsonify({"erro": "Perfil inválido. Use 'usuario' ou 'admin'."}), 400

    # Nunca salvamos a senha original: só o hash
    senha_hash = generate_password_hash(senha)

    conexao = conectar_banco()
    try:
        cursor = conexao.execute("""
            INSERT INTO usuarios (nome, email, senha, perfil)
            VALUES (?, ?, ?, ?)
        """, (nome, email, senha_hash, perfil))
        conexao.commit()
        novo_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        # email UNIQUE: já existe um usuário com esse e-mail
        conexao.rollback()
        return jsonify({"erro": "E-mail já cadastrado."}), 409
    except sqlite3.Error:
        conexao.rollback()
        return jsonify({"erro": "Não foi possível cadastrar o usuário."}), 500
    finally:
        conexao.close()

    # A resposta NÃO devolve a senha (nem o hash)
    return jsonify({
        "mensagem": "Usuário cadastrado com sucesso!",
        "usuario": {"id": novo_id, "nome": nome, "email": email, "perfil": perfil}
    }), 201


# ----------------------------------------------------------
# POST /login  (público) - confere a senha e devolve o token JWT
# ----------------------------------------------------------
@auth_bp.route("/login", methods=["POST"])
def login():
    dados = request.get_json(silent=True)

    if not dados:
        return jsonify({"erro": "Envie os dados em formato JSON."}), 400

    email = dados.get("email")
    senha = dados.get("senha")

    if not email or not senha:
        return jsonify({"erro": "Informe e-mail e senha."}), 400

    conexao = conectar_banco()
    try:
        usuario = conexao.execute(
            "SELECT * FROM usuarios WHERE email = ?", (email,)
        ).fetchone()
    except sqlite3.Error:
        return jsonify({"erro": "Não foi possível realizar o login."}), 500
    finally:
        conexao.close()

    # Mesma mensagem para e-mail inexistente e senha errada:
    # assim ninguém descobre quais e-mails estão cadastrados
    if usuario is None or not check_password_hash(usuario["senha"], senha):
        return jsonify({"erro": "E-mail ou senha inválidos."}), 401

    # identity precisa ser string; guardamos o id do usuário
    token = create_access_token(
        identity=str(usuario["id"]),
        additional_claims={"perfil": usuario["perfil"]}
    )

    return jsonify({
        "mensagem": "Login realizado com sucesso!",
        "token": token
    }), 200


# ----------------------------------------------------------
# GET /meu-acesso  (autenticado) - mostra quem é o dono do token
# ----------------------------------------------------------
@auth_bp.route("/meu-acesso", methods=["GET"])
@jwt_required()
def meu_acesso():
    usuario_id = get_jwt_identity()  # o mesmo valor passado em identity= no login

    conexao = conectar_banco()
    try:
        usuario = conexao.execute(
            "SELECT id, nome, email, perfil FROM usuarios WHERE id = ?", (usuario_id,)
        ).fetchone()
    finally:
        conexao.close()

    if usuario is None:
        return jsonify({"erro": "Usuário não encontrado."}), 404

    return jsonify({
        "mensagem": "Acesso autorizado!",
        "usuario": dict(usuario)  # sem a coluna senha
    }), 200


# ----------------------------------------------------------
# GET /administracao  (só perfil admin) - exemplo de autorização (401 x 403)
# ----------------------------------------------------------
@auth_bp.route("/administracao", methods=["GET"])
@jwt_required()
def administracao():
    usuario_id = get_jwt_identity()

    conexao = conectar_banco()
    try:
        usuario = conexao.execute(
            "SELECT perfil FROM usuarios WHERE id = ?", (usuario_id,)
        ).fetchone()
    finally:
        conexao.close()

    if usuario is None:
        return jsonify({"erro": "Usuário não encontrado."}), 404

    if usuario["perfil"] != "admin":
        # 403: está autenticado, mas não tem permissão
        return jsonify({"erro": "Acesso negado. Área exclusiva para administradores."}), 403

    return jsonify({"mensagem": "Bem-vindo à área administrativa!"}), 200

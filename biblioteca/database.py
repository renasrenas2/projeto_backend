import os
import sqlite3

# Caminho do banco ao lado deste arquivo: funciona de qualquer pasta onde o app for executado
CAMINHO_BANCO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "biblioteca.db")


def conectar_banco():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.row_factory = sqlite3.Row  # acessar colunas pelo nome
    conexao.execute("PRAGMA foreign_keys = ON")  # ativa chaves estrangeiras
    return conexao


def criar_tabelas():
    conexao = conectar_banco()

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS autores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            nacionalidade TEXT
        )
    """)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS livros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            ano INTEGER,
            autorid INTEGER,
            FOREIGN KEY (autorid)
                REFERENCES autores(id)
        )
    """)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            senha TEXT NOT NULL,
            perfil TEXT DEFAULT 'usuario'
        )
    """)

    conexao.commit()
    conexao.close()

    print("Banco de Dados conectado e tabelas criadas")


if __name__ == "__main__":
    criar_tabelas()

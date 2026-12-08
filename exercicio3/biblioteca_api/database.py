import os
import sqlite3

# O banco fica ao lado deste arquivo, não importa de qual pasta o app for executado
CAMINHO_BANCO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "biblioteca.db")


def conectar_banco():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.row_factory = sqlite3.Row            # acessar colunas pelo nome: linha["titulo"]
    conexao.execute("PRAGMA foreign_keys = ON")  # SQLite só respeita FOREIGN KEY com isso ligado
    return conexao


def criar_tabelas():
    conexao = conectar_banco()

    try:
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
                autor_id INTEGER NOT NULL,
                FOREIGN KEY (autor_id) REFERENCES autores(id)
            )
        """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                senha TEXT NOT NULL,
                perfil TEXT NOT NULL DEFAULT 'usuario'
                    CHECK (perfil IN ('usuario', 'admin'))
            )
        """)

        conexao.commit()
    except sqlite3.Error:
        conexao.rollback()
        raise
    finally:
        conexao.close()


def popular_banco():
    """Insere autores e livros de exemplo (só se as tabelas estiverem vazias)."""
    conexao = conectar_banco()

    try:
        total = conexao.execute("SELECT COUNT(*) FROM autores").fetchone()[0]
        if total == 0:
            autores = [
                ("Machado de Assis", "Brasileira"),
                ("Clarice Lispector", "Brasileira"),
                ("George Orwell", "Britânica"),
            ]
            conexao.executemany(
                "INSERT INTO autores (nome, nacionalidade) VALUES (?, ?)", autores
            )

            livros = [
                ("Dom Casmurro", 1899, 1),
                ("A Hora da Estrela", 1977, 2),
                ("1984", 1949, 3),
            ]
            conexao.executemany(
                "INSERT INTO livros (titulo, ano, autor_id) VALUES (?, ?, ?)", livros
            )

        conexao.commit()
    except sqlite3.Error:
        conexao.rollback()
        raise
    finally:
        conexao.close()


if __name__ == "__main__":
    criar_tabelas()
    popular_banco()
    print("Banco de dados criado e populado com sucesso!")

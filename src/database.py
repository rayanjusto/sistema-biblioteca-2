import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "biblioteca.db"


class Database:
    """Camada de acesso ao banco SQLite."""

    def __init__(self, caminho=DB_PATH):
        self.conn = sqlite3.connect(caminho)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._criar_tabelas()

    def _criar_tabelas(self):
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS livros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            autor TEXT NOT NULL,
            ano INTEGER
        );
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT
        );
        CREATE TABLE IF NOT EXISTS emprestimos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            livro_id INTEGER NOT NULL REFERENCES livros(id),
            usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
            data_emprestimo TEXT NOT NULL DEFAULT (date('now')),
            data_devolucao TEXT
        );
        """)
        self.conn.commit()

    # ---------- Livros ----------
    def adicionar_livro(self, titulo, autor, ano):
        self.conn.execute(
            "INSERT INTO livros (titulo, autor, ano) VALUES (?, ?, ?)",
            (titulo, autor, ano),
        )
        self.conn.commit()

    def listar_livros(self):
        return self.conn.execute("""
            SELECT l.id, l.titulo, l.autor, l.ano,
                   CASE WHEN EXISTS (
                       SELECT 1 FROM emprestimos e
                       WHERE e.livro_id = l.id AND e.data_devolucao IS NULL
                   ) THEN 'Emprestado' ELSE 'Disponível' END AS status
            FROM livros l ORDER BY l.titulo
        """).fetchall()

    def listar_livros_disponiveis(self):
        return [l for l in self.listar_livros() if l["status"] == "Disponível"]

    def remover_livro(self, livro_id):
        self.conn.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
        self.conn.commit()

    # ---------- Usuários ----------
    def adicionar_usuario(self, nome, email):
        self.conn.execute(
            "INSERT INTO usuarios (nome, email) VALUES (?, ?)", (nome, email)
        )
        self.conn.commit()

    def listar_usuarios(self):
        return self.conn.execute(
            "SELECT id, nome, email FROM usuarios ORDER BY nome"
        ).fetchall()

    def remover_usuario(self, usuario_id):
        self.conn.execute("DELETE FROM usuarios WHERE id = ?", (usuario_id,))
        self.conn.commit()

    # ---------- Empréstimos ----------
    def emprestar(self, livro_id, usuario_id):
        self.conn.execute(
            "INSERT INTO emprestimos (livro_id, usuario_id) VALUES (?, ?)",
            (livro_id, usuario_id),
        )
        self.conn.commit()

    def devolver(self, emprestimo_id):
        self.conn.execute(
            "UPDATE emprestimos SET data_devolucao = date('now') WHERE id = ?",
            (emprestimo_id,),
        )
        self.conn.commit()

    def listar_emprestimos_ativos(self):
        return self.conn.execute("""
            SELECT e.id, l.titulo, u.nome, e.data_emprestimo
            FROM emprestimos e
            JOIN livros l ON l.id = e.livro_id
            JOIN usuarios u ON u.id = e.usuario_id
            WHERE e.data_devolucao IS NULL
            ORDER BY e.data_emprestimo DESC
        """).fetchall()

    def fechar(self):
        self.conn.close()
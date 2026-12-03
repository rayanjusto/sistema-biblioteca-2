import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

from database import Database


class Interface(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Biblioteca")
        self.geometry("760x500")
        self.db = Database()

        abas = ttk.Notebook(self)
        abas.pack(fill="both", expand=True, padx=8, pady=8)

        self.aba_livros = ttk.Frame(abas)
        self.aba_usuarios = ttk.Frame(abas)
        self.aba_emprestimos = ttk.Frame(abas)
        abas.add(self.aba_livros, text="Livros")
        abas.add(self.aba_usuarios, text="Usuários")
        abas.add(self.aba_emprestimos, text="Empréstimos")

        self._montar_livros()
        self._montar_usuarios()
        self._montar_emprestimos()
        self.atualizar_tudo()

        self.protocol("WM_DELETE_WINDOW", self._fechar)

    # ---------- utilidades ----------
    def _tabela(self, pai, colunas):
        """colunas: lista de (id, titulo, largura)."""
        tree = ttk.Treeview(
            pai, columns=[c[0] for c in colunas], show="headings", height=10
        )
        for cid, titulo, largura in colunas:
            tree.heading(cid, text=titulo)
            tree.column(cid, width=largura)
        tree.pack(fill="both", expand=True, padx=8, pady=8)
        return tree

    def _campo(self, pai, rotulo, coluna):
        ttk.Label(pai, text=rotulo).grid(row=0, column=coluna * 2, padx=4)
        entrada = ttk.Entry(pai, width=22)
        entrada.grid(row=0, column=coluna * 2 + 1, padx=4)
        return entrada

    def _selecionado(self, tree, msg):
        sel = tree.selection()
        if not sel:
            messagebox.showwarning("Atenção", msg)
            return None
        return int(sel[0])  # o iid de cada linha é o id do banco

    # ---------- aba Livros ----------
    def _montar_livros(self):
        form = ttk.Frame(self.aba_livros)
        form.pack(fill="x", padx=8, pady=8)
        self.e_titulo = self._campo(form, "Título", 0)
        self.e_autor = self._campo(form, "Autor", 1)
        self.e_ano = self._campo(form, "Ano", 2)
        self.e_ano.config(width=8)
        ttk.Button(form, text="Cadastrar", command=self.cadastrar_livro).grid(
            row=0, column=6, padx=6
        )

        self.tree_livros = self._tabela(
            self.aba_livros,
            [("id", "ID", 40), ("titulo", "Título", 260), ("autor", "Autor", 180),
             ("ano", "Ano", 60), ("status", "Status", 110)],
        )
        ttk.Button(
            self.aba_livros, text="Remover selecionado", command=self.remover_livro
        ).pack(pady=(0, 8))

    def cadastrar_livro(self):
        titulo = self.e_titulo.get().strip()
        autor = self.e_autor.get().strip()
        ano = self.e_ano.get().strip()
        if not titulo or not autor:
            messagebox.showwarning("Atenção", "Preencha título e autor.")
            return
        if ano and not ano.isdigit():
            messagebox.showwarning("Atenção", "O ano deve ser um número.")
            return
        self.db.adicionar_livro(titulo, autor, int(ano) if ano else None)
        for e in (self.e_titulo, self.e_autor, self.e_ano):
            e.delete(0, tk.END)
        self.atualizar_tudo()

    def remover_livro(self):
        livro_id = self._selecionado(self.tree_livros, "Selecione um livro.")
        if livro_id is None:
            return
        try:
            self.db.remover_livro(livro_id)
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro", "Este livro possui empréstimos registrados.")
        self.atualizar_tudo()

    # ---------- aba Usuários ----------
    def _montar_usuarios(self):
        form = ttk.Frame(self.aba_usuarios)
        form.pack(fill="x", padx=8, pady=8)
        self.e_nome = self._campo(form, "Nome", 0)
        self.e_email = self._campo(form, "E-mail", 1)
        ttk.Button(form, text="Cadastrar", command=self.cadastrar_usuario).grid(
            row=0, column=4, padx=6
        )

        self.tree_usuarios = self._tabela(
            self.aba_usuarios,
            [("id", "ID", 40), ("nome", "Nome", 260), ("email", "E-mail", 260)],
        )
        ttk.Button(
            self.aba_usuarios, text="Remover selecionado", command=self.remover_usuario
        ).pack(pady=(0, 8))

    def cadastrar_usuario(self):
        nome = self.e_nome.get().strip()
        if not nome:
            messagebox.showwarning("Atenção", "Preencha o nome.")
            return
        self.db.adicionar_usuario(nome, self.e_email.get().strip())
        self.e_nome.delete(0, tk.END)
        self.e_email.delete(0, tk.END)
        self.atualizar_tudo()

    def remover_usuario(self):
        usuario_id = self._selecionado(self.tree_usuarios, "Selecione um usuário.")
        if usuario_id is None:
            return
        try:
            self.db.remover_usuario(usuario_id)
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro", "Este usuário possui empréstimos registrados.")
        self.atualizar_tudo()

    # ---------- aba Empréstimos ----------
    def _montar_emprestimos(self):
        form = ttk.Frame(self.aba_emprestimos)
        form.pack(fill="x", padx=8, pady=8)
        ttk.Label(form, text="Livro").grid(row=0, column=0, padx=4)
        self.cb_livro = ttk.Combobox(form, state="readonly", width=30)
        self.cb_livro.grid(row=0, column=1, padx=4)
        ttk.Label(form, text="Usuário").grid(row=0, column=2, padx=4)
        self.cb_usuario = ttk.Combobox(form, state="readonly", width=24)
        self.cb_usuario.grid(row=0, column=3, padx=4)
        ttk.Button(form, text="Emprestar", command=self.emprestar).grid(
            row=0, column=4, padx=6
        )

        self.tree_emprestimos = self._tabela(
            self.aba_emprestimos,
            [("id", "ID", 40), ("livro", "Livro", 260), ("usuario", "Usuário", 200),
             ("data", "Data", 100)],
        )
        ttk.Button(
            self.aba_emprestimos, text="Registrar devolução", command=self.devolver
        ).pack(pady=(0, 8))

    def emprestar(self):
        i_livro = self.cb_livro.current()
        i_usuario = self.cb_usuario.current()
        if i_livro < 0 or i_usuario < 0:
            messagebox.showwarning("Atenção", "Escolha um livro e um usuário.")
            return
        self.db.emprestar(self._ids_livros[i_livro], self._ids_usuarios[i_usuario])
        self.atualizar_tudo()

    def devolver(self):
        emp_id = self._selecionado(
            self.tree_emprestimos, "Selecione um empréstimo."
        )
        if emp_id is None:
            return
        self.db.devolver(emp_id)
        self.atualizar_tudo()

    # ---------- atualização ----------
    def atualizar_tudo(self):
        for tree in (self.tree_livros, self.tree_usuarios, self.tree_emprestimos):
            tree.delete(*tree.get_children())

        for l in self.db.listar_livros():
            self.tree_livros.insert(
                "", tk.END, iid=l["id"],
                values=(l["id"], l["titulo"], l["autor"], l["ano"] or "", l["status"]),
            )
        usuarios = self.db.listar_usuarios()
        for u in usuarios:
            self.tree_usuarios.insert(
                "", tk.END, iid=u["id"], values=(u["id"], u["nome"], u["email"] or "")
            )
        for e in self.db.listar_emprestimos_ativos():
            self.tree_emprestimos.insert(
                "", tk.END, iid=e["id"],
                values=(e["id"], e["titulo"], e["nome"], e["data_emprestimo"]),
            )

        disponiveis = self.db.listar_livros_disponiveis()
        self._ids_livros = [l["id"] for l in disponiveis]
        self.cb_livro["values"] = [l["titulo"] for l in disponiveis]
        self.cb_livro.set("")
        self._ids_usuarios = [u["id"] for u in usuarios]
        self.cb_usuario["values"] = [u["nome"] for u in usuarios]
        self.cb_usuario.set("")

    def _fechar(self):
        self.db.fechar()
        self.destroy()
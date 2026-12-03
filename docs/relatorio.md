# 1. Título
Sistema de Biblioteca

# 2. Descrição
<!-- O que o sistema faz, em 1 ou 2 parágrafos. -->
Sistema desktop para gerenciar o acervo de uma biblioteca: cadastro de livros e usuários,
registro de empréstimos e devoluções, com os dados salvos em banco de dados.

# 3. Justificativa
<!-- Qual problema resolve? Quem usa? Por que o controle manual é ruim? -->
Bibliotecas pequenas costumam controlar o acervo em papel ou planilhas, o que gera perda de
informação e dificulta saber quais livros estão emprestados. O sistema centraliza esses dados.

# 4. Bibliotecas utilizadas
| Biblioteca | Para que foi usada |
|------------|--------------------|
| tkinter    | Interface gráfica (janelas, tabelas, formulários) |
| sqlite3    | Persistência dos dados em banco SQLite |
| pathlib    | Localização do arquivo do banco |

Todas fazem parte da biblioteca padrão do Python, sem instalação extra.

# 5. Base de dados
SGBD: **SQLite** (arquivo `biblioteca.db`, sem servidor, ideal para projeto acadêmico).

| Tabela | Campos principais |
|--------|-------------------|
| livros | id (PK), titulo, autor, ano |
| usuarios | id (PK), nome, email |
| emprestimos | id (PK), livro_id (FK), usuario_id (FK), data_emprestimo, data_devolucao |

Relacionamentos: um usuário pode ter vários empréstimos; um livro pode ter vários empréstimos
ao longo do tempo (apenas um ativo por vez).

<!-- Opcional: insira print do banco aberto no DB Browser for SQLite. -->

# 6. Interface gráfica
A interface tem três abas:
- **Livros:** formulário de cadastro, tabela com status (Disponível/Emprestado) e botão de remover.
- **Usuários:** formulário de cadastro, tabela e botão de remover.
- **Empréstimos:** escolha de livro e usuário, tabela de empréstimos ativos e botão de devolução.

# 7. Distribuição das tarefas
| Integrante | Responsabilidades |
|------------|-------------------|
| Nome 1 | Ex.: banco de dados (`database.py`) |
| Nome 2 | Ex.: interface gráfica (`interface.py`) |
| Nome 3 | Ex.: classes do domínio e diagrama |
| Nome 4 | Ex.: relatório, README e testes |

# 8. Evidências
**Tela de livros**
![Livros](evidencias/01_livros.png)

**Tela de usuários**
![Usuários](evidencias/02_usuarios.png)

**Tela de empréstimos**
![Empréstimos](evidencias/03_emprestimos.png)

**Banco de dados com registros**
![Banco](evidencias/04_banco.png)

**Histórico de commits no GitHub**
![Commits](evidencias/05_commits.png)
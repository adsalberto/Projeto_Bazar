# banco.py
# ==============================================================================
# CAMADA DE DADOS E PERSISTÊNCIA (SQLite)
# ==============================================================================
# Conceitos para Apresentação ao Docente:
# 1. Evolução de Schema (Migrations): Adição do campo 'parcelas' na tabela de vendas.
# 2. Transações SQL: Registro de vendas de múltiplos produtos em lote garantindo
#    a consistência do estoque (status = 'Vendido').
# ==============================================================================

import hashlib
import os
import sqlite3

NOME_BANCO = "bazar.db"

PBKDF2_ITERATIONS = 200000


def _hash_senha(senha: str) -> str:
    """Gera um hash seguro a partir da senha do usuário."""
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"{digest.hex()}:{salt.hex()}"


def _verificar_senha(senha: str, senha_armazenada: str) -> bool:
    """Valida uma senha em comparação com o valor armazenado no banco."""
    if not senha_armazenada:
        return False

    if ":" not in senha_armazenada:
        return senha == senha_armazenada

    digest_hex, salt_hex = senha_armazenada.split(":", 1)
    salt = bytes.fromhex(salt_hex)
    digest = hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return digest.hex() == digest_hex

def conectar():
    """Abre e retorna uma conexão com o banco de dados SQLite local."""
    return sqlite3.connect(NOME_BANCO)

def inicializar_banco():
    """
    Cria e/ou atualiza a estrutura de tabelas relacionais do sistema.
    Aplica migrações automáticas para manter dados existentes sem erros.
    """
    conn = conectar()
    cursor = conn.cursor()

    # Tabela de Usuários
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            senha TEXT NOT NULL,
            nome TEXT NOT NULL,
            cargo TEXT NOT NULL DEFAULT 'Vendedor'
        )
    """)

    # Tabela de Configurações Gerais
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS configuracoes (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            nome_bazar TEXT NOT NULL DEFAULT 'Bazar Comunitário',
            caminho_logo TEXT DEFAULT '',
            meta_arrecadacao REAL NOT NULL DEFAULT 2000.00
        )
    """)

    # Migração: Adiciona coluna meta_arrecadacao caso o banco seja de versão antiga
    cursor.execute("PRAGMA table_info(configuracoes)")
    cols_config = [c[1] for c in cursor.fetchall()]
    if 'meta_arrecadacao' not in cols_config:
        cursor.execute("ALTER TABLE configuracoes ADD COLUMN meta_arrecadacao REAL NOT NULL DEFAULT 2000.00")

    # Tabela de Produtos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            preco_base REAL NOT NULL,
            categoria TEXT NOT NULL,
            tipo TEXT NOT NULL,
            tamanho TEXT,
            conservacao TEXT,
            doador TEXT,
            status TEXT NOT NULL DEFAULT 'Disponível',
            desconto_percentual REAL NOT NULL DEFAULT 20.0
        )
    """)

    # Migração: mantém o desconto padrão de 20% para roupas usadas já cadastradas.
    cursor.execute("PRAGMA table_info(produtos)")
    cols_produtos = [c[1] for c in cursor.fetchall()]
    if 'desconto_percentual' not in cols_produtos:
        cursor.execute("ALTER TABLE produtos ADD COLUMN desconto_percentual REAL NOT NULL DEFAULT 20.0")

    # Tabela de Vendas (Com suporte a parcelamento)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            produto_id INTEGER NOT NULL,
            valor_final REAL NOT NULL,
            comprador TEXT NOT NULL,
            forma_pagamento TEXT NOT NULL,
            parcelas INTEGER NOT NULL DEFAULT 1,
            vendedor_id INTEGER NOT NULL,
            data_venda DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (produto_id) REFERENCES produtos (id),
            FOREIGN KEY (vendedor_id) REFERENCES usuarios (id)
        )
    """)

    # Migração: Adiciona coluna parcelas caso o banco seja antigo
    cursor.execute("PRAGMA table_info(vendas)")
    cols_vendas = [c[1] for c in cursor.fetchall()]
    if 'parcelas' not in cols_vendas:
        cursor.execute("ALTER TABLE vendas ADD COLUMN parcelas INTEGER NOT NULL DEFAULT 1")

    # Carga Inicial: Cria usuário Administrador caso não exista
    cursor.execute("SELECT id, usuario, senha FROM usuarios")
    usuarios_existentes = cursor.fetchall()
    for _, usuario, senha_atual in usuarios_existentes:
        if senha_atual and ":" not in senha_atual:
            cursor.execute(
                "UPDATE usuarios SET senha = ? WHERE usuario = ?",
                (_hash_senha(senha_atual), usuario)
            )

    if not usuarios_existentes:
        cursor.execute(
            "INSERT INTO usuarios (usuario, senha, nome, cargo) VALUES (?, ?, ?, ?)",
            ('admin', _hash_senha('admin123'), 'Administrador Principal', 'Admin')
        )

    # Carga Inicial: Configuração do Bazar
    cursor.execute("SELECT COUNT(*) FROM configuracoes")
    if cursor.fetchone()[0] == 0:
        cursor.execute(
            "INSERT INTO configuracoes (id, nome_bazar, caminho_logo, meta_arrecadacao) VALUES (1, ?, ?, ?)",
            ('Meu Bazar Beneficente', '', 2000.00)
        )

    conn.commit()
    conn.close()

def autenticar_usuario(usuario, senha):
    """Valida as credenciais de acesso no banco de dados."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, usuario, nome, cargo, senha FROM usuarios WHERE usuario = ?",
        (usuario,)
    )
    user = cursor.fetchone()
    conn.close()

    if not user:
        return None

    _, _, _, _, senha_armazenada = user
    if not _verificar_senha(senha, senha_armazenada):
        return None

    return (user[0], user[1], user[2], user[3])


def cadastrar_novo_usuario(usuario, senha, nome, cargo) -> bool:
    """Cadastra um novo funcionário tratando login duplicado."""
    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO usuarios (usuario, senha, nome, cargo) VALUES (?, ?, ?, ?)",
            (usuario, _hash_senha(senha), nome, cargo)
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False

def listar_todos_usuarios():
    """Retorna todos os usuários da equipe."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT id, usuario, nome, cargo FROM usuarios")
    users = cursor.fetchall()
    conn.close()
    return users

def obter_configuracoes():
    """Retorna o nome do bazar, o logo e a meta de arrecadação."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT nome_bazar, caminho_logo, meta_arrecadacao FROM configuracoes WHERE id = 1")
    config = cursor.fetchone()
    conn.close()
    return config if config else ("Meu Bazar Beneficente", "", 2000.00)

def salvar_configuracoes(nome_bazar, caminho_logo, meta_arrecadacao):
    """Atualiza as preferências gerais e a meta financeira do bazar."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE configuracoes SET nome_bazar = ?, caminho_logo = ?, meta_arrecadacao = ? WHERE id = 1",
        (nome_bazar, caminho_logo, meta_arrecadacao)
    )
    conn.commit()
    conn.close()

def salvar_produto(produto) -> int:
    """Insere o objeto produto no banco."""
    conn = conectar()
    cursor = conn.cursor()
    tamanho = getattr(produto, 'tamanho', None)
    conservacao = getattr(produto, 'conservacao', None)
    doador = getattr(produto, 'doador', None)
    desconto_percentual = getattr(produto, 'desconto_percentual', 20.0)

    cursor.execute("""
        INSERT INTO produtos (nome, preco_base, categoria, tipo, tamanho, conservacao, doador, status, desconto_percentual)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        produto.nome, produto.preco_base, produto.categoria, produto.tipo,
        tamanho, conservacao, doador, produto.status, desconto_percentual
    ))
    conn.commit()
    p_id = cursor.lastrowid
    conn.close()
    return p_id

def listar_produtos_disponiveis():
    """Retorna itens com status 'Disponível'."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM produtos WHERE status = 'Disponível'")
    registros = cursor.fetchall()
    conn.close()
    return registros

def registrar_venda_multipla_db(itens_carrinho, comprador: str, forma_pagamento: str, parcelas: int, vendedor_id: int):
    """
    Explicação para o Docente:
    Processa a venda de múltiplos produtos em uma única transação no banco.
    Cada item tem seu status alterado para 'Vendido' e um registro gravado na tabela vendas.
    """
    if not itens_carrinho:
        return

    conn = conectar()
    cursor = conn.cursor()

    try:
        cursor.execute("BEGIN")
        for item in itens_carrinho:
            produto_id = item['id']
            valor_final = item['valor_final']

            produto = cursor.execute(
                "SELECT id FROM produtos WHERE id = ? AND status = 'Disponível'",
                (produto_id,)
            ).fetchone()
            if produto is None:
                raise ValueError(f"Produto {produto_id} não está disponível para venda.")

            cursor.execute("UPDATE produtos SET status = 'Vendido' WHERE id = ?", (produto_id,))
            cursor.execute("""
                INSERT INTO vendas (produto_id, valor_final, comprador, forma_pagamento, parcelas, vendedor_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (produto_id, valor_final, comprador, forma_pagamento, parcelas, vendedor_id))

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def obter_total_vendas() -> float:
    """Soma o valor total arrecadado no banco de dados."""
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT SUM(valor_final) FROM vendas")
    total = cursor.fetchone()[0]
    conn.close()
    return total if total else 0.0

def listar_historico_vendas():
    """
    Explicação para o Docente:
    Utiliza JOIN para trazer os detalhes completos de vendas, produtos e usuários,
    incluindo a quantidade de parcelas utilizada na transação.
    """
    conn = conectar()
    cursor = conn.cursor()
    query = """
        SELECT v.id, p.nome, v.valor_final, v.comprador, v.forma_pagamento, v.parcelas, u.nome, v.data_venda
        FROM vendas v
        JOIN produtos p ON v.produto_id = p.id
        JOIN usuarios u ON v.vendedor_id = u.id
        ORDER BY v.id DESC
    """
    cursor.execute(query)
    historico = cursor.fetchall()
    conn.close()
    return historico
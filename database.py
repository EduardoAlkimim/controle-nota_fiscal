import sqlite3

def init_db():
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS notas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cliente TEXT NOT NULL,
            data_nota TEXT NOT NULL,
            numero_nf TEXT NOT NULL,
            valor_venda REAL NOT NULL,
            custo_medio REAL NOT NULL,
            lucro REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def insert_nota(cliente, data_nota, numero_nf, valor_venda, custo_medio, lucro):
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO notas (cliente, data_nota, numero_nf, valor_venda, custo_medio, lucro) 
        VALUES (?, ?, ?, ?, ?, ?)
    """, (cliente, data_nota, numero_nf, valor_venda, custo_medio, lucro))
    conn.commit()
    conn.close()

def get_todas_notas():
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, cliente, numero_nf, valor_venda, data_nota FROM notas ORDER BY id DESC")
    notas = cursor.fetchall()
    conn.close()
    return notas

def get_nota_por_id(id_nota):
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notas WHERE id = ?", (id_nota,))
    nota = cursor.fetchone()
    conn.close()
    return nota

def get_nota_por_nf(numero_nf):
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM notas WHERE numero_nf = ?", (str(numero_nf),))
    nota = cursor.fetchone()
    conn.close()
    return nota

def delete_nota(id_nota):
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM notas WHERE id = ?", (id_nota,))
    conn.commit()
    conn.close()

def delete_cliente_completo(cliente_nome):
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    cursor.execute("DELETE FROM notas WHERE cliente = ?", (cliente_nome,))
    conn.commit()
    conn.close()

def get_notas_por_cliente(cliente_nome):
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT data_nota, cliente, numero_nf, valor_venda, custo_medio, lucro 
        FROM notas 
        WHERE cliente = ?
    """, (cliente_nome,))
    notas = cursor.fetchall()
    conn.close()
    return notas

def get_clientes_unicos():
    """NOVA: Retorna lista de todas as empresas cadastradas"""
    conn = sqlite3.connect("data.db")
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT cliente FROM notas")
    clientes = [row[0] for row in cursor.fetchall()]
    conn.close()
    return clientes
from database import Database
import hashlib

def create_tables():
    commands = (
        """
        CREATE TABLE IF NOT EXISTS usuarios (
            id SERIAL PRIMARY KEY,
            nome VARCHAR(100) NOT NULL,
            login VARCHAR(50) UNIQUE NOT NULL,
            senha_hash VARCHAR(255) NOT NULL,
            perfil VARCHAR(20) NOT NULL CHECK (perfil IN ('ADM', 'GERENTE', 'OPERADOR'))
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS produtos (
            id SERIAL PRIMARY KEY,
            codigo VARCHAR(50) UNIQUE NOT NULL,
            descricao VARCHAR(255) NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS lotes (
            id SERIAL PRIMARY KEY,
            produto_id INTEGER NOT NULL REFERENCES produtos(id),
            numero_lote VARCHAR(50) NOT NULL,
            validade DATE,
            quantidade_atual INTEGER NOT NULL DEFAULT 0,
            UNIQUE(produto_id, numero_lote)
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS movimentacoes (
            id SERIAL PRIMARY KEY,
            tipo VARCHAR(20) NOT NULL CHECK (tipo IN ('ENTRADA', 'SAIDA', 'AJUSTE')),
            data TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            usuario_id INTEGER REFERENCES usuarios(id),
            nota_fiscal VARCHAR(100),
            fornecedor VARCHAR(100)
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS itens_movimentacao (
            id SERIAL PRIMARY KEY,
            movimentacao_id INTEGER NOT NULL REFERENCES movimentacoes(id),
            lote_id INTEGER NOT NULL REFERENCES lotes(id),
            quantidade INTEGER NOT NULL
        )
        """
    )
    
    try:
        conn = None
        Database.initialize()
        conn = Database.get_connection()
        cur = conn.cursor()
        
        for command in commands:
            cur.execute(command)
            
        # Criar usuário ADM padrão se não existir
        # Senha padrão: admin123
        senha_hash = hashlib.sha256("admin123".encode()).hexdigest()
        cur.execute("SELECT * FROM usuarios WHERE login = 'admin'")
        if cur.fetchone() is None:
            cur.execute(
                "INSERT INTO usuarios (nome, login, senha_hash, perfil) VALUES (%s, %s, %s, %s)",
                ('Administrador', 'admin', senha_hash, 'ADM')
            )
            print("Usuário ADM padrão criado (login: admin, senha: admin123)")
            
        conn.commit()
        cur.close()
        print("Tabelas criadas com sucesso!")
        
    except Exception as e:
        print(f"Erro ao criar tabelas: {e}")
    finally:
        if conn:
            Database.return_connection(conn)
            Database.close_all_connections()

if __name__ == '__main__':
    create_tables()

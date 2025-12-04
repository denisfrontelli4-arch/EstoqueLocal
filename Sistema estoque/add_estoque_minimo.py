from database import Database

def add_estoque_minimo_column():
    try:
        Database.initialize()
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        # Verificar se a coluna já existe
        cursor.execute("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name='produtos' AND column_name='estoque_minimo'
        """)
        
        if cursor.fetchone() is None:
            # Adicionar coluna
            cursor.execute("ALTER TABLE produtos ADD COLUMN estoque_minimo INTEGER DEFAULT 0")
            conn.commit()
            print("Coluna 'estoque_minimo' adicionada com sucesso!")
        else:
            print("Coluna 'estoque_minimo' já existe.")
        
        cursor.close()
        Database.return_connection(conn)
        Database.close_all_connections()
        
    except Exception as e:
        print(f"Erro ao adicionar coluna: {e}")

if __name__ == "__main__":
    add_estoque_minimo_column()

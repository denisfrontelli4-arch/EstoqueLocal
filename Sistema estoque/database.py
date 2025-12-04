import psycopg2
from psycopg2 import pool
import os
from tkinter import messagebox
from dotenv import load_dotenv

# Carrega as variáveis de ambiente do arquivo .env
load_dotenv()

class Database:
    _connection_pool = None

    @staticmethod
    def initialize():
        try:
            Database._connection_pool = psycopg2.pool.SimpleConnectionPool(
                1, 10,
                user=os.getenv('DB_USER'),
                password=os.getenv('DB_PASSWORD'),
                host=os.getenv('DB_HOST'),
                port=os.getenv('DB_PORT'),
                database=os.getenv('DB_NAME')
            )
            print("Conexão com o banco de dados estabelecida com sucesso.")
        except (Exception, psycopg2.DatabaseError) as error:
            print("Erro ao conectar ao PostgreSQL:", repr(error))
            # Em uma aplicação real, poderíamos abrir uma janela de configuração aqui
            # se a conexão falhar.
            raise error

    @staticmethod
    def get_connection():
        if Database._connection_pool:
            return Database._connection_pool.getconn()
        else:
            raise Exception("Pool de conexões não inicializado.")

    @staticmethod
    def return_connection(connection):
        if Database._connection_pool:
            Database._connection_pool.putconn(connection)

    @staticmethod
    def close_all_connections():
        if Database._connection_pool:
            Database._connection_pool.closeall()
            print("Todas as conexões com o banco de dados foram fechadas.")

    @staticmethod
    def execute_query(query, params=None):
        conn = None
        try:
            conn = Database.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            cursor.close()
        except (Exception, psycopg2.DatabaseError) as error:
            print(f"Erro ao executar query: {error}")
            if conn:
                conn.rollback()
            raise error
        finally:
            if conn:
                Database.return_connection(conn)

    @staticmethod
    def fetch_all(query, params=None):
        conn = None
        result = None
        try:
            conn = Database.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            result = cursor.fetchall()
            cursor.close()
        except (Exception, psycopg2.DatabaseError) as error:
            print(f"Erro ao buscar dados: {error}")
            raise error
        finally:
            if conn:
                Database.return_connection(conn)
        return result

    @staticmethod
    def fetch_one(query, params=None):
        conn = None
        result = None
        try:
            conn = Database.get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            result = cursor.fetchone()
            cursor.close()
        except (Exception, psycopg2.DatabaseError) as error:
            print(f"Erro ao buscar dado: {error}")
            raise error
        finally:
            if conn:
                Database.return_connection(conn)
        return result

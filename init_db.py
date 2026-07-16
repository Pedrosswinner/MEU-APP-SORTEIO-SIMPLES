import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'database.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cotas (
            numero INTEGER PRIMARY KEY,
            status TEXT DEFAULT 'disponivel',
            comprador TEXT,
            telefone TEXT
        )
    ''')
    
    cursor.execute("SELECT COUNT(*) FROM cotas")
    if cursor.fetchone()[0] == 0:
        print("Populando o banco de dados com 600 cotas...")
        cotas = [(i, 'disponivel', None, None) for i in range(1, 601)]
        cursor.executemany("INSERT INTO cotas VALUES (?, ?, ?, ?)", cotas)
        conn.commit()
        print("600 cotas geradas com sucesso!")
    else:
        print("O banco de dados já possui cotas cadastradas.")
        
    conn.close()


if __name__ == '__main__':
    init_db()

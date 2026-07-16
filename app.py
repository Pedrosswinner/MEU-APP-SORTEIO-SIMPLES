from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os
from init_db import init_db

app = Flask(__name__)
app.secret_key = 'sorteio-chave-secreta-super-segura'

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'database.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def ensure_database():
    if not os.path.exists(DB_PATH):
        init_db()
    else:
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
        conn.commit()
        conn.close()


ensure_database()


@app.route('/')
def public_view():
    conn = get_db_connection()
    cotas = conn.execute('SELECT * FROM cotas ORDER BY numero').fetchall()
    conn.close()
    
    total = len(cotas)
    vendidas = sum(1 for c in cotas if c['status'] == 'vendido')
    disponiveis = total - vendidas
    
    return render_template('public.html', cotas=cotas, total=total, vendidas=vendidas, disponiveis=disponiveis)


@app.route('/admin', methods=['GET', 'POST'])
def admin_view():
    senha_acesso = request.args.get('senha')
    if senha_acesso != 'admin123':
        return "Acesso não autorizado! Use o link correto com a senha de acesso (ex: /admin?senha=suasenha).", 403
    
    conn = get_db_connection()
    
    if request.method == 'POST':
        numero = request.form.get('numero')
        novo_status = request.form.get('status')
        comprador = request.form.get('comprador', '')
        telefone = request.form.get('telefone', '')
        
        conn.execute(
            'UPDATE cotas SET status = ?, comprador = ?, telefone = ? WHERE numero = ?',
            (novo_status, comprador, telefone, numero)
        )
        conn.commit()
        conn.close()
        return redirect(url_for('admin_view', senha=senha_acesso))
        
    cotas = conn.execute('SELECT * FROM cotas ORDER BY numero').fetchall()
    conn.close()
    return render_template('admin.html', cotas=cotas, senha=senha_acesso)


if __name__ == '__main__':
    app.run(debug=True)

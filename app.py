import sqlite3
import os
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
DB_NAME = "cofre.db"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "cofre.db")

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # Permite acessar colunas pelo nome (ex: item.titulo)
    return conn


def init_db():
    """Cria a tabela de READMEs se ela ainda não existir."""
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS readmes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL UNIQUE,
                categoria TEXT NOT NULL,
                conteudo TEXT NOT NULL,
                criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

init_db()

@app.route("/")
def index():
    categoria_filtro = request.args.get("categoria", "").strip()
    busca = request.args.get("busca", "").strip()

    with get_db() as conn:
        # Lista todas as categorias únicas para montar os botões de filtro
        categorias_rows = conn.execute(
            "SELECT DISTINCT categoria FROM readmes ORDER BY categoria ASC"
        ).fetchall()
        categorias = [row["categoria"] for row in categorias_rows]

        # Monta a consulta de acordo com os filtros ativos
        query = "SELECT * FROM readmes WHERE 1=1"
        params = []

        if categoria_filtro:
            query += " AND categoria = ?"
            params.append(categoria_filtro)

        if busca:
            query += " AND (titulo LIKE ? OR conteudo LIKE ?)"
            termo = f"%{busca}%"
            params.extend([termo, termo])

        query += " ORDER BY criado_em DESC"
        readmes = conn.execute(query, params).fetchall()

    return render_template(
        "index.html",
        readmes=readmes,
        categorias=categorias,
        categoria_ativa=categoria_filtro,
        busca=busca,
    )


@app.route("/adicionar", methods=["POST"])
def adicionar():
    titulo = request.form.get("titulo", "").strip()
    categoria = request.form.get("categoria", "").strip()
    conteudo = request.form.get("conteudo", "").strip()

    if titulo and categoria and conteudo:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO readmes (titulo, categoria, conteudo) VALUES (?, ?, ?)",
                (titulo, categoria, conteudo),
            )
    return redirect(url_for("index"))


@app.route("/excluir/<int:readme_id>", methods=["POST"])
def excluir(readme_id):
    with get_db() as conn:
        conn.execute("DELETE FROM readmes WHERE id = ?", (readme_id,))
    return redirect(url_for("index"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
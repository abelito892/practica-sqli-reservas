import os
from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev_secret")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME", "reservas_db"),
}


def get_conn():
    return mysql.connector.connect(**DB_CONFIG)


@app.route("/", methods=["GET"])
def index():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        # ❌ VULNERABLE: concatenación directa
        query = (
            "SELECT id, username, rol FROM usuarios "
            f"WHERE username = '{username}' AND password = '{password}'"
        )
        print("[DEBUG] SQL:", query)

        conn = get_conn()
        cur = conn.cursor()
        cur.execute(query)
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user:
            session["user_id"] = user[0]
            session["username"] = user[1]
            session["rol"] = user[2]
            return redirect(url_for("buscar"))
        else:
            error = "Credenciales incorrectas"

    return render_template("login.html", error=error)


@app.route("/buscar", methods=["GET", "POST"])
def buscar():
    if "user_id" not in session:
        return redirect(url_for("login"))

    resultados = []

    if request.method == "POST":
        username = request.form.get("username", "")

        # ❌ VULNERABLE: concatenación directa
        query = (
            "SELECT r.id, rc.nombre, r.fecha_inicio, r.fecha_fin, r.estado "
            "FROM reservas r "
            "JOIN usuarios u ON r.usuario_id = u.id "
            "JOIN recursos rc ON r.recurso_id = rc.id "
            f"WHERE u.username = '{username}'"
        )
        print("[DEBUG] SQL:", query)

        conn = get_conn()
        cur = conn.cursor()
        cur.execute(query)
        resultados = cur.fetchall()
        cur.close()
        conn.close()

    return render_template("buscar.html", resultados=resultados)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)

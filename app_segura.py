import os
import re
from datetime import datetime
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

# Logging simple a fichero (suficiente para la práctica)
LOG_FILE = "security.log"

def log_sospechoso(evento: str, valor: str):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{datetime.now().isoformat()} | {evento} | {valor!r}\n")

def get_conn():
    return mysql.connector.connect(**DB_CONFIG)

def validar_username(username: str) -> bool:
    # Whitelist estricta (evita comillas, espacios, #, --, etc.)
    # 3..50 caracteres, letras/números/._-
    return bool(re.fullmatch(r"[A-Za-z0-9_.-]{3,50}", username))

@app.route("/", methods=["GET"])
def index():
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        # Validación (corta ataques antes de tocar BD)
        if not validar_username(username):
            log_sospechoso("LOGIN_USERNAME_INVALIDO", username)
            error = "Usuario inválido"
            return render_template("login.html", error=error)

        # ✅ Parametrizada (NO concatenación)
        query = "SELECT id, username, rol FROM usuarios WHERE username = %s AND password = %s"
        params = (username, password)

        conn = get_conn()
        cur = conn.cursor()
        cur.execute(query, params)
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
    error = ""

    if request.method == "POST":
        username = request.form.get("username", "").strip()

        if not validar_username(username):
            log_sospechoso("BUSCAR_USERNAME_INVALIDO", username)
            error = "Formato de usuario inválido"
            return render_template("buscar.html", resultados=[], error=error)

        # ✅ Parametrizada
        query = """
            SELECT r.id, rc.nombre, r.fecha_inicio, r.fecha_fin, r.estado
            FROM reservas r
            JOIN usuarios u ON r.usuario_id = u.id
            JOIN recursos rc ON r.recurso_id = rc.id
            WHERE u.username = %s
        """
        params = (username,)

        conn = get_conn()
        cur = conn.cursor()
        cur.execute(query, params)
        resultados = cur.fetchall()
        cur.close()
        conn.close()

    return render_template("buscar.html", resultados=resultados, error=error)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)

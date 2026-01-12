import os
import random
from datetime import date, timedelta

import mysql.connector
from faker import Faker
from dotenv import load_dotenv

load_dotenv()

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER"),
    "password": os.getenv("DB_PASSWORD"),
    "database": os.getenv("DB_NAME", "reservas_db"),
}

fake = Faker("es_ES")


def conectar():
    return mysql.connector.connect(**DB_CONFIG)


def insertar_usuarios(cur, n_clientes=20):
    # Admin fijo (para pruebas)
    cur.execute(
        "INSERT INTO usuarios (username, password, rol) VALUES (%s, %s, %s)",
        ("admin", "123456", "admin"),
    )
    # Clientes
    for _ in range(n_clientes):
        username = fake.unique.user_name()[:50]
        password = fake.password(length=10)
        cur.execute(
            "INSERT INTO usuarios (username, password, rol) VALUES (%s, %s, %s)",
            (username, password, "cliente"),
        )


def insertar_recursos(cur, n=25):
    tipos = ["habitacion", "mesa", "sala"]
    for _ in range(n):
        tipo = random.choice(tipos)
        if tipo == "habitacion":
            nombre = f"Habitación {fake.random_int(100, 599)}"
            capacidad = random.choice([1, 2, 3, 4])
            precio = random.choice([49.99, 69.99, 89.99, 129.99])
        elif tipo == "mesa":
            nombre = f"Mesa {fake.random_int(1, 40)}"
            capacidad = random.choice([2, 4, 6, 8])
            precio = random.choice([0.00, 0.00, 0.00])  # si no aplica
        else:
            nombre = f"Sala {fake.word().title()} {fake.random_int(1, 9)}"
            capacidad = random.choice([10, 20, 30, 40])
            precio = random.choice([59.99, 79.99, 99.99])

        cur.execute(
            "INSERT INTO recursos (nombre, tipo, capacidad, precio_noche) VALUES (%s, %s, %s, %s)",
            (nombre[:100], tipo, capacidad, precio),
        )


def insertar_reservas(cur, n=40):
    # Obtener ids válidos
    cur.execute("SELECT id FROM usuarios WHERE rol='cliente'")
    usuarios = [r[0] for r in cur.fetchall()]

    cur.execute("SELECT id FROM recursos")
    recursos = [r[0] for r in cur.fetchall()]

    estados = ["pendiente", "confirmada", "cancelada"]

    for _ in range(n):
        usuario_id = random.choice(usuarios)
        recurso_id = random.choice(recursos)

        inicio = date.today() + timedelta(days=random.randint(-10, 30))
        duracion = random.randint(1, 7)
        fin = inicio + timedelta(days=duracion)

        estado = random.choice(estados)

        cur.execute(
            """
            INSERT INTO reservas (usuario_id, recurso_id, fecha_inicio, fecha_fin, estado)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (usuario_id, recurso_id, inicio, fin, estado),
        )


def main():
    conn = conectar()
    conn.autocommit = False
    cur = conn.cursor()

    try:
        insertar_usuarios(cur, n_clientes=25)
        insertar_recursos(cur, n=30)
        insertar_reservas(cur, n=60)
        conn.commit()
        print("OK: datos insertados correctamente.")
    except mysql.connector.Error as e:
        conn.rollback()
        print(f"ERROR MySQL: {e}")
    finally:
        cur.close()
        conn.close()


if __name__ == "__main__":
    main()

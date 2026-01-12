# Práctica SQL Injection (Flask + MySQL) — Sistema de Reservas

## Objetivo
Desarrollar dos versiones de una aplicación de reservas:
- `app_vulnerable.py`: vulnerable a SQL Injection por concatenación.
- `app_segura.py`: protegida con consultas parametrizadas y validación.

## Requisitos
- Python 3
- MySQL/MariaDB
- Paquetes Python: ver `requirements.txt`

## Instalación
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

Base de datos

Crear BD y tablas:

mysql -u root -p < db/database.sql


Crear usuario de aplicación (mínimo privilegio) y permisos (ejemplo):

CREATE USER IF NOT EXISTS 'reservas_app'@'localhost' IDENTIFIED BY 'CambiaEstaPass_123!';
GRANT SELECT, INSERT, UPDATE, DELETE ON reservas_db.* TO 'reservas_app'@'localhost';
FLUSH PRIVILEGES;


Configurar .env en la raíz del proyecto:

DB_HOST=localhost
DB_USER=reservas_app
DB_PASSWORD=CambiaEstaPass_123!
DB_NAME=reservas_db
FLASK_SECRET_KEY=un_secreto_largo


Poblar datos con Faker:

python3 db/generar_datos.py

Ejecución
Versión vulnerable
source venv/bin/activate
python3 app_vulnerable.py


Abrir: http://127.0.0.1:5000/login

Versión segura
source venv/bin/activate
python3 app_segura.py


Abrir: http://127.0.0.1:5000/login

Credenciales de prueba

Usuario: admin

Password: 123456

Reproducción del ataque (solo en app_vulnerable.py)
1) Exposición de todas las reservas (en /buscar)

Payload:

' OR '1'='1' #

2) Extracción de usuarios/contraseñas (UNION en /buscar)

Payload:

' UNION SELECT u.id, u.username, u.password, 'X', 'X' FROM usuarios u #


Evidencias en capturas/ y detalle en ATAQUES.md.

Defensa (app_segura.py)

Consultas parametrizadas (%s)

Validación whitelist en username

Logging de intentos sospechosos en security.log

Evidencia: capturas/app_segura_resistente.png


---

### 9.2 Revisión final del repositorio
Ejecuta en la raíz:

```bash
ls -la
tree


Comprueba que existen:

capturas/ con tus PNG

ATAQUES.md

DEFENSAS.md

requirements.txt

db/database.sql

db/generar_datos.py

9.3 Git (si vais a GitHub)

Desde la raíz:

git init
git add .
git commit -m "Practica SQLi reservas: vulnerable y segura"

# ATAQUES (Red Team)

## Objetivo
Explotar SQL Injection en la versión vulnerable (Flask + MySQL/MariaDB) para:
- Exposición de datos
- Extracción mediante UNION

## Punto de entrada
Ruta: `/buscar`  
Parámetro: `username` (formulario HTML)

## Vulnerabilidad
Concatenación directa del input en la consulta SQL (sin parametrización).

Consulta vulnerable (forma general):
```sql
... WHERE u.username = '<INPUT>'

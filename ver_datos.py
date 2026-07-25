import sqlite3

conn = sqlite3.connect("procesador.db")

# Esto permite acceder a las columnas por su nombre en lugar de un índice numérico
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

cursor.execute("SELECT * FROM textos_procesados")
filas = cursor.fetchall()

print("--- REGISTROS EN LA BASE DE DATOS ---\n")

if not filas:
    print("No hay registros en la base de datos.")
else:
    for fila in filas:
        print(f"ID: {fila['id']}")
        print(f"Archivo: {fila['nombre_archivo']}")
        print(f"Categoría: {fila['categoria']}")
        print(f"Resumen: {fila['resumen']}")
        print(f"Fecha: {fila['fecha']}")
        print("-" * 50)

conn.close()
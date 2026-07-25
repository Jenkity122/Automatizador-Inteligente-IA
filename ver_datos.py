import sqlite3

conn = sqlite3.connect("procesador.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM textos_procesados")
filas = cursor.fetchall()

print("--- REGISTROS EN LA BASE DE DATOS ---")
for fila in filas:
    print(f"ID: {fila[0]}")
    print(f"Categoría: {fila[2]}")
    print(f"Resumen: {fila[3]}")
    print(f"Fecha: {fila[4]}")
    print("-" * 30)

conn.close()
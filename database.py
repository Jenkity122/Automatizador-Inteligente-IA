import sqlite3

class DatabaseManager:
    """Clase encargada de la conexión y operaciones con SQLite."""
    
    def __init__(self, db_name="procesador.db"):
        self.db_name = db_name
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS textos_procesados (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre_archivo TEXT DEFAULT 'Texto Directo',
                    texto_original TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    resumen TEXT NOT NULL,
                    fecha DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def guardar_resultado(self, texto_original: str, categoria: str, resumen: str, nombre_archivo: str = "Texto Directo"):
        # Usamos 'with sqlite3.connect' para que cierre la conexión automáticamente al terminar
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO textos_procesados (nombre_archivo, texto_original, categoria, resumen)
                VALUES (?, ?, ?, ?)
            """, (nombre_archivo, texto_original, categoria, resumen))
            conn.commit()
            print(f"[DB] Registro guardado con éxito para: '{nombre_archivo}'.")
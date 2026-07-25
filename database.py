import sqlite3

class DatabaseManager:
    """Clase encargada de la conexión y operaciones con SQLite."""

    def __init__(self, db_name="procesador.db"):
        self.db_name = db_name
        self._init_db()

    def _init_db(self):
        """Crea la tabla principal si no existe."""
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS textos_procesados (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    texto_original TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    resumen TEXT NOT NULL,
                    fecha DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def guardar_resultado(self, texto_original: str, categoria: str, resumen: str):
        """Inserta un registro procesado en la base de datos."""
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO textos_procesados (texto_original, categoria, resumen)
                VALUES (?, ?, ?)
            """, (texto_original, categoria, resumen))
            conn.commit()
            print("[DB] Datos guardados exitosamente en SQLite.")
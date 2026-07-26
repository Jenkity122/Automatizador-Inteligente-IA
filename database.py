import sqlite3

class DatabaseManager:
    """Clase encargada de la conexión y operaciones con SQLite."""

    def __init__(self, db_name="procesador.db"):
        self.db_name = db_name
        self._init_db()

    def _init_db(self):
        """Crea la tabla principal si no existe con la restricción UNIQUE en nombre_archivo."""
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS textos_procesados (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre_archivo TEXT UNIQUE,
                    texto_original TEXT NOT NULL,
                    categoria TEXT NOT NULL,
                    resumen TEXT NOT NULL,
                    fecha DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    def existe_archivo(self, nombre_archivo: str) -> bool:
        """Consulta si un archivo ya fue registrado previamente en la base de datos."""
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1 FROM textos_procesados WHERE nombre_archivo = ?", (nombre_archivo,))
            return cursor.fetchone() is not None

    def guardar_resultado(self, texto_original: str, categoria: str, resumen: str, nombre_archivo: str = "Texto Directo") -> bool:
        """Inserta un registro nuevo. Si el archivo ya existe, omite la inserción."""
        if self.existe_archivo(nombre_archivo):
            print(f"[DB] El archivo '{nombre_archivo}' ya existe en la base de datos. Saltando registro.")
            return False

        try:
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO textos_procesados (nombre_archivo, texto_original, categoria, resumen)
                    VALUES (?, ?, ?, ?)
                """, (nombre_archivo, texto_original, categoria, resumen))
                conn.commit()
                print(f"[DB] Registro guardado con éxito para: '{nombre_archivo}'.")
                return True
        except sqlite3.IntegrityError:
            print(f"[DB] Error de integridad: '{nombre_archivo}' ya estaba guardado.")
            return False
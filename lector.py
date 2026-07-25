import os
from pypdf import PdfReader

class LectorArchivos:
    """Clase encargada de leer contenido textual de archivos .txt y .pdf."""

    def __init__(self, carpeta_entrada: str = "documentos"):
        self.carpeta_entrada = carpeta_entrada
        # Crea la carpeta automáticamente si no existe
        if not os.path.exists(self.carpeta_entrada):
            os.makedirs(self.carpeta_entrada)
            print(f"[Lector] Carpeta creada: '{self.carpeta_entrada}'. Pon tus archivos .txt o .pdf aquí.")

    def obtener_archivos(self) -> list:
        """Devuelve la lista de archivos soportados (.txt y .pdf) en la carpeta."""
        archivos_validos = []
        for archivo in os.listdir(self.carpeta_entrada):
            if archivo.lower().endswith((".txt", ".pdf")):
                archivos_validos.append(os.path.join(self.carpeta_entrada, archivo))
        return archivos_validos

    def extraer_texto(self, ruta_archivo: str) -> str:
        """Extrae y retorna todo el texto legible de un archivo TXT o PDF."""
        texto = ""
        
        if ruta_archivo.lower().endswith(".txt"):
            with open(ruta_archivo, "r", encoding="utf-8", errors="ignore") as f:
                texto = f.read()

        elif ruta_archivo.lower().endswith(".pdf"):
            reader = PdfReader(ruta_archivo)
            for pagina in reader.pages:
                texto_pagina = pagina.extract_text()
                if texto_pagina:
                    texto += texto_pagina + "\n"

        return texto.strip()
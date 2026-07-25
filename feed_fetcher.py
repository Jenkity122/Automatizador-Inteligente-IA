import os
import re
import feedparser
from bs4 import BeautifulSoup

class FeedFetcher:
    """Clase encargada de obtener entradas desde un feed RSS y guardarlas en disco."""

    def __init__(self, carpeta_destino: str = "documentos"):
        self.carpeta_destino = carpeta_destino
        if not os.path.exists(self.carpeta_destino):
            os.makedirs(self.carpeta_destino)

    def _limpiar_texto(self, html_content: str) -> str:
        """Elimina etiquetas HTML y caracteres extraños del contenido."""
        soup = BeautifulSoup(html_content, "html.parser")
        texto = soup.get_text(separator="\n")
        # Eliminar saltos de línea excesivos
        texto_limpio = re.sub(r'\n+', '\n', texto).strip()
        return texto_limpio

    def _sanear_nombre_archivo(self, titulo: str) -> str:
        """Convierte el título de un artículo en un nombre de archivo válido."""
        # Reemplaza caracteres no alfanuméricos por guiones bajos
        nombre_valido = re.sub(r'[^\w\s-]', '', titulo).strip()
        nombre_valido = re.sub(r'[-\s]+', '_', nombre_valido)
        return nombre_valido[:50]  # Limitar longitud del nombre

    def descargar_articulos_rss(self, url_feed: str, limite: int = 3) -> list:
        """Descarga los últimos N artículos de un feed RSS y los guarda como .txt."""
        print(f"[Feed] Conectando a: {url_feed}...")
        feed = feedparser.parse(url_feed)

        if not feed.entries:
            print("[Feed] No se encontraron entradas o la URL es inválida.")
            return []

        archivos_creados = []

        for i, entry in enumerate(feed.entries[:limite]):
            titulo = entry.get("title", f"Articulo_{i+1}")
            # Intentar obtener el contenido completo, si no, el resumen
            contenido_raw = ""
            if "content" in entry:
                contenido_raw = entry.content[0].value
            else:
                contenido_raw = entry.get("summary", "")

            texto_limpio = self._limpiar_texto(contenido_raw)

            # Formatear el archivo con encabezados claros para que la IA los lea con facilidad
            contenido_final = f"Título: {titulo}\n"
            if "link" in entry:
                contenido_final += f"Fuente: {entry.link}\n"
            contenido_final += f"--- CONTRAPORTADA / CONTENIDO ---\n\n{texto_limpio}"

            nombre_archivo = f"feed_{self._sanear_nombre_archivo(titulo)}.txt"
            ruta_completa = os.path.join(self.carpeta_destino, nombre_archivo)

            # Guardar el archivo en la carpeta 'documentos'
            with open(ruta_completa, "w", encoding="utf-8") as f:
                f.write(contenido_final)

            print(f"[Feed] Guardado: {nombre_archivo}")
            archivos_creados.append(ruta_completa)

        return archivos_creados
import os
import re
import requests
from urllib.parse import urlparse
from bs4 import BeautifulSoup
from ddgs import DDGS

class WebSearcher:
    """Clase encargada de buscar en la web, filtrar sitios prohibidos y extraer contenido."""

    def __init__(self, carpeta_destino: str = "documentos", blacklist: list = None):
        self.carpeta_destino = carpeta_destino
        if not os.path.exists(self.carpeta_destino):
            os.makedirs(self.carpeta_destino)
            
        # Lista de dominios/palabras clave baneadas por defecto si no se especifica ninguna
        if blacklist is None:
            self.blacklist = [
                "facebook.com",
                "twitter.com",
                "instagram.com",
                "youtube.com",
                "tiktok.com",
                "pinterest.com",
                "cnnespanol.cnn.com"
            ]
        else:
            self.blacklist = [domain.lower() for domain in blacklist]

        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

    def _es_url_baneada(self, url: str) -> bool:
        """Verifica si la URL o su dominio pertenecen a la lista negra."""
        url_lower = url.lower()
        # Extraer el nombre de dominio de la URL
        dominio = urlparse(url_lower).netloc
        
        for baneado in self.blacklist:
            if baneado in dominio or baneado in url_lower:
                return True
        return False

    def _sanear_nombre_archivo(self, titulo: str) -> str:
        nombre_valido = re.sub(r'[^\w\s-]', '', titulo).strip()
        nombre_valido = re.sub(r'[-\s]+', '_', nombre_valido)
        return nombre_valido[:50]

    def _extraer_texto_de_url(self, url: str) -> str:
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code != 200:
                return ""

            soup = BeautifulSoup(response.text, "html.parser")

            for script_or_style in soup(["script", "style", "nav", "footer", "header", "aside"]):
                script_or_style.decompose()

            parrafos = [p.get_text().strip() for p in soup.find_all("p") if len(p.get_text().strip()) > 40]
            return "\n\n".join(parrafos)
        except Exception as e:
            print(f"   [!] Error al descargar {url}: {e}")
            return ""

    def buscar_y_descargar_noticias(self, query: str, limite: int = 3) -> list:
        print(f"[Buscador] Buscando en la web: '{query}'...")
        
        archivos_creados = []

        try:
            with DDGS() as ddgs:
                # Pedimos más resultados inicialmente por si algunos son descartados por la blacklist
                resultados = list(ddgs.text(query, region="es-es", max_results=limite * 2))

            if not resultados:
                print("[Buscador] No se encontraron resultados.")
                return []

            procesados = 0
            for i, res in enumerate(resultados):
                if procesados >= limite:
                    break # Detenerse cuando hayamos alcanzado el límite de páginas válidas solicitadas

                titulo = res.get("title", f"Resultado_{i+1}")
                link = res.get("href", "")

                # 1. FILTRO DE LISTA NEGRA
                if self._es_url_baneada(link):
                    print(f"[Baneado] Omitiendo sitio en lista negra: {link}")
                    continue

                print(f"[Buscador] Extrayendo ({procesados + 1}/{limite}): {titulo}")
                print(f"           URL: {link}")

                contenido = self._extraer_texto_de_url(link)

                if not contenido or len(contenido) < 100:
                    print("   [!] Contenido insuficiente o bloqueado por el sitio. Saltando...\n")
                    continue

                contenido_final = f"Título: {titulo}\nFuente: {link}\n--- CONTENIDO WEB ---\n\n{contenido}"

                nombre_archivo = f"search_{self._sanear_nombre_archivo(titulo)}.txt"
                ruta_completa = os.path.join(self.carpeta_destino, nombre_archivo)

                with open(ruta_completa, "w", encoding="utf-8") as f:
                    f.write(contenido_final)

                print(f"   [✓] Guardado en: {nombre_archivo}\n")
                archivos_creados.append(ruta_completa)
                procesados += 1

        except Exception as e:
            print(f"[ERROR Buscador] Falló la conexión con el motor de búsqueda: {e}")

        return archivos_creados
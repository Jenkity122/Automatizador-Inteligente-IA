import os
import re
import requests
from bs4 import BeautifulSoup
from ddgs import DDGS
from htmldate import find_date

class WebSearcher:
    """Clase encargada de buscar en la web, filtrar páginas y extraer contenido con su fecha de publicación."""

    def __init__(self, carpeta_destino: str = "documentos", blacklist: list = None):
        self.carpeta_destino = carpeta_destino
        if not os.path.exists(self.carpeta_destino):
            os.makedirs(self.carpeta_destino)
            
        if blacklist is None:
            self.blacklist = [
                "facebook.com",
                "twitter.com",
                "instagram.com",
                "youtube.com",
                "tiktok.com",
                "pinterest.com",
                "cnnespanol.cnn.com",
                "eltiempo.com"
            ]
        else:
            self.blacklist = [domain.lower() for domain in blacklist]

        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

    def _obtener_fecha_noticia(self, url: str) -> str:
        """Intenta extraer la fecha de publicación de la URL usando htmldate."""
        try:
            # find_date analiza los metadatos HTML de la URL y devuelve la fecha en formato YYYY-MM-DD
            fecha = find_date(url, original_date=True)
            return fecha if fecha else "Fecha no detectada"
        except Exception:
            return "Fecha no detectada"

    def _extraer_texto_de_url(self, url: str) -> str:
        """Extrae el texto intentando con Jina Reader primero, y BeautifulSoup como respaldo."""
        contenido = ""

        # Intento 1: Jina Reader (Ideal para evitar bloqueos)
        try:
            jina_url = f"https://r.jina.ai/{url}"
            response = requests.get(jina_url, headers=self.headers, timeout=10)
            if response.status_code == 200 and len(response.text.strip()) >= 100:
                contenido = response.text.strip()
        except Exception:
            pass # Si falla Jina, pasamos al plan B silenciosamente

        # Intento 2: Scraping directo con BeautifulSoup (Respaldo si Jina devuelve vacío)
        if not contenido or len(contenido) < 100:
            try:
                response = requests.get(url, headers=self.headers, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.text, "html.parser")
                    
                    # Limpiar elementos irrelevantes
                    for script_or_style in soup(["script", "style", "nav", "footer", "header", "aside"]):
                        script_or_style.decompose()

                    # Extraer párrafos con contenido útil
                    parrafos = [p.get_text().strip() for p in soup.find_all("p") if len(p.get_text().strip()) > 30]
                    contenido = "\n\n".join(parrafos)
            except Exception as e:
                print(f"   [!] Error en scraping directo para {url}: {e}")

        return contenido

    def _sanear_nombre_archivo(self, titulo: str) -> str:
        nombre_valido = re.sub(r'[^\w\s-]', '', titulo).strip()
        nombre_valido = re.sub(r'[-\s]+', '_', nombre_valido)
        return nombre_valido[:50]

    def buscar_y_descargar_noticias(self, query: str, limite: int = 3) -> list:
        print(f"[Buscador] Buscando en la web: '{query}'...")
        archivos_creados = []

        try:
            with DDGS() as ddgs:
                resultados = list(ddgs.text(query, region="es-es", max_results=limite * 2))

            if not resultados:
                print("[Buscador] No se encontraron resultados.")
                return []

            procesados = 0
            for i, res in enumerate(resultados):
                if procesados >= limite:
                    break

                titulo = res.get("title", f"Resultado_{i+1}")
                link = res.get("href", "")

                if any(baneado in link.lower() for baneado in self.blacklist):
                    continue

                print(f"[Buscador] Extrayendo ({procesados + 1}/{limite}): {titulo}")
                
                # 1. Obtener la fecha de publicación
                fecha_noticia = self._obtener_fecha_noticia(link)
                print(f"           URL: {link}")
                print(f"           Fecha de publicación: {fecha_noticia}")

                # 2. Obtener el contenido del texto
                contenido = self._extraer_texto_de_url(link)

                if not contenido or len(contenido) < 40:
                    print("   [!] Contenido insuficiente. Saltando...\n")
                    continue

                # 3. Incluir la fecha en la estructura del texto para la IA
                contenido_final = (
                    f"Título: {titulo}\n"
                    f"Fuente: {link}\n"
                    f"Fecha Publicación: {fecha_noticia}\n"
                    f"--- CONTENIDO WEB ---\n\n{contenido}"
                )

                nombre_archivo = f"search_{self._sanear_nombre_archivo(titulo)}.txt"
                ruta_completa = os.path.join(self.carpeta_destino, nombre_archivo)

                with open(ruta_completa, "w", encoding="utf-8") as f:
                    f.write(contenido_final)

                print(f"   [✓] Guardado en: {nombre_archivo}\n")
                archivos_creados.append(ruta_completa)
                procesados += 1

        except Exception as e:
            print(f"[ERROR Buscador] Falló la búsqueda: {e}")

        return archivos_creados
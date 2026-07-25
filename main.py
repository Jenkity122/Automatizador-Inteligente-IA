import os
from dotenv import load_dotenv
from groq import Groq
from database import DatabaseManager
from lector import LectorArchivos
from feed_fetcher import FeedFetcher

# 1. Cargar variables de entorno
load_dotenv()

# 2. Inicializar componentes
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
db = DatabaseManager()
lector = LectorArchivos(carpeta_entrada="documentos")
fetcher = FeedFetcher(carpeta_destino="documentos")

def procesar_texto_con_ia(texto: str) -> dict:
    """Consulta a la API de Groq para categorizar y resumir un texto."""
    
    texto_recortado = texto[:4000]

    prompt = f"""
    Analiza el siguiente texto extraído de un archivo y responde strictly en este formato de 2 líneas:
    Categoría: [Categoría general del texto]
    Resumen: [Un resumen conciso en 1 o 2 oraciones]

    Texto a analizar:
    "{texto_recortado}"
    """

    response = client.chat.completions.create(
        messages=[
            {"role": "system", "content": "Eres un asistente especializado en análisis documental."},
            {"role": "user", "content": prompt}
        ],
        model="llama-3.3-70b-versatile",
        temperature=0.3
    )

    respuesta_raw = response.choices[0].message.content.strip()
    
    lineas = respuesta_raw.split("\n")
    categoria = lineas[0].replace("Categoría:", "").strip()
    resumen = lineas[1].replace("Resumen:", "").strip()

    return {
        "categoria": categoria,
        "resumen": resumen
    }

if __name__ == "__main__":
    print("=== PIPELINE AUTOMÁTICO: FEED RSS ➔ ARCHIVOS .TXT ➔ IA ➔ SQLITE ===\n")

    # URL de ejemplo de Feed RSS (Noticias de tecnología en Xataka)
    # Puedes probar con cualquier RSS, por ejemplo de BBC: "http://feeds.bbci.co.uk/news/rss.xml"
    URL_FEED_EJEMPLO = "https://www.xataka.com/index.xml"

    # 1. PASO NUEVO: Obtener los últimos 2 artículos del feed y guardarlos en .txt
    print(">>> Paso 1: Descargando noticias desde Feed RSS...")
    fetcher.descargar_articulos_rss(url_feed=URL_FEED_EJEMPLO, limite=2)
    print()

    # 2. Leer y procesar todos los archivos presentes en la carpeta 'documentos'
    print(">>> Paso 2: Escaneando carpeta 'documentos/' y procesando con IA...")
    archivos = lector.obtener_archivos()

    if not archivos:
        print("\n[!] No se encontraron archivos para procesar.")
    else:
        print(f"Se encontraron {len(archivos)} archivo(s) para analizar.\n")

        for ruta_archivo in archivos:
            nombre_archivo = os.path.basename(ruta_archivo)
            print(f"--- Procesando: {nombre_archivo} ---")

            contenido = lector.extraer_texto(ruta_archivo)

            if not contenido:
                print(f"[ADVERTENCIA] No se pudo extraer texto de {nombre_archivo}. Saltando...\n")
                continue

            try:
                # Procesar con la IA
                resultado = procesar_texto_con_ia(contenido)
                
                print(f" Categoría: {resultado['categoria']}")
                print(f" Resumen: {resultado['resumen']}")

                # Guardar en SQLite
                db.guardar_resultado(
                    texto_original=contenido[:500],
                    categoria=resultado["categoria"],
                    resumen=resultado["resumen"],
                    nombre_archivo=nombre_archivo
                )
                print()

            except Exception as e:
                print(f"[ERROR] Ocurrió una falla procesando {nombre_archivo}: {e}\n")
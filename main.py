import os
from dotenv import load_dotenv
from groq import Groq
from database import DatabaseManager
from lector import LectorArchivos
from web_searcher import WebSearcher

# 1. Cargar variables de entorno
load_dotenv()

# 2. Inicializar componentes
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
db = DatabaseManager()
lector = LectorArchivos(carpeta_entrada="documentos")
searcher = WebSearcher(carpeta_destino="documentos")

def procesar_texto_con_ia(texto: str) -> dict:
    """Consulta a la API de Groq para categorizar y resumir un texto."""
    
    texto_recortado = texto[:4000]

    prompt = f"""
    Analiza el siguiente texto extraído de una búsqueda web y responde estrictamente en este formato de 2 líneas:
    Categoría: [Categoría general del tema]
    Resumen: [Un resumen conciso en 1 o 2 oraciones]

    Texto a analizar:
    "{texto_recortado}"
    """

    response = client.chat.completions.create(
        messages=[
            {"role": "system", "content": "Eres un asistente especializado en análisis de noticias y artículos web."},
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
    print("=== PIPELINE AUTOMÁTICO: BÚSQUEDA WEB ➔ SCRAPING ➔ IA ➔ SQLITE ===\n")

    # TEMA A BUSCAR (Puedes cambiarlo por lo que quieras consultar)
    TEMA_BUSQUEDA = "Avances en inteligencia artificial y su impacto en la sociedad"

    # 1. PASO NUEVO: Buscar en la web los mejores links sobre el tema y extraer su contenido a .txt
    print(">>> Paso 1: Buscando noticias en la web como un usuario...")
    searcher.buscar_y_descargar_noticias(query=TEMA_BUSQUEDA, limite=3)
    print()

    # 2. Leer y procesar los archivos descargados
    print(">>> Paso 2: Leyendo los archivos descargados y procesando con la IA...")
    archivos = lector.obtener_archivos()

    if not archivos:
        print("\n[!] No se encontraron archivos para procesar.")
    else:
        print(f"Se encontraron {len(archivos)} archivo(s) para analizar.\n")

        for ruta_archivo in archivos:
            nombre_archivo = os.path.basename(ruta_archivo)
            print(f"--- Evaluando: {nombre_archivo} ---")

            # 1. VERIFICACIÓN PREVIA: Si ya está en la base de datos, lo saltamos de inmediato
            if db.existe_archivo(nombre_archivo):
                print(f"[Aviso] '{nombre_archivo}' ya fue procesado con anterioridad. Saltando llamada a la IA...\n")
                continue

            # 2. Extraer el texto
            contenido = lector.extraer_texto(ruta_archivo)

            if not contenido:
                print(f"[ADVERTENCIA] No se pudo extraer texto de {nombre_archivo}. Saltando...\n")
                continue

            try:
                # 3. Procesar con la IA solo si es un archivo NUEVO
                print(" Procesando con IA...")
                resultado = procesar_texto_con_ia(contenido)
                
                print(f" Categoría: {resultado['categoria']}")
                print(f" Resumen: {resultado['resumen']}")

                # 4. Guardar en SQLite
                db.guardar_resultado(
                    texto_original=contenido[:500],
                    categoria=resultado["categoria"],
                    resumen=resultado["resumen"],
                    nombre_archivo=nombre_archivo
                )
                print()

            except Exception as e:
                print(f"[ERROR] Ocurrió una falla procesando {nombre_archivo}: {e}\n")
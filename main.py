import os
from dotenv import load_dotenv
from groq import Groq
from database import DatabaseManager

# 1. Cargar variables de entorno (.env)
load_dotenv()

# 2. Inicializar el cliente de Groq y la Base de Datos
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
db = DatabaseManager()

def procesar_texto_con_ia(texto: str) -> dict:
    """Consulta a la API de Groq (Llama 3) para categorizar y resumir un texto."""
    
    prompt = f"""
    Analiza el siguiente texto y responde estrictamente en este formato de 2 líneas:
    Categoría: [Categoría del texto (ej. Tecnología, Deportes, Finanzas, etc.)]
    Resumen: [Un resumen conciso en 1 o 2 oraciones]

    Texto a analizar:
    "{texto}"
    """

    response = client.chat.completions.create(
        messages=[
            {"role": "system", "content": "Eres un asistente especializado en procesar y clasificar texto."},
            {"role": "user", "content": prompt}
        ],
        model="llama-3.3-70b-versatile",  # Modelo gratuito, rápido y potente
        temperature=0.3
    )

    respuesta_raw = response.choices[0].message.content.strip()
    
    # Procesar la respuesta estructurada
    lineas = respuesta_raw.split("\n")
    categoria = lineas[0].replace("Categoría:", "").strip()
    resumen = lineas[1].replace("Resumen:", "").strip()

    return {
        "categoria": categoria,
        "resumen": resumen
    }

if __name__ == "__main__":
    print("=== PROCESADOR INTELIGENTE DE TEXTO CON GROQ ===")
    
    noticia_ejemplo = (
        "La empresa SpaceX lanzó con éxito una nueva tanda de satélites Starlink "
        "desde Cabo Cañaveral. La misión busca expandir la cobertura de internet de alta velocidad "
        "en zonas rurales de América Latina durante este año."
    )

    print(f"\nTexto original:\n{noticia_ejemplo}\n")
    print("Procesando con IA...")

    try:
        resultado = procesar_texto_con_ia(noticia_ejemplo)
        
        print(f"\n[IA] Categoría detectada: {resultado['categoria']}")
        print(f"[IA] Resumen: {resultado['resumen']}\n")

        # Guardar en base de datos SQLite
        db.guardar_resultado(
            texto_original=noticia_ejemplo,
            categoria=resultado["categoria"],
            resumen=resultado["resumen"]
        )

    except Exception as e:
        print(f"\nOcurrió un error durante la ejecución: {e}")
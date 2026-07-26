import streamlit as st
import pandas as pd
import sqlite3
import os
from database import DatabaseManager
from web_searcher import WebSearcher
from lector import LectorArchivos
from main import procesar_texto_con_ia

# Configuración de la página
st.set_page_config(
    page_title="IA News Dashboard",
    page_icon="🤖",
    layout="wide"
)

# Inicializar componentes backend
db = DatabaseManager()
searcher = WebSearcher(carpeta_destino="documentos")
lector = LectorArchivos(carpeta_entrada="documentos")

# Título y Encabezado
st.title("🤖 Dashboard Inteligente de Noticias & IA")
st.markdown("Busca temas en la web, procesa las noticias con **Llama 3 (Groq)** y consulta el historial en SQLite.")

# --- BARRA LATERAL (Acciones y Búsqueda) ---
st.sidebar.header("🔍 Ejecutar Nuevo Pipeline")

query_busqueda = st.sidebar.text_input("Tema o palabra clave:", value="Inteligencia Artificial 2026")
limite_resultados = st.sidebar.slider("Cantidad de noticias a buscar:", min_value=1, max_value=5, value=2)

if st.sidebar.button("🚀 Buscar y Procesar", use_container_width=True):
    if query_busqueda.strip():
        with st.status("Ejecutando pipeline de datos...", expanded=True) as status:
            st.write("1. Buscando enlaces en la web y descargando contenido...")
            archivos = searcher.buscar_y_descargar_noticias(query=query_busqueda, limite=limite_resultados)
            
            if not archivos:
                st.warning("No se encontraron páginas válidas o todas estaban en la lista negra.")
            else:
                st.write("2. Analizando con IA y almacenando en SQLite...")
                for ruta in archivos:
                    nombre = os.path.basename(ruta)
                    
                    if db.existe_archivo(nombre):
                        st.info(f"Omitido (ya estaba en DB): {nombre}")
                        continue
                    
                    texto = lector.extraer_texto(ruta)
                    if texto:
                        resultado = procesar_texto_con_ia(texto)
                        db.guardar_resultado(
                            texto_original=texto[:500],
                            categoria=resultado["categoria"],
                            resumen=resultado["resumen"],
                            nombre_archivo=nombre
                        )
                        st.success(f"Procesado: {nombre}")

            status.update(label="¡Pipeline finalizado con éxito!", state="complete")
        st.rerun()  # Recargar la app para actualizar la tabla de datos
    else:
        st.sidebar.error("Escribe un término de búsqueda válido.")

# --- CUERPO PRINCIPAL (Visualización de Datos) ---

# Cargar datos desde SQLite a un DataFrame de Pandas
def cargar_datos_sqlite():
    with sqlite3.connect("procesador.db") as conn:
        df = pd.read_sql_query("SELECT * FROM textos_procesados ORDER BY id DESC", conn)
    return df

df_noticias = cargar_datos_sqlite()

if not df_noticias.empty:
    # 1. Métricas superiores
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Noticias Almacenadas", len(df_noticias))
    col2.metric("Categorías Únicas", df_noticias["categoria"].nunique())
    col3.metric("Última Actualización", df_noticias["fecha"].iloc[0][:10] if "fecha" in df_noticias else "Hoy")

    st.markdown("---")

    # 2. Filtros interactivos
    st.subheader("📚 Historial de Análisis")
    
    categorias = ["Todas"] + list(df_noticias["categoria"].unique())
    cat_seleccionada = st.selectbox("Filtrar por Categoría:", categorias)

    df_filtrado = df_noticias if cat_seleccionada == "Todas" else df_noticias[df_noticias["categoria"] == cat_seleccionada]

    # 3. Vista en tarjetas interactivas
    for idx, row in df_filtrado.iterrows():
        with st.expander(f"📌 **{row['nombre_archivo']}** — Categoría: *{row['categoria']}*"):
            st.write(f"**Resumen IA:** {row['resumen']}")
            if "fecha_publicacion" in row and pd.notnull(row["fecha_publicacion"]):
                st.caption(f"📅 Fecha Noticia: {row['fecha_publicacion']} | Registrado: {row['fecha']}")
            st.text_area("Fragmento guardado:", row['texto_original'], height=80, key=f"txt_{row['id']}")

    # 4. Botón para exportar a CSV
    st.markdown("---")
    csv = df_filtrado.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Exportar Vista Actual a CSV",
        data=csv,
        file_name="noticias_procesadas.csv",
        mime="text/csv",
    )
else:
    st.info("La base de datos está vacía. Ejecuta una búsqueda desde el panel lateral para empezar.")
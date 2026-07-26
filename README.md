# 🤖 AI-Powered Web News Scraper & Intelligence Dashboard

Un pipeline automatizado de extracción de datos, procesamiento con Inteligencia Artificial (**Llama 3 vía Groq**) y persistencia de datos relacional con **SQLite**, presentado mediante un dashboard web interactivo en **Streamlit**.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Groq](https://img.shields.io/badge/Groq_API-Llama_3-f34f29?style=for-the-badge)

---

## 📌 Descripcion del Proyecto

Este sistema resuelve el problema del filtrado y análisis de noticias de la web mediante un flujo end-to-end automatizado:

1. **Búsqueda Web Dinámica:** Realiza consultas en la web utilizando `duckduckgo_search` / `ddgs`.
2. **Evasión de Bloqueos y Extracción:** Aplica técnicas de fallback dinámico (Jina Reader Proxy / BeautifulSoup) para saltar restricciones y bloqueos de scrapers convencionales.
3. **Control de Duplicados y Fechas:** Extrae la fecha real de publicación mediante heurísticas con `htmldate` y descarta dominios no deseados (redes sociales o enciclopedias) usando una lista negra configurable.
4. **Análisis por IA:** Clasifica el contenido e extrae resúmenes estructurados en formato JSON utilizando el LLM Llama 3 impulsado por la infraestructura ultra-rápida de **Groq**.
5. **Persistencia de Datos:** Almacena la información en **SQLite3** con restricciones de unicidad (`UNIQUE`) para evitar consumo innecesario de tokens.
6. **Dashboard Interactivo:** Visualiza resultados, filtra por categorías y exporta reportes a **CSV** mediante una interfaz web responsiva construida en **Streamlit**.

---

## 🛠️ Arquitectura y Tecnologías

* **Lenguaje Principal:** Python 3.x
* **Frontend / Dashboard:** Streamlit
* **Modelos de Lenguaje (LLM):** Groq API (Llama 3)
* **Web Scraping & Evasión:** DDGS, BeautifulSoup4, Requests, Jina Reader Proxy
* **Extracción de Metadatos:** Htmldate
* **Base de Datos:** SQLite3
* **Manipulación de Datos:** Pandas

---

## 📁 Estructura del Repositorio

```text
├── app.py              # Interfaz gráfica interactiva en Streamlit
├── main.py             # Script principal de ejecución por terminal (Pipeline)
├── web_searcher.py     # Módulo de búsqueda, scraping y evasión de bloqueos
├── lector.py           # Módulo de lectura e ingesta de archivos locales (.txt)
├── database.py         # Gestor de conexiones y consultas para SQLite3
├── documentos/         # Directorio donde se guardan temporalmente las noticias extraídas
├── procesador.db       # Base de datos relacional SQLite
├── requirements.txt    # Dependencias del proyecto
└── README.md           # Documentación del proyecto

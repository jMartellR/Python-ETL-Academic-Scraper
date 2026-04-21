
# Documentación del Proyecto: Extracción y Transformación de Artículos Académicos

## Objetivo del Proyecto

Desarrollar un sistema que permita:
- Buscar artículos académicos en distintas fuentes (Google Scholar, ACM Digital Library).
- Descargar automáticamente los archivos PDF.
- Extraer el texto completo de los documentos.
- Transformar esa información a un formato estructurado (JSON) compatible con SFT (Supervised Fine-Tuning).

---

## 1. Investigación y Selección de Fuentes

### Fuentes implementadas:
- **Google Scholar**: A través de la librería `scholarly`, se obtienen metadatos como título, resumen, enlace y fuente.
- **ACM Digital Library**: Se realiza scraping usando `requests` y `BeautifulSoup` para extraer títulos, enlaces y tratar de identificar el enlace directo al PDF (si está disponible).

### Limitaciones:
- **Google Scholar**: Proporciona pocos enlaces directos a PDFs, ya que depende de la disponibilidad abierta.
- **ACM**: Muchos PDFs están restringidos por suscripción. El scraping depende de la estabilidad del HTML de la página.

---

## 2. Extracción de la Información

### PDF ➜ Texto
Se utiliza **PyMuPDF (fitz)** para abrir y leer el contenido completo de cada PDF.

```python
def extraer_texto_pdf(ruta_pdf):
    doc = fitz.open(ruta_pdf)
    texto = "".join([pagina.get_text() for pagina in doc])
    doc.close()
    return texto
```

---

## 3. Scripts del Proyecto

### Estructura de carpetas

```
proyecto_descarga/
│
├── main.py
├── requirements.txt
├── busqueda/
│   └── busqueda.py
├── descargas/
│   └── descargar_archivo.py
├── convertir/
│   └── convertir_json.py
└── data/
    ├── pdfs/
    └── jsons/
```

### `busqueda/busqueda.py`
Realiza búsquedas simultáneas en Google Scholar y ACM, guarda los resultados preliminares en `resultados_busqueda.json`.

### `descargas/descargar_archivo.py`
Descarga PDFs disponibles desde los enlaces obtenidos.

### `convertir/convertir_json.py`
Convierte el texto extraído a un JSON estructurado en el formato requerido para SFT.

---

## 4. Transformación al Formato SFT

Los datos se almacenan en formato JSON estructurado:

```json
[
  {
    "cve_id": "",
    "title": "Título del artículo",
    "description": "Resumen o los primeros 400 caracteres del contenido",
    "cvss_score": null,
    "cvss_vector": "",
    "products": [],
    "protocols": [],
    "vulnerability_type": "",
    "mitigation": "",
    "exploit_available": false,
    "fuente": "Google Scholar / ACM",
    "enlace": "https://..."
  }
]
```

---

## Estado Actual

-  Búsqueda en Google Scholar y ACM funcionando.
-  Descarga automática de PDFs si hay enlace directo.
-  Extracción de texto con PyMuPDF.
-  Conversión a JSON con estructura SFT.

---

##  Pendiente / Futuro

-  Añadir resumen y etiquetado automático con LLMs locales.
-  Mejorar la detección y descarga de PDFs en otras fuentes.
-  Desarrollar una interfaz web básica para gestionar criterios de búsqueda y visualizar resultados.
-  Automatizar el flujo completo desde `main.py`.

---

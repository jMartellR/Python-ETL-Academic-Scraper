import os
import requests
import fitz  # PyMuPDF
from bs4 import BeautifulSoup
import json

# ================================================
# 1. BÚSQUEDA (Google Scholar)
# ================================================
def buscar_articulos(query, max_resultados=1):
    resultados = []
    url = f"https://scholar.google.com/scholar?q={query.replace(' ', '+')}"
    headers = {"User-Agent": "Mozilla/5.0"}
    print(f"Buscando: {query}")
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")
    links = soup.select(".gs_or_ggsm a")

    for link in links:
        if link['href'].endswith(".pdf"):
            resultados.append(link['href'])
        if len(resultados) >= max_resultados:
            break
    return resultados

# ================================================
# 2. DESCARGA PDF
# ================================================
def descargar_pdf(url, nombre_archivo):
    os.makedirs("data/pdfs", exist_ok=True)
    ruta_destino = os.path.join("data/pdfs", nombre_archivo)
    print(f" Descargando PDF desde: {url}")
    response = requests.get(url)
    with open(ruta_destino, "wb") as f:
        f.write(response.content)
    print(f"PDF guardado en: {ruta_destino}")
    return ruta_destino

# ================================================
# 3. CONVERSIÓN A JSON ESTÁNDAR
# ================================================
def convertir_a_json(path_pdf, nombre_salida, enlace_pdf):
    os.makedirs("data/jsons", exist_ok=True)
    ruta_json = os.path.join("data/jsons", nombre_salida)
    print(f"Extrayendo texto de: {path_pdf}")
    doc = fitz.open(path_pdf)
    texto = "".join([pagina.get_text() for pagina in doc])
    json_data = [{
        "cve_id": "",
        "title": os.path.splitext(nombre_salida)[0].replace("_", " ").title(),
        "description": texto[:500].strip(),
        "cvss_score": None,
        "cvss_vector": "",
        "products": [],
        "protocols": [],
        "vulnerability_type": "",
        "mitigation": "",
        "exploit_available": False,
        "fuente": "Google Scholar",
        "enlace": enlace_pdf
    }]
    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(json_data, f, indent=2, ensure_ascii=False)
    print(f"JSON guardado en: {ruta_json}")
    return ruta_json

# ================================================
# 4. TRANSFORMACIÓN A FORMATO SFT
# ================================================
def transformar_a_sft(input_file, output_file):
    with open(input_file, "r", encoding="utf-8") as f:
        datos = json.load(f)

    sft_data = []
    for entrada in datos:
        cve_id = entrada.get("cve_id", "CVE-UNKNOWN")
        title = entrada.get("title", "")
        desc = entrada.get("description", "")
        cvss = entrada.get("cvss_score", "")
        vector = entrada.get("cvss_vector", "")
        producto = ", ".join(entrada.get("products", []))
        protocolo = ", ".join(entrada.get("protocols", []))
        mitigacion = entrada.get("mitigation", "")
        tipo = entrada.get("vulnerability_type", "")
        exploit = "Sí" if entrada.get("exploit_available") else "No"

        input_text = f"""Título: {title}
CVE: {cve_id}
CVSS: {cvss}
Vector: {vector}
Productos: {producto}
Protocolos: {protocolo}
Tipo: {tipo}
Descripción: {desc}
Exploit disponible: {exploit}"""

        output_text = f"""Esta vulnerabilidad afecta a {producto or 'productos no especificados'}. El tipo de ataque es {tipo or 'desconocido'} y puede ser explotado a través de {protocolo or 'protocolos no especificados'}, con un score CVSS de {cvss or 'N/A'}.
{desc if desc else ''}
{f"La mitigación recomendada es: {mitigacion}" if mitigacion else ""}"""

        sft_data.append({
            "instruction": f"Describe la vulnerabilidad {cve_id or 'desconocida'}",
            "input": input_text.strip(),
            "output": output_text.strip()
        })

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(sft_data, f, indent=2, ensure_ascii=False)

    print(f"Dataset SFT guardado en: {output_file} ({len(sft_data)} ejemplos)")

# ================================================
# 5. FLUJO PRINCIPAL
# ================================================
def main():
    query = "guerra de ucrania"
    print("Preparando carpetas...")
    os.makedirs("data", exist_ok=True)
    resultados = buscar_articulos(query)
    for i, url in enumerate(resultados):
        nombre_pdf = f"articulo_{i+1}.pdf"
        path_pdf = descargar_pdf(url, nombre_pdf)
        nombre_json = f"articulo_{i+1}.json"
        ruta_json = convertir_a_json(path_pdf, nombre_json, url)
        transformar_a_sft(ruta_json, "data/dataset_sft.json")
    print("Proceso completo. Revisa la carpeta ./data")

# ================================================
# EJECUCIÓN
# ================================================
if __name__ == "__main__":
    main()

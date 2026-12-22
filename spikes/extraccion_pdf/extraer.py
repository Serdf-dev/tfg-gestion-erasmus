"""Extrae la tabla A de un Learning Agreement con PyMuPDF o pdfplumber.

La lectura del PDF depende de cada librería. La interpretación de las tablas es común,
para que las diferencias de resultado se deban solo a la librería.
"""

import re

import pdfplumber
import pymupdf

ESTRATEGIAS = ("lines", "text")

pymupdf.no_recommend_layout()  # Evita un aviso que se mezcla con los resultados.


def tablas_pymupdf(ruta, estrategia):
    with pymupdf.open(ruta) as pdf:
        return [t.extract() for pagina in pdf for t in pagina.find_tables(strategy=estrategia)]


def tablas_pdfplumber(ruta, estrategia):
    ajustes = {"vertical_strategy": estrategia, "horizontal_strategy": estrategia}
    with pdfplumber.open(ruta) as pdf:
        return [tabla for pagina in pdf.pages for tabla in pagina.extract_tables(ajustes)]


def texto_pymupdf(ruta):
    with pymupdf.open(ruta) as pdf:
        return "\n".join(pagina.get_text() for pagina in pdf)


def texto_pdfplumber(ruta):
    with pdfplumber.open(ruta) as pdf:
        return "\n".join(pagina.extract_text() or "" for pagina in pdf.pages)


TABLAS = {"PyMuPDF": tablas_pymupdf, "pdfplumber": tablas_pdfplumber}
TEXTO = {"PyMuPDF": texto_pymupdf, "pdfplumber": texto_pdfplumber}


def limpiar(celda):
    return " ".join((celda or "").split())


def leer_semestre(texto):
    texto = texto.lower()
    if re.search(r"autumn|fall|winter|\b(1|1st|first)\b", texto):
        return 1
    if re.search(r"spring|summer|\b(2|2nd|second)\b", texto):
        return 2
    return None


def leer_ects(texto):
    encontrado = re.fullmatch(r"(\d+(?:[.,]\d+)?)(?:\s*ECTS)?", texto, re.IGNORECASE)
    return float(encontrado[1].replace(",", ".")) if encontrado else None


def leer_cabecera(fila):
    """Devuelve la posición de cada campo, o None si la fila no es una cabecera completa."""
    columnas = {}
    for i, celda in enumerate(fila):
        texto = limpiar(celda).lower()
        if "title" in texto or "name" in texto:
            columnas.setdefault("nombre", i)
        elif "code" in texto or "course no" in texto:
            columnas.setdefault("codigo", i)
        elif "semester" in texto or "term" in texto:
            columnas.setdefault("semestre", i)
        elif "credits" in texto or "ects" in texto:
            columnas.setdefault("ects", i)
    return columnas if len(columnas) == 4 else None


def interpretar(tablas):
    """Convierte las tablas en asignaturas, ignorando la tabla B y los totales."""
    asignaturas = []
    columnas, ancho = None, 0
    for tabla in tablas:
        if columnas and any(len(fila) != ancho for fila in tabla):
            columnas = None
        for fila in tabla:
            cabecera = leer_cabecera(fila)
            if cabecera:
                es_tabla_b = "sending" in limpiar(fila[cabecera["nombre"]]).lower()
                columnas, ancho = (None if es_tabla_b else cabecera), len(fila)
                continue
            if not columnas:
                continue
            valores = {campo: limpiar(fila[i]) for campo, i in columnas.items()}
            if not valores["codigo"] or not valores["nombre"]:
                continue
            valores["ects"] = leer_ects(valores["ects"])
            valores["semestre"] = leer_semestre(valores["semestre"])
            asignaturas.append(valores)
    return asignaturas


def extraer(ruta, libreria, estrategia="lines"):
    return interpretar(TABLAS[libreria](ruta, estrategia))

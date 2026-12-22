"""Genera Learning Agreements ficticios con su solución (JSON) para probar la extracción."""

import json
import sys
from io import BytesIO
from pathlib import Path

import pymupdf
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table

ESTILOS = getSampleStyleSheet()
NORMAL = ESTILOS["BodyText"]

CABECERA_A = [
    "Component code (if any)",
    "Component title at the Receiving Institution (as indicated in the course catalogue)",
    "Semester [e.g. autumn/spring; term]",
    "Number of ECTS credits (or equivalent)",
]
CABECERA_B = [
    "Component code (if any)",
    "Component title at the Sending Institution (as indicated in the course catalogue)",
    "Semester [e.g. autumn/spring; term]",
    "Number of ECTS credits (or equivalent) to be recognised",
]
ANCHOS = [28 * mm, 82 * mm, 32 * mm, 32 * mm]

REJILLA = [("GRID", (0, 0), (-1, -1), 0.5, colors.black), ("VALIGN", (0, 0), (-1, -1), "TOP")]
SOLO_HORIZONTALES = [
    ("LINEBELOW", (0, 0), (-1, -1), 0.5, colors.black),
    ("LINEABOVE", (0, 0), (-1, 0), 0.5, colors.black),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
]
SIN_LINEAS = [("VALIGN", (0, 0), (-1, -1), "TOP")]

CORTAS = [
    ("42310", "Bases de Datos", 6.0, 1),
    ("42315", "Sistemas Operativos", 6.0, 1),
    ("42322", "Ingeniería del Software", 6.0, 2),
    ("42330", "Redes de Computadores", 4.5, 2),
]
LARGAS = [
    ("42341", "Diseño y Evaluación de Sistemas Interactivos Centrados en la Persona", 6.0, 1),
    ("42342", "Aseguramiento de la Calidad y Gestión de la Configuración del Software", 4.5, 1),
    ("42343", "Seguridad de Sistemas Software y Protección de Datos Personales", 6.0, 2),
]
MUCHAS = [(f"425{i:02}", f"Asignatura Optativa {i}", 6.0, 1 + i % 2) for i in range(1, 46)]
ORIGEN = [("CS-201", "Databases", 6.0, 1), ("CS-305", "Operating Systems", 6.0, 1)]

ESTACION = {1: "autumn", 2: "spring"}
TERMINO = {1: "Fall", 2: "Spring"}


def _numero(valor):
    return f"{valor:g}"


def _filas(asignaturas):
    return [[c, n, ESTACION[s], _numero(e)] for c, n, e, s in asignaturas]


def _tabla(cabecera, filas, estilo, anchos=ANCHOS):
    celdas = [[Paragraph(texto, NORMAL) for texto in fila] for fila in [cabecera, *filas]]
    return Table(celdas, colWidths=anchos, style=estilo)


def _documento(ruta, *bloques):
    elementos = [
        Paragraph("Learning Agreement - Student Mobility for Studies", ESTILOS["Title"]),
        Paragraph("Student: Persona Ficticia. Sending Institution: Universidad Inventada.", NORMAL),
        Spacer(1, 8),
    ]
    for bloque in bloques:
        elementos += [bloque, Spacer(1, 8)]
    SimpleDocTemplate(str(ruta), pagesize=A4, title="LA ficticio").build(elementos)


def _estandar(ruta, asignaturas, estilo):
    _documento(
        ruta,
        Paragraph("Table A: Study programme at the Receiving Institution", NORMAL),
        _tabla(CABECERA_A, _filas(asignaturas), estilo),
        Paragraph("Table B: Recognition at the Sending Institution", NORMAL),
        _tabla(CABECERA_B, _filas(ORIGEN), estilo),
    )


def _otra_plantilla(ruta, asignaturas):
    """Columnas en otro orden, otros títulos y una fila de total."""
    filas = [[n, c, _numero(e), TERMINO[s]] for c, n, e, s in asignaturas]
    filas.append(["Total", "", _numero(sum(a[2] for a in asignaturas)), ""])
    _documento(
        ruta,
        Paragraph("Courses to be taken at the host university", NORMAL),
        _tabla(
            ["Course title", "Course No.", "Credits", "Term"],
            filas,
            REJILLA,
            [82 * mm, 28 * mm, 32 * mm, 32 * mm],
        ),
    )


def _escaneado(ruta, original):
    """Convierte la primera página en una imagen, sin capa de texto."""
    with pymupdf.open(original) as pdf:
        png = pdf[0].get_pixmap(dpi=120).tobytes("png")
    documento = SimpleDocTemplate(str(ruta), pagesize=A4)
    ancho = documento.width * 0.95
    documento.build([Image(BytesIO(png), width=ancho, height=ancho * A4[1] / A4[0])])


def generar(destino):
    """Crea los PDF y sus soluciones en `destino`."""
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    casos = {
        "1_plantilla_rejilla": CORTAS,
        "2_nombres_largos": LARGAS,
        "3_varias_paginas": MUCHAS,
        "4_solo_horizontales": LARGAS,
        "5_sin_lineas": CORTAS,
        "6_otra_plantilla": CORTAS,
        "7_escaneado": CORTAS,
    }
    for nombre, asignaturas in casos.items():
        ruta = destino / f"{nombre}.pdf"
        if nombre == "4_solo_horizontales":
            _estandar(ruta, asignaturas, SOLO_HORIZONTALES)
        elif nombre == "5_sin_lineas":
            _estandar(ruta, asignaturas, SIN_LINEAS)
        elif nombre == "6_otra_plantilla":
            _otra_plantilla(ruta, asignaturas)
        elif nombre == "7_escaneado":
            _escaneado(ruta, destino / "1_plantilla_rejilla.pdf")
        else:
            _estandar(ruta, asignaturas, REJILLA)
        solucion = [
            dict(zip(("codigo", "nombre", "ects", "semestre"), a, strict=True)) for a in asignaturas
        ]
        ruta.with_suffix(".json").write_text(
            json.dumps(solucion, ensure_ascii=False, indent=2), encoding="utf-8"
        )


if __name__ == "__main__":
    generar(sys.argv[1] if len(sys.argv) > 1 else "datos/ficticios")

"""Compara PyMuPDF y pdfplumber sobre una carpeta de LA con su solución.

Cada `x.pdf` necesita un `x.json` con la lista de asignaturas correctas (codigo, nombre, ects
y semestre). Solo se muestran métricas: ni el contenido ni los nombres de los archivos, porque
en los LA reales pueden incluir datos personales. Con --nombres se muestran los archivos.
"""

import argparse
import json
from pathlib import Path
from statistics import median
from time import perf_counter

from extraer import ESTRATEGIAS, TABLAS, TEXTO, extraer, limpiar

CAMPOS = ("codigo", "nombre", "ects", "semestre")
REPETICIONES = 3


def puntuar(esperadas, obtenidas):
    """Devuelve (campos correctos, filas que sobran), emparejando las filas más parecidas."""
    libres = list(obtenidas)
    correctos = 0
    for esperada in esperadas:
        aciertos = [sum(esperada[c] == fila[c] for c in CAMPOS) for fila in libres]
        if aciertos and max(aciertos) >= 2:
            mejor = aciertos.index(max(aciertos))
            correctos += aciertos[mejor]
            libres.pop(mejor)
    return correctos, len(libres)


def nombres_intactos(esperadas, texto):
    """Cuenta los nombres que aparecen seguidos, sin trozos de otras columnas en medio."""
    texto = limpiar(texto)
    return sum(limpiar(a["nombre"]) in texto for a in esperadas)


def cronometrar(funcion, *argumentos):
    tiempos = []
    for _ in range(REPETICIONES):
        inicio = perf_counter()
        resultado = funcion(*argumentos)
        tiempos.append(perf_counter() - inicio)
    return resultado, median(tiempos) * 1000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("carpeta", type=Path)
    parser.add_argument("--nombres", action="store_true", help="muestra los nombres de archivo")
    opciones = parser.parse_args()

    print("| LA | Librería | Estrategia | Campos correctos | Filas de más | Tiempo (ms) |")
    print("|---|---|---|---|---|---|")
    textos = []
    for numero, pdf in enumerate(sorted(opciones.carpeta.glob("*.pdf")), start=1):
        etiqueta = pdf.stem if opciones.nombres else f"LA {numero}"
        solucion = pdf.with_suffix(".json")
        if not solucion.exists():
            print(f"| {etiqueta} | - | - | sin solución JSON | - | - |")
            continue
        esperadas = json.loads(solucion.read_text(encoding="utf-8"))
        total = len(esperadas) * len(CAMPOS)
        for libreria in TABLAS:
            for estrategia in ESTRATEGIAS:
                inicio = f"| {etiqueta} | {libreria} | {estrategia} |"
                try:
                    obtenidas, ms = cronometrar(extraer, pdf, libreria, estrategia)
                except Exception as error:  # Solo el tipo: el mensaje podría incluir datos.
                    print(f"{inicio} error: {type(error).__name__} | - | - |")
                    continue
                correctos, sobran = puntuar(esperadas, obtenidas)
                print(f"{inicio} {correctos}/{total} | {sobran} | {ms:.0f} |")
            try:
                texto, ms = cronometrar(TEXTO[libreria], pdf)
            except Exception as error:
                textos.append(f"| {etiqueta} | {libreria} | error: {type(error).__name__} | - |")
                continue
            intactos = nombres_intactos(esperadas, texto)
            textos.append(f"| {etiqueta} | {libreria} | {intactos}/{len(esperadas)} | {ms:.0f} |")

    print("\n| LA | Librería | Nombres intactos en el texto plano | Tiempo (ms) |")
    print("|---|---|---|---|")
    print("\n".join(textos))


if __name__ == "__main__":
    main()

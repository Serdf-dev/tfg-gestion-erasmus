import json
import sys

import comparar
import pytest
from extraer import TABLAS, extraer, interpretar
from generar_la import CABECERA_A, generar


@pytest.fixture(scope="module")
def carpeta(tmp_path_factory):
    destino = tmp_path_factory.mktemp("la")
    generar(destino)
    return destino


@pytest.mark.parametrize("libreria", TABLAS)
@pytest.mark.parametrize(
    "caso", ["1_plantilla_rejilla", "2_nombres_largos", "3_varias_paginas", "6_otra_plantilla"]
)
def test_extrae_la_tabla_a_completa_si_hay_rejilla(carpeta, libreria, caso):
    solucion = json.loads((carpeta / f"{caso}.json").read_text(encoding="utf-8"))
    assert extraer(carpeta / f"{caso}.pdf", libreria) == solucion


@pytest.mark.parametrize("libreria", TABLAS)
def test_un_escaneado_no_devuelve_asignaturas(carpeta, libreria):
    assert extraer(carpeta / "7_escaneado.pdf", libreria) == []


def test_conserva_como_vacio_un_valor_ilegible():
    filas = interpretar([[CABECERA_A, ["1", "Física", "anual", "seis"]]])
    assert filas == [{"codigo": "1", "nombre": "Física", "ects": None, "semestre": None}]


def test_puntuar_cuenta_errores_ausencias_y_filas_de_mas():
    a = {"codigo": "1", "nombre": "A", "ects": 6.0, "semestre": 1}
    b = {"codigo": "2", "nombre": "B", "ects": 4.5, "semestre": 2}
    assert comparar.puntuar([a, b], [b, a]) == (8, 0)
    assert comparar.puntuar([a, b], [a | {"nombre": "X"}]) == (3, 0)
    assert comparar.puntuar([a], [a, b]) == (4, 1)


def test_el_informe_no_muestra_datos_ni_nombres_de_archivo(tmp_path, monkeypatch, capsys):
    (tmp_path / "Persona Ficticia.pdf").write_bytes(b"no es un PDF")
    (tmp_path / "Persona Ficticia.json").write_text(
        '[{"codigo": "42310", "nombre": "Bases de Datos", "ects": 6, "semestre": 1}]',
        encoding="utf-8",
    )
    monkeypatch.setattr(sys, "argv", ["comparar.py", str(tmp_path)])
    comparar.main()
    captura = capsys.readouterr()
    salida = captura.out + captura.err
    assert "LA 1" in salida and "error:" in salida
    assert "Ficticia" not in salida and "Bases de Datos" not in salida

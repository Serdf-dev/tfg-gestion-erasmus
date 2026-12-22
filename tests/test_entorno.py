"""Comprueba que las librerías de PDF funcionan en este entorno."""

import pdfplumber
import pymupdf
import pytest

TEXTO = "Learning Agreement"


@pytest.fixture
def pdf_de_prueba(tmp_path):
    ruta = tmp_path / "prueba.pdf"
    with pymupdf.open() as documento:
        documento.new_page().insert_text((72, 72), TEXTO)
        documento.save(ruta)
    return ruta


def test_pymupdf_lee_texto(pdf_de_prueba):
    with pymupdf.open(pdf_de_prueba) as documento:
        assert TEXTO in documento[0].get_text()


def test_pdfplumber_lee_texto(pdf_de_prueba):
    with pdfplumber.open(pdf_de_prueba) as documento:
        assert TEXTO in documento.pages[0].extract_text()

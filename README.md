# tfg-gestion-erasmus
TFG de ingeniería informática sobre la gestión académica de estudiantes de movilidad Erasmus

## Puesta en marcha

Requiere Python 3.15. En PowerShell, desde la carpeta del proyecto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
```

## Comprobaciones

Son las mismas que ejecuta la CI en cada push y pull request:

```powershell
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m pytest
```

## Datos reales

Los Learning Agreements y las hojas de cupos contienen datos personales. Guárdalos en `datos/`,
que está excluida de git, y no los subas nunca al repositorio.

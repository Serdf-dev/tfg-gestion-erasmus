# Product Goals y Sprint 1

*Asistente basado en modelos de lenguaje para la gestión académica de estudiantes de movilidad Erasmus*

| Product Goal | Periodo | Objetivo | Sprints |
|---|---|---|---|
| PG1. Registro automático de estudiantes visitantes | 1 dic 2026 – 7 mar 2027 | El coordinador carga un Learning Agreement y registra sus asignaturas en la hoja de control de plazas, con aviso cuando se alcanza el cupo máximo. | 1–5 |
| PG2. Reconocimiento de calificaciones de estudiantes salientes | 8 mar – 18 abr 2027 | El coordinador genera el documento de reconocimiento (.docx) a partir del Transcript of Records, aplicando la tabla de equivalencias de la normativa de movilidad. | 6–8 |
| PG3. Validación de horarios y evaluación del sistema | 19 abr – 16 may 2027 | La herramienta detecta solapes entre las sesiones de las asignaturas del Learning Agreement, y se evalúa la precisión de la extracción comparando distintos modelos (local SIMD y comercial). | 9–10 |
| Cierre de la memoria | 17 – 31 may 2027 | La memoria se redacta en paralelo desde el inicio y se cierra en este periodo. | — |

## Sprint 1 (todo spikes)

**Sprint Goal:** comprobar que la tecnología permite extraer las asignaturas de un LA real y leer la hoja de cupos.

### Issues

Los tres primeros siguen el orden de prioridad anotado a mano; los otros dos no tienen número.

1. Montar el entorno Python, el repositorio, GitHub Projects y una CI mínima.
2. Probar PyMuPDF y pdfplumber con 3–5 LA reales y comparar cómo extraen la tabla de asignaturas.
3. Conseguir acceso al servidor del SIMD (vLLM) y hacer una primera llamada al modelo («Hola Mundo»).

- Probar la salida estructurada (JSON con esquema) del LLM y validarla con Pydantic.
- Leer una copia del Excel de cupos con openpyxl y analizar su estructura: hojas, celdas combinadas, macros.

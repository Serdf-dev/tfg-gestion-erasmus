# Spike: extracción de la tabla de asignaturas con PyMuPDF y pdfplumber

**Estado:** primera criba con LA ficticios. Falta repetirla con 3–5 LA reales para cerrar el spike.

## Pregunta

¿Pueden PyMuPDF o pdfplumber extraer la tabla A de un Learning Agreement (código, nombre, ECTS y
semestre)? ¿Cuál conviene usar?

## Conclusión provisional

- **Con todas las líneas de la tabla dibujadas, ambas aciertan todos los campos.** No hay diferencia
  de precisión entre ellas.
- **Sin líneas verticales, ninguna sirve por sí sola.** Tampoco con PDF escaneados, que necesitan OCR.
- **Recomendación:** usar pdfplumber para las tablas. Empata en precisión y su licencia (MIT) es más
  flexible que la de PyMuPDF (AGPL 3.0 o comercial).
- **Texto para el LLM:** queda abierto. En estas pruebas PyMuPDF conservó mejor los nombres largos.

## Método

- Siete LA ficticios generados con reportlab, una librería ajena a la comparación. Imitan la
  estructura de la plantilla Erasmus+, pero no son el documento oficial.
- Se prueban dos formas de detectar tablas: `lines` (por las líneas dibujadas) y `text` (por la
  alineación del texto), con los ajustes por defecto.
- La interpretación de las tablas es la misma para las dos librerías. Descarta la tabla B y los totales.
- Se cuentan los campos idénticos a la solución. El tiempo es la mediana de 3 repeticiones en un
  solo equipo, así que es orientativo.

## Resultados

Campos correctos de la tabla A. Ninguna combinación añadió filas de más.

| LA ficticio | PyMuPDF `lines` | pdfplumber `lines` | PyMuPDF `text` | pdfplumber `text` |
|---|---|---|---|---|
| Plantilla con rejilla | 16/16 | 16/16 | 0/16 | 0/16 |
| Nombres en varias líneas | 12/12 | 12/12 | 0/12 | 0/12 |
| Tabla en varias páginas | 180/180 | 180/180 | 0/180 | 0/180 |
| Solo líneas horizontales | 0/12 | 0/12 | 0/12 | 0/12 |
| Sin líneas | 0/16 | 0/16 | 0/16 | 0/16 |
| Otra plantilla, con rejilla | 16/16 | 16/16 | 16/16 | 16/16 |
| Escaneado (sin texto) | 0/16 | 0/16 | 0/16 | 0/16 |

Con `lines`, cada LA digital tardó entre 15 y 126 ms, sin diferencias relevantes para este uso.

### Texto plano

Asignaturas cuyo nombre aparece seguido, sin trozos de otras columnas en medio. Importa porque es el
texto que recibiría el LLM.

| LA ficticio | PyMuPDF | pdfplumber |
|---|---|---|
| Plantilla con rejilla | 4/4 | 4/4 |
| Nombres en varias líneas | 3/3 | 0/3 |
| Tabla en varias páginas | 45/45 | 45/45 |
| Solo líneas horizontales | 3/3 | 0/3 |
| Sin líneas | 4/4 | 4/4 |
| Otra plantilla, con rejilla | 4/4 | 4/4 |
| Escaneado (sin texto) | 0/4 | 0/4 |

## Análisis

- Con `text`, un 0 no significa que no se lea nada. Ambas librerías separan bien códigos, semestres y
  ECTS, pero parten los nombres («Bases de Datos» sale como `Bases de Da` y `tos`) y reparten la
  cabecera en varias filas. Nuestro intérprete exige la cabecera completa en una sola fila; si no la
  reconoce, descarta la tabla entera y todos sus campos cuentan como fallo.
- «Otra plantilla» funciona con `text` porque sus títulos son cortos y caben en una línea, igual que
  los nombres. El acierto se debe a ese diseño sencillo, no a que `text` sea fiable.
- Un intérprete más tolerante recuperaría parte de los campos con `text`, pero tendría que recomponer
  los nombres partidos. No se ha probado.
- pdfplumber lee el texto línea a línea. Si un nombre ocupa dos, intercala el semestre y los ECTS.
  PyMuPDF sigue el orden interno del PDF, que aquí va celda a celda; otro programa podría guardarlo
  en otro orden.
- Para tablas sin líneas, el texto plano sí conserva los datos, así que es el caso en el que el LLM
  puede aportar más.

## Limitaciones

- Con datos ficticios se ve qué formatos fallan, no qué fiabilidad habrá con LA reales.
- No se han probado formularios rellenables, celdas combinadas ni páginas giradas.
- Los créditos de universidades de fuera de Europa pueden no ser ECTS. El extractor lee el número,
  pero no lo convierte.

## Cómo repetirlo

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe spikes\extraccion_pdf\generar_la.py datos\ficticios
.\.venv\Scripts\python.exe spikes\extraccion_pdf\comparar.py datos\ficticios --nombres
```

### Con LA reales

1. Guardar los PDF en `datos/reales/`, que está excluida de git.
2. Crear junto a cada `x.pdf` un `x.json` con las asignaturas correctas, revisado a mano:

   ```json
   [{"codigo": "42310", "nombre": "Bases de Datos", "ects": 6, "semestre": 1}]
   ```

3. Ejecutar la comparación sin `--nombres`. Solo muestra métricas, sin contenido ni nombres de archivo:

   ```powershell
   .\.venv\Scripts\python.exe spikes\extraccion_pdf\comparar.py datos\reales
   ```

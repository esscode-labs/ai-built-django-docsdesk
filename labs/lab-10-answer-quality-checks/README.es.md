# Laboratorio 10: ¿la cita respalda de verdad la respuesta?

Lección 10. Tiempo: hasta 8 minutos. Sin conexión; sin clave, sin red.

Inicio: `python tools/checkout_lesson.py 10 --start` y luego `cd work`.

1. Ejecuta `python -m pytest -q tests/test_quality.py`. Toda respuesta cuenta como totalmente respaldada.
2. En `docsdesk/quality.py` escribe `support_ratio`: toma las palabras con contenido de la respuesta (sin las marcas de cita, con `tokenize`) y devuelve la proporción de ellas que también aparece en el fragmento. Sin palabras con contenido da 0.0.
3. Ejecuta también `tests/test_quality_gate.py` y después, desde la raíz del playground: `python -m checks lab-10`. Luego ejecuta `python tools/sweep.py` y lee la tabla.

Archivos: `docsdesk/quality.py`.
Opcional: añade una pregunta de referencia tuya a `eval/golden.json` y mira si la barrera sigue pasando.

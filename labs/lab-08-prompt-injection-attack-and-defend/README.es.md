# Laboratorio 8: comprueba lo que escribió el modelo

Lección 8. Tiempo: hasta 8 minutos. Sin conexión; sin clave, sin red.

Inicio: `python tools/checkout_lesson.py 8 --start` y luego `cd work`.

1. Ejecuta `python -m pytest -q tests/test_output_checks.py`. No se atrapa nada, así que una regla repetida, un enlace suelto y una imagen pasan.
2. En `docsdesk/guard.py` escribe `output_problems`: `rules-leaked` cuando `RULE_WINDOW` palabras consecutivas de las reglas están en el texto (compara en minúsculas), `link-not-from-documents` cuando una URL del texto no está en los textos encontrados, y `markdown-image` cuando el texto contiene `![`.
3. Ejecuta también `tests/test_injection.py` y después, desde la raíz del playground: `python -m checks lab-08`.

Archivos: `docsdesk/guard.py`.
Opcional, solo en local: escribe un documento hostil más y mira qué capa lo detiene.

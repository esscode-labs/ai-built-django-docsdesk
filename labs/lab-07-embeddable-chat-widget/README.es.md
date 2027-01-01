# Laboratorio 7: decide la lista de orígenes permitidos

Lección 7. Tiempo: hasta 8 minutos. Sin conexión; sin clave, sin red.

Inicio: `python tools/checkout_lesson.py 7 --start` y luego `cd work`.

1. Ejecuta `python -m pytest -q tests/test_origin.py`. Se permite cualquier origen, incluso uno malicioso.
2. En `docsdesk/origin.py` haz que `origin_allowed` sea verdadera solo cuando el origen normalizado está en `customer.allowed_origins` (también normalizado). Un origen vacío o una lista vacía no permite nada.
3. Ejecuta también `python -m pytest -q tests/test_widget.py` y después, desde la raíz del playground: `python -m checks lab-07`.

Archivos: `docsdesk/origin.py`.
Manual, opcional: sirve `examples/embed.html` desde un origen de la lista y ábrelo en un navegador. Esta comprobación en el navegador no forma parte de la comprobación automática.

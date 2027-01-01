# Laboratorio 6: sin fuente, sin llamada al modelo

Lección 6. Tiempo: hasta 8 minutos. Sin conexión; sin clave, sin red.

Inicio: `python tools/checkout_lesson.py 6 --start` y luego `cd work`.

1. Ejecuta `python -m pytest -q tests/test_answer.py`. Una pregunta sin fragmento de sustento llega igualmente al modelo.
2. En `docsdesk/answering.py` llama al modelo solo cuando `hits` no está vacío (la línea que dice `if True`).
3. Ejecuta los tests, incluido `tests/test_pipeline.py`, y después, desde la raíz del playground: `python -m checks lab-06`.

Archivos: `docsdesk/answering.py`.
Opcional, solo en local: pídele a tu agente que ataque el endpoint con cinco preguntas que no tengan fuente y que muestre la salida.

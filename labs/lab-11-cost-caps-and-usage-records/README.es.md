# Laboratorio 11: dinero sin floats

Lección 11. Tiempo: hasta 8 minutos. Sin conexión; sin clave, sin red.

Inicio: `python tools/checkout_lesson.py 11 --start` y luego `cd work`.

1. Ejecuta `python -m pytest -q tests/test_costs.py`. El costo es un float, no está redondeado hacia arriba y el código usa `float`.
2. En `docsdesk/costs.py` calcula el costo solo con `Decimal`: tokens por la tarifa, dividido entre `Decimal(1000)`, y después `quantize(Decimal("0.0001"), rounding=ROUND_UP)`.
3. Ejecuta también `tests/test_caps.py` y después, desde la raíz del playground: `python -m checks lab-11`.

Archivos: `docsdesk/costs.py`.
Opcional, solo en local: pídele a tu agente que busque cualquier otro lugar del proyecto por donde el dinero o los tokens pasen por un float.

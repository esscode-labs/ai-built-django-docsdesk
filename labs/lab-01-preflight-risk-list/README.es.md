# Laboratorio 1: escribe la lista de riesgos antes de cualquier código

Lección 1. Tiempo: hasta 8 minutos. Sin conexión; sin clave, sin red.

Inicio: `python tools/checkout_lesson.py 1 --start` y luego `cd work`.

1. Abre `THREATS.md`. De D1 a D8 tienen una línea Risk y `TODO` en Defence, Test idea y Lecture.
2. Para cada amenaza escribe una Defence (qué la detiene), una Test idea (qué lo demuestra) y una Lecture (dónde la construimos, como `3.5`). El esquema del curso está en la lección.
3. Deja Status en `open`. Añade una amenaza tuya como D9 con los cinco campos. Piensa en una forma de que el bot parezca más seguro de lo que está.
4. Ejecuta la comprobación desde la raíz del playground: `python -m checks lab-01`.

Archivos: `THREATS.md` (y `tests/test_threats.py`, la comprobación que lo lee).
Opcional, solo en local: pídele a tu agente, en modo plan, que revise tu lista y nombre una amenaza que falte. Nunca le des datos reales ni una clave.

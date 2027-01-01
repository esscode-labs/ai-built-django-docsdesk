# Laboratorio 13: la búsqueda

Lección 13. Tiempo: hasta 8 minutos propios más la ejecución del crítico. Sin conexión.

Inicio: `python tools/start_hunt.py` y luego `cd work`. Construye `work/` a partir de el snapshot limpio de la lección 13 y le superpone seis defectos plantados. Los parches vienen empaquetados en `hunt/hunt-final.pack`, así que el código con defectos no se puede explorar en el árbol de carpetas. Es una cortesía contra los spoilers casuales, no seguridad: no lo desempaquetes a mano, eso son las respuestas.

1. Ejecuta `python -m pytest -q` en `work/`. Solo falla el test del formato de hallazgos. Los tests del proyecto no atrapan los defectos plantados; ese es el sentido.
2. Lee `docs/critic-prompt.md`. Dale el prompt a un revisor de solo lectura (o haz tú mismo de crítico) y pide hallazgos, cada uno con su reproducción.
3. Escribe al menos cinco hallazgos en `findings.md`, un bloque `## F1` cada uno, con `Where: path/file.py::name`.
4. Ejecuta la comprobación desde la raíz del playground: `python -m checks lab-13`. Necesitas cinco de seis.
5. Opcional: arregla lo que encontraste, añade un test que fallara primero y escribe una entrada al estilo de `EVIDENCE.md`.

Archivos: `findings.md`. La lista de defectos está sellada como hashes en `checks/sealed.py`; la comprobación nunca la imprime.

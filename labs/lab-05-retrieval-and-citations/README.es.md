# Laboratorio 5: puntúa con BM25

Lección 5. Tiempo: hasta 8 minutos. Sin conexión; sin modelo, sin descargas.

Inicio: `python tools/checkout_lesson.py 5 --start` y luego `cd work`.

1. Ejecuta `python -m pytest -q tests/test_retrieval.py`. El puntuador solo cuenta las palabras coincidentes.
2. En `docsdesk/retrieval.py` escribe `bm25_scores`: para cada palabra de la pregunta, el idf por la frecuencia por el factor de longitud, y se suma. La fórmula está en la lección y en la pista.
3. Vuelve a ejecutar los tests y después, desde la raíz del playground: `python -m checks lab-05`.

Archivos: `docsdesk/retrieval.py`.
Opcional: cambia `RETRIEVAL_MIN_COVERAGE` y mira qué preguntas empiezan o dejan de encontrar una fuente.

# Laboratorio 4: rechaza la subida mala

Lección 4. Tiempo: hasta 8 minutos. Sin conexión; SQLite en memoria.

Inicio: `python tools/checkout_lesson.py 4 --start` y luego `cd work`.

1. Ejecuta `python -m pytest -q tests/test_ingest.py`. Entran ejecutables, archivos binarios y archivos enormes.
2. En `docsdesk/ingest.py` escribe `validate_upload`: sufijo, tamaño, un byte NUL, UTF-8, texto vacío, y cada uno lanza `UploadRejected` con un mensaje que nunca repite el contenido del archivo.
3. Vuelve a ejecutar los tests y después, desde la raíz del playground: `python -m checks lab-04`.

Archivos: `docsdesk/ingest.py`.
Opcional: añade D9 (subidas duplicadas) primero como test y después el código.

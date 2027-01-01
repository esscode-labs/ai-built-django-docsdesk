# Laboratorio 3: limita cada lectura a un solo cliente

Lección 3. Tiempo: hasta 8 minutos. Sin conexión; SQLite en memoria.

Inicio: `python tools/checkout_lesson.py 3 --start` y luego `cd work`.

1. Ejecuta `python -m pytest -q tests/test_models.py`. Las filas del cliente A le llegan al cliente B.
2. En `docsdesk/models.py` haz que `TenantQuerySet.for_customer` filtre por el cliente.
3. Ejecuta también `python -m pytest -q tests/test_scoping.py`: lee el código y falla cuando un módulo lee filas de clientes sin `for_customer`.
4. Ejecuta la comprobación desde la raíz del playground: `python -m checks lab-03`.

Archivos: `docsdesk/models.py`.
Opcional: añade al código una línea que lea `Chunk.objects.all()` y mira cómo el test de límites la nombra.

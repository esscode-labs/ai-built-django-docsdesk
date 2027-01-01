# Laboratorio 12: datos de clientes, de la ocultación a la prueba del borrado

Lección 12. Tiempo: hasta 18 minutos. Sin conexión; sin clave, sin red. Fundamentos de ingeniería, no asesoría legal.

Inicio: `python tools/checkout_lesson.py 12 --start` y luego `cd work`.

El proyecto ya oculta, lleva un inventario, limpia y borra. Cuatro piezas tienen un defecto plantado. Ejecuta los tests archivo por archivo y arregla cada vez el primer fallo.

1. `python -m pytest -q tests/test_privacy.py`. Una mayúscula en una dirección se cuela por el patrón. Arregla `EMAIL` en `docsdesk/privacy.py` (una clase de caracteres por cada parte). Un patrón nunca encuentra los nombres; el test que lo dice debe seguir pasando.
2. `python -m pytest -q tests/test_retention.py`. La tarea conserva las filas equivocadas. Arregla la comparación en `docsdesk/retention.py` para que se borren las respuestas MÁS ANTIGUAS que la regla.
3. `python -m pytest -q tests/test_erase.py`. `customer.delete()` elimina las filas, pero un registro también es un almacén. En `delete_customer` de `docsdesk/erase.py`: borra dentro de una sola transacción, limpia las líneas del registro del cliente, vuelve a contar con `count_rows`, lanza `ErasureIncomplete` si queda algo y solo entonces escribe el `DeletionRecord`.
4. `python -m pytest -q tests/test_subprocessors.py`. En `problems` de `docsdesk/subprocessors.py`: un proveedor nombrado por el inventario pero que no está en la lista es una pregunta abierta, y también lo es un proveedor de la lista que nada usa.
5. Desde la raíz del playground: `python -m checks lab-12`. Después ejecuta `python -m docsdesk.subprocessors` dentro de `work/` y lee las dos preguntas abiertas que imprime. Son honestas: los proveedores de ejemplo son ficticios y todos los estados son ejemplos.

Archivos: `docsdesk/privacy.py`, `docsdesk/retention.py`, `docsdesk/erase.py`, `docsdesk/subprocessors.py`.
Opcional, solo en local: pídele a tu agente que añada un campo de texto nuevo a un modelo y mira cómo `test_every_text_field_is_declared...` falla hasta que lo declares.

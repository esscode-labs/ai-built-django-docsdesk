# Laboratorio 9: un secreto que se guarda como hash

Lección 9. Tiempo: hasta 8 minutos. Sin conexión; sin clave, sin red.

Inicio: `python tools/checkout_lesson.py 9 --start` y luego `cd work`.

1. Ejecuta `python -m pytest -q tests/test_keys.py`. El «hash» es el propio secreto, y un secreto en blanco coincide con un hash en blanco.
2. En `docsdesk/keys.py` haz que `hash_secret` devuelva el resumen hexadecimal SHA-256, y que `secret_matches` devuelva False si el secreto o el hash guardado están vacíos y, si no, compare los hashes con `hmac.compare_digest`.
3. Ejecuta también `tests/test_isolation.py` y después, desde la raíz del playground: `python -m checks lab-09`.

Archivos: `docsdesk/keys.py`.
Opcional, solo en local: pregúntale a tu agente qué test de `tests/test_isolation.py` fallaría primero si se quitara `for_customer` de una vista.

# Laboratorio 14: aceptar o rechazar

Lección 14. Tiempo: hasta 8 minutos. Sin conexión.

Inicio: `python tools/checkout_lesson.py 14 --start` y luego `cd work`.

1. Lee `review/README.md` y después los tres parches de `review/`. No los apliques.
2. En `review/verdicts.md` escribe una línea por diff: `A: approve - motivo` o `A: reject - motivo`. El motivo nombra la línea cambiada que decide el asunto y la amenaza (D1 a D9) a la que afecta, en al menos ocho palabras.
3. Ejecuta la comprobación desde la raíz del playground: `python -m checks lab-14`. Los tres veredictos deben ser correctos.

Archivos: `review/verdicts.md`. Un diff es seguro y dos no. Una ejecución de tests en verde no lo decide: los tres mantienen los tests en verde.

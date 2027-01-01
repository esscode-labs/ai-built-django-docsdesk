# Laboratorio 2: haz que el límite rechace antes de la llamada

Lección 2. Tiempo: hasta 8 minutos. Sin conexión; sin clave, sin red.

Inicio: `python tools/checkout_lesson.py 2 --start` y luego `cd work`.

1. Ejecuta `python -m pytest -q tests/test_budget.py`. La llamada que supera el límite llega igualmente al modelo stub.
2. En `docsdesk/ai/budget.py` escribe `RunBudget.check`: lanza `BudgetExceeded` cuando los tokens ya usados más los planificados superan el límite.
3. Vuelve a ejecutar los tests y después, desde la raíz del playground: `python -m checks lab-02`.
4. Ejecuta también `python -m checks key-hygiene` para ver pasar el escáner de claves.

Archivos: `docsdesk/ai/budget.py`.
Opcional, solo en local: crea un `.env` a partir de `.env.example`, fija primero un límite de gasto en tu proveedor y prueba el modo en línea con una pregunta. Nunca pegues la clave en ningún otro sitio.

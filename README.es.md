# Aplicaciones Django hechas con IA, sección 3: playground de DocsDesk (lecciones 3.1 a 3.15)

Para usar con el curso. Datos sintéticos, clientes ficticios (Harbor Cafe y Pine Street Clinic).

Un pequeño asistente de soporte construido paso a paso con una estructura de seguridad alrededor: primero una lista de amenazas, un modelo detrás de una sola interfaz con un stub sin conexión por defecto, un límite duro que se comprueba antes de cada llamada al modelo, una clave que no puede imprimirse sola, filas que pertenecen a un solo cliente, una búsqueda por palabras clave que nunca cruza de un cliente a otro y respuestas que llevan citas o dicen «no lo sé». Cada laboratorio funciona **sin conexión**: sin clave, sin red, con SQLite para los tests. Las lecciones 1 a 6 construyen el camino hasta una búsqueda y una respuesta que funcionan; las lecciones 7 a 11 añaden el widget insertable (lista de orígenes permitidos, límites de frecuencia), la defensa contra documentos que dan órdenes, una batería de tests de aislamiento con claves públicas y secretas, comprobaciones de calidad de las respuestas con una barrera contra el empeoramiento y límites de gasto por cliente y globales; la lección 12 trata los datos de los clientes (un inventario de datos, ocultación antes del modelo, una tarea de conservación, un camino de borrado con prueba, una lista de subencargados); las lecciones 13 a 15 son la búsqueda de defectos plantados, una revisión de diff y el archivo de evidencias final.

## Empieza en 3 pasos

**GitHub Codespaces o un dev container**
1. Haz clic en "Use this template" y luego en "Open in a codespace" (o en "Reopen in Container" en VS Code).
2. Espera a que se construya el contenedor; instala solo los paquetes fijados.
3. Ejecuta `python -m checks all --solutions`. Deberías ver quince líneas PASS.

**En local (Python 3.12 o superior)**
1. Clona el repositorio y abre la carpeta.
2. `python -m venv .venv`, actívalo y ejecuta `pip install -r requirements.txt`.
3. `python -m checks all --solutions`.

## Cómo funciona

- `lessons/NN-slug/`: todo el proyecto tal como queda después de la lección NN. Es pequeño. Cada uno tiene su propio `pytest -q` que pasa. La lección 1 es solo la lista de riesgos; Django empieza en la lección 2.
- `labs/lab-NN-slug/`: las instrucciones del laboratorio y los archivos de `starter/`. Un starter es el snapshot de la lección con una pieza quitada o rota.
- `work/`: tu copia. `python tools/checkout_lesson.py 4 --start` deja ahí el inicio del laboratorio 4. `python tools/checkout_lesson.py 4` deja ahí la lección 4 terminada, para ponerte al día.
- `python -m checks lab-04` comprueba `work/`. Imprime PASS, o FAIL con el primer problema y una pista. `python -m checks all` comprueba todos los laboratorios presentes en `work/`. Añade `--solutions` para comprobar las soluciones de referencia.
- `python -m checks quality-gate` ejecuta la barrera de regresión del conjunto de referencia sobre el proyecto terminado; `python tools/sweep.py` (dentro de la lección 10 o posterior) imprime el barrido del umbral.
- `python -m checks key-hygiene` falla si aparece una cadena con forma de clave en cualquier parte de este playground.
- `hooks/pre-commit` (dentro de cada snapshot desde la lección 2): cópialo a `.git/hooks/` en tu propio proyecto; rechaza un commit que añada una cadena con forma de clave o un archivo `.env`.
- `tests/`: `pytest -q` prueba el propio playground (los starters fallan con una pista, las soluciones pasan, no hay cadenas con forma de clave y las trampas plantadas siguen ocultas).

Cuando este playground se publique como su propio repositorio de plantilla, cada snapshot `lessons/NN-slug/` pasará a ser una etiqueta de git `lesson-NN`, y `git checkout lesson-NN` sustituirá al script de checkout.

## Laboratorios

| Laboratorio | Lección | Carpeta | Qué haces | Comprobación |
|---|---|---|---|---|
| 01 | 3.1 | `labs/lab-01-preflight-risk-list/` | terminar THREATS.md y añadir tu propia D9 | `python -m checks lab-01` |
| 02 | 3.2 | `labs/lab-02-offline-mode-and-your-own-key/` | hacer que el límite rechace antes de la llamada | `python -m checks lab-02` |
| 03 | 3.3 | `labs/lab-03-data-model-and-tenant-isolation/` | limitar cada lectura a un solo cliente | `python -m checks lab-03` |
| 04 | 3.4 | `labs/lab-04-upload-and-chunk-documents/` | rechazar la subida mala | `python -m checks lab-04` |
| 05 | 3.5 | `labs/lab-05-retrieval-and-citations/` | puntuar con BM25 | `python -m checks lab-05` |
| 06 | 3.6 | `labs/lab-06-answer-endpoint-and-stub-model/` | sin fuente, sin llamada al modelo | `python -m checks lab-06` |
| 07 | 3.7 | `labs/lab-07-embeddable-chat-widget/` | decide la lista de orígenes permitidos | `python -m checks lab-07` |
| 08 | 3.8 | `labs/lab-08-prompt-injection-attack-and-defend/` | comprobar lo que escribió el modelo | `python -m checks lab-08` |
| 09 | 3.9 | `labs/lab-09-isolation-hardening/` | un secreto guardado como hash | `python -m checks lab-09` |
| 10 | 3.10 | `labs/lab-10-answer-quality-checks/` | si la cita respalda la respuesta | `python -m checks lab-10` |
| 11 | 3.11 | `labs/lab-11-cost-caps-and-usage-records/` | dinero sin floats | `python -m checks lab-11` |
| 12 | 3.12 | `labs/lab-12-customer-data-lifecycle/` | arreglar cuatro defectos plantados: ocultación, conservación, borrado con prueba, lista de subencargados | `python -m checks lab-12` |
| 13 | 3.13 | `labs/lab-13-qa-hunt-planted-bugs/` | encontrar cinco de seis defectos plantados (`python tools/start_hunt.py`) | `python -m checks lab-13` |
| 14 | 3.14 | `labs/lab-14-review-a-diff/` | aceptar o rechazar tres diffs | `python -m checks lab-14` |
| 15 | 3.15 | `labs/lab-15-final-checkpoint-evidence/` | terminar el archivo de evidencias (la tarea está en `assignment/`) | `python -m checks lab-15` |

## Modo sin conexión y tu propia clave

- Por defecto es `DOCSDESK_MODE=offline`: un modelo stub determinista. Sin clave, sin red y sin importar ningún paquete de proveedor.
- El modo en línea es opcional. Creas tu propia clave en tu proveedor, primero fijas allí un límite mensual de gasto y compruebas que existe, y luego pones la clave en un `.env` que git ignora, en tu propio equipo (mira `.env.example`). Nunca la pegues en un chat, un registro ni un archivo de lección. El proyecto la envuelve en `Secret`, que se imprime como `Secret(***)`.
- El curso no cita ningún precio ni límite de proveedor. El límite por ejecución de este proyecto cuenta tokens, estimados sin conexión como una palabra por token; es una red de seguridad, no una factura.
- El paquete extra opcional para el modo en línea no está fijado en `requirements.txt` a propósito: instala el paquete del proveedor que nombra su documentación, en la versión que elijas.

## Límites honestos

- **El adaptador en línea no se ejecutó aquí contra un proveedor real.** Su forma (constructor del cliente con una clave de API, una llamada de mensajes con modelo, máximo de tokens, sistema y mensajes, bloques de respuesta de tipo texto, uso con el número de tokens de entrada y de salida) se comprobó con la documentación del SDK de Python del proveedor, y el adaptador se prueba con un cliente falso con esa forma. Revisa la documentación de la versión de tu SDK antes de fiarte. No se usan las clases de error del proveedor: todo fallo se convierte en un solo `ModelError` sin la clave ni el prompt.
- **La búsqueda es una búsqueda por palabras clave**, una puntuación al estilo BM25 sobre los fragmentos de un solo cliente con una pequeña regla de plurales. No puede emparejar sinónimos. Los embeddings son una lección opcional posterior y no forman parte de ninguna comprobación.
- **El límite de tokens usa un recuento de palabras**, no un tokenizador real. Los límites mensuales de dinero usan tarifas de demostración FICTICIAS (centavos por 1000 tokens) en `Decimal`; pon las tarifas de tu proveedor en `.env` desde su página de precios. Una carrera entre dos peticiones que cruzan un límite en el mismo instante solo se evita en PostgreSQL (bloqueo de fila) y aquí no se prueba.
- **El widget protege a los navegadores, no al presupuesto.** La lista de orígenes permitidos impide que otras páginas web usen el widget de un cliente; un script fuera de un navegador puede enviar cualquier `Origin`. Los límites de frecuencia y los topes mensuales protegen el presupuesto. El límite de frecuencia vive en la caché local de un solo proceso; un despliegue real necesita una caché compartida y un proxy de confianza configurado. El widget es JavaScript puro, comprobado con tests que lo leen y con una página manual de navegador (`examples/embed.html`); no se incluye ningún test automático de navegador.
- **La defensa contra instrucciones inyectadas es por capas e incompleta.** La alarma al subir es una lista de frases que una redacción educada esquiva; el stub «obey» es la simulación de un modelo crédulo, no uno real. Los modelos reales varían, así que el proyecto además no le da herramientas al modelo y muestra las respuestas como texto plano.
- **El conjunto de referencia tiene dieciséis preguntas.** Es una comprobación de humo y una barrera de regresión, no una medida de calidad. Contiene a propósito un fallo conocido.
- **Los hooks, los permisos y los tests reducen el riesgo; no son un sandbox.** Ejecuta un agente solo en una máquina o un contenedor desechables y nunca con datos reales. La sintaxis de los ajustes y los hooks del agente depende de la versión de tu herramienta: revisa la documentación de tu versión.
- **Las copias con defectos plantados** para la búsqueda no están en el árbol de carpetas: `hunt/hunt-final.pack` (seis defectos para el laboratorio 13) y `hunt/hunt-traps.pack` (cinco defectos de la primera mitad) son conjuntos de parches en zlib y base64, una cortesía contra los spoilers casuales, no seguridad. Por favor, no los desempaquetes antes de la búsqueda. `lessons/NN-...` son los estados limpios.

- **Los datos de clientes (lección 12) son fundamentos de ingeniería, no asesoría legal.** La ocultación es una lista de patrones: encuentra correos, números de tarjeta (con dígito de control) y números que parecen un teléfono, y no puede encontrar nombres ni texto libre. Los números de conservación son ejemplos. Borrar a un cliente cubre las tablas de este proyecto y su registro de eventos, no las copias de seguridad, ni el lado del proveedor del modelo, ni ninguna copia que hayas hecho a mano. Los proveedores de `data/subprocessors.json` son ficticios y todos sus estados son ejemplos; los campos de región dicen `UNVERIFIED` a propósito.

## Solución de problemas

- `No module named checks`: ejecuta los comandos desde la raíz del playground (la carpeta con este README).
- `No module named django`: activa el entorno virtual y ejecuta `pip install -r requirements.txt`.
- `work/ is not empty`: guarda lo que necesites y añade `--force` al comando de checkout.
- `SKIP lab-NN`: los tests de ese laboratorio no están en `work/`; ejecuta `python tools/checkout_lesson.py NN --start`.
- Una comprobación dice `FAIL` con una línea larga: arregla el primer problema que nombra y vuelve a ejecutarla.

Licencia: para usar con el curso. Datos sintéticos, clientes ficticios.

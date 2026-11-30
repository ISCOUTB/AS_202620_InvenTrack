# Verificación técnica de InvenTrack

## Capturas de la aplicación

El equipo obtuvo estas seis capturas con el cliente Flutter de pruebas en Windows, autenticado contra `https://inventrack.iscoutb.dev`. El historial identifica a `demo-s16` como actor de los movimientos. [Comando usado en el ensayo](../frontend/README.md#reproducir-el-ensayo-de-windows-contra-dokploy).

| Alta del producto | Entrada de inventario |
|---|---|
| ![La aplicación confirma la creación de Tornillo M8](evidencias/inventario/alta-producto.png) | ![Entrada de 16 unidades de PROD-001 con saldo final de 16](evidencias/inventario/entrada.png) |

| Stock bajo | Salida rechazada |
|---|---|
| ![Aviso de stock bajo con 6 unidades disponibles tras la segunda salida de 5](evidencias/inventario/stock-bajo.png) | ![La aplicación rechaza la salida de 10 unidades de PROD-001 porque quedan 6](evidencias/inventario/salida-rechazada.png) |

| Historial del producto | Conciliación del cierre |
|---|---|
| ![Historial de PROD-001 con una entrada de 16 y dos salidas de 5, registradas por demo-s16](evidencias/inventario/historial.png) | ![El cierre detecta el SKU A1 sin contar y una diferencia de +2 en PROD-001, con 6 unidades esperadas y 8 contadas](evidencias/inventario/conciliacion.png) |

## Comprobaciones del 29 de noviembre de 2026

Sobre el código local de `9b177d4` se verificaron las correcciones de identificadores y permisos. El contrato OpenAPI incluye el patrón `^[A-Za-z0-9_-][A-Za-z0-9._-]*$` para el ID de alta. Las pruebas HTTP comprueban el rechazo con `422` de IDs vacíos o incompatibles con las rutas y el recorrido de un SKU válido por entrada, salida, consulta y desactivación. [Pruebas de catálogo](../tests/productos/test_api_corte_vertical.py).

Las pruebas de widgets cubren los roles administrador, operador y lector en Inicio, Productos e Inventario, incluido el permiso de deslizar para eliminar. El recorrido de demostración verifica el alta, la validación del formulario y una entrada de inventario con HTTP simulado. [Pruebas del cliente](../frontend/test/widget_test.dart).

El README, el contrato narrativo, arc42, la propiedad de datos y C4 se contrastaron con el código. Describen SQLite en el perfil durable, memoria en la demostración, la caché de saldos del cliente, las variables de entorno y las funciones de CI y Dokploy. Las capturas existentes proceden de Windows como entorno de pruebas. El recorrido Android y la asociación del ensayo público con el SHA activo siguen pendientes de evidencia.

La ejecución anterior a esta actualización documental registró 57 pruebas Python y 15 pruebas Flutter aprobadas, con análisis Flutter sin hallazgos. Al repetir las comprobaciones durante esta actualización, Python completó de nuevo las 57 pruebas. La repetición de Flutter se interrumpió por falta de memoria del equipo, también con `--concurrency=1`. El resultado anterior de Flutter conserva su alcance de prueba local con HTTP simulado. El verificador documental comprobó los enlaces de 59 documentos y los cinco aspectos.

La consulta pública del 29 de noviembre confirmó el run de `13a85574a74e7d741b33df627fd0b8661d3f2b92` con estado `completed` y conclusión `success`. Los tres jobs, `flutter`, `test` y `dependency-audit`, terminaron correctamente. También finalizaron correctamente los pasos de pruebas y análisis Flutter, Pytest con cobertura, contrato OpenAPI, trazabilidad y SonarCloud. El cambio funcional de `9b177d4` tiene su propio run exitoso. Esta evidencia de CI complementa el registro de falta de memoria de la repetición local. [Run 13a8557](https://github.com/ISCOUTB/AS_202620_InvenTrack/actions/runs/46333456334) · [Run 9b177d4](https://github.com/ISCOUTB/AS_202620_InvenTrack/actions/runs/46330531900).

## Comprobaciones del 27 de noviembre de 2026

**Inventario por HTTP en dos revisiones.** En Windows y Python 3.11.9 se extrajeron el código y las pruebas de cada SHA con `git archive`. Para cada revisión se inició Uvicorn en loopback con una base SQLite temporal y una credencial de ensayo. Cada corrida creó su propio producto, cargó 40 unidades, lanzó 50 ventas de una unidad, repitió una venta con su clave y midió 40 lecturas. [Escenario y aserciones](../tests/inventario/test_escenarios_calidad.py) · [Configuración para repetirlo](#escenarios-de-negocio).

| Código ejecutado | Respuestas por corrida (3 corridas) | Saldo tras repetir la venta | p95 de lectura por corrida, umbral 400 ms |
|---|---|---:|---|
| `51f3537`, candidato revisado el 25 de noviembre | 40 ventas aceptadas y 10 conflictos HTTP 409 | 0 | 6,788 / 5,343 / 5,309 ms |
| `6c031e0`, cambio posterior de auditoría | 40 ventas aceptadas y 10 conflictos HTTP 409 | 0 | 6,548 / 5,100 / 5,400 ms |

**Cierre y recuperación.** Sobre el archivo Git de `51f3537` pasaron las 13 pruebas de perfil durable, conciliación y Gestión. En `6c031e0`, la prueba ampliada tomó un corte de 14 unidades de café. Dos ventas distintas dejaron 9 unidades. Al restaurar una copia en otro archivo y arrancar otro proceso, el historial conservó al operador, el cierre siguió mostrando 14, el conteo de 9 arrojó una diferencia de −5 y el receptor SMTP de loopback recibió un aviso. Durante el turno se registraron tres eventos en SQLite y cero publicaciones al simulador. Para repetirlo, ejecutar `python -m pytest -q tests/test_gestion_integrada.py tests/test_perfil_durable.py tests/inventario/test_conciliacion_turno.py`. [Prueba de Gestión](../tests/test_gestion_integrada.py) · [Desafío de conciliación por SKU](#conciliación-por-sku).

**Regresión local.** Pasaron las 49 pruebas Python, incluido el contrato OpenAPI, y las 12 pruebas Flutter tras añadir los casos de navegación, sesión y tema. `flutter analyze --no-pub` terminó sin hallazgos. Las pruebas del cliente usaron widgets y un cliente HTTP simulado.

**Servicio institucional.** El 27 de noviembre, desde una conexión externa, `GET /health` devolvió 200 y `GET /sesion` sin credencial devolvió 401. Para acreditar qué revisión atendió el recorrido Android, el operador necesita el SHA del despliegue activo en Dokploy, la hora del ensayo y un SKU de prueba. Con ese SKU puede registrar alta, entrada, salida, conflicto por stock y conciliación por corte. Conservar saldos y códigos HTTP sin incluir credenciales. [Salud pública](https://inventrack.iscoutb.dev/health).

**SonarCloud.** El análisis público `8e03df00-aacd-4ea1-8e62-131e1917cd55` identifica la revisión `51f353704cabdd0100c082d6af3912d18dc83795` con gate `OK`. El 27 de noviembre la consulta de todos los *issues* sin resolver de `main` devolvió 0 y la de *hotspots* devolvió 0. Son inventarios de la rama en el momento de la consulta. El análisis se aplica a las fuentes declaradas en `sonar-project.properties`. [Configuración](../sonar-project.properties) · [Scanner de CI](../.github/workflows/test.yml) · [Run del candidato](https://github.com/ISCOUTB/AS_202620_InvenTrack/actions/runs/45112590983) · [Gate por ID](https://sonarcloud.io/api/qualitygates/project_status?analysisId=8e03df00-aacd-4ea1-8e62-131e1917cd55) · [Issues sin resolver](https://sonarcloud.io/api/issues/search?componentKeys=ISCOUTB_AS_202620_InvenTrack&branch=main&resolved=false) · [Hotspots](https://sonarcloud.io/api/hotspots/search?projectKey=ISCOUTB_AS_202620_InvenTrack&branch=main).

**Historial Git.** Antes de crear los commits del cierre se revisaron 476 commits y 901 objetos de archivo distintos alcanzables desde las referencias del clon. Se buscaron nombres de archivo `.env`, cabeceras de clave privada y prefijos de credenciales AWS, GitHub, Slack y OpenAI. El barrido obtuvo cero coincidencias en esos patrones. Las credenciales con otros formatos quedan fuera de esa comprobación.

## Revisiones de la entrega

| Cambio integrado en `main` | Commit |
|---|---|
| Gestión de proveedores y usuarios, historial, cortes y alertas | [`21cc2b4`](https://github.com/ISCOUTB/AS_202620_InvenTrack/commit/21cc2b4a28f8df3f5015d452ebf44802de97ce62) |
| Validación SMTP y respuestas HTTP de proveedores y cierres | [`8e1779c`](https://github.com/ISCOUTB/AS_202620_InvenTrack/commit/8e1779c15c490863ff1f8841bd7ae665586075b3) |
| Sincronización del esquema de errores OpenAPI | [`6f868f6`](https://github.com/ISCOUTB/AS_202620_InvenTrack/commit/6f868f692e3e5fbef188aff37122fe589145e154) |
| Registro de decisiones y evidencia de recuperación | [`1563759`](https://github.com/ISCOUTB/AS_202620_InvenTrack/commit/156375915d752a3229b57f9ebf9845f0975fd3e5) |
| Despliegue institucional y consolidación de las evidencias | [`2c57cb2`](https://github.com/ISCOUTB/AS_202620_InvenTrack/commit/2c57cb2fe99529b92f1796e06a8c3e9d5da559a3) |
| Corrección de referencias en el registro de IA | [`d5ea0e5`](https://github.com/ISCOUTB/AS_202620_InvenTrack/commit/d5ea0e506457d6ce5c208e8e5672cc474d42b340) |
| Diagramas de contexto, contenedores, componentes, despliegue y flujos | [`4261496`](https://github.com/ISCOUTB/AS_202620_InvenTrack/commit/4261496022f09d182ed9c234ea457707474462b8) |

En `4261496` finalizaron correctamente los jobs de pruebas Python, Flutter y auditoría de dependencias, y el análisis de SonarCloud. [Ejecución de CI](https://github.com/ISCOUTB/AS_202620_InvenTrack/actions/runs/45107822814) · [análisis de SonarCloud](https://github.com/ISCOUTB/AS_202620_InvenTrack/runs/137473408676).

## Escenarios de negocio

Tres corridas sobre Uvicorn en Windows, Python 3.11, HTTP por loopback, SQLite en archivo y un actor de ensayo autenticado. Cada corrida creó un SKU nuevo. ESC-01 lanzó 50 salidas distintas sobre 40 unidades. En cada corrida hubo 40 respuestas 200 con saldos consecutivos de 39 a 0 y diez respuestas 409. Repetir una clave exitosa reprodujo la respuesta original y el saldo siguió en cero. Para ESC-04 se calentó la lectura y se programaron 40 consultas de stock espaciadas 50 ms. Cada respuesta fue 200 con el saldo esperado. Los p95 por rango más cercano fueron 9,169, 14,095 y 8,000 ms frente a 400 ms. Las marcas de inicio permiten inspeccionar el espaciamiento efectivo. [Muestras individuales](retos/escenarios-2026-11-19.json) · [prueba reproducible](../tests/inventario/test_escenarios_calidad.py).

El reto anterior de 20 escrituras conserva su propio umbral y sus [cinco corridas del 15 de noviembre](retos/resultados-concurrencia-2026-11-15.json). Para repetir el nuevo ensayo por red, usar una instancia dedicada con datos desechables, configurar `INVENTRACK_ENSAYO_URL`, `INVENTRACK_ENSAYO_TOKEN` de un administrador de prueba y `INVENTRACK_ENSAYO_JSON` con la ruta de salida. Ejecutar `python -m pytest -q tests/inventario/test_escenarios_calidad.py`. Sin URL la prueba usa ASGI local. El experimento crea productos y movimientos.

## Conciliación por SKU

En el ensayo, tanto el inventario como el conteo físico sumaron 35 unidades. La comparación por producto detectó dos unidades faltantes de ARROZ, dos sobrantes de CAFE, la omisión de SAL (saldo cero) y el SKU OTRO fuera del corte. TE, desactivado y con cinco unidades, coincidió. Una venta posterior redujo ARROZ a 19 en la aplicación y el corte conservó las 20 unidades originales. Con el conteo corregido quedaron cero incidencias.

La prueba verifica también la integridad de la copia SQLite. Se reproduce desde la raíz con `python -m pytest -q tests/inventario/test_conciliacion_turno.py`. Para comparar datos propios, `python -m scripts.conciliar_conteo cierre.sqlite3 conteo.csv` lee una copia y un CSV con cabecera `sku,cantidad`. Devuelve un informe JSON y termina con código 0 si coincide, 1 si hay diferencias o 2 si la entrada es inválida. [Prueba de conciliación](../tests/inventario/test_conciliacion_turno.py) · [herramienta](../scripts/conciliar_conteo.py).

## Disponibilidad pública

Comprobación pública verificada el 22 de noviembre de 2026:
- **Dokploy (`https://inventrack.iscoutb.dev/health`):** Responde `200 OK` con cuerpo `{"status":"ok","service":"InvenTrack"}`. La sonda de salud confirma que la instancia del servicio se encuentra activa y operativa en el subdominio institucional.
- **Política de exposición en producción:** Conforme al [ADR-0018](adr/0018-restringir-superficies-internas-en-produccion.md), las superficies de negocio (`/productos`, `/inventario`) responden de forma preventiva con `503 Service Unavailable` mientras `INVENTRACK_ALLOW_BUSINESS_DATA=false`. Las rutas internas (`/docs`, `/redoc`, `/openapi.json`, `/metrics`) responden `404 Not Found` ante peticiones que no presenten el token interno por cabecera `X-Internal-Token`.

*(Registro histórico previo: consultas anónimas del 19 de noviembre reportaron 404 transitorio antes de la estabilización del despliegue).* [Dokploy](https://inventrack.iscoutb.dev/health).

## Integración continua y Quality Gate

El [workflow](../.github/workflows/test.yml) ejecuta el scanner y espera el gate. La [configuración](../sonar-project.properties) selecciona el proyecto público de la organización isco-utb. La consulta de jobs de GitHub mostró el paso SonarCloud Scan exitoso en los siguientes runs. Los enlaces de la última columna fijan el análisis individual consultado, independiente del estado posterior de main.

| Corte en main | Run con scanner | Estado público por revisión |
|---|---|---|
| Roles e IDs · [9b177d4](https://github.com/ISCOUTB/AS_202620_InvenTrack/commit/9b177d4) | [46330531900](https://github.com/ISCOUTB/AS_202620_InvenTrack/actions/runs/46330531900) | Run completado con conclusión success, consultado el 29 de noviembre |
| Coherencia documental · [13a8557](https://github.com/ISCOUTB/AS_202620_InvenTrack/commit/13a8557) | [46333456334](https://github.com/ISCOUTB/AS_202620_InvenTrack/actions/runs/46333456334) | Backend, Flutter y auditoría aprobados. Pasos de SonarCloud, contrato y trazabilidad exitosos |
| S13 · 190db13 | [41386451056](https://github.com/ISCOUTB/AS_202620_InvenTrack/actions/runs/41386451056) | No se encontró el hash exacto en el [historial público de análisis](https://sonarcloud.io/api/project_analyses/search?project=ISCOUTB_AS_202620_InvenTrack&ps=100). En la consulta del periodo del 1 de octubre al 15 de noviembre de 2026 figuraban cuatro análisis y ninguno correspondía al hash de S13. El gate de esa revisión sigue sin acreditar. |
| S14 · 2f33856 | [42556529986](https://github.com/ISCOUTB/AS_202620_InvenTrack/actions/runs/42556529986) | [OK](https://sonarcloud.io/api/qualitygates/project_status?analysisId=9c869869-c4a9-48cc-bd26-0cd6193be37d) |
| S15 · b36f889 | [43789460138](https://github.com/ISCOUTB/AS_202620_InvenTrack/actions/runs/43789460138) | [OK](https://sonarcloud.io/api/qualitygates/project_status?analysisId=20a21c0a-aa2c-4e02-ba82-c7ec1a0a141a) |
| Revisión evaluada · 95baaf0 | [44051745711](https://github.com/ISCOUTB/AS_202620_InvenTrack/actions/runs/44051745711) | [OK](https://sonarcloud.io/api/qualitygates/project_status?analysisId=6bb24866-c09b-4f9f-ba0f-7f369075f821) |
| S16 · 1e3e632 (revisión verificada) | [45102554695](https://github.com/ISCOUTB/AS_202620_InvenTrack/actions/runs/45102554695) | [OK](https://sonarcloud.io/api/qualitygates/project_status?analysisId=4a492c1a-f085-426f-bfc1-be15038b7de7) |
| Cierre con las seis capturas · [afd88d2](https://github.com/ISCOUTB/AS_202620_InvenTrack/commit/afd88d2721cf513cb89b4f96c4124678565e1e70) | [46327447680](https://github.com/ISCOUTB/AS_202620_InvenTrack/actions/runs/46327447680) · backend, Flutter y auditoría de dependencias aprobados | [Quality Gate OK](https://sonarcloud.io/api/qualitygates/project_status?analysisId=6cea97a5-8ab2-48e7-987f-d89fb2778cd4) · [check asociado al SHA](https://github.com/ISCOUTB/AS_202620_InvenTrack/runs/141549674628) |

En la revisión S16 indicada pasaron los jobs de pruebas del backend, Flutter y auditoría de dependencias, además del análisis de SonarCloud. Los permisos de rama y la autoría individual del equipo requieren verificación en GitHub y por el docente. Las reescrituras históricas de ADR constan en [ADR-0009](adr/0009-consolidacion-inmutabilidad-adrs-previos.md). Los commits posteriores identificados en ADR-0012 (`ab80c28`) y ADR-0016 (`1269ffb`) corresponden a ratificación de estado ("Pendiente" a "Aceptado") y adición de detalles de observabilidad/deduplicación realizados el mismo día de su creación (25 de octubre), sin alteraciones de diseño sustantivas. Las decisiones nuevas se agregan estrictamente como sucesoras. [Evaluación original](https://github.com/ISCOUTB/AS_202620_feedback/blob/master/revisiones/2026-2/AS_202620_InvenTrack/evaluacion-s13-s14-s15-2026-11-17.md) · [contrato del curso](https://github.com/ISCOUTB/AS_202620_feedback/blob/master/CONTRATO.md).

## Verificación local

El 19 de noviembre pasaron 37 pruebas Python, incluidas las de contrato OpenAPI, y nueve pruebas Flutter. El analizador de Flutter terminó sin hallazgos.

## Restauración, auditoría e historial

La [prueba del perfil durable](../tests/test_perfil_durable.py) inicia procesos separados, compara el saldo antes y después de restaurar una copia, reproduce una respuesta idempotente y comprueba un solo movimiento y evento con actor. También fuerza un fallo al registrar el evento y comprueba que la transacción revierte. La suite verifica la revocación por rotación y las respuestas de acceso denegado.

El barrido de los 305 commits alcanzables desde 95baaf0 encontró cero archivos con los prefijos de claves AWS, GitHub, Slack, OpenAI o cabeceras de clave privada buscados. Tampoco aparecieron archivos llamados .env en el historial consultado. Esta comprobación se limita a esos patrones. El registro de IA documenta esta intervención posterior al cierre.

## Concurrencia y recuperación

Como antecedente del nuevo reto se conservan la mejora del escritor SQLite y las mediciones de los cortes anteriores.

Desde la raíz, con Python 3.11 y las dependencias del README, ejecutar `python scripts/comparar_concurrencia.py --actual trabajo --salida resultado-local.json`. El comando extrae el código S10 con Git, crea datos temporales y alterna los perfiles en tres rondas. Cada proceso crea el SKU de arroz, carga 100 unidades y recibe 20 salidas de una unidad, cada una con clave distinta. El p95 es la 19.ª latencia ordenada. Se conservan tiempos individuales, respuestas HTTP y saldos. La herramienta devuelve error si una corrida supera 400 ms. Para repetir la referencia publicada sustituir `trabajo` por `522af50`.

| Ensayo | p95 por corrida (ms) | Resultado |
|---|---|---|
| S10 en memoria, referencia repetida junto al candidato | 15,424 / 13,267 / 13,358 | 3 de 3 dentro del límite |
| S16 en memoria, mismo montaje | 25,795 / 25,283 / 24,471 | 3 de 3 |
| SQLite en el commit publicado, antes del ajuste | 341,296 / 771,660 / 388,914 | 2 de 3 |
| SQLite con conexión escritora reutilizada | 98,660 / 98,089 / 102,243 | 3 de 3 |

Cada corrida terminó con 20 respuestas 200, saldos consecutivos de 99 a 80 y stock final 80. La mediana de los p95 en SQLite bajó 290,254 ms (74,6 %) respecto del perfil durable publicado. El lector puede contrastar también las dos variantes intermedias en el ADR. Las tres rondas describen este equipo y esta carga. [Datos iniciales](retos/comparacion-s10-s16.json) · [Datos finales](retos/comparacion-s16-final.json) · [ADR-0021](adr/0021-serializar-escrituras-sqlite.md).

El ensayo distinto de ESC-01 y ESC-04, del 19 de noviembre, abrió una conexión HTTP real a Uvicorn y autenticó a un administrador de ensayo. En cada una de tres rondas, 50 salidas sobre 40 unidades dieron 40 éxitos y diez conflictos. El p95 de las consultas programadas a 20/s fue 9,169 / 14,095 / 8,000 ms. La prueba de restauración mantiene siete unidades y un solo movimiento al repetir la misma entrada tras recuperar la copia. [Muestras HTTP](retos/escenarios-2026-11-19.json) · [Procedimiento](verificacion-final.md) · [Prueba de recuperación](../tests/test_perfil_durable.py).

En S16 se repitió ese ensayo sobre Uvicorn en loopback, con la conexión escritora del candidato, una base desechable y un usuario autenticado. En cada ronda, 40 ventas se confirmaron, diez obtuvieron 409 y el saldo quedó en cero incluso al repetir la clave. Los tres p95 de lectura fueron **5,644 / 6,057 / 8,336 ms**. Con el ensayo de conciliación se ejecutaron 46 pruebas Python, todas aprobadas. En la verificación previa del cliente pasaron 9 pruebas Flutter. `flutter analyze --no-pub` terminó sin hallazgos. El verificador de CI recorrió los enlaces locales de 49 documentos y los cinco aspectos. [Muestras HTTP del candidato](retos/escenarios-s16-http.json) · [Prueba ejecutada](../tests/inventario/test_escenarios_calidad.py).

**Verificación local de las funciones de Gestión.** Pasaron 48 pruebas de Python y 10 de Flutter. El análisis estático de Flutter terminó sin hallazgos. Además de la prueba de navegación, el cliente HTTP de la aplicación se conectó por loopback a Uvicorn en los perfiles de demostración y SQLite. Se comprobó el directorio, el historial, la conciliación contra un saldo anterior a la venta y, con credencial administrativa, la creación, el cambio de rol, la rotación y la revocación de un usuario. La prueba SMTP recibió un correo al reiniciar con un aviso pendiente. [Pruebas del backend](../tests/test_gestion_integrada.py) · [navegación en Flutter](../frontend/test/gestion_page_test.dart) · [decisión de correo](adr/0022-entregar-alertas-de-stock-desde-sqlite.md).

## Verificación pública y colaboración

El 22/11/2026 a las 04:29 UTC−5 se consultó Dokploy sin credenciales. `GET /health` devolvió 200 y el identificador InvenTrack (1,641 s). `GET /inventario/S16-CONSULTA` devolvió 503 con el mensaje de negocio deshabilitado (0,339 s). `GET /s16-ruta-inexistente` devolvió 404 (0,314 s). La sonda solo acredita ese instante. [Salud](https://inventrack.iscoutb.dev/health) · [Compose](../deploy/compose.lab.yaml).

Tras la activación comunicada por el equipo, se repitieron las lecturas públicas en Dokploy. `GET /health` devolvió **200**. Tanto `GET /productos` como `GET /inventario/S16-CONSULTA` devolvieron **401** con el detalle `Credencial individual requerida`. El cambio de 503 a 401 confirma que las rutas de negocio ya alcanzan la autenticación.

**Prueba manual autenticada.** El equipo reportó que creó un producto desde Flutter contra Dokploy y registró una entrada. La primera salida se aplicó y el saldo mostrado coincidió con el esperado. En la segunda se solicitó una cantidad superior a las existencias disponibles y la operación fue rechazada. Durante la prueba, la tarjeta de existencias mostró «Stock bajo» cuando el producto tenía pocas unidades.

En la comprobación pública posterior a los cambios locales de Gestión, Dokploy respondió 200 a `GET /health` y 404 a `GET /sesion`. El 22/11/2026 a las 22:15 UTC−5 se confirmaron 200 en `/health`, 401 en `/sesion` sin credencial y 404 en una ruta inexistente. En las comprobaciones de acceso sin credencial, `/sesion`, `/proveedores`, `/cierres` y `/usuarios` respondieron 401. Una ruta inexistente respondió 404.

**Comprobaciones manuales confirmadas por el equipo.** El equipo probó Gestión desde Flutter con una credencial de ensayo contra Dokploy y confirmó la recepción del correo de stock bajo por SMTP. Para comprobar la recuperación fuera del host, transfirió el respaldo SQLite a su PC, lo restauró como `recuperada.sqlite3` y consultó la API local desde Flutter en `http://127.0.0.1:8001`.

**Repetición cronometrada fuera del host.** Con el respaldo de 86 016 bytes ya disponible en el PC, transcurrieron **1,738 s** frente al objetivo de **120 s** en una ejecución. El cronómetro comenzó al copiar el respaldo a un directorio temporal e incluyó restaurar una base nueva con el comando de respaldo, emitir una credencial de lector de ensayo en esa base, iniciar Uvicorn y consultar un SKU por HTTP. Se detuvo tras recibir 200 y verificar que el SKU y la cantidad coincidían con los del respaldo. La descarga desde Dokploy ya se había completado antes de iniciar el cronómetro. La medición cubre la recuperación local con copia disponible. El tiempo de reponer el servicio público tras perder el host sigue sin medirse.

Entre las revisiones `539840b` (S10) y `1563759` (S16), `git diff --shortstat` contabilizó 201 archivos, 20 426 inserciones y 433 eliminaciones. En la segunda revisión se ejecutaron las pruebas del backend, de Flutter y la auditoría de dependencias. [Diferencia entre revisiones](https://github.com/ISCOUTB/AS_202620_InvenTrack/compare/539840b...1563759) · [ejecución de CI](https://github.com/ISCOUTB/AS_202620_InvenTrack/actions/runs/45103793565).

El historial de la revisión publicada contiene los siguientes aportes por mes de autoría, agrupados por persona, incluidos merges. Se usaron `git shortlog -sne 1563759`, `git log --format="%as %an" 1563759`, correos coincidentes y referencias del curso. Dos commits de José fechados en febrero de 2025 quedan fuera de la tabla. Los ejemplos identifican responsabilidades ejercidas. [Listado oficial](https://github.com/ISCOUTB/AS_202620_feedback/blob/master/EQUIPOS.md) · [Planilla de correspondencias](https://github.com/ISCOUTB/AS_202620_feedback/blob/master/revisiones/2026-2/AS_202620_InvenTrack/planilla.md).

| Integrante y firmas | Ago | Sep | Oct | Nov | Aportes comprobables |
|---|---:|---:|---:|---:|---|
| Félix Taborda · FlexT21, Felix Taborda, negro | 13 | 59 | 21 | 28 | Perfil SQLite y escenarios (`df16ecb`), respaldo y pruebas (`ca2f4e8`). |
| José Vargas · Jose Vargas, Josephva24 | 70 | 60 | 33 | 3 | Simulador de mensajería (`5507934`), decisiones de almacenamiento (`87208d4`). |
| Esteban Peluffo · Esteban Peluffo | 13 | 6 | 5 | 11 | Amenazas y controles (`e12e765`), sincronización de catálogo (`335e524`). |
| Javier Carta · jxviercarta-a11y, atribución provisional en la planilla | 3 | 0 | 0 | 10 | C4 (`dd4ea1c`), interfaz y pruebas ([PR 15](https://github.com/ISCOUTB/AS_202620_InvenTrack/pull/15)). |

La primera consulta pública encontró nueve PR, siete de Dependabot y dos de integrantes del equipo. Cada PR del equipo tenía un comentario automático del análisis de calidad. La consulta de revisiones por línea del 27 de noviembre identificó además ocho comentarios humanos de `Josephva24`, tres en el PR 15 y cinco en el PR 16, enviados el 22 de noviembre en horario de Bogotá. Los enlaces a cada hilo y las respuestas técnicas están en la [matriz](../correcciones.md#retroalimentación-del-cierre). [Comentario del PR 15](https://github.com/ISCOUTB/AS_202620_InvenTrack/pull/15#issuecomment-7073171914) · [comentario del PR 16](https://github.com/ISCOUTB/AS_202620_InvenTrack/pull/16#issuecomment-7090255636).

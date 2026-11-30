# Índice Trazable de Correcciones — InvenTrack

Este documento consolida los hallazgos reportados en las evaluaciones automáticas/docentes (S1 a S10), la contrastación de evidencia con la fecha de cierre de cada commit y la trazabilidad de sus correcciones.

---

## 1. Criterios de Auditoría y Verificación de Feedback

> **Criterio Utilizado:** Se evalúa el estado del repositorio según el hash calificado en cada fecha de cierre. Las discrepancias encontradas entre la revisión automática y los artefactos reales se documentan a continuación para garantizar la trazabilidad del Reto Corte 1.

---

## 2. Matriz Trazable de Hallazgos y Correcciones

| ID Hallazgo | Entrega Orig. | Descripción del Hallazgo / Observación | Análisis / Acción Correctiva Aplicada | Ruta del Artefacto / Commit / Run | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **HAL-01** | S1 / S2 | Formato de aspectos de calidad en prosa y columnas incompletas. | Reestructurado a la tabla de 8 columnas navegable (`ID -> Aspecto -> Requisito -> C4 -> ADR -> Código -> Pruebas -> Evidencia`). | [`docs/aspectos.md`](./docs/aspectos.md) | **Corregido** |
| **HAL-02** | S3 | ADR-0001 en estado propuesto. | Ratificado ADR-0001 como **Aceptado** con justificación explícita de la arquitectura de monolito modular. | [`docs/adr/0001-usar-monolito-modular-con-hexagonal-por-modulo.md`](./docs/adr/0001-usar-monolito-modular-con-hexagonal-por-modulo.md) | **Corregido** |
| **HAL-03** | S4 | Reporte de secciones §4, §5, §6 y §9 de arc42 como no realizadas. | **Aclaración / Discrepancia:** Las secciones sí existían en `arc42-template-EN.md` previo al cierre. Se unificó toda la documentación bajo la ruta estándar de arc42. | [`docs/arc42/`](./docs/arc42/) | **Corregido** |
| **HAL-04** | S4 | Observación sobre C4 Nivel 2 (Frontend y BD no implementados). | **Aclaración:** C4 Nivel 2 documentaba la arquitectura objetivo, marcando explícitamente contenedores como "Por definir". Se refinó para mostrar el estado implementado actual. | [`docs/c4/containers.md`](./docs/c4/containers.md) | **Corregido** |
| **HAL-05** | S5 | Formato de `correcciones.md` redactado en prosa sin matriz estructurada. | Transformado en este índice trazable formal de 6 columnas exigido por la rúbrica. | [`correcciones.md`](./correcciones.md) | **Corregido** |
| **HAL-06** | S6 | Ausencia de mapa de contextos y definición de propiedad de datos. | Creados `context-map.md` y `propiedad-datos.md` delimitando Single Ownership y canales entre módulos. | [`docs/context-map.md`](./docs/context-map.md), [`docs/propiedad-datos.md`](./docs/propiedad-datos.md) | **Corregido** |
| **HAL-07** | S6 | Violación de fronteras de dominio en verificación de movimientos (`in_memory_verificador_movimientos.py`). | Resuelto mediante la implementación de puertos de aplicación e inversión de dependencias cruzada (`ADR-0003`). Documentado en auditoría. | [`docs/adr/0003-integracion-productos-inventario-via-puertos-de-aplicacion.md`](./docs/adr/0003-integracion-productos-inventario-via-puertos-de-aplicacion.md), [`docs/auditoria-modularidad.md`](./docs/auditoria-modularidad.md) | **Corregido** |
| **HAL-08** | S6 | C4 Nivel 3 (Componentes) marcado como pendiente. | Diseñado e integrado el diagrama de componentes internos de la API Backend en Mermaid. | [`docs/c4/components.md`](./docs/c4/components.md) | **Corregido** |
| **HAL-09** | S9 / S10 | La medición de p95 ejercitaba `/health` y no el flujo de negocio declarado; la línea base anterior no era reproducible. | La prueba de concurrencia mide 20 `POST /inventario/{sku}/salidas` reales, calcula p95 y exige `<= 400 ms`. La cifra histórica de 28 ms se conserva solo como referencia no reproducible; no se inventa una línea base ausente. | [`tests/inventario/test_concurrencia.py`](./tests/inventario/test_concurrencia.py), [`docs/retos/corte-2-experimento.md`](./docs/retos/corte-2-experimento.md), [`docs/evidencia-ia-corte-s9.md`](./docs/evidencia-ia-corte-s9.md) | **Flujo de medición corregido. Línea base previa al bloqueo sin evidencia reproducible.** Las [mediciones comparables de S10 y S16](docs/verificacion-final.md#concurrencia-y-recuperación) corresponden a revisiones posteriores. |
| **HAL-10** | S10 | Cantidades `0` o negativas podían alcanzar el dominio y producir un error no contractual. | Validación `cantidad > 0` en el esquema HTTP, contrato OpenAPI actualizado y pruebas negativas para entradas y salidas. | [`app/inventario/infrastructure/router.py`](./app/inventario/infrastructure/router.py), [`contracts/openapi/v1.json`](./contracts/openapi/v1.json), [`tests/inventario/test_inventario.py`](./tests/inventario/test_inventario.py) | **Corregido** |
| **HAL-11** | S12 / S15 | Observación sobre modificaciones post-creación en ADR-0012 y ADR-0016. | **Aclaración factual:** Los commits `ab80c28` (ADR-0012) y `1269ffb` (ADR-0016) corresponden a la misma jornada de trabajo del 25/octubre para ratificar estado ("Pendiente" a "Aceptado") y detallar observabilidad/deduplicación, sin introducir divergencia o revocación de decisiones arquitectónicas previas. | [`docs/adr/0012-mantener-repositorios-en-memoria-en-el-mvp.md`](docs/adr/0012-mantener-repositorios-en-memoria-en-el-mvp.md), [`docs/adr/0016-integrar-eventos-de-auditoria-en-movimientos.md`](docs/adr/0016-integrar-eventos-de-auditoria-en-movimientos.md) | **Aclarado** |

## Seguimiento posterior a S15

| Hallazgo | Cambio | Evidencia |
|---|---|---|
| S13 · Frontera operativa sin decisión propia | ADR-0018 ratifica el token operativo y ADR-0019 formaliza identidad por usuario. | [ADR-0018](docs/adr/0018-restringir-superficies-internas-en-produccion.md), [ADR-0019](docs/adr/0019-autenticar-usuarios-y-autorizar-por-rol.md) |
| S14 · Carga distinta a §10 | Se conservó el reto anterior y se midieron ambos escenarios literales. | [Ensayo y muestras](docs/verificacion-final.md) |
| Final · Recuperación, actor y gate público | Perfil SQLite con restauración e identidad. Resultados de Sonar por revisión y disponibilidad remota registrados por separado. | [ADR-0020](docs/adr/0020-persistir-inventario-y-auditoria-en-sqlite.md), [verificación](docs/verificacion-final.md) |
| S16 · Una corrida de 20 ventas en SQLite superaba los 400 ms | Serializar las escrituras de la instancia y reutilizar la conexión. Las tres corridas del candidato terminaron con saldo 80 y p95 entre 98,089 y 102,243 ms. | [ADR-0021](docs/adr/0021-serializar-escrituras-sqlite.md), [comparación con S10 y muestras](docs/verificacion-final.md#concurrencia-y-recuperación) |

## Retroalimentación del cierre

La referencia de partida es el commit `51f353704cabdd0100c082d6af3912d18dc83795` de `main`. Las recomendaciones del jurado proceden de lo que expresó en la sustentación final. El formulario escrito «Recomendaciones del jurado» no estaba disponible para el equipo al cerrar esta matriz, y la lista de los pares de S14 tampoco está confirmada, por lo que no se puede asegurar que esta lista sea completa. Las observaciones técnicas públicas de la revisión S16 y la solicitud del equipo tienen su propio origen en la tabla.

| Recomendación | Origen | Decisión | Justificación o resultado | Cambio y evidencia |
|---|---|---|---|---|
| Determinar qué colores y estilos cambian con el tema | [José · PR 15](https://github.com/ISCOUTB/AS_202620_InvenTrack/pull/15#discussion_r4661649344) | Aceptada | La pantalla de acceso ahora lee la paleta bajo el `MaterialApp`. Una prueba cambia de tema y compara el color del título. | [061ff1e][cliente] |
| Probar la selección de cada pestaña | [José · PR 15](https://github.com/ISCOUTB/AS_202620_InvenTrack/pull/15#discussion_r4661662981) | Aceptada | La prueba toca Productos, Inventario e Inicio y comprueba la selección de la barra y la vista visible. | [061ff1e][cliente] |
| Cubrir la salida de sesión con y sin callback | [José · PR 15](https://github.com/ISCOUTB/AS_202620_InvenTrack/pull/15#discussion_r4661668079) | Aceptada | La demo oculta el control. Al proporcionar la acción, la prueba pulsa «Cerrar sesión» y comprueba una invocación. | [061ff1e][cliente] |
| Reutilizar los estilos de título de Inicio | [José · PR 16](https://github.com/ISCOUTB/AS_202620_InvenTrack/pull/16#discussion_r4661695362) | Aceptada | Cuatro títulos comparten el peso y el color del tema. Cada uno conserva su tamaño y espaciado. | [061ff1e][cliente] |
| Revisar el contraste de los acentos de marca | [José · PR 16](https://github.com/ISCOUTB/AS_202620_InvenTrack/pull/16#discussion_r4661697081) | Aceptada | Inicio adapta los verdes y el aviso al tema. En claro y oscuro la prueba exige contraste ≥ 4,5 para estos tres acentos sobre sus fondos tintados y para la etiqueta del botón de acceso. | [061ff1e][cliente] |
| Probar el registro de las dos paletas | [José · PR 16](https://github.com/ISCOUTB/AS_202620_InvenTrack/pull/16#discussion_r4661717186) | Aceptada | La prueba inspecciona las dos extensiones de `MaterialApp` y lee el título ya renderizado al alternar el tema. | [061ff1e][cliente] |
| Unificar el nombre del getter de sombra | [José · PR 16](https://github.com/ISCOUTB/AS_202620_InvenTrack/pull/16#discussion_r4661719984) | Aceptada | `SurfacePanel` usa `context.shadow`, como el campo de la paleta. | [061ff1e][cliente] |
| Guardar el tema entre arranques o declarar su alcance | [José · PR 16](https://github.com/ISCOUTB/AS_202620_InvenTrack/pull/16#discussion_r4661722873) | Aceptada | Se documentó la opción de sesión. En un arranque nuevo vuelve el modo del sistema. La prueba restaura el valor anterior al terminar. | [061ff1e][cliente] |
| Explicar el destino del cliente | Solicitud del equipo · 27/11 | Aceptada | README, guía del cliente, C4 y arc42 identifican Android como plataforma final y Windows como entorno exclusivo de pruebas. | [061ff1e][cliente] |
| Distinguir mensajería de demo y auditoría durable | [Revisión técnica, C4][s16] | Aceptada | El almacenamiento durable confirma el evento con el movimiento. El simulador dejó de duplicarlo en RAM. El verificador de enlaces incluye las vistas C4 actuales. | [6c031e0][backend] · [061ff1e][cliente] · [ADR-0025](docs/adr/0025-limitar-el-broker-simulado-a-la-demostracion.md) |
| Repetir inventario, errores, cierre, copia y restauración sobre código identificado | [Corte, C1/C2][corte] y [S16][s16] | Aceptada | Se ejecutó el candidato original y el cambio posterior en bases desechables. En tres corridas por SHA, 50 ventas sobre 40 unidades terminaron con saldo cero. La prueba ampliada recupera desde copia el historial, el corte y el aviso. | [6c031e0][backend] · [061ff1e][cliente] · [Resultados][ensayos] |
| Relacionar la demo institucional con el SHA servido y medir recuperación pública | [Corte, publicación][corte] y [S16, despliegue][s16] | Aplazada | El recorrido ya muestra inventario, historial y conciliación. | [Capturas del recorrido](docs/verificacion-final.md#capturas-de-la-aplicación) · [Ensayo de recuperación con copia disponible](docs/verificacion-final.md#verificación-pública-y-colaboración) |
| Contrastar el inventario completo de Sonar y el historial de credenciales | [Corte, C3][corte] y [S16, transversal][s16] | Aceptada | Se identificaron el análisis del SHA y los inventarios públicos por rama. Se revisaron los objetos Git alcanzables con patrones específicos. El informe conserva el alcance de cada comprobación. | [061ff1e][cliente] · [Consultas y resultados][ensayos] |
| Consolidar registro de IA y evidencia de revisión humana | [S16, colaboración y registro de IA][s16] | Aceptada | La bitácora enlaza versiones de los cuatro meses. Los ocho hilos anteriores permiten comprobar el contenido técnico y su autor. | [061ff1e][cliente] · [Bitácora](docs/ia.md) |
| Verificar alcance, asignación del desafío y contribución individual | [S16, rúbrica][s16] y [corte, C1/C5][corte] | Aplazada | La conciliación tiene pruebas, pero la asignación y el alcance acordado requieren la consigna del aula. La planilla conserva una atribución provisional. La valoración de la defensa corresponde al docente. | [Prueba del desafío](tests/inventario/test_conciliacion_turno.py) · [Planilla del equipo](https://github.com/ISCOUTB/AS_202620_feedback/blob/master/revisiones/2026-2/AS_202620_InvenTrack/planilla.md) |
| Soportar varios usuarios operando a la vez | Jurado · sustentación final | Aceptada en parte | Dentro de una instancia ya está cubierto: credencial individual por usuario, roles admin/operador/lector y 50 ventas simultáneas sobre 40 unidades con 40 aceptadas, 10 conflictos 409 y saldo 0. Lo que no cubre es operar con varias instancias a la vez, que se aplaza en la fila siguiente. | [ADR-0019](docs/adr/0019-autenticar-usuarios-y-autorizar-por-rol.md) · [ADR-0021](docs/adr/0021-serializar-escrituras-sqlite.md) · [Escenario de calidad](tests/inventario/test_escenarios_calidad.py) · [9b177d4](https://github.com/ISCOUTB/AS_202620_InvenTrack/commit/9b177d4) (roles en el cliente y validación de ID) · [Prueba del cliente](frontend/test/widget_test.dart) · [Prueba de productos](tests/productos/test_api_corte_vertical.py) |
| Reemplazar SQLite por una base con más capacidad de carga y de instancias | Jurado · sustentación final | Aplazada | Migrar obliga a rediseñar el bloqueo por producto entre instancias, la idempotencia compartida y la copia de seguridad, y a repetir las mediciones de p95, porque ADR-0021 se midió sobre SQLite con un escritor único. Se conserva la salida: los puertos de repositorio permiten cambiar el adaptador sin tocar el dominio. | [ADR-0020](docs/adr/0020-persistir-inventario-y-auditoria-en-sqlite.md) · [ADR-0021](docs/adr/0021-serializar-escrituras-sqlite.md)  ·  [ADR-0026](docs/adr/0026-aplazar-base-compartida-y-multinegocio.md)|
| Atender a varios negocios con el mismo sistema | Jurado · sustentación final | Aplazada | El esquema no separa datos por negocio: ninguna de las 9 tablas identifica a qué negocio pertenece una fila. Añadirlo cambia el modelo de datos, el control de acceso y todas las consultas. El piloto es de una sola PYME, así que no hay un escenario de calidad que lo exija todavía. | [Modelo de datos](app/shared/infrastructure/sqlite.py) · [ADR-0019](docs/adr/0019-autenticar-usuarios-y-autorizar-por-rol.md) |

Las 18 filas tienen una decisión: con 13 aceptadas más 1 aceptada en parte (14) y 4 aplazadas. Ocho proceden de hilos de revisión interna de los PR 15 y 16. Las pruebas modificadas comprueban [el turno restaurado y la auditoría durable](tests/test_gestion_integrada.py) y [la navegación, la sesión y los temas en Flutter](frontend/test/widget_test.dart).

[backend]: https://github.com/ISCOUTB/AS_202620_InvenTrack/commit/6c031e04df3f8539d8166d609e29830b365eef18
[cliente]: https://github.com/ISCOUTB/AS_202620_InvenTrack/commit/061ff1e112eb32a27c7293b240b94132a49982ef
[s16]: https://github.com/ISCOUTB/AS_202620_feedback/blob/master/revisiones/2026-2/AS_202620_InvenTrack/semana-16-final.md
[corte]: https://github.com/ISCOUTB/AS_202620_feedback/blob/master/revisiones/2026-2/AS_202620_InvenTrack/corte-final-2026-11-25.md
[ensayos]: docs/verificacion-final.md#comprobaciones-del-27-de-noviembre-de-2026

## Retrospectiva

**Qué funcionó.** Decidir con medición: serializar las escrituras (ADR-0021) bajó el p95 de 341, 772 y 389 ms a 98,7, 98,1 y 102,2 ms. Los ADR sucesores (0019 a 0026) permitieron cambiar de decisión sin reescribir el pasado. Los comentarios de los PR 15 y 16 se convirtieron en pruebas de navegación, sesión y contraste.

**Qué no funcionó.** Las revisiones cruzadas llegaron al final del ciclo y la primera consulta pública solo encontró comentarios automáticos. Algunos documentos describían el perfil en memoria sin decirlo. Las mediciones se hicieron en local y no sobre el servidor público. La imagen Docker sigue con 45 vulnerabilidades. El formulario escrito del jurado no llegó al equipo a tiempo para cerrar la matriz.

**Qué haríamos distinto.** Revisar los PR durante el desarrollo y no al cierre, fijar el SHA desplegado en cada ensayo, revisar el escaneo de la imagen antes de la entrega y pedir pronto la retroalimentación escrita.

**Lecciones por integrante.**

| Integrante | Lección |
|---|---|
| Felix Taborda | Medir las variantes antes de elegir (ADR-0021) y no acreditar la auditoría durable con un contador que se pierde al reiniciar (ADR-0025). |
| José Vargas | Un ADR aceptado no se edita: la edición de los ADR 0002, 0004 y 0005 obligó a escribir el ADR-0009. La regla se sostiene solo si cada cambio va en un ADR sucesor. |
| Esteban Peluffo | Cada sección de arc42 debe decir a qué perfil del sistema se refiere. El texto de S13 sobre identidad quedó desactualizado cuando llegaron los roles. |
| Javier Carta | Lo que la interfaz promete debe tener prueba: los comentarios sobre tema, pestañas y sesión se volvieron pruebas de widgets con contraste mínimo de 4,5. |
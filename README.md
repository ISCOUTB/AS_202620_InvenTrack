<div align="center">

# InvenTrack — Sistema Inteligente de Inventarios

**Curso:** Arquitectura de Software (AS_202620) · Universidad Tecnológica de Bolívar  
**Repositorio:** `AS_202620_InvenTrack` · Organización [ISCOUTB](https://github.com/ISCOUTB)

</div>

---

## Semana 16 · Entrega técnica final

El equipo implementó la conciliación por SKU al cierre de turno. En el ensayo, el inventario y el conteo sumaban 35 unidades y la aplicación identificó las cuatro diferencias que ese total ocultaba. [Prueba de conciliación](docs/verificacion-final.md#conciliación-por-sku) · [Sistema institucional](https://inventrack.iscoutb.dev).

En Flutter, **Gestión → Cierre de turno** permite tomar el corte y comparar un CSV con cabecera `sku,cantidad`. En la verificación de S16 pasaron 49 pruebas Python y 10 pruebas Flutter. Las comprobaciones posteriores están en el [registro de verificación](docs/verificacion-final.md#comprobaciones-del-29-de-noviembre-de-2026). En Dokploy, se obtuvo 200 en `/health` y 401 en las rutas de Gestión sin credencial. El equipo confirmó el acceso autenticado a Gestión desde Flutter, la entrega del aviso por SMTP y la restauración de una copia en su PC. [Evidencia de S16](docs/verificacion-final.md) · [commits y CI de la entrega](docs/verificacion-final.md#revisiones-de-la-entrega).

La aplicación final está dirigida a **Android**. Para el ensayo de inventario, el equipo ejecutó el cliente de pruebas en Windows contra la API de Dokploy. Las seis capturas muestran el alta del producto, los movimientos, el rechazo por stock insuficiente, el historial y la conciliación del turno. [Capturas del recorrido](docs/verificacion-final.md#capturas-de-la-aplicación) · [Ejecución en Android](frontend/README.md) · [Matriz de correcciones](correcciones.md#retroalimentación-del-cierre).

## Ejecutar el perfil durable

Requiere Python 3.11 y las dependencias de `python -m pip install --require-hashes --only-binary :all: -r requirements.txt`. Desde la raíz, `python -m uvicorn app.main:app` inicia la API. Sin configuración se obtiene la demostración local en memoria. Para el perfil autenticado en PowerShell, preparar el entorno y emitir una credencial individual en una terminal privada:

```powershell
$env:INVENTRACK_DB_PATH = 'inventrack.sqlite3'
$env:INVENTRACK_ENV = 'production'
$env:INVENTRACK_ALLOW_BUSINESS_DATA = 'true'
python -m app.usuarios.infrastructure.credenciales emitir admin-inicial admin
python -m uvicorn app.main:app
```

Entregar la credencial una sola vez y usar `Authorization: Bearer <credencial individual>` por HTTPS fuera de localhost. Los roles disponibles son `admin`, `operador` y `lector`. Reemitir para el mismo ID rota la credencial. `python -m app.usuarios.infrastructure.credenciales revocar operador-01` invalida el acceso. Para crear productos se necesita un administrador. Emitir las credenciales dentro del servicio con acceso al mismo volumen. El secreto operativo de métricas y documentación se configura por separado.

El Compose de Dokploy monta un volumen en `/app/data` y mantiene negocio cerrado por defecto. Verificar permisos del volumen, TLS y respaldo externo antes de activarlo. Hacer copias con `python -m app.shared.infrastructure.respaldo inventrack.sqlite3 copia.sqlite3`. Ambos nombres se interpretan dentro del directorio de `INVENTRACK_DB_PATH`, o del directorio de trabajo si la variable está ausente. El volumen debe admitir enlaces duros para publicar la copia verificada con un nombre nuevo. Para restaurar, detener el servicio, ejecutar el mismo comando desde la copia hacia un archivo nuevo y arrancar con esa ruta en `INVENTRACK_DB_PATH`. Proteger las copias y el volumen con permisos de operador.

Para el cliente autenticado, desde `frontend/` ejecutar `flutter run --dart-define=INVENTRACK_AUTH=true --dart-define=INVENTRACK_API_URL=https://dominio-del-ensayo` y escribir el token individual en la pantalla de acceso. Para verificar el backend ejecutar `python -m pytest -q`. [Resultados y estado de los despliegues](docs/verificacion-final.md) · [decisión de identidad](docs/adr/0019-autenticar-usuarios-y-autorizar-por-rol.md) · [decisión de almacenamiento](docs/adr/0020-persistir-inventario-y-auditoria-en-sqlite.md).

Flutter consulta `/sesion` al ingresar y muestra las acciones del rol. El administrador gestiona el catálogo y el administrador u operador registra entradas y salidas. El lector consulta el catálogo y las existencias. Al crear un producto, el ID debe cumplir `^[A-Za-z0-9_-][A-Za-z0-9._-]*$`, por ejemplo `PROD-001` o `REV_1.a-2`. La API devuelve `422` ante un ID inválido. [Permisos y validación del cliente](frontend/README.md#catálogo-y-acceso).

La variable de entorno de la API es `INVENTRACK_ENV`, como indica `.env.example`. Las variables se exportan en la terminal o se configuran en el servicio Dokploy antes de iniciar la API. `INVENTRACK_DB_PATH` selecciona el perfil SQLite. En producción, habilitar las rutas de negocio requiere además `INVENTRACK_ALLOW_BUSINESS_DATA=true`.

## 🚀 Estado actual del proyecto

* **Estilo Arquitectónico:** Monolito Modular con Arquitectura Hexagonal por Módulo ([ADR-0001](docs/adr/0001-usar-monolito-modular-con-hexagonal-por-modulo.md)).
* **Mecanismo de Concurrencia:** Exclusión mutua asíncrona por SKU (`asyncio.Lock()`) ([ADR-0002](docs/adr/0002-control-concurrencia-memoria-inventario.md)).
* **Medición de Concurrencia:** La prueba ejecuta 20 salidas reales sobre el mismo SKU, calcula el p95 y exige el umbral de $\le 400\text{ ms}$ ([Experimento reproducible](docs/retos/corte-2-experimento.md)).
* **Matriz de Trazabilidad:** Cadena navegable `Aspecto → Requisito → C4 → ADR → Código → Pruebas → Evidencia` ([Aspectos de Calidad](docs/aspectos.md)).
* **Contrato de API:** OpenAPI v1 versionado y validado automáticamente contra la implementación FastAPI ([ADR-0004](docs/adr/0004-contrato-api-versionado-openapi.md)).
* **Mensajería asíncrona:** La demo publica eventos en un broker en memoria con reintentos y DLQ. En Dokploy, SQLite confirma el movimiento y su auditoría en una transacción. El correo de stock bajo usa una cola persistente ([ADR-0013](docs/adr/0013-evaluacion-mensajeria-asincrona-vs-sincrona.md), [ADR-0016](docs/adr/0016-integrar-eventos-de-auditoria-en-movimientos.md)).
* **Despliegue institucional.** Dokploy construye la imagen de la API mediante [Compose](deploy/compose.lab.yaml) y monta el volumen SQLite.
* **CI y cobertura.** En `13a8557` pasaron los trabajos de backend, Flutter y auditoría de dependencias, incluidos los pasos de contrato OpenAPI, trazabilidad y SonarCloud. [Run verificado](https://github.com/ISCOUTB/AS_202620_InvenTrack/actions/runs/46333456334) · [Ejecuciones por revisión](docs/verificacion-final.md#integración-continua-y-quality-gate).
* **Transparencia en Uso de IA:** Prompts, decisiones aceptadas, correcciones y rechazos por criterio técnico ([Registro de IA](docs/ia.md)).

---
 
## 🌐 Entorno Institucional (iscoutb.dev)

* **URL Pública:** `https://inventrack.iscoutb.dev`
* **Health Check:** `https://inventrack.iscoutb.dev/health` (verificado `200 OK`: `{"status":"ok","service":"InvenTrack"}`)
* **Métricas y Swagger:** restringidos en producción; devuelven `404` sin el token interno configurado por plataforma ([ADR-0018](docs/adr/0018-restringir-superficies-internas-en-produccion.md)).
* **Estado documentado:** El cambio 503 a 401 confirmó que las rutas de negocio alcanzan la autenticación. Dokploy respondió 200 en `/health` y 401 en `/sesion`, `/proveedores`, `/usuarios` y `/cierres` sin credencial. El equipo ya comprobó el alta de producto, la entrada, la salida válida y el rechazo por stock insuficiente. El equipo también confirmó el recorrido autenticado de Gestión. [Verificación de S16](docs/verificacion-final.md#verificación-pública-y-colaboración).

---

## Tabla de contenidos

- [Navegación rápida](#navegación-rápida)
- [Descripción](#descripción)
- [Equipo de desarrollo](#equipo-de-desarrollo)
- [Aspecto de calidad declarado](#aspecto-de-calidad-declarado)
- [Cómo está organizado este repositorio](#cómo-está-organizado-este-repositorio)
- [Documentación de arquitectura](#documentación-de-arquitectura)
- [Matriz comparativa de estilos](#matriz-comparativa-de-estilos)
- [Diagramas C4](#diagramas-c4)
- [Mapa de contextos y propiedad de datos](#mapa-de-contextos-y-propiedad-de-datos)
- [Decisiones de arquitectura (ADR)](#decisiones-de-arquitectura-adr)
- [Evidencia de prueba contractual](docs/evidencia-prueba-contrato.md)
- [Despliegue y costos](docs/despliegue-y-costos.md)
- [Mensajería asíncrona y auditoría](#mensajería-asíncrona-y-auditoría)
- [Despliegue en iscoutb.dev](#despliegue-en-iscoutbdev)
- [Stack tecnológico](#stack-tecnológico)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Cómo ejecutar el esqueleto](#cómo-ejecutar-el-esqueleto)
- [Flujo de trabajo del equipo](#flujo-de-trabajo-del-equipo)
- [Progreso por semana](#progreso-por-semana)
- [Uso de IA](#uso-de-ia)
- [Análisis estático](#análisis-estático)
- [Licencia y uso académico](#licencia-y-uso-académico)
- [Contacto](#contacto)

---

## Navegación rápida

| Documento | Contenido |
|---|---|
| [Ficha del problema](docs/ficha_problema.md) | Problema, solución propuesta, alcance del MVP y usuarios objetivo |
| [Aspecto de calidad declarado](docs/aspectos.md) | Consistencia de datos: descripción, diagnóstico, escenarios y trazabilidad |
| [Documentación arc42](docs/arc42/arc42-template-EN.md) | Objetivos, stakeholders, restricciones, contexto, estrategia, vistas conceptos y calidad |
| [C4 — Nivel 1 (Contexto)](docs/c4/context.md) | Diagrama de contexto: actores, sistema y sistema externo |
| [C4 — Nivel 2 (Contenedores)](docs/c4/containers.md) | Diagrama de contenedores, evolución post-reto y aislamiento en memoria |
| [C4 — Nivel 3 (Componentes)](docs/c4/components.md) | Componentes reales del API Backend y dependencias entre módulos |
| [C4 actual (reconstruido del código)](c4-actual/README.md) | Contexto, contenedores, componentes, despliegue y flujos vigentes del código |
| [Mapa de contextos](docs/context-map.md) | Límites de dominio y relaciones tipificadas entre contextos |
| [Propiedad de datos](docs/propiedad-datos.md) | Dueño único por entidad, lectores y canales de consulta |
| [Auditoría de modularidad](docs/auditoria-modularidad.md) | Análisis de acoplamientos y corrección de violaciones entre módulos |
| [Contrato de API](docs/api/inventrack-contrato.md) | Contrato HTTP versionado del MVP, errores, concurrencia y endpoints |
| [Árbol de utilidad](docs/utility-tree.md) | Priorización de atributos de calidad por impacto y riesgo |
| [ADR-0001](docs/adr/0001-usar-monolito-modular-con-hexagonal-por-modulo.md) | Registro de decisión: Monolito modular con hexagonal por módulo (Aceptado) |
| [ADR-0002](docs/adr/0002-control-concurrencia-memoria-inventario.md) | Control de concurrencia en memoria, criterios de revisión y costo de reversión (Aceptado) |
| [ADR-0003](docs/adr/0003-integracion-productos-inventario-via-puertos-de-aplicacion.md) | Integración entre productos e inventario mediante puertos de aplicación y adaptadores (Aceptado) |
| [ADR-0004](docs/adr/0004-contrato-api-versionado-openapi.md) | Contrato de API versionado con OpenAPI y validación automática (Aceptado) |
| [ADR-0005](docs/adr/0005-eleccion-plataforma-despliegue.md) | Restricción de costo y antecedentes del despliegue |
| [ADR-0006](docs/adr/0006-desplegar-en-dokploy-institucional.md) | Despliegue en Dokploy institucional (Aceptado) |
| [ADR-0007](docs/adr/0007-exponer-p95-de-latencia-en-metricas.md) | Exposición del p95 de latencia en métricas HTTP (Aceptado) |
| [ADR-0008](docs/adr/0008-no-incorporar-componente-generativo.md) | No incorporar un componente generativo al MVP (Aceptado) |
| [ADR-0009](docs/adr/0009-consolidacion-inmutabilidad-adrs-previos.md) | Consolidación e inmutabilidad de ADRs previos (Aceptado) |
| [ADR-0010](docs/adr/0010-decision-extraccion-microservicios.md) | No extraer inventario a un microservicio en el MVP (Aceptado) |
| [ADR-0011](docs/adr/0011-idempotencia-y-sagas-en-movimientos.md) | Idempotencia de movimientos y no uso de Saga en el MVP (Aceptado) |
| [ADR-0012](docs/adr/0012-mantener-repositorios-en-memoria-en-el-mvp.md) | Mantener repositorios en memoria en el MVP y ruta de evolución de persistencia (Aceptado) |
| [ADR-0013](docs/adr/0013-evaluacion-mensajeria-asincrona-vs-sincrona.md) | Mensajería asíncrona para auditoría de movimientos y comparación con invocación síncrona (Aceptado) |
| [ADR-0014](docs/adr/0014-estrategia-de-almacenamiento-y-costo-de-reversion.md) | Almacenamiento in-memory, movimientos inmutables y costo de reversión (Aceptado) |
| [ADR-0015](docs/adr/0015-completar-decision-de-almacenamiento-y-reversion.md) | Completar decisión de almacenamiento, consecuencias y costo de reversión (Aceptado) |
| [ADR-0016](docs/adr/0016-integrar-eventos-de-auditoria-en-movimientos.md) | Integrar eventos de auditoría en movimientos de inventario (Aceptado) |
| [ADR-0017](docs/adr/0017-idempotencia-http-en-comandos-de-inventario.md) | Idempotencia HTTP en comandos de inventario (Aceptado) |
| [ADR-0018](docs/adr/0018-restringir-superficies-internas-en-produccion.md) | Restricción de documentación, métricas y datos en producción (Aceptado) |
| [ADR-0019](docs/adr/0019-autenticar-usuarios-y-autorizar-por-rol.md) | Identidad individual y autorización por rol (Aceptado) |
| [ADR-0020](docs/adr/0020-persistir-inventario-y-auditoria-en-sqlite.md) | Persistencia transaccional en SQLite (Aceptado) |
| [ADR-0021](docs/adr/0021-serializar-escrituras-sqlite.md) | Serialización de escrituras SQLite (Aceptado) |
| [ADR-0022](docs/adr/0022-entregar-alertas-de-stock-desde-sqlite.md) | Entrega de alertas de stock desde SQLite (Aceptado) |
| [ADR-0023](docs/adr/0023-administrar-identidades-desde-flutter.md) | Administración de identidades desde Flutter (Aceptado) |
| [ADR-0024](docs/adr/0024-usar-solo-dokploy-institucional.md) | Usar el servidor institucional Dokploy como único destino de despliegue (Aceptado) |
| [ADR-0025](docs/adr/0025-limitar-el-broker-simulado-a-la-demostracion.md) | Limitar el broker simulado a la demostración en memoria (Aceptado) |
| [Evidencia S12 de CI y despliegue](docs/evidencia-despliegue-s12.md) | Run público, Quality Gate y estado verificable de los despliegues |
| [Evidencia S12 de mensajería](docs/evidencia-mensajeria-s12.md) | Contrato, duplicados, reintentos, DLQ y trazabilidad del simulador |
| [Evidencia S13 de seguridad](docs/evidencia-seguridad-s13.md) | Amenazas STRIDE, controles, superficie y análisis de dependencias |
| [Evidencia de prueba contractual](docs/evidencia-prueba-contrato.md) | Reproducción del fallo ante un cambio incompatible y recuperación de la prueba |
| [Verificación técnica final](docs/verificacion-final.md) | Conciliación de cierre, concurrencia, despliegue, CI y recuperación verificada |
| [Despliegue y costos](docs/despliegue-y-costos.md) | URL pública, Compose institucional, observabilidad, secretos y estimación mensual |
| [Medición Reto Corte 1](docs/retos/corte-1-medicion.md) | Diagnóstico, pruebas de concurrencia, degradación controlada y comando de reproducción |
| [Reporte Experimento Corte 2](docs/retos/corte-2-experimento.md) | Hipótesis, montaje, variables y resultados del experimento de concurrencia de inventario (S10) |
| [Uso de IA](docs/ia.md) | Registro transparente de IA (sugerencias aceptadas vs. rechazadas)|

---

## Descripción

Sistema de gestión de inventarios dirigido a pequeñas y medianas empresas que hoy gestionan su stock mediante Excel o registros manuales. La entrega permite gestionar el catálogo, registrar entradas y salidas y consultar existencias. El perfil SQLite conserva el historial con actor. Desde **Gestión** en Flutter se administran proveedores y usuarios, se consulta el historial por SKU y se concilia el conteo físico contra un corte de turno.

Resuelve problemas concretos de las PYMEs objetivo: descuadres de stock, quiebres no detectados a tiempo, compras mal planificadas por falta de datos históricos, ausencia de trazabilidad, y dependencia de una sola persona como punto único de fallo operativo. Ver el planteamiento completo en [`docs/ficha_problema.md`](docs/ficha_problema.md).

## Equipo de desarrollo

| Integrante | Rol en el proyecto |
|---|---|
| Esteban Peluffo | Equipo de desarrollo |
| Felix Taborda | Equipo de desarrollo |
| Jose Vargas | Equipo de desarrollo |
| Javier Carta | Equipo de desarrollo |

## Aspecto de calidad declarado

**Consistencia de datos** — el sistema debe garantizar que movimientos de inventario registrados por distintos usuarios de forma simultánea no generen datos inconsistentes (stock negativo, doble descuento del mismo movimiento). Un inventario con cifras incorrectas es peor que uno manual, porque genera falsa confianza en la toma de decisiones.

Ver detalle, justificación, escenarios de calidad y matriz de trazabilidad del Reto en [`docs/aspectos.md`](docs/aspectos.md).

## Cómo está organizado este repositorio

Antes de entrar a cada carpeta, vale la pena explicar la lógica detrás de la estructura:

- **`docs/arc42/`** cuenta la historia completa en texto: objetivos, restricciones, contexto, estrategia de solución, vista de bloques, vista de ejecución, atributos de calidad, conceptos transversales y los escenarios que los hacen medibles.
- **`docs/c4/`** y **`docs/utility-tree.md`** son los diagramas — representaciones visuales que se enlazan desde el arc42.
- **`docs/adr/`** registra las decisiones arquitectónicas concretas, una por archivo: estilo general, concurrencia, integración entre módulos, contrato versionado, despliegue, observabilidad y exclusión de componentes generativos.
- **`docs/api/`** reúne el contrato técnico y la vista funcional de la API de InvenTrack, incluyendo el contrato ejecutable de la versión actual.
- **`docs/retos/`** documenta el diagnóstico, carga simulada, comandos de reproducción y resultados del reto del Corte 1.
- **`docs/evidencia-prueba-contrato.md`** documenta la reproducción controlada de un cambio incompatible en OpenAPI y la recuperación de la prueba contractual.
- **`docs/evidencia-mensajeria-s12.md`** contiene el comando y el mapa de evidencia del taller de mensajería: contrato, duplicados, reintentos, DLQ, flujo real y trazabilidad.
- **`docs/aspectos.md`** es el índice que conecta todo siguiendo la cadena navegable: `Aspecto → Requisito → C4 → ADR → Código → Pruebas → Evidencia`.
- **`docs/auditoria-modularidad.md`** documenta la revisión de acoplamiento y las correcciones aplicadas para mantener los límites del monolito modular.
- **`contracts/openapi/v1.json`** contiene el contrato HTTP versionado y `tests/contract/` valida que la implementación lo cumpla.
- **`contracts/events/movimiento_registrado_v1.json`** contiene el contrato JSON Schema del evento de inventario y `tests/messaging/test_contrato_evento.py` valida su estructura.

## Mensajería asíncrona y auditoría

En Dokploy, SQLite confirma saldo, historial, clave idempotente y evento con actor en una transacción. Si la salida cruza el umbral de stock bajo, la misma transacción guarda un aviso para el despachador SMTP. [Decisión de auditoría](docs/adr/0025-limitar-el-broker-simulado-a-la-demostracion.md).

En la demostración en memoria se aplica el [ADR-0013](docs/adr/0013-evaluacion-mensajeria-asincrona-vs-sincrona.md):

1. El registro de stock y movimiento permanece síncrono y protegido por el
   lock por SKU.
2. Después de una entrada o salida exitosa, el router crea un evento
   `MovimientoDeInventarioRegistrado`.
3. La publicación y el consumidor de auditoría se ejecutan como tarea posterior
   mediante `BackgroundTasks`, sin bloquear la respuesta principal.
4. El evento lleva `event_id`, `correlation_id`, `idempotency_key`, `timestamp`
   y el payload de inventario.

Los clientes pueden enviar `X-Correlation-ID` para correlación extremo a extremo
y `X-Idempotency-Key` para conservar la clave del comando de origen. Si esta
última no se envía, el productor usa `event_id` como clave única del evento.

La implementación se encuentra en [`app/inventario/infrastructure/router.py`](app/inventario/infrastructure/router.py),
[`app/messaging/broker_simulador.py`](app/messaging/broker_simulador.py) y
[`app/main.py`](app/main.py).

### Garantías y límites del simulador en memoria

| Propiedad | Implementación |
|---|---|
| Entrega | At-Least-Once durante la vida del proceso |
| Duplicados | Deduplicación por `idempotency_key` |
| Fallos recuperables | Hasta 3 intentos por defecto con backoff exponencial |
| Fallos persistentes | Envío a Dead Letter Queue (DLQ) |
| Trazabilidad | `event_id`, `correlation_id`, `audit_log` y log `inventory_message_consumed` |
| Métricas | `/metrics` expone mensajes publicados, procesados, duplicados, reintentos y enviados a DLQ cuando se accede localmente o con token interno en producción |
| Durabilidad | No garantizada: broker y DLQ son volátiles en el MVP |

El contrato y sus reglas de compatibilidad están en
[`contracts/events/movimiento_registrado_v1.json`](contracts/events/movimiento_registrado_v1.json)
y en [ADR-0016](docs/adr/0016-integrar-eventos-de-auditoria-en-movimientos.md).
Agregar campos opcionales sin cambiar la semántica es compatible; cambiar
campos obligatorios, tipos, valores permitidos o semántica exige una nueva
versión del evento.

La evidencia reproducible está en
[`docs/evidencia-mensajeria-s12.md`](docs/evidencia-mensajeria-s12.md).

## Documentación de arquitectura

La documentación sigue la plantilla **arc42**, disponible completa en [`docs/arc42/arc42-template-EN.md`](docs/arc42/arc42-template-EN.md). Incluye:

| Sección arc42 | Contenido |
|---|---|
| 1 · Introduction and Goals | Objetivos del sistema, atributos de calidad priorizados y stakeholders |
| 2 · Architecture Constraints | Restricciones técnicas, legales y organizativas |
| 3 · Context and Scope | Contexto de negocio y contexto técnico |
| 4 · Solution Strategy | Decisiones clave (Monolito Modular, Hexagonal por módulo, desacoplamiento) |
| 5 · Building Block View | Descomposición en subsistemas y módulos internos (Productos, Inventario, Proveedores, etc.) |
| 6 · Runtime View | Diagramas de secuencia para flujos críticos (ej. Registro concurrente de movimientos) |
| 7 · Deployment View | Despliegue institucional mediante Docker y Dokploy |
| 8 · Cross-cutting Concepts | Lenguaje ubicuo, mapa de contextos, mecanismo de exclusión mutua asíncrona por SKU y manejo unificado de excepciones |
| 9 · Architecture Decisions | Enlace y matriz de trazabilidad con los ADRs |
| 10 · Quality Requirements | Árbol de utilidad y 5 escenarios de calidad medibles |
| 12 · Glossary | Glosario de términos de dominio técnico y de negocio |

## Matriz comparativa de estilos

La comparación entre arquitectura por capas, hexagonal y monolito modular está en [`docs/matriz-comparativa-estilos.md`](docs/matriz-comparativa-estilos.md). La decisión adoptada combina un **Monolito Modular** como estructura general con **Hexagonal por módulo**.

## Diagramas C4

- **[Nivel 1 — Contexto](docs/c4/context.md):** actores del sistema, InvenTrack, y el servicio de notificaciones.
- **[Nivel 2 — Contenedores](docs/c4/containers.md):** desglose de contenedores ejecutables (Frontend Web/Móvil, API Backend FastAPI, Base de Datos y Servicio de Notificaciones).
- **[Nivel 3 — Componentes](docs/c4/components.md):** componentes implementados de `productos` e `inventario` dentro del API Backend.
- **[C4 actual (reconstruido del código)](c4-actual/README.md):** vistas de contexto, contenedores, componentes, despliegue y flujos dinámicos del código vigente.
- **[Mapa de contextos](docs/context-map.md):** relaciones cliente-proveedor, capa anticorrupción y propiedad de datos.
- **[Árbol de utilidad](docs/utility-tree.md):** priorización de los escenarios de calidad por impacto de negocio y riesgo técnico.

Todos los diagramas están escritos en Mermaid y se renderizan directamente en GitHub.

## Mapa de contextos y propiedad de datos

El sistema separa los contextos `productos` e `inventario`. Cada uno es dueño
de sus entidades y las integraciones cruzadas se realizan mediante puertos de
aplicación y adaptadores. `usuarios` administra credenciales y roles en el perfil durable. `proveedores` gestiona el directorio y `alertas` envía avisos de stock bajo por SMTP desde una cola SQLite.
La matriz detallada está en [`docs/propiedad-datos.md`](docs/propiedad-datos.md).

## Decisiones de arquitectura (ADR)

Las decisiones arquitectónicas se documentan como archivos individuales en [`docs/adr/`](docs/adr/):

- **[ADR-0001](docs/adr/0001-usar-monolito-modular-con-hexagonal-por-modulo.md):** Selección de Monolito Modular con Hexagonal por módulo para la estructura base.
- **[ADR-0002](docs/adr/0002-control-concurrencia-memoria-inventario.md):** Adopción de exclusión mutua asíncrona (`asyncio.Lock()`) por SKU para resolver el reto de consistencia ante peticiones simultáneas de inventario.
- **[ADR-0003](docs/adr/0003-integracion-productos-inventario-via-puertos-de-aplicacion.md):** Integración entre productos e inventario mediante puertos de aplicación y adaptadores.
- **[ADR-0004](docs/adr/0004-contrato-api-versionado-openapi.md):** Versionado del contrato de API con OpenAPI y validación automática de compatibilidad en CI.
- **[ADR-0005](docs/adr/0005-eleccion-plataforma-despliegue.md):** Antecedentes y restricciones de costo del despliegue.
- **[ADR-0006](docs/adr/0006-desplegar-en-dokploy-institucional.md):** Incorporación del servicio institucional en Dokploy.
- **[ADR-0007](docs/adr/0007-exponer-p95-de-latencia-en-metricas.md):** Exposición del p95 de latencia en métricas HTTP.
- **[ADR-0008](docs/adr/0008-no-incorporar-componente-generativo.md):** Decisión de no incorporar un componente generativo al MVP.
- **[ADR-0010](docs/adr/0010-decision-extraccion-microservicios.md):** Decisión de no extraer inventario a un microservicio independiente en el MVP.
- **[ADR-0011](docs/adr/0011-idempotencia-y-sagas-en-movimientos.md):** Tratamiento de idempotencia y Saga para los movimientos de inventario.
- **[ADR-0012](docs/adr/0012-mantener-repositorios-en-memoria-en-el-mvp.md):** Mantener los repositorios en memoria durante el MVP y conservar los puertos para una futura persistencia durable.
- **[ADR-0014](docs/adr/0014-estrategia-de-almacenamiento-y-costo-de-reversion.md):** Precisar la inmutabilidad de movimientos y cuantificar el costo de migrar el almacenamiento a una base durable.
- **[ADR-0015](docs/adr/0015-completar-decision-de-almacenamiento-y-reversion.md):** Completar la trazabilidad, consecuencias y comparación de costos sin editar ADR-0014, que permanece inmutable.

**Decisiones del perfil durable y de Gestión**

- La autenticación individual y los permisos por rol siguen la decisión aceptada en [ADR-0019](docs/adr/0019-autenticar-usuarios-y-autorizar-por-rol.md).
- La persistencia transaccional en SQLite está aceptada. El equipo también aceptó serializar las escrituras. [ADR-0020](docs/adr/0020-persistir-inventario-y-auditoria-en-sqlite.md) · [ADR-0021](docs/adr/0021-serializar-escrituras-sqlite.md).
- El equipo aceptó enviar los avisos de stock desde una cola SQLite. [ADR-0022](docs/adr/0022-entregar-alertas-de-stock-desde-sqlite.md).
- ADR-0023 reemplaza la restricción de ADR-0019 que reservaba la administración de identidades a la consola. La primera credencial administrativa se emite por CLI. Con ella, el administrador puede gestionar otras cuentas desde Flutter. [ADR-0023](docs/adr/0023-administrar-identidades-desde-flutter.md).

- [ADR-0024](docs/adr/0024-usar-solo-dokploy-institucional.md) establece Dokploy como único destino del despliegue.
- [ADR-0025](docs/adr/0025-limitar-el-broker-simulado-a-la-demostracion.md) limita el broker simulado a la demostración en memoria y conserva la auditoría transaccional y la cola SMTP en SQLite.
- [ADR-0026](docs/adr/0026-aplazar-base-compartida-y-multinegocio.md) mantiene una instancia para una PYME y aplaza la base compartida y la operación multinegocio.

## Despliegue en iscoutb.dev

El proyecto está desplegado en el servidor institucional Dokploy descrito en
[iscoutb.dev](https://github.com/ISCOUTB/iscoutb.dev#3-paso-a-paso-para-publicar-tu-proyecto).
La definición reproducible está en [`deploy/compose.lab.yaml`](deploy/compose.lab.yaml).
Este MVP publica únicamente la API y no necesita una base de datos externa. El
token interno se configura como secreto en el entorno del proyecto Dokploy y se
referencia desde el servicio; nunca se versiona. Dokploy monta el volumen SQLite definido en Compose. El perfil local sin `INVENTRACK_DB_PATH` usa memoria. [ADR-0020](docs/adr/0020-persistir-inventario-y-auditoria-en-sqlite.md).
### Publicación

1. Haz push de `deploy/compose.lab.yaml` y `Dockerfile` a la rama `main`.
2. Entra a [panel.iscoutb.dev](https://panel.iscoutb.dev), abre el proyecto `inventrack`,
    entorno `production`, servicio `sistema` y confirma el proveedor GitHub, el repositorio,
    la rama `main` y `./deploy/compose.lab.yaml` como Compose Path.
3. En **Project Environment**, configura `INVENTRACK_INTERNAL_TOKEN` con un valor
    aleatorio y secreto. En las variables del servicio `api`, referencia ese valor
    con `INVENTRACK_INTERNAL_TOKEN=${{project.INVENTRACK_INTERNAL_TOKEN}}`.
    Mantén `INVENTRACK_ENV=production`. El valor predeterminado de `INVENTRACK_ALLOW_BUSINESS_DATA` es `false`. La instancia institucional de ensayo utiliza `true` para habilitar el acceso con credenciales individuales.

    Para entregar alertas por correo, configura `INVENTRACK_SMTP_HOST`, `INVENTRACK_SMTP_DE` (remitente) e `INVENTRACK_SMTP_PARA` (destinatario) en el entorno de Dokploy. El adaptador usa STARTTLS y puerto 587 por defecto. Si el proveedor lo requiere, indica `INVENTRACK_SMTP_PUERTO`, `INVENTRACK_SMTP_USUARIO` e `INVENTRACK_SMTP_CLAVE`. Al redesplegar con esos valores se despachan también los avisos pendientes en SQLite. El correo se genera una vez por salida que cruce de más de 10 unidades a 10 o menos. [Verificación con SMTP local](tests/test_gestion_integrada.py).
4. En **Domains**, agrega `inventrack.iscoutb.dev` para el servicio `api`, ruta `/`,
    HTTPS activado y puerto del contenedor `10000`.
5. Pulsa **Deploy**. Con el autodespliegue activo, los siguientes pushes a `main`
    reconstruyen el servicio automáticamente.

La API queda disponible en `https://inventrack.iscoutb.dev`. `/health` permanece
público; `/docs`, `/redoc`, `/openapi.json` y `/metrics` requieren el token
interno y devuelven `404` sin él. Las rutas de negocio devuelven `503` de forma
preventiva mientras `INVENTRACK_ALLOW_BUSINESS_DATA=false`; esto no representa
una caída del servicio ni reemplaza autenticación y autorización de usuarios.
El Compose no publica puertos directamente: Dokploy enruta el dominio al
puerto expuesto por el contenedor. No se deben añadir `ports:`, `container_name`,
montajes bind ni secretos al repositorio. Compose recibe el secreto mediante
`${INVENTRACK_INTERNAL_TOKEN:?INVENTRACK_INTERNAL_TOKEN must be configured}` y
falla explícitamente si no está configurado. La comprobación fechada y el hash de
la respuesta están en [`evidencia-seguridad-s13.md`](docs/evidencia-seguridad-s13.md).

## Stack tecnológico

| Capa | Tecnología | Estado |
|---|---|---|
| Frontend | Flutter (Dart / Material 3 / Provider) | Aplicación cliente nativa (móvil y escritorio) en [`frontend/`](frontend/) alineada estrictamente al contrato OpenAPI v1; **no constituye un sitio web desplegado de forma independiente** |
| Backend | FastAPI + Uvicorn | Implementado |
| Persistencia | SQLite transaccional durable ([ADR-0020](docs/adr/0020-persistir-inventario-y-auditoria-en-sqlite.md)) y adaptadores In-Memory de demostración ([ADR-0012](docs/adr/0012-mantener-repositorios-en-memoria-en-el-mvp.md)) | Implementado con soporte de respaldos y recuperación |
| Mensajería | Simulador asíncrono local | Broker de auditoría en memoria y cola SQLite persistente para el correo de stock bajo |
| Hosting / despliegue | Dokploy institucional y Docker | API pública en `https://inventrack.iscoutb.dev` |
| CI / calidad de código | GitHub Actions + Pytest + pytest-asyncio + pytest-cov + Flutter SDK | Suite síncrona y asíncrona con cobertura XML (`coverage.xml`), análisis SonarCloud, `pip-audit`, validación de contrato OpenAPI y suite Flutter (`analyze` + `test`) |

## Estructura del repositorio

```text
.github/
└── workflows/
    ├── test.yml                 # Flutter, pytest, trazabilidad, OpenAPI, SonarCloud y pip-audit
    └── deploy.yml               # Flujo manual histórico de Azure con el job deshabilitado
Dockerfile                       # Imagen reproducible de producción (no-root user)
deploy/
└── compose.lab.yaml             # Dokploy construye la imagen con el Dockerfile y ejecuta la API
infra/                           # Prototipo histórico Terraform (Azure, descartado por C5)
c4-actual/                       # Modelo C4 vigente reconstruido desde el código
├── README.md
├── 01-contexto.md
├── 02-contenedores.md
├── 03-componentes.md
├── 04-despliegue.md
└── 05-flujos.md
docs/
├── arc42/
│   ├── arc42-template-EN.md     # Narrativa completa arc42
│   └── images/
│       └── arc42-logo.png
├── c4/
│   ├── context.md               # C4 Nivel 1 — Diagrama de contexto
│   ├── containers.md            # C4 Nivel 2 — Diagrama de contenedores
│   └── components.md            # C4 Nivel 3 — Componentes reales del backend
├── api/
│   └── inventrack-contrato.md   # Contrato funcional y técnico de la API actual
├── context-map.md               # Mapa de contextos y relaciones tipificadas
├── propiedad-datos.md           # Dueño único y canales de consulta
├── auditoria-modularidad.md     # Revisión de desacoplamiento y plan de corrección
├── adr/
│   ├── 0001–0017                  # Decisiones base e idempotencia
│   ├── 0018-restringir-superficies-internas-en-produccion.md
│   ├── 0019-autenticar-usuarios-y-autorizar-por-rol.md
│   ├── 0020-persistir-inventario-y-auditoria-en-sqlite.md
│   ├── 0021-serializar-escrituras-sqlite.md
│   ├── 0022-entregar-alertas-de-stock-desde-sqlite.md
│   ├── 0023-administrar-identidades-desde-flutter.md
│   ├── 0024-usar-solo-dokploy-institucional.md
│   └── 0025-limitar-el-broker-simulado-a-la-demostracion.md
├── evidencia-despliegue-s12.md   # Evidencia S12 de CI, Quality Gate y despliegue
├── evidencia-ia-corte-s6.md      # Evidencia S6 de integración real y defecto controlado
├── evidencia-ia-corte-s9.md      # Evidencia S9 de latencia p95 y defecto controlado
├── evidencia-prueba-contrato.md  # Reproducción del fallo de compatibilidad OpenAPI
├── evidencia-mensajeria-s12.md   # Evidencia reproducible del taller de mensajería
├── evidencia-seguridad-s13.md    # Amenazas, controles y exposición en producción
├── verificacion-final.md         # Verificación técnica final (S15–S16)
├── retos/
│   ├── corte-1-medicion.md      # Diagnóstico y medición del Reto de Concurrencia
│   ├── corte-2-experimento.md   # Experimento de concurrencia de inventario
│   └── fallos-distribuidos-s11.md # Análisis de fallos parciales (S11)
├── ficha_problema.md            # Planteamiento del problema
├── aspectos.md                  # Matriz de trazabilidad navegable de 8 columnas
├── matriz-comparativa-estilos.md # Comparativa de estilos arquitectónicos
├── utility-tree.md              # Árbol de utilidad
└── ia.md                        # Registro de uso de IA en el proyecto
contracts/
├── openapi/v1.json              # Contrato versionado de la API HTTP
└── events/
    └── movimiento_registrado_v1.json # Contrato JSON Schema del evento
scripts/
├── comparar_concurrencia.py     # Repite y compara mediciones S10/S16
├── conciliar_conteo.py          # Compara una copia SQLite con un CSV físico
└── verificar_trazabilidad.py    # Valida enlaces y matriz de arquitectura
app/                             # Aplicación FastAPI Monolito Modular
├── main.py                      # Composición, métricas p95 y rutas principales
├── shared/                      # Núcleo SQLite, transacción, actor y respaldo
├── productos/                   # Módulo de productos
├── inventario/                  # Módulo de inventario (concurrencia por SKU y cierres)
├── proveedores/                 # Módulo de proveedores
├── usuarios/                    # Módulo de usuarios
├── alertas/                     # Cola y entrega de alertas de stock
└── messaging/                   # Broker simulador (demo en memoria)
frontend/                        # Cliente Flutter (Material 3 + Provider)
├── README.md                    # Guía de ejecución, pruebas y límites del cliente
├── pubspec.yaml                 # Dependencias Flutter (http, provider, google_fonts, intl)
├── lib/
│   ├── main.dart                # Punto de entrada, SesionIndividual, MultiProvider y temas
│   ├── config/                  # Configuración de URL base y timeout
│   ├── models/                  # Modelos alineados con OpenAPI v1
│   ├── services/                # Cliente HTTP REST y mapeo de excepciones
│   ├── providers/               # Gestión de estado (salud, productos, inventario)
│   ├── ui/                      # Paleta claro/oscuro y estilos (inventrack_style.dart)
│   ├── screens/                 # Home, Productos, Inventario y Gestión (cierres/usuarios/proveedores)
│   └── widgets/                 # Diálogos de producto/movimiento y tarjetas de stock/movimiento
├── test/                        # Pruebas unitarias y de widgets con MockClient
├── android/                     # Runner nativo Android
├── ios/                         # Configuración iOS fuera del alcance de entrega
└── windows/                     # Runner Windows para pruebas locales
tests/                           # Batería de pruebas automatizadas
├── test_health.py
├── test_metrics.py
├── test_gestion_integrada.py     # Gestión, usuarios, proveedores y SMTP
├── test_perfil_durable.py        # Respaldo, restauración y permisos
├── productos/
│   ├── test_api_corte_vertical.py
│   ├── test_eliminar_producto.py
│   └── test_historial_real.py
├── inventario/
│   ├── test_conciliacion_turno.py
│   ├── test_concurrencia.py     # Pruebas de simulación concurrente
│   ├── test_degradacion_lock.py
│   ├── test_escenarios_calidad.py
│   ├── test_inventario.py
│   └── test_validacion_producto.py
├── contract/
│   └── test_openapi_contract.py  # Compatibilidad del contrato OpenAPI
└── messaging/
    ├── test_taller_mensajeria.py # Duplicados, reintentos, backoff y DLQ
    └── test_contrato_evento.py   # Validación del contrato del evento
requirements.in                  # Dependencias directas del proyecto
requirements.txt                 # Lock con versiones, hashes y dependencias transitivas
```

## Cómo ejecutar el esqueleto

Requisito: Python 3.11 o superior.

```powershell
python -m pip install --require-hashes --only-binary :all: -r requirements.txt
python -m uvicorn app.main:app --reload
```

La aplicación queda disponible en `http://127.0.0.1:8000` y expone `GET /health`.
La prueba automatizada se ejecuta con:

```powershell
python -m pytest -v
```

La verificación local del 29 de noviembre registró 57 pruebas Python y 15 pruebas Flutter aprobadas. Al actualizar la documentación, Python volvió a completar las 57 pruebas y la repetición de Flutter se interrumpió por falta de memoria del equipo. El detalle está en el [registro de verificación](docs/verificacion-final.md#comprobaciones-del-29-de-noviembre-de-2026).

La prueba contractual aislada se ejecuta con:

```powershell
$env:PYTHONPATH='.'
python -m pytest -v tests/contract/test_openapi_contract.py
```

La evidencia focalizada del taller de mensajería se ejecuta con:

```powershell
$env:PYTHONPATH='.'
python -m pytest -q tests/messaging/test_taller_mensajeria.py tests/messaging/test_contrato_evento.py tests/inventario/test_inventario.py tests/contract/test_openapi_contract.py
```

Esta ejecución verifica el contrato del evento, publicación desde una operación
real de inventario, deduplicación, fallo recuperable con reintentos y backoff,
envío a DLQ y trazabilidad mediante `correlation_id`. La evidencia detallada
está en [`docs/evidencia-mensajeria-s12.md`](docs/evidencia-mensajeria-s12.md).

### Cómo ejecutar el frontend (Flutter)

El cliente Flutter se instala en Android y consume la API REST. Dokploy aloja la API.

Se requieren Flutter, Android SDK y un emulador o teléfono conectado. `flutter devices` muestra el identificador del dispositivo. Los ejemplos usan `emulator-5554`. [Requisitos del cliente](frontend/README.md).

Con la API en el puerto 8000 del equipo anfitrión, ejecutar desde la raíz para el emulador Android:

```powershell
cd frontend
flutter run -d emulator-5554 --dart-define=INVENTRACK_API_URL=http://10.0.2.2:8000
```

Para apuntar a la API institucional desplegada en Dokploy:

```powershell
cd frontend
flutter run -d emulator-5554 --dart-define=INVENTRACK_AUTH=true --dart-define=INVENTRACK_API_URL=https://inventrack.iscoutb.dev
```

Las pruebas y el análisis estático del frontend se ejecutan desde `frontend/` con:

```powershell
flutter analyze
flutter test
```

## Flujo de trabajo del equipo

- Los cambios se integran en `main` manteniendo trazabilidad en cada commit.
- El contrato del curso evalúa el último commit de `main` anterior o igual al cierre publicado en Moodle.
- Los enlaces internos en la documentación utilizan rutas relativas validadas.

## Progreso por semana

| Semana | Evidencia | Estado |
|---|---|---|
| S1 | Equipo, problema y repositorio | Completo |
| S2 | Escenarios de calidad y restricciones | Completo |
| S3 | Estrategia, matriz, ADR y esqueleto ejecutable | Completo |
| S4 | Vista de Contenedores (C4 N2), Secciones arc42 y Corte Vertical | Completo |
| Corte 1 | Reto de concurrencia e integración de inventario (ADR-0002 + Medición) | Completo |
| S6 | Mapa de contextos, propiedad de datos, auditoría de modularidad y C4 Nivel 3 | Completo |
| S7 | Contrato OpenAPI versionado (ADR-0004) y validación automática en CI | Completo |
| S8 | Observabilidad, costos y evaluación de alternativas de despliegue (ADR-0005) | Documentado |
| S9 | Observabilidad de latencia, p95 HTTP y evidencia de defecto/medición con apoyo de IA (ADR-0007) | Completo |
| S10 | Experimento operativo, hipótesis y validación de alta concurrencia de inventario (S10) | Completo |
| S12 | Mensajería asíncrona para auditoría: contrato, integración real, duplicados, reintentos, DLQ y trazabilidad (ADR-0016) | Completo; suite de mensajería documentada |
| S15 | Persistencia SQLite, identidad por usuario, restauración y serialización de escrituras | Implementado y verificado localmente |
| S16 | [Resultados del reto de conciliación y evidencias](docs/verificacion-final.md) | Documentación final. Gestión, correo y restauración fuera del host confirmados por el equipo |

## Uso de IA

Este proyecto documenta el uso de herramientas de IA de forma transparente en [`docs/ia.md`](docs/ia.md), detallando propuestas aceptadas y correcciones técnicas aplicadas por el equipo.

## Análisis estático

[![SonarCloud](https://sonarcloud.io/images/project_badges/sonarcloud-black.svg)](https://sonarcloud.io/project/overview?id=ISCOUTB_AS_202620_InvenTrack)

- Proyecto en SonarCloud: https://sonarcloud.io/project/overview?id=ISCOUTB_AS_202620_InvenTrack
- Project Key: `ISCOUTB_AS_202620_InvenTrack`
- Organization Key: `isco-utb`

La configuración del análisis estático incluye Python 3.11, la separación entre `app` (fuente) y `tests` (pruebas), y el reporte `coverage.xml` generado por `pytest-cov`. El proyecto está configurado en SonarCloud con `sonar-project.properties`; el workflow ejecuta el análisis mediante un commit fijado de la acción y requiere el secreto `SONAR_TOKEN` configurado en GitHub.

## Licencia y uso académico

Este repositorio es un proyecto académico desarrollado para el curso Arquitectura de Software (AS_202620) de la Universidad Tecnológica de Bolívar. Su contenido está sujeto a la política de uso responsable de IA y a las rúbricas del curso.

## Contacto

**Docente:** Jairo Serrano — jserrano@utb.edu.co

---

<div align="center">

Programa de Ingeniería de Sistemas y Computación · Universidad Tecnológica de Bolívar

</div>

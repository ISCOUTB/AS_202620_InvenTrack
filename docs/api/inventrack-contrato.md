# Contrato de API de InvenTrack

**Actualización posterior a S15.** El perfil durable añade un usuario y un rol por credencial, 401/403 en las rutas de negocio y persistencia transaccional de catálogo, stock, historial y auditoría con actor. Producción cerrada conserva el 503 preventivo. Las observaciones previas corresponden al perfil inicial. [ADR-0019](../adr/0019-autenticar-usuarios-y-autorizar-por-rol.md) · [ADR-0020](../adr/0020-persistir-inventario-y-auditoria-en-sqlite.md) · [verificación](../verificacion-final.md).

> **Qué es este documento:** El contrato funcional y arquitectónico de la API de InvenTrack. Describe la comunicación HTTP/JSON del sistema, las operaciones expuestas, las reglas de desacoplamiento entre módulos y el manejo de concurrencia en el inventario.
>
> **Qué NO es:** Un listado de funcionalidades ideales. Refleja estrictamente el MVP implementado y verificado en la entrega actual.

---

## 1. Alcance de la API

InvenTrack es un sistema inteligente de gestión de inventarios para PYMEs localizadas que permite registrar productos, auditar sus entradas/salidas con control estricto de concurrencia y mantener la trazabilidad de los movimientos sin inconsistencias de stock.

| Actor o sistema | Necesita realizar | Operación o interacción |
|---|---|---|
| Administrador | Crear un nuevo producto en el catálogo | `POST /productos` |
| Administrador | Eliminar o desactivar un producto | `DELETE /productos/{producto_id}` |
| Administrador u operador | Registrar entrada de mercancía | `POST /inventario/{producto_id}/entradas` |
| Administrador u operador | Registrar salida/venta de mercancía | `POST /inventario/{producto_id}/salidas` |
| Usuario / Cliente HTTP | Consultar existencias de un producto | `GET /inventario/{producto_id}` |
| Módulo `productos` | Verificar si un producto tiene historial | Invocación interna al puerto `ConsultarHistorialMovimientos` |
| Módulo `inventario` | Validar existencia y estado activo de un producto | Invocación interna al puerto `ValidadorDeProducto` |

---

## 2. Convenciones del contrato

- **Estilo de integración:** REST síncrono sobre HTTP.
- **Formato de intercambio:** JSON.
- **Servidor local:** `http://localhost:8000`.
- **Autenticación.** El perfil SQLite utiliza `Authorization: Bearer <credencial individual>`. El perfil local en memoria admite la demostración anónima. En producción, métricas y documentación requieren `X-Internal-Token`.
- **Versionado:** `0.1.0` (Contrato OpenAPI versionado).
- **Concurrencia.** El caso de uso protege cada SKU con `asyncio.Lock` y una espera máxima de 2 s. El perfil durable además serializa las escrituras de la instancia y abre una transacción SQLite por petición. La espera de escritura agotada devuelve `503` con `Retry-After`. [ADR-0021](../adr/0021-serializar-escrituras-sqlite.md).
- **Estrategia de Borrado:** Borrado físico si el producto no tiene movimientos; borrado lógico (desactivación) si cuenta con historial en inventario (Escenario ESC-02).

---

## 3. Contrato síncrono REST (OpenAPI)

El contrato técnico ejecutable se encuentra definido y versionado en:

`contracts/openapi/v1.json`

### Endpoints Principales

El saldo del perfil SQLite admite enteros entre cero y 9 223 372 036 854 775 807. Una entrada que excede esa capacidad devuelve 400 y revierte la operación completa.

En el perfil durable todas las operaciones de negocio verifican la credencial individual. Un fallo de autenticación devuelve 401 y un rol insuficiente devuelve 403. En producción cerrada se devuelve 503.

Al crear un producto, `id` debe cumplir `^[A-Za-z0-9_-][A-Za-z0-9._-]*$`. Admite letras ASCII, dígitos, guiones y guiones bajos, y puntos desde el segundo carácter. `REV_1.a-2` es válido. Un ID vacío, con espacios, `REV/1`, `.` o `..` devuelve `422` antes de crear el producto. Flutter valida el ID y recorta los espacios exteriores antes de enviarlo. La API aplica el patrón al valor recibido. [Esquema ejecutable](../../contracts/openapi/v1.json) · [Pruebas HTTP](../../tests/productos/test_api_corte_vertical.py).

Flutter obtiene el rol con `GET /sesion` al ingresar y muestra las escrituras permitidas en Inicio, Productos e Inventario. Crear, eliminar y desactivar productos requiere `admin`. Registrar movimientos requiere `admin` u `operador`. El lector puede consultar. La API verifica el permiso en cada petición. La demostración en memoria admite las escrituras de catálogo e inventario. [Guía del cliente](../../frontend/README.md#catálogo-y-acceso).

| Método | Endpoint | Código Éxito | Códigos de Error | Propósito |
|---|---|---|---|---|
| `GET` | `/productos` | `200 OK` | Acceso según perfil | Listar el catálogo. |
| `POST` | `/productos` | `201 Created` | `409`, `422` | Registrar un producto en el sistema. |
| `DELETE` | `/productos/{producto_id}` | `200 OK` | `404` | Eliminar físicamente o desactivar lógicamente un producto. |
| `POST` | `/inventario/{producto_id}/entradas` | `200 OK` | `400`, `404`, `409`, `422`, `503` | Registrar incremento de stock sobre un SKU. La cantidad debe ser positiva. |
| `POST` | `/inventario/{producto_id}/salidas` | `200 OK` | `400`, `404`, `409`, `422`, `503` | Registrar decremento de stock validando disponibilidad. La cantidad debe ser positiva. |
| `GET` | `/inventario/{producto_id}` | `200 OK` | `404` | Consultar la cantidad actual en stock. |

---

## 4. Mapeo de Respuestas y Errores de Dominio

| Excepción de Dominio | Código HTTP | Razón / Significado |
|---|---|---|
| `ProductoNoEncontrado` / `ProductoInvalidoError` | `404 Not Found` | El producto no existe en la base de datos o está desactivado. |
| `ProductoSinStockError` | `404 Not Found` | El producto no posee un registro de existencias inicializado. |
| `StockInsuficienteError` | `409 Conflict` | La cantidad solicitada supera el stock disponible (evita stock negativo). |
| Validación de `MovimientoRequest` | `422 Unprocessable Entity` | La cantidad debe ser un entero estrictamente positivo; se rechazan `0` y valores negativos antes de invocar el dominio. |
| `TiempoDeEsperaLockAgotado` | `503 Service Unavailable` | El tiempo de espera del Mutex ($2\text{ s}$) expiró ante una alta contención concurrente. |
| Validación de `CrearProductoRequest.id` | `422 Unprocessable Entity` | El ID recibido incumple el patrón del contrato. |

---

## 5. Contratos asíncronos

La operación HTTP de InvenTrack utiliza el modelo síncrono solicitud-respuesta
para garantizar la consistencia inmediata del inventario. En el **perfil de
demostración en memoria**, después de una entrada o salida exitosa, el sistema
publica además un evento de auditoría en segundo plano mediante el simulador de
mensajería en memoria; este flujo no forma parte del contrato HTTP y no ofrece
durabilidad ante reinicios. En el **perfil durable con SQLite**, el evento de
auditoría (con actor) y, cuando corresponde, el aviso de stock bajo se guardan
en la misma transacción del comando sin publicar en el simulador ([ADR-0025](../adr/0025-limitar-el-broker-simulado-a-la-demostracion.md)).
El contrato JSON del evento y las garantías del simulador están documentados en
[`contracts/events/movimiento_registrado_v1.json`](../../contracts/events/movimiento_registrado_v1.json)
y [evidencia-mensajeria-s12.md](../evidencia-mensajeria-s12.md).

---

## 6. Estado actual de implementación

| Operación o funcionalidad | En el contrato | Implementado actualmente |
|---|---|---|
| Creación de productos | Sí | Sí, mediante `POST /productos` |
| Borrado físico / lógico de productos | Sí | Sí, mediante `DELETE /productos/{producto_id}` |
| Entradas de inventario | Sí | Sí, mediante `POST /inventario/{producto_id}/entradas` |
| Salidas de inventario con validación de stock | Sí | Sí, mediante `POST /inventario/{producto_id}/salidas` |
| Consulta de stock por producto | Sí | Sí, mediante `GET /inventario/{producto_id}` |
| Cliente gráfico (Frontend Flutter) | Consume este contrato | Sí, implementado en [`frontend/`](../../frontend/) sin rutas fuera de `contracts/openapi/v1.json` |
| Aislamiento de concurrencia por SKU | Sí | `asyncio.Lock` por SKU y, en SQLite, turno de escritura y transacción por petición dentro de una instancia |
| Trazabilidad e historial de movimientos | Sí | SQLite guarda el movimiento y su actor en la transacción del comando. La demostración en memoria pierde los datos al reiniciarse. |
| Predicción de demanda con IA | No | No (declarado fuera de alcance en el MVP) |
| Autenticación y roles de usuario | Sí | Credencial individual con roles `admin`, `operador` y `lector` en SQLite. |

---

### Operaciones disponibles desde Gestión

| Operación | Ruta | Acceso en SQLite |
|---|---|---|
| Consultar rol actual | `GET /sesion` | Cualquier usuario autenticado |
| Directorio de proveedores | `GET /proveedores` | Todos los roles |
| Crear, editar o eliminar proveedor | `POST /proveedores`, `PUT` o `DELETE /proveedores/{id}` | Administrador |
| Historial con fecha, tipo, cantidad y actor, del más reciente al más antiguo | `GET /inventario/{producto_id}/movimientos` | Todos los roles |
| Tomar un corte de saldos o listar los cortes | `POST /cierres`, `GET /cierres` | Administrador u operador para tomarlo. Todos pueden listar |
| Comparar el conteo físico con un corte guardado | `POST /cierres/{id}/conciliar` | Administrador u operador |
| Listar o crear usuarios | `GET /usuarios`, `POST /usuarios` | Administrador |
| Rotar la credencial, cambiar el rol o revocar el acceso | `POST /usuarios/{id}/rotar`, `PUT /usuarios/{id}/rol`, `DELETE /usuarios/{id}` | Administrador |

El conteo recibe un campo `csv` con cabecera `sku,cantidad`. Devuelve totales y diferencias por SKU. Un corte inexistente devuelve 404 y un conteo inválido devuelve 422. En demostración, proveedores, movimientos y cortes viven en memoria. Las cuentas y el correo requieren el perfil SQLite. [Contrato ejecutable](../../contracts/openapi/v1.json).

## 7. Relación con la Arquitectura Hexagonal

El sistema está estructurado mediante un Monolito Modular con Arquitectura Hexagonal por módulo (`productos` e `inventario`). Los módulos no se acoplan directamente a nivel de infraestructura ni base de datos, sino a través de **Puertos de Aplicación y Adaptadores Cruzados (ADR-0003)**.

El perfil durable comparte una transacción SQLite por petición. El perfil de demostración mantiene los adaptadores en memoria. [Decisión de almacenamiento](../adr/0020-persistir-inventario-y-auditoria-en-sqlite.md).

```text
Cliente HTTP / Frontend
        │
        │ REST (HTTP + JSON)
        ▼
   FastAPI Routers
        │
  ┌─────┴───────────────────────────────┐
  │                                     │
  ▼                                     ▼
Módulo Productos              Módulo Inventario
  │                                     │
  ├─ CrearProducto                      ├─ RegistrarMovimiento
  ├─ EliminarProducto                   ├─ ConsultarHistorial
  │                                     │
  └───► [ Adaptador Cruzado ] ──────────┘
        VerificadorDeMovimientos
```
## 8. Versionado e Historial

La administración por HTTP desde Flutter amplía el canal de consola de ADR-0019. [ADR-0023](../adr/0023-administrar-identidades-desde-flutter.md).

La versión actual del contrato ejecutable es **`0.1.0`** y se ubica en `contracts/openapi/v1.json`.

La evidencia reproducible de compatibilidad y detección de cambios incompatibles está documentada en [`docs/evidencia-prueba-contrato.md`](../evidencia-prueba-contrato.md).

| Versión | Fecha | Descripción |
|---|---|---|
| 0.1.0 | 2026-09-20 | Versión inicial del contrato OpenAPI HTTP para InvenTrack. Incluye catálogo de productos, registro de entradas/salidas de inventario con aislamiento por Mutex, y políticas de eliminación. |

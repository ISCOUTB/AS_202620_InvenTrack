# InvenTrack — Frontend (Flutter)

La aplicación final de InvenTrack es un cliente Flutter para **Android**. La configuración de Windows sirve exclusivamente para pruebas locales del equipo. El directorio `ios/` conserva archivos de Flutter fuera del alcance de la entrega.

> **Aclaración arquitectónica:** Este frontend es un **cliente nativo que se compila y ejecuta en el dispositivo del usuario**; **no es una aplicación web desplegada en servidor** ni un sitio web alojado independientemente. Toda su comunicación se realiza vía HTTP/HTTPS contra los endpoints expuestos por la API de InvenTrack, cumpliendo de forma estricta el contrato OpenAPI versionado [`contracts/openapi/v1.json`](../contracts/openapi/v1.json) sin extender ni alterar los endpoints del backend.

---

La acción **Gestión** de la pantalla principal abre el directorio de proveedores, el historial por SKU y los cierres de turno. Un administrador puede editar proveedores y administrar usuarios del perfil SQLite. Un operador puede tomar un corte y comparar el conteo físico en formato `sku,cantidad`. El lector puede consultar proveedores, movimientos y la lista de cortes. La primera credencial administrativa se emite desde la consola del servicio. [Configuración de la API](../README.md).

## Requisitos previos

- **Flutter SDK** `>= 3.41` y **Dart SDK** `>= 3.0.0 <4.0.0` (verificado con Flutter `3.41.6` / Dart `3.11.4`).
- Para ejecutar en **Android**: Android Studio, Android SDK y un emulador o dispositivo habilitado en `flutter doctor`.
- **Backend FastAPI** de InvenTrack en ejecución (por defecto en `http://localhost:8000`).

---

## Cómo ejecutar

### 1. Arrancar el backend (desde la raíz del repositorio)

```powershell
python -m uvicorn app.main:app --reload
```

### 2. Arrancar el frontend móvil (desde `frontend/`)

```powershell
flutter devices
# Sustituye emulator-5554 por el identificador de tu emulador Android.
flutter run -d emulator-5554 --dart-define=INVENTRACK_API_URL=http://10.0.2.2:8000
```

> Si aún no se han descargado los paquetes en el entorno local, ejecutar previamente `flutter pub get`.

### Configurar otra URL de API

`INVENTRACK_API_URL` fija la dirección al compilar. El valor predeterminado es `http://localhost:8000`. Para usar la API institucional en Dokploy con autenticación individual:

```powershell
flutter run -d emulator-5554 --dart-define=INVENTRACK_AUTH=true --dart-define=INVENTRACK_API_URL=https://inventrack.iscoutb.dev
```

> **Acceso en Dokploy.** Para probar catálogo e inventario en la instancia institucional, usa una credencial individual de ensayo. El 22/11/2026 las consultas anónimas devolvieron 401. En un entorno con `INVENTRACK_ALLOW_BUSINESS_DATA=false`, el negocio devuelve 503. [Verificación institucional](../docs/verificacion-final.md#verificación-pública-y-colaboración).
>
> **Conexión desde móvil:** En el emulador Android, `10.0.2.2` apunta al `localhost` de la máquina anfitriona. En un teléfono conectado por USB, `adb reverse tcp:8000 tcp:8000` permite usar `http://localhost:8000` con la API local.

### Reproducir el ensayo de Windows contra Dokploy

Desde `frontend/`, ejecuta el mismo comando que se usó para obtener las capturas e introduce la credencial individual en la pantalla de acceso. La API se ejecuta en Dokploy, por lo que basta con iniciar el cliente.

```powershell
flutter run -d windows --dart-define=INVENTRACK_AUTH=true --dart-define=INVENTRACK_API_URL=https://inventrack.iscoutb.dev
```

En el ensayo de `PROD-001`, el historial mostró una entrada de 16 unidades y dos salidas de 5. Con 6 disponibles, la aplicación rechazó una salida de 10. [Capturas de inventario y cierre de turno](../docs/verificacion-final.md#capturas-de-la-aplicación).

Para probar la demo con la API local en el puerto 8000, ejecuta `flutter run -d windows`.

---

El selector de tema permite alternar claro y oscuro durante la sesión. Al cerrar el proceso, la siguiente apertura vuelve a seguir el tema del dispositivo.

## Cómo probar y verificar

Desde la carpeta `frontend/`:

```powershell
# Análisis estático (linting y tipos)
flutter analyze

# Pruebas unitarias y de widgets (usan MockClient; no requieren backend levantado)
flutter test
```

---

## Operaciones del contrato OpenAPI v1 soportadas

| Vista / Acción en UI | Método y Endpoint | Respuestas manejadas | Notas de contrato |
|---|---|---|---|
| Indicador de estado en `AppBar` | `GET /health` | `200 OK` | Verifica disponibilidad del servicio al iniciar y permite reverificar al tocar el indicador. |
| **Productos** → Crear producto | `POST /productos` | `201 Created`, `409`, `422` | Envía `{"id", "nombre"}` y muestra el `ProductoResponse` (`activo: true`). |
| **Productos** → Eliminar / desactivar | `DELETE /productos/{producto_id}` | `200 OK`, `404` | Refleja borrado físico o desactivación lógica (**ESC-02**) según `eliminado_fisicamente` / `desactivado`. |
| **Inventario** → Consultar stock | `GET /inventario/{producto_id}` | `200 OK`, `404` | Muestra el stock actual con indicador visual por nivel. |
| **Inventario** → Registrar entrada | `POST /inventario/{producto_id}/entradas` | `200 OK`, `400`, `404`, `409`, `422`, `503` | Valida `cantidad > 0` y envía `X-Correlation-ID` y `X-Idempotency-Key` técnicos sin PII (**ADR-0017**). |
| **Inventario** → Registrar salida | `POST /inventario/{producto_id}/salidas` | `200 OK`, `400`, `404`, `409`, `422`, `503` | Maneja `409 Conflict` ante stock insuficiente o conflicto de idempotencia y `503` ante timeout de lock. |

### Catálogo y acceso

Flutter consulta `GET /sesion` al ingresar con credencial individual y al abrir **Gestión**. El administrador ve el alta desde Inicio y Productos, el botón para eliminar o desactivar y el gesto de deslizar para esa acción. El administrador y el operador ven el registro de entradas y salidas. El lector consulta el catálogo y las existencias. La demostración local permite ensayar las escrituras de catálogo e inventario. La API verifica el rol en cada petición. Si se cambia el rol de una cuenta durante la sesión, volver a ingresar actualiza las acciones de Inicio, Productos e Inventario.

Al crear un producto, el ID admite letras de la A a la Z (mayúsculas o minúsculas), dígitos, guiones y guiones bajos. A partir del segundo carácter también admite puntos. Por ejemplo, `REV-1.2` identifica el mismo producto en el catálogo y en las rutas de inventario.

El formulario recorta espacios exteriores y valida `^[A-Za-z0-9_-][A-Za-z0-9._-]*$` antes de enviar el alta. La API devuelve `422` si el valor recibido incumple ese patrón. El acceso individual requiere que `/sesion` devuelva un rol autenticado válido. Una credencial rechazada, un error de conexión o una respuesta de demostración mantiene la pantalla de acceso.

| Sección | Operaciones del cliente |
|---|---|
| Proveedores | `GET /proveedores` lista el directorio. El administrador crea con `POST /proveedores` y edita o elimina con `PUT` o `DELETE /proveedores/{id}`. |
| Historial por producto | `GET /inventario/{producto_id}/movimientos` muestra las entradas y salidas más recientes primero, con cantidad, fecha y actor en el perfil durable. |
| Cierre de turno | `GET /cierres` lista los cortes. El operador o administrador toma uno con `POST /cierres` y compara su CSV mediante `POST /cierres/{id}/conciliar`. |
| Usuarios | El administrador lista y crea cuentas en `/usuarios`, cambia roles, rota credenciales y revoca accesos. La credencial nueva se muestra al emitirla. |

La tarjeta de existencias indica **Stock bajo** entre 1 y 10 unidades. El backend encola un correo cuando una salida cruza de más de 10 unidades a 10 o menos. Su entrega requiere SMTP en el perfil SQLite. [Configuración del correo](../README.md#despliegue-en-iscoutbdev).

La pestaña Productos sincroniza el catálogo mediante `GET /productos`. Para el perfil durable se activa `--dart-define=INVENTRACK_AUTH=true` y se introduce la credencial en la pantalla inicial. El cliente admite credenciales por HTTPS o por HTTP en loopback. Los permisos los valida la API.

---

## Estructura de carpetas

```text
frontend/
├── lib/
│   ├── main.dart                         # INVENTRACK_AUTH, SesionIndividual, MultiProvider y temas
│   ├── config/
│   │   └── api_config.dart               # URL base (INVENTRACK_API_URL) y timeout HTTP
│   ├── models/
│   │   ├── producto.dart                 # Producto, CrearProductoRequest, EliminarProductoResponse
│   │   ├── movimiento.dart               # MovimientoRequest (cantidad > 0), MovimientoResponse
│   │   ├── stock.dart                    # Stock
│   │   └── rol_sesion.dart               # Roles y permisos de catálogo e inventario
│   ├── services/
│   │   ├── api_service.dart              # Cliente HTTP para catálogo, inventario, sesión, proveedores, cierres y usuarios
│   │   └── api_exception.dart            # Mapeo de errores HTTP (400, 401, 403, 404, 409, 422, 500, 503)
│   ├── providers/
│   │   ├── health_provider.dart          # Estado de salud del backend
│   │   ├── productos_provider.dart       # Estado local de productos sincronizado con API
│   │   └── inventario_provider.dart      # Stock actual, caché y movimientos recientes
│   ├── ui/
│   │   └── inventrack_style.dart         # Paletas claro/oscuro (InvenTrackColors), estilos y BotonModoTema
│   ├── screens/
│   │   ├── home_page.dart                # Navegación Inicio / Productos / Inventario, Gestión, tema, sesión y /health
│   │   ├── productos_page.dart           # Sincronización, alta y borrado físico/lógico (ESC-02)
│   │   ├── inventario_page.dart          # Consulta de stock y registro de entradas/salidas
│   │   └── gestion_page.dart             # Proveedores, historial por SKU, cierre de turno/conciliación y usuarios
│   └── widgets/
│       ├── crear_producto_dialog.dart    # Diálogo de creación de producto
│       ├── movimiento_dialog.dart        # Diálogo de entrada/salida con validación > 0
│       ├── stock_card.dart               # Tarjeta visual de stock por nivel
│       └── movimiento_card.dart          # Tarjeta de resultado/historial reciente
└── test/
    ├── api_service_test.dart             # 8 pruebas contractuales del cliente HTTP con MockClient
    ├── gestion_page_test.dart            # Prueba de Gestión (proveedores, historial, cierres y usuarios)
    └── widget_test.dart                  # 3 pruebas de navegación, sesión, temas y flujo Productos -> Inventario
```

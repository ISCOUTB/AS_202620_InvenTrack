# ![arc42](images/arc42-logo.png) InvenTrack — Documentación de Arquitectura (arc42)

Plantilla arc42 v9.0-EN (versión académica). Fuente: <https://arc42.org>.

## Revisión posterior a S15

El perfil de demostración conserva los adaptadores en memoria descritos en los cortes históricos. El perfil durable incorpora usuarios individuales, permisos y SQLite. La vista de despliegue vigente usa una instancia de la API y un volumen local en Dokploy. Las vistas de [contexto](../c4/context.md), [contenedores](../c4/containers.md), [componentes](../c4/components.md) y [C4 actual](../../c4-actual/README.md) ubican estas fronteras. [Verificación del 19 de noviembre](../verificacion-final.md).

## Cómo leer este documento

Este archivo es la **narrativa completa** de la arquitectura de InvenTrack:
aquí se explica en texto qué decisiones de calidad se tomaron y por qué.
Los **diagramas** (C4 de contexto, nivel 2 de contenedores y árbol de utilidad) viven como archivos
aparte en [`docs/c4/`](../c4/) y [`docs/utility-tree.md`](../utility-tree.md)
y se enlazan desde aquí. Las **decisiones arquitectónicas
concretas** (ADR) se documentan por separado en [`docs/adr/`](../adr/). El archivo [`docs/aspectos.md`](../aspectos.md)
es el índice que conecta todo: por cada aspecto de calidad declarado, enlaza
su requisito, su C4, su ADR, su código y sus pruebas.

Se encuentran redactadas y actualizadas las secciones de alcance, contexto, estrategia, bloques de construcción, vistas de ejecución, despliegue, decisiones arquitectónicas, requisitos de calidad y glosario.

# Introduction and Goals

## Requirements Overview

Las pequeñas y medianas empresas en Cartagena (tiendas, distribuidoras,
minimercados, ferreterías) gestionan su inventario principalmente en Excel o
en papel. Esto produce descuadres de stock, quiebres no detectados a tiempo,
compras mal planificadas por falta de datos históricos, ausencia de
trazabilidad sobre los movimientos y dependencia de una sola persona como
punto único de fallo operativo.

**InvenTrack** es un sistema de gestión de inventarios que centraliza
productos, proveedores, entradas y salidas de mercancía, con control de
usuarios y trazabilidad completa de cada movimiento, además de alertas
automáticas cuando el stock de un producto baja de un umbral crítico.

Alcance propuesto al inicio del semestre. Los flujos entregados se describen en el [contrato de la API](../api/inventrack-contrato.md). El directorio de proveedores se gestiona desde Flutter y las alertas por correo requieren un servidor SMTP configurado.

- Gestión de productos
- Gestión de proveedores
- Registro de entradas y salidas
- Consulta de inventario actual
- Gestión de usuarios
- Historial de movimientos (trazabilidad)
- Alertas de stock bajo

Fuera de alcance por ahora: predicción de demanda mediante modelos
históricos. Se deja como extensión futura, condicionada a contar con
suficiente volumen de datos históricos, sin comprometer la base
arquitectónica definida en esta entrega.

## Quality Goals

Antes de listar atributos, vale la pena recordar por qué esta sección
existe: en clase se vio que "rápido" no es verificable — sin contexto ni
medida, un requisito de calidad no se puede probar ni usar para decidir
nada. Por eso cada atributo de esta tabla se responde con la pregunta guía
específica que le corresponde, no con una palabra suelta.

Siguiendo el marco visto en clase — "cinco atributos, cinco preguntas"
(Rendimiento, Escalabilidad, Disponibilidad, Mantenibilidad, Seguridad) —
más el aspecto de calidad ya declarado en
[`docs/aspectos.md`](../aspectos.md):

| Atributo | Pregunta guía (clase) | Respuesta para InvenTrack | Prioridad |
|---|---|---|---|
| **Consistencia de datos** *(aspecto declarado; fuera del marco de 5 preguntas)* | — | Movimientos concurrentes de distintos usuarios no deben producir stock negativo ni doble descuento del mismo movimiento. | Muy alta |
| Disponibilidad | ¿Qué fallos y recuperación? | El sistema debe seguir disponible en horario comercial; una caída se traduce en venta perdida o vuelta al papel. | Alta |
| Rendimiento | ¿Con qué carga y latencia? | Consultas y registros deben sentirse instantáneos en el mostrador, incluso en hora pico. | Media-alta |
| Seguridad | ¿Qué activo, amenaza y control? | Activo: historial de movimientos y datos personales de usuarios (restricción legal C1). Amenaza: suplantación o acceso sin el rol adecuado. Control: autenticación + roles. | Media-alta |
| Escalabilidad | ¿Qué crecimiento debe absorber? | Identificado, no priorizado: el piloto es una sola PYME; se revisa si el proyecto crece a varios negocios. | Baja por ahora |
| Mantenibilidad | ¿Qué cambio, esfuerzo y riesgo? | Identificado, no priorizado esta semana: se aborda junto con las decisiones de Building Block View. | Baja por ahora |

> **Sobre Usabilidad:** también es relevante para el perfil de usuario
> descrito en la ficha (personas no técnicas, ver restricción C6), pero al
> aplicar el árbol de utilidad no alcanzó la misma prioridad que
> Seguridad, porque la protección de datos personales es además una
> restricción legal (C1) que no se puede posponer. Se documentará como
> aspecto propio si el equipo decide priorizarla en semanas futuras.
>
> **Pregunta guía de la clase — "¿qué atributo sacrificarían y a cambio de
> qué?":** si tuviéramos que elegir, sacrificaríamos algo de latencia
> (Rendimiento) a cambio de Consistencia, porque el aspecto declarado del
> proyecto prioriza la integridad del dato sobre la velocidad. El
> desarrollo completo de este trade-off, y otros dos más, está en la
> sección 10.3 más abajo.

## Stakeholders

Un interesado no opina sobre "la calidad" en abstracto — opina desde una
responsabilidad concreta. Por eso se clasifican en dos perspectivas
trabajadas en clase:

- **Usuario y negocio** → exige respuesta, costo y continuidad.
- **Operaciones y seguridad** → exige recuperación, control y
  trazabilidad.

| Rol | Perspectiva | Contacto | Expectativas |
|---|---|---|---|
| Dueño de la PYME (patrocinador / usuario principal) | Usuario y negocio | Equipo InvenTrack / negocio piloto | Ver el stock real en cualquier momento; tomar decisiones de compra con datos históricos; no depender de una sola persona para conocer el inventario. |
| Operador (vendedor o empleado de bodega) | Usuario y negocio | Equipo InvenTrack | Registrar entradas y salidas rápido, sin errores y sin capacitación extensa, con credencial individual y rol `operador`. |
| Lector (consulta) | Usuario y negocio | Equipo InvenTrack | Consultar catálogo y existencias sin poder modificarlos (rol `lector`). |
| Administrador (dueño de la PYME, rol `admin`) | Operaciones y seguridad | Equipo InvenTrack | Gestionar usuarios, credenciales, catálogo, proveedores y cierres de turno; auditar qué actor hizo cada movimiento. |
| Proveedor (interesado indirecto, no usa el sistema) | Usuario y negocio (indirecto) | No aplica | Que la información de sus productos y órdenes quede registrada correctamente por el negocio. |
| Equipo de desarrollo / arquitectura (curso) | Operaciones y seguridad | Esteban Peluffo, Felix Taborda, Jose Vargas, Javier Carta — equipo AS_202620_InvenTrack | Poder evolucionar y mantener el sistema; decisiones arquitectónicas trazables (aspecto → requisito → C4 → ADR → código → pruebas → evidencia). |
| Docente / evaluador (interesado académico) | — (fuera del marco de negocio) | Jairo Serrano (jserrano@utb.edu.co) | Verificar que la arquitectura responde a los atributos de calidad declarados, con evidencia y trazabilidad real. |

# Architecture Constraints

Una restricción es distinta de un requisito: el requisito dice qué debe
hacer el sistema, la restricción acota entre qué opciones se puede elegir
para lograrlo. Ejemplo concreto de este proyecto: *"el sistema debe
permitir registrar entradas y salidas de mercancía"* es un requisito (está
en el alcance del MVP, en la sección 1); *"no hay presupuesto para
servicios de pago"* es una restricción (no dice qué debe hacer el sistema,
solo limita con qué se puede construir).

La prueba de comprensión vista en clase es simple: una restricción no se
negocia con el diseño, se acata o se escala — si el equipo puede decidir
no cumplirla, no era una restricción real, era una preferencia.

**Cómo leer la tabla:** la columna *Tipo* distingue el origen de la
restricción (porque cada tipo se negocia distinto):

- **Legal** — la impone una ley externa al proyecto; nunca se negocia, se
  cumple sin excepción (C1).
- **Organizativa** — la impone el curso o el calendario académico; se
  podría escalar (hablar con el docente), pero no se ignora unilateralmente (C2, C3, C4).
- **Técnica** — nace de las condiciones reales del contexto (presupuesto,
  perfil de usuario, infraestructura); es la más propensa a cambiar si
  cambian esas condiciones, pero hoy es tan vinculante como las otras (C5, C6, C7).

| # | Tipo | Restricción | Quién la impone / justificación |
|---|---|---|---|
| C1 | Legal | Los datos personales de usuarios y clientes deben protegerse conforme a la Ley 1581 de 2012 (protección de datos personales, Colombia): credenciales cifradas, acceso restringido por rol. | Legislación colombiana. No se puede decidir no cumplirla. |
| C2 | Organizativa | El repositorio debe alojarse en la organización GitHub `ISCOUTB` con la estructura fija del curso (`/docs/arc42`, [`/docs/adr`](../adr/), [`/docs/c4`](../c4/), [`docs/aspectos.md`](../aspectos.md), [`docs/ia.md`](../ia.md)). | Impuesta por el curso AS_202620. |
| C3 | Organizativa | El código debe poder evaluarse de forma continua con SonarCloud. | Impuesta por el curso (recurso "Sonarcloud" en Inicio y orientación). |
| C4 | Organizativa | Equipo de 3–4 personas con dedicación parcial (curso de un semestre) y entregas semanales fijas los domingos. | Calendario académico; limita cuánto alcance se construye por iteración y obliga a priorizar el MVP declarado en la ficha del problema. |
| C5 | Técnica | Sin presupuesto para servicios de pago; debe usarse stack y hosting con capa gratuita/open source. | Restricción real del contexto: son PYMEs sin músculo financiero para licencias, y el equipo no cuenta con presupuesto del curso. |
| C6 | Técnica | La interfaz debe ser utilizable por personas con alfabetización digital variable, que hoy trabajan con Excel o papel. | Perfil real de los usuarios objetivo descrito en la ficha del problema; condiciona la complejidad admisible de los flujos. |
| C7 | Técnica (pendiente de confirmar) | Conectividad e infraestructura de despliegue disponibles en las PYMEs piloto. | Queda por contrastar en una PYME piloto la disponibilidad de un dispositivo para el cliente Flutter y la conectividad HTTPS con la API. |

**Por qué importan para la arquitectura, no solo para la gestión del
proyecto:** C5 (sin presupuesto) descarta de entrada cualquier solución
que dependa de servicios de pago, antes incluso de evaluar si serían
técnicamente mejores. C1 (ley de datos) obliga a que el control de acceso
(ver ESC-05 en la sección 10) no sea opcional, sino parte del diseño desde
el principio. Ninguna restricción de esta tabla es solo "administrativa":
todas terminan afectando qué se puede construir y cómo.

# Context and Scope

## Business Context

Esta sección responde una pregunta simple: ¿quién está afuera del sistema
y cómo se conecta con él? El diagrama vive en
[`docs/c4/context.md`](../c4/context.md) (C4 Nivel 1); aquí se explica en
texto lo mismo que muestra ese diagrama, para quien prefiera leer antes de
ver la imagen.

El dueño y los empleados trabajan sobre el catálogo y las existencias. El operador del servicio administra las credenciales y los respaldos del perfil durable.

| Actor / sistema externo | Tipo | Interacción con InvenTrack |
|---|---|---|
| Dueño de la PYME | Persona | Gestiona el catálogo, consulta existencias y registra movimientos. |
| Operador (vendedor o empleado de bodega) | Persona | Registra entradas y salidas de mercancía y consulta stock actual con rol `operador`. |
| Lector | Persona | Consulta catálogo y existencias con rol `lector`, sin permisos de escritura. |
| Operaciones | Persona | Emite y revoca credenciales, gestiona el volumen y restaura copias. |
| Servicio de notificaciones | SMTP externo | Recibe alertas de stock bajo desde la cola durable. |
| Proveedor | Interesado indirecto | El administrador mantiene el directorio de nombres y contactos. |

## Technical Context

La implementación actual usa FastAPI y Uvicorn dentro de un contenedor Docker.
La API se publica mediante Dokploy institucional, según el [ADR-0024](../adr/0024-usar-solo-dokploy-institucional.md). El cliente Flutter usa el primer canal de la tabla. El segundo entrega alertas al servidor de correo configurado. La conectividad en PYMEs piloto sigue pendiente de validar bajo C7.

| Canal | Protocolo/formato | Entre |
|---|---|---|
| Interfaz de usuario | HTTP/HTTPS · JSON (Flutter) | Aplicación cliente Flutter (`frontend/`) ↔ API InvenTrack |
| Envío de alertas de stock | SMTP | InvenTrack → Servicio de notificaciones (correo electrónico) |

# Solution Strategy

Para InvenTrack se adopta un **Monolito Modular** como estructura general del
sistema, con **Arquitectura Hexagonal (Puertos y Adaptadores)** aplicada dentro
de cada módulo. Los módulos funcionales son `productos`, `proveedores`,
`inventario`, `usuarios` y `alertas`.

La aplicación se despliega inicialmente como una sola unidad. Esta decisión
mantiene baja la complejidad operativa y el costo de infraestructura, mientras
que los límites por módulo reducen el acoplamiento entre funcionalidades. La
arquitectura hexagonal separa el dominio y los casos de uso de FastAPI, la
persistencia y el servicio externo de correo.

La estructura ejecutable inicial se encuentra en [`app/`](../../app/):

```text
app/
├── main.py
├── shared/
└── <modulo>/
    ├── domain/
    ├── application/
    └── infrastructure/
```

Dentro de cada módulo, la dependencia apunta hacia el centro: `infrastructure`
depende de `application`, y `application` depende de `domain`. El dominio no
depende de FastAPI ni de otro detalle de infraestructura. Las dependencias se
ensamblan en `app/main.py`.

El cliente de interfaz gráfica reside separado en [`frontend/`](../../frontend/) (Flutter + Material 3 + Provider) y consume únicamente los endpoints REST definidos en [`contracts/openapi/v1.json`](../../contracts/openapi/v1.json), sin duplicar reglas de negocio ni acoplarse a los repositorios internos del backend.

Al ingresar con credencial individual, `SesionIndividual` consulta `GET /sesion` y entrega el rol a la aplicación. Inicio y Productos muestran las acciones de catálogo para `admin`. Inventario muestra las escrituras para `admin` y `operador`. El lector conserva las consultas. Gestión vuelve a consultar el rol al abrirse. La API autentica y autoriza cada petición. [Cliente y permisos](../../frontend/README.md#catálogo-y-acceso).

El ID de alta cumple `^[A-Za-z0-9_-][A-Za-z0-9._-]*$`. La validación HTTP rechaza con `422` los valores como `REV/1` antes de escribir en el catálogo. El formulario valida el mismo patrón. [Contrato HTTP](../api/inventrack-contrato.md) · [Pruebas de catálogo](../../tests/productos/test_api_corte_vertical.py).

FastAPI se utilizará como adaptador HTTP y Uvicorn como servidor de desarrollo.
El endpoint `GET /health` demuestra que la composición arranca; no contiene
lógica de negocio.

La estrategia responde a los objetivos de calidad así:

- **Consistencia:** el módulo `inventario` coordina los casos de uso de
  movimientos mediante exclusión mutua asíncrona por SKU, según ADR-0002.
- **Mantenibilidad:** los módulos separan responsabilidades por dominio y
  permiten trabajar con menor interferencia entre integrantes.
- **Seguridad:** la autorización se ubicará en los casos de uso y no dependerá
  solamente de los endpoints HTTP.
- **Rendimiento:** las llamadas entre módulos permanecen dentro del mismo
  proceso, sin el costo de coordinación de microservicios.
- **Disponibilidad:** el despliegue único reduce la complejidad inicial, aunque
  implica que la recuperación deba considerar toda la aplicación.

Las alternativas y sus consecuencias están documentadas en la
[matriz comparativa](../matriz-comparativa-estilos.md) y en el
[ADR-0001](../adr/0001-usar-monolito-modular-con-hexagonal-por-modulo.md).

# Building Block View

## Whitebox Overall System

InvenTrack se implementa como un Monolito Modular. La aplicación se despliega como una sola unidad, pero su estructura interna está dividida en módulos funcionales con responsabilidades y límites explícitos.

Los módulos principales definidos para el MVP son:

* `productos`
* `proveedores`
* `inventario`
* `usuarios`
* `alertas`

La decisión de utilizar estos módulos responde a los principales dominios funcionales identificados en el alcance del sistema. Cada módulo aplica internamente una organización inspirada en Arquitectura Hexagonal, separando dominio, aplicación e infraestructura.

```mermaid
flowchart TB

    IT["InvenTrack<br/>Modular Monolith"]

    IT --> PROD["Productos"]
    IT --> INV["Inventario"]
    IT --> USERS["Usuarios"]
    IT --> PROV["Proveedores"]
    IT --> ALERT["Alertas"]
```
### Responsabilidades

| Bloque        | Responsabilidad                                                                                                            |
| ------------- | -------------------------------------------------------------------------------------------------------------------------- |
| `productos`   | Gestionar la información del catálogo de productos.                                                                        |
| `proveedores` | Gestionar la información de proveedores asociados al negocio.                                                              |
| `inventario`  | Registrar entradas y salidas, consultar stock y preservar el historial de movimientos.             |
| `usuarios`    | Gestionar usuarios, roles y acceso al sistema.                                                                             |
| `alertas`     | Gestionar las alertas relacionadas con condiciones como stock bajo.                                                        |
| `shared`      | Contener elementos realmente compartidos entre módulos, evitando convertirlo en un módulo de dependencias indiscriminadas. |
| `main.py`     | Componer y arrancar la aplicación.                                                                                         |

## Level 2 — Módulo Productos

El módulo `productos` constituye el corte vertical seleccionado para
demostrar la estructura arquitectónica del sistema.

Su estructura sigue la separación:

```text
productos/
├── domain/
├── application/
└── infrastructure/
```

### Domain

Contiene los conceptos y reglas propias del dominio de productos.

No debe depender de:

* FastAPI.
* Uvicorn.
* HTTP.
* Base de datos concreta.
* Frameworks externos.

### Application

Contiene los casos de uso y coordina el flujo entre el dominio y los puertos necesarios.

El catálogo implementa alta, listado y eliminación o desactivación según el historial del producto.

### Infrastructure

Contiene los adaptadores que permiten conectar el módulo con el exterior.

En el corte vertical inicial incluye:

* Adaptador HTTP.
* Implementación inicial del acceso a datos.

La infraestructura depende de la aplicación, pero el dominio no depende de la infraestructura.

```mermaid
flowchart TB

    subgraph INV["Módulo Productos"]

        INF["Infrastructure"]
        APP["Application"]
        DOM["Domain"]

        INF --> APP
        APP --> DOM

    end

    HTTP["Cliente HTTP"] --> INF
```

## Level 3 — Corte vertical inicial

El primer corte vertical implementado recorre las tres partes del módulo `productos`.

```mermaid
flowchart LR

    HTTP["HTTP Request"]

    INF["Infrastructure"]

    APP["Application"]

    DOM["Domain"]

    RESP["Response"]

    HTTP --> INF
    INF --> APP
    APP --> DOM

    DOM --> APP
    APP --> INF
    INF --> RESP
```
Este corte no pretende implementar todavía toda la gestión de productos. Su objetivo es demostrar que la arquitectura definida por el ADR-0001 puede ejecutarse mediante un flujo completo de punta a punta.

# Runtime View

En el perfil durable las escrituras esperan turno y usan una transacción por petición en la conexión escritora de la instancia. Las lecturas abren conexiones independientes. [ADR-0021](../adr/0021-serializar-escrituras-sqlite.md). El middleware abre la transacción, resuelve la credencial individual y verifica el rol antes de ejecutar el caso de uso. El registro de movimiento guarda saldo, historial, evento y resultado idempotente. Tras una respuesta exitosa se confirma la transacción. Si el registro del evento falla, todo el comando se revierte. [Prueba con un fallo de auditoría inducido](../../tests/test_perfil_durable.py).

## Consulta del catálogo

```mermaid
sequenceDiagram
    actor U as Usuario Flutter
    participant API as Router de productos
    participant APP as ConsultarProducto
    participant Repo as Repositorio de catálogo
    U->>API: GET /productos
    API->>APP: listar()
    APP->>Repo: listar()
    Repo-->>APP: Productos
    APP-->>API: Lista
    API-->>U: 200 con id, nombre y activo
```

En SQLite el middleware autentica al usuario antes de que la petición alcance el router. [Router del catálogo](../../app/productos/infrastructure/router.py).

## Movimiento concurrente de inventario

El escenario ESC-01 es el principal escenario arquitectónico para el aspecto de Consistencia de Datos y Rendimiento.

Su mecanismo concreto de ejecución se resolvió en el [ADR-0002](../adr/0002-control-concurrencia-memoria-inventario.md) mediante un esquema de exclusión mutua asíncrona (`asyncio.Lock`) por SKU en el módulo `app/inventario/`. Cuando ocurren peticiones simultáneas sobre el mismo producto, el sistema serializa el procesamiento en memoria de forma atómica. La prueba vigente ejecuta 20 salidas reales, verifica 0 inconsistencias de stock y exige una latencia $p95 \le 400\text{ ms}$; el resultado histórico de $28\text{ ms}$ se conserva como referencia del cierre anterior, no como una serie reproducible actual. Ver [`docs/retos/corte-2-experimento.md`](../retos/corte-2-experimento.md).

# 7. Deployment View

Dokploy publica la API de InvenTrack en `inventrack.iscoutb.dev`. Construye la imagen desde el `Dockerfile` y monta el volumen SQLite del servicio. El alojamiento institucional cumple la restricción C5 de costo cero para el equipo.

## 7.1 Infrastructure Level 1 (Modelo de 6 Nodos de Infraestructura)

El modelo de despliegue integra 6 nodos funcionales distribuidos entre el cliente, el flujo de integración continua, el análisis de calidad y el entorno de ejecución en la nube.

```mermaid
flowchart TD
    subgraph CLIENTE["1. Nodo Cliente"]
        USER["Cliente Flutter Android (frontend/) / HTTP Client<br/>(HTTP / HTTPS · JSON)"]
    end

    subgraph CI_CD["Entorno de Integración Continua"]
        GH["2. GitHub Repository & Actions<br/>(Pipeline CI/CD)"]
        SONAR["3. SonarCloud<br/>(Quality Gate & Static Analysis)"]
    end

    subgraph DEPLOY["4. Despliegue institucional"]
      DOKPLOY["Dokploy Compose Service<br/>(iscoutb.dev)"]
      VOL["5. Volumen SQLite de Dokploy"]
    end

    subgraph EXTERNAL["Servicios Externos"]
        NOTIF["6. Notificaciones por SMTP"]
    end

    USER -->|"HTTPS / REST"| DOKPLOY
    GH -->|"Trigger de Tests & Pipeline"| SONAR
    GH -->|"Auto-Deploy via Dokploy"| DOKPLOY
    DOKPLOY --- VOL
    DOKPLOY -. SMTP con STARTTLS .-> NOTIF
```

La aplicación se inicia localmente mediante:

```text
python -m uvicorn app.main:app --reload
```

El cliente de la entrega se ejecuta en Android. Windows sirve exclusivamente para pruebas locales. Desde `frontend/`, con la API en el equipo anfitrión, se usa el identificador que muestre `flutter devices`. [Guía del cliente](../../frontend/README.md).

```text
flutter run -d emulator-5554 --dart-define=INVENTRACK_API_URL=http://10.0.2.2:8000
```

El despliegue institucional se construye con `Dockerfile` y
`deploy/compose.lab.yaml`; Dokploy publica automáticamente los cambios de `main`
en `https://inventrack.iscoutb.dev`. Los costos y límites están documentados en
[`docs/despliegue-y-costos.md`](../despliegue-y-costos.md) y en el
[ADR-0006](../adr/0006-desplegar-en-dokploy-institucional.md).

### Descripción de los 6 Nodos

| # | Nodo | Rol / Tecnología | Responsabilidad Arquitectónica |
|---|---|---|---|
| 1 | **Cliente / Frontend** | Flutter para Android (`frontend/`) / HTTP Client | Aplicación Material 3 que consume `/health`, `/sesion`, `/productos`, `/inventario`, `/proveedores`, `/cierres` y `/usuarios` según el contrato y los permisos del usuario. Windows sirve para pruebas locales. |
| 2 | **GitHub CI/CD** | GitHub Actions Workflow | Ejecuta las pruebas automatizadas (`pytest`) y orquesta el flujo de integración. |
| 3 | **SonarCloud** | Scanner SAST SaaS | Evalúa la calidad del código, cobertura y vulnerabilidades antes del despliegue. |
| 4 | **Plataforma institucional** | Dokploy | Ejecuta FastAPI/Uvicorn mediante `deploy/compose.lab.yaml`. |
| 5 | **Volumen de Dokploy** | SQLite | Conserva catálogo, stock, credenciales y auditoría entre reinicios del proceso. |
| 6 | **Notificaciones por correo** | SMTP | La API procesa los cruces del umbral desde una cola SQLite. |

---

## 7.2 Infrastructure Level 2 (Nodo de Ejecución Backend)

Dentro de los contenedores hospedados en Dokploy, el proceso principal
corre sobre Uvicorn administrando FastAPI:

```mermaid
flowchart LR
    subgraph DEPLOYMENT_NODES["Dokploy Container Nodes"]
        UVI["Uvicorn ASGI Server"]
        FAST["FastAPI Main App"]
        MIDDLEWARE["Metrics & Latency Middleware<br/>(Cálculo p95 / Ventana 1000 req por método y ruta)"]
        MODS["Módulos Hexagonales<br/>(productos, inventario, etc.)"]
        MUTEX["Mutex Manager<br/>(asyncio.Lock per SKU)"]

        UVI --> FAST --> MIDDLEWARE --> MODS --> MUTEX
    end
```

Todos los módulos se ejecutan inicialmente dentro del mismo proceso.

Esta decisión reduce:

Complejidad operativa.
Costos de infraestructura.
Comunicación distribuida.

A cambio, la aplicación comparte el mismo ciclo de despliegue y recuperación.

La aplicación emite logs JSON a stdout y expone la métrica Prometheus
`GET /metrics`. Las métricas se conservan en la memoria del proceso con independencia del perfil de almacenamiento del inventario.

## 7.3 Estimación Financiera y Punto de Quiebre

### Tabla de Costos Mensuales (MVP - 50,000 transacciones/mes)

| Componente / Servicio | Nivel de Servicio / Plan | Consumo Estimado | Costo Mensual ($) |
|---|---|---|---|
| **Dokploy institucional** | Cuota compartida (512 MB por equipo / 0.5 CPU por contenedor) | API limitada a 256 MB / 50k req. | $0.00 USD |
| **GitHub Actions** | Public Repository Free Tier | ~120 min de build / mes | $0.00 USD |
| **SonarCloud** | Open Source Plan | Análisis ilimitados sobre repo público | $0.00 USD |
| **Email SMTP Notifier** | Free Tier (SendGrid/Mailgun) | < 1,000 correos de alerta / mes | $0.00 USD |
| **Total Estimado** | — | — | **$0.00 USD** |

### Análisis de Arranque en Frío (*Cold Start*) vs. Escenario ESC-04
* **Dokploy:** gestiona el contenedor y el proxy HTTPS; la disponibilidad está
  sujeta a la cuota y operación del servidor compartido.
* **Comportamiento en caliente:** El procesamiento en memoria junto con el
  `asyncio.Lock` resuelve las transacciones en **< 50 ms**, cumpliendo holgadamente
  con la latencia **p95 ≤ 400 ms** requerida por **ESC-04**.

### Punto de Quiebre (*Breaking Point*)
El modelo de infraestructura gratuita entrará en quiebre bajo dos condiciones:
1. **Límite de RAM (OOM):** Superar los **512 MB** asignados al equipo en Dokploy.
2. **Cuota de CPU o build:** Exceder 0.5 CPU por contenedor o la memoria compartida durante la compilación en Dokploy.
3. **Persistencia y disponibilidad:** El perfil durable usa SQLite en una instancia. Exigir varios escritores o alta disponibilidad requiere evaluar un motor de servidor y registrar otra decisión.

---

## 8. Cross-cutting Concepts (Consistencia, Concurrencia y Estrategia de Datos)

### 8.1 Matriz de Operaciones y Garantías de Consistencia (S12)

Para responder a las operaciones reales del sistema InvenTrack, se definen explícitamente los modelos de consistencia y los mecanismos de control implementados:

| Operación del Sistema | Modelo de Consistencia | Mecanismo en Código | Prueba / Justificación y Límite Arquitectónico |
| :--- | :--- | :--- | :--- |
| **Registrar entrada** (`POST /inventario/{producto_id}/entradas`) | **Consistencia fuerte e idempotencia en proceso** | `asyncio.Lock` por `producto_id`, validación de producto activo, `InMemoryIdempotencyStore` y actualización de stock seguida del registro de movimiento (`app/inventario/application/registrar_movimiento.py`). | [Prueba de inventario](../../tests/inventario/test_inventario.py) y [prueba de concurrencia/idempotencia](../../tests/inventario/test_inventario.py). El lock y las claves solo cubren una instancia; timeout de 2 s retorna `503`. |
| **Registrar salida** (`POST /inventario/{producto_id}/salidas`) | **Consistencia fuerte e idempotencia en proceso** | Lock por `producto_id`, fingerprint de comando, comprobación de stock suficiente y mutación atómica dentro del caso de uso. | [Prueba de inventario](../../tests/inventario/test_inventario.py) y [prueba de concurrencia](../../tests/inventario/test_concurrencia.py). Evita stock negativo local; claves y resultados se pierden al reiniciar. |
| **Consultar stock actual** (`GET /inventario/{producto_id}`) | **Lectura directa del estado local** | Consulta al repositorio de stock sin modificarlo. | [Prueba de inventario](../../tests/inventario/test_inventario.py). El dato es volátil y no se comparte entre réplicas. |
| **Eliminar o desactivar producto** (`DELETE /productos/{producto_id}`) | **Consistencia referencial fuerte en proceso** | Consulta del historial mediante `VerificadorDeMovimientos`; desactivación si hay movimientos y borrado físico solo si no existen. | [Prueba de historial real](../../tests/productos/test_historial_real.py) y [prueba de corte vertical](../../tests/productos/test_api_corte_vertical.py). Preserva trazabilidad local. |

---

### 8.2 Estrategia y Diseño de Caché (S12)

La API consulta el catálogo y las existencias directamente en el repositorio del perfil activo. En la demostración los datos viven en la memoria del proceso y se pierden al reiniciar. En el perfil durable, las lecturas consultan SQLite en el volumen de Dokploy y los cambios quedan visibles tras confirmar la transacción. Ambos perfiles operan sin caché externa. Las mediciones de latencia del perfil durable están en la [verificación de ESC-04](../verificacion-final.md).

En Flutter, `InventarioProvider` conserva los saldos consultados durante la sesión y actualiza el saldo al recibir un movimiento exitoso. El resumen muestra esos valores locales. Volver a consultar el producto obtiene su saldo vigente en la API. [Estado del cliente](../../frontend/lib/providers/inventario_provider.dart).

---

### Perfil durable posterior a S15

La transacción abarca validación de producto, saldo, historial, respuesta idempotente por actor y evento de auditoría. Las lecturas consultan SQLite directamente. Un movimiento queda atribuido al ID autenticado incluso después de restaurar la base. El token operativo solo protege la telemetría. [ADR-0018](../adr/0018-restringir-superficies-internas-en-produccion.md), [ADR-0019](../adr/0019-autenticar-usuarios-y-autorizar-por-rol.md) y [ADR-0020](../adr/0020-persistir-inventario-y-auditoria-en-sqlite.md).

Con SQLite, cada movimiento nuevo guarda el evento en la tabla `auditoria` y el cruce de umbral puede insertar un aviso en `correos_stock`. El trabajador SMTP reintenta los avisos pendientes. El simulador con deduplicación y DLQ procesa eventos exclusivamente en la demo en memoria. [ADR-0025](../adr/0025-limitar-el-broker-simulado-a-la-demostracion.md) · [Flujo durable](../../c4-actual/05-flujos.md).

### 8.3 Seguridad, privacidad y cadena de suministro (S13)

Al cierre S13 el MVP aún carecía de identidad individual y roles. Los controles siguientes describen ese corte. El perfil durable posterior implementa la frontera de acceso descrita en ADR-0019.

En el perfil de S13 se aplicaban estos controles:

- Validación Pydantic de payloads y cantidades positivas en el borde HTTP.
- Locks por SKU, control de stock e idempotencia HTTP dentro de una instancia.
- Deduplicación, reintentos y DLQ para eventos de auditoría en memoria.
- Separación modular, propiedad única de datos y contratos de aplicación.
- Ejecución del contenedor con usuario no root.
- Lockfile con hashes e instalación mediante `--require-hashes`.

Los repositorios, las claves de idempotencia y el broker son volátiles. Un
reinicio puede perder stock, historial, resultados de replay y eventos; varias
réplicas tampoco comparten locks ni estado. En producción, `/metrics`, `/docs`,
`/redoc` y `/openapi.json` requieren el token interno y responden `404` sin él;
las rutas de negocio permanecen bloqueadas con `503` mientras no exista
autenticación y autorización de usuarios. `/health` se mantiene como sonda
mínima pública.

No se deben incluir nombres, correos, documentos, tokens o credenciales en
`X-Correlation-ID`, `X-Idempotency-Key` ni logs. El MVP no solicita
directamente esos datos, pero un proveedor de despliegue o proxy puede tratar
IP, user-agent y registros de acceso. La futura implementación de usuarios
deberá definir minimización, finalidad, base jurídica, retención, derechos de
los titulares, acceso a logs y respuesta a incidentes, tomando como referencia
la Ley 1581 de 2012 y la política aprobada por el responsable del tratamiento.

El análisis reproducible de dependencias (`pip check` y
`pip-audit -r requirements.txt --no-deps`) no encontró dependencias rotas ni
vulnerabilidades conocidas con el lock vigente. El lock incluye hashes
completos, el workflow ejecuta la auditoría con hashes y las actualizaciones
futuras deben conservar la validación de compatibilidad. La evidencia fechada
completa está en [evidencia-seguridad-s13.md](../evidencia-seguridad-s13.md).

---

## Lenguaje Ubicuo (Ubiquitous Language)

Para garantizar la consistencia conceptual entre desarrolladores, arquitectura y dominio de negocio, se establece la siguiente tabla de términos del dominio:

| Término | Contexto Delimitado | Definición Semántica en InvenTrack |
| :--- | :--- | :--- |
| **SKU** | `productos` / `inventario` | Código único alfanumérico que identifica la variante exacta de un producto en el catálogo y en la bodega. |
| **Stock Disponible** | `inventario` | Cantidad física real en bodega susceptible de ser vendida o despachada inmediatamente. |
| **Reserva / Lock** | `inventario` | Bloqueo temporal en memoria sobre un SKU (`ADR-0002`) para garantizar la consistencia en escrituras concurrentes. |
| **Movimiento** | `inventario` | Registro inmutable (`INSERT` únicamente) de entrada, salida o ajuste que altera el saldo de stock. |
| **Alerta de Stock** | `alertas` | Notificación automática generada cuando el `Stock Disponible` es menor o igual al `Umbral Crítico`. |

---

## Mapa de Contextos y Propiedad de Datos

InvenTrack se organiza como un monolito modular respetando estrictamente la regla de **Dueño Único (Single Ownership)**: cada entidad o tabla tiene un solo módulo con permisos de escritura. La comunicación entre contextos se realiza a través de **Puertos de Aplicación e Inversión de Dependencias (`ADR-0003`)**.

* **Mapa de Contextos Completo:** Ver [`docs/context-map.md`](../context-map.md) para el diagrama conceptual de límites y dependencias.
* **Matriz de Propiedad de Datos:** Ver [`docs/propiedad-datos.md`](../propiedad-datos.md) para la tabla explicativa de entidades, escritores únicos y canales de consulta.

---

## Control de Concurrencia en Memoria (Mutex por SKU)

Para dar cumplimiento a los escenarios **ESC-01** y **ESC-04**, la consistencia de los movimientos de inventario se gestiona de forma transversal en el módulo `app/inventario/` mediante un diccionario en memoria de bloqueos asíncronos (`asyncio.Lock()`) asignados por cada SKU (`ADR-0002`). Esto garantiza atomicidad sin introducir sobrecostos de infraestructura.

En el perfil durable, estos bloqueos operan dentro del turno de escritura y la transacción SQLite que abre el middleware. La configuración vigente utiliza una instancia y un escritor. La coordinación entre réplicas y la operación multinegocio están aplazadas. [ADR-0021](../adr/0021-serializar-escrituras-sqlite.md) · [ADR-0026](../adr/0026-aplazar-base-compartida-y-multinegocio.md).

---

## Manejo de Excepciones y Respuestas de Error

Los errores de dominio y de validación del borde HTTP (como `StockInsuficienteError`, `ProductoInvalidoError` o una cantidad no positiva) se traducen en la capa de infraestructura mediante los handlers de los routers y la validación de Pydantic, retornando respuestas JSON estandarizadas con códigos `404 Not Found`, `409 Conflict`, `422 Unprocessable Entity` o `503 Service Unavailable`, según el caso.

# Architecture Decisions

El perfil durable aplica [ADR-0019](../adr/0019-autenticar-usuarios-y-autorizar-por-rol.md), [ADR-0020](../adr/0020-persistir-inventario-y-auditoria-en-sqlite.md), [ADR-0021](../adr/0021-serializar-escrituras-sqlite.md), [ADR-0022](../adr/0022-entregar-alertas-de-stock-desde-sqlite.md), [ADR-0023](../adr/0023-administrar-identidades-desde-flutter.md), [ADR-0024](../adr/0024-usar-solo-dokploy-institucional.md) y [ADR-0025](../adr/0025-limitar-el-broker-simulado-a-la-demostracion.md). El registro de la frontera operativa está en [ADR-0018](../adr/0018-restringir-superficies-internas-en-produccion.md).

Las decisiones arquitectónicas de InvenTrack se documentan formalmente mediante **Architecture Decision Records (ADR)** almacenados en [`docs/adr/`](../adr/).

El modelo de trazabilidad utilizado en el proyecto es:

```text
Aspecto → Requisito → C4 → ADR → Código → Pruebas → Evidencia
```

## ADR-0001 — Monolito Modular con Hexagonal por módulo

La primera decisión arquitectónica establece:

> InvenTrack se organiza como un Monolito Modular y cada módulo utiliza una separación entre Domain, Application e Infrastructure.

Esta decisión permite:

* Mantener un único despliegue.
* Reducir complejidad para un equipo pequeño.
* Separar los dominios funcionales.
* Mantener la lógica de negocio independiente de FastAPI y otros detalles externos.
* Facilitar las pruebas automatizadas.
* Permitir una evolución futura de los módulos si el crecimiento lo justifica.

Las alternativas consideradas incluyen arquitectura por capas, arquitectura hexagonal aplicada al sistema completo y microservicios.

La decisión completa se encuentra en:

[ADR-0001 — Monolito Modular con Hexagonal por módulo](../adr/0001-usar-monolito-modular-con-hexagonal-por-modulo.md)

## ADR-0002 — Control de Concurrencia en Memoria para Inventario

Se definió el mecanismo para garantizar la atomicidad del stock bajo peticiones simultáneas:

> InvenTrack utiliza exclusión mutua asíncrona (`asyncio.Lock`) por SKU dentro del caso de uso de actualización de stock en el módulo `inventario`.

Esta decisión permite:
* Prevenir condiciones de carrera (*race conditions*) sin impactar el rendimiento.
* Mantener la arquitectura simple sin añadir dependencias externas de infraestructura para el MVP.
* Asegurar que 20 peticiones simultáneas procesen el descuento de inventario con consistencia exacta y latencias $p95 \le 400\text{ ms}$.

La decisión completa se encuentra en:
[ADR-0002 — Control de Concurrencia en Memoria para Inventario](../adr/0002-control-concurrencia-memoria-inventario.md)

### Idempotencia, Saga y extracción de módulos

El MVP mantiene `productos` e `inventario` dentro del mismo monolito y no
coordina pasos distribuidos; por ello una Saga no aplica actualmente. Los
comandos HTTP de entradas y salidas ofrecen deduplicación por
`X-Idempotency-Key` dentro de una instancia y durante la vida del proceso.
En memoria este control se pierde al reiniciar. El perfil durable conserva la clave por actor junto al resultado. La decisión inicial está
formalizada en [ADR-0017](../adr/0017-idempotencia-http-en-comandos-de-inventario.md).
La decisión de no extraer el módulo en el MVP está en
[ADR-0010](../adr/0010-decision-extraccion-microservicios.md).

### Persistencia y propiedad de datos

El perfil de demostración conserva repositorios en memoria para `Producto`, `StockProducto` y
`Movimiento`. Esta elección evita agregar una dependencia operativa mientras se
validan los cortes verticales, pero implica pérdida de datos ante reinicio y no
permite coordinar varias réplicas. [ADR-0012](../adr/0012-mantener-repositorios-en-memoria-en-el-mvp.md) y su complemento documental [ADR-0015](../adr/0015-completar-decision-de-almacenamiento-y-reversion.md)
formaliza esta decisión y establece como evolución preferida evaluar una base
relacional compartida mediante adaptadores separados por módulo. La migración
debe conservar los puertos y la propiedad única de los datos; una base por
servicio solo se considerará si el crecimiento justifica consistencia
distribuida.

```mermaid
flowchart TB
    REQ["Requisitos y<br/>Escenarios de calidad"]
    ADR1["ADR-0001<br/>Monolito Modular +<br/>Hexagonal por módulo"]
    ADR2["ADR-0002<br/>Control Concurrencia<br/>en Memoria (Mutex)"]
    CODE["Estructura del código<br/>(app/inventario)"]
    TEST["Pruebas automatizadas<br/>(test_concurrencia.py)"]

    REQ --> ADR1
    REQ --> ADR2
    ADR1 --> CODE
    ADR2 --> CODE
    CODE --> TEST
```

# Quality Requirements

## Quality Requirements Overview

**De la preocupación al atributo (método visto en clase, aplicado a
InvenTrack):** una preocupación suelta de un interesado no sirve para
diseñar nada hasta que se convierte en un atributo con nombre, y ese
atributo en un escenario medible. Ejemplo real de este proyecto:

> Preocupación (Dueño/Empleado): *"las consultas de inventario se demoran
> en hora pico."*
> Atributo: eficiencia de desempeño (Rendimiento).
> Escenario: ver **ESC-04** más abajo, con sus seis partes.
> Evidencia: prueba de carga, midiendo el percentil p95. Población:
> consultas de listado de inventario. Ventana: hora pico (12 m.–2 p. m.).
> Carga: 20 usuarios concurrentes. Método: prueba de carga automatizada.

Este mismo método (preocupación → atributo → escenario de seis partes →
evidencia) se aplicó a los otros cuatro escenarios de esta sección.

**Árbol de utilidad.** Es la herramienta que ordena la priorización:
Utilidad general del sistema → atributo de calidad → refinamiento más
específico → escenario medible, cada uno etiquetado como (impacto en el
negocio, riesgo técnico), con A=alto, M=medio, B=bajo. El diagrama
completo, coloreado por prioridad y con la explicación de por qué cada
escenario quedó donde quedó, está en
[`docs/utility-tree.md`](../utility-tree.md). Aquí va solo el resumen en
texto:

```
Utilidad de InvenTrack
├─ Consistencia de datos (aspecto declarado)
│   ├─ Concurrencia en movimientos de inventario
│   │   └─ ESC-01 Registro simultáneo de salida del mismo producto (A, A)
│   └─ Integridad referencial del catálogo
│       └─ ESC-02 Eliminar producto con movimientos asociados (M, M)
├─ Disponibilidad
│   └─ Continuidad operativa en horario comercial
│       └─ ESC-03 Caída del servidor durante el registro de una venta (A, M)
├─ Rendimiento
│   └─ Tiempo de respuesta en consulta de inventario
│       └─ ESC-04 Consulta de stock en hora pico (M, B)
└─ Seguridad
    └─ Control de acceso por rol
        └─ ESC-05 Intento de acceso sin autenticación o sin rol suficiente (M, M)
```

Los escenarios con mayor impacto de negocio y/o riesgo técnico (ESC-01,
ESC-03, en rojo en el árbol) orientan las primeras decisiones
arquitectónicas: control de concurrencia y estrategia de disponibilidad,
respectivamente. ESC-01 es, de los dos, el que también tiene riesgo
técnico alto — por eso es el candidato natural para el primer ADR del
proyecto.

## Quality Scenarios

Cada escenario sigue el formato de seis partes visto en clase. Antes de
leer los cinco de abajo, esto es lo que significa cada parte y por qué
está ahí — usando ESC-01 como ejemplo de referencia:

| Parte | Qué significa | Ejemplo en ESC-01 |
|---|---|---|
| **Fuente** | Quién o qué origina el estímulo. Sin esto, no se sabe a quién afecta el escenario. | Dos empleados usando el sistema al mismo tiempo |
| **Estímulo** | La condición concreta que llega y necesita una respuesta del sistema. | Registran una salida del mismo producto simultáneamente |
| **Artefacto** | Qué parte específica del sistema recibe el estímulo. Sin esto, el escenario aplicaría "a todo el sistema" y sería imposible de probar. | Módulo de registro de movimientos y stock |
| **Entorno** | Las circunstancias bajo las que ocurre — no es lo mismo en operación normal que durante una falla. | Operación normal, horario comercial |
| **Respuesta** | Lo que el sistema debe hacer ante el estímulo, en ese entorno. | Serializa las transacciones y aplica ambos descuentos, o rechaza uno |
| **Medida (verificable)** | El número o condición exacta que confirma si la respuesta fue correcta. Es la parte que convierte el escenario en una prueba real, no en una intención. | 0 casos de stock negativo en 50 transacciones simultáneas |

Un escenario completo permite diseñar una prueba automatizada directamente
a partir de su texto — si no se puede escribir un caso de prueba con lo
que dice el escenario, algo de las seis partes quedó demasiado vago.

**Fuente + Estímulo + Artefacto + Entorno → Respuesta + Medida
verificable.**

Además de las seis partes, cada escenario trae dos etiquetas que no son
parte del formato oficial pero ayudan a ubicarlo: **Perspectiva** (de qué
interesado viene, según la clasificación de la sección 1) y **Prioridad**
(impacto de negocio, riesgo técnico), que es la misma que aparece en el
árbol de utilidad de la sección 10.1 — así no hay que saltar entre
secciones para saber por qué un escenario importa más que otro.

### ESC-01 — Consistencia de datos (aspecto declarado)

*Perspectiva: Operaciones y seguridad · Prioridad (A, A)*

- **Fuente:** dos empleados usando el sistema al mismo tiempo.
- **Estímulo:** registran una salida de inventario del mismo producto simultáneamente.
- **Artefacto:** módulo de registro de movimientos y stock.
- **Entorno:** operación normal, horario comercial.
- **Respuesta:** el sistema serializa las transacciones concurrentes y aplica ambos descuentos de forma consistente, o rechaza uno si el stock resultante sería negativo.
- **Medida (verificable):** 0 casos de stock negativo y 0 casos de doble descuento del mismo movimiento en el 100 % de una prueba de concurrencia con 50 transacciones simultáneas sobre el mismo producto.

> Este escenario motivó la decisión de estructura en [ADR-0001](../adr/0001-usar-monolito-modular-con-hexagonal-por-modulo.md).

### ESC-02 — Consistencia de datos (integridad referencial)

*Perspectiva: Operaciones y seguridad · Prioridad (M, M)*

- **Fuente:** usuario administrador.
- **Estímulo:** intenta eliminar un producto con movimientos históricos asociados.
- **Artefacto:** módulo de gestión de productos.
- **Entorno:** operación normal.
- **Respuesta:** el sistema impide el borrado físico y solo permite desactivar (borrado lógico) el producto.
- **Medida (verificable):** 100 % de los intentos de borrado sobre productos con historial retornan un código de error HTTP 400/409 o aplican borrado lógico, preservando el 100 % de los registros históricos de movimientos.

### ESC-03 — Disponibilidad

*Perspectiva: Usuario y negocio · Prioridad (A, M)*

- **Fuente:** falla inesperada de infraestructura o error no capturado en la aplicación.
- **Estímulo:** el proceso de InvenTrack se detiene o pierde conectividad durante una transacción.
- **Artefacto:** contenedor API Backend (FastAPI / Uvicorn).
- **Entorno:** horario comercial.
- **Respuesta:** el sistema reinicia el servicio y recupera su estado consistente sin corrupción de datos.
- **Medida (verificable):** tiempo medio de recuperación ($RTO$) $\le 2\text{ minutos}$ y $0\%$ de corrupción en los registros de inventario persistidos.

### ESC-04 — Rendimiento

*Perspectiva: Usuario y negocio · Prioridad (M, B)*

- **Fuente:** múltiples usuarios (vendedores / empleados de bodega).
- **Estímulo:** realizan consultas simultáneas sobre el catálogo o el stock de productos en hora pico.
- **Artefacto:** módulo de productos e inventario.
- **Entorno:** pico de carga en horario comercial (hasta 20 solicitudes/s).
- **Respuesta:** el sistema procesa y entrega los resultados de stock de manera fluida.
- **Medida (verificable):** latencia en el percentil 95 ($p95$) $\le 400\text{ ms}$ medida mediante pruebas de carga automatizadas.

### ESC-05 — Seguridad

*Perspectiva: Operaciones y seguridad · Prioridad (M, M)*

- **Fuente:** usuario no autenticado o con rol sin permisos (p. ej., Vendedor).
- **Estímulo:** intenta acceder a endpoints administrativos o modificar la configuración de usuarios/proveedores.
- **Artefacto:** middleware de seguridad / casos de uso en el módulo `usuarios`.
- **Entorno:** operación normal.
- **Respuesta:** el sistema deniega el acceso mediante rechazo explícito y registra el intento no autorizado.
- **Medida (verificable):** 100 % de las solicitudes sin token o con rol insuficiente reciben una respuesta HTTP 401 Unauthorized o 403 Forbidden.

---

### Verificación de escenarios en el perfil durable

ESC-01 exige 50 transacciones simultáneas en un SKU. ESC-04 exige consultas a 20 solicitudes/s con p95 ≤ 400 ms. El ensayo de 20 escrituras de ADR-0002 sigue como reto histórico independiente. Las [tres corridas por HTTP](../verificacion-final.md) verifican los dos escenarios de §10 sobre una instancia local. ESC-05 tiene pruebas 401/403 para las operaciones existentes. La [restauración](../../tests/test_perfil_durable.py) cubre integridad de ESC-03. El equipo confirmó la restauración fuera del host y la consulta autenticada desde Flutter. Una repetición con la copia ya disponible en el PC alcanzó la consulta autenticada en 1,738 s frente al objetivo de 120 s. La reposición del servicio público completo queda por medir. [Registro de S16](../verificacion-final.md#verificación-pública-y-colaboración).

## 10.3 Trade-offs de Arquitectura

1. **Consistencia vs. Latencia (Prioridad Alta):** Se sacrifica un margen mínimo de tiempo de respuesta (enqueuing en event loop mediante `asyncio.Lock` en `ADR-0002`) para garantizar que nunca existan descuadres ni stock negativo en el módulo `inventario`.
2. **Monolito Modular vs. Despliegue Independiente (Prioridad Media):** Se adopta un monolito modular (`ADR-0001`) sacrificando el despliegue independiente de microservicios a cambio de simplificar la operación, reducir los costos de infraestructura (C5) y evitar latencias por red entre componentes.
3. **Persistencia In-Memory vs. Persistencia Durable (Transición):** Para el MVP se priorizó la velocidad de desarrollo, el costo cero y las pruebas de concurrencia en memoria, asumiendo la volatilidad. [ADR-0012](../adr/0012-mantener-repositorios-en-memoria-en-el-mvp.md) y [ADR-0015](../adr/0015-completar-decision-de-almacenamiento-y-reversion.md) conservan los puertos como frontera para evaluar una base relacional compartida sin trasladar la propiedad de los datos entre módulos.

# 11. Risks and Technical Debt (Riesgos y Deuda Técnica)

Esta sección documenta explícitamente las divergencias conocidas, riesgos asumidos y la deuda técnica del MVP actual desplegado:

- **Observaciones de la revisión de pares incorporadas:** La revisión solicitó
  que la medición se contrastara explícitamente con el umbral del escenario y
  que sus riesgos quedaran visibles en esta sección. La ejecución reproducible
  de 20 salidas reales obtuvo **p95 = 32.891 ms**, frente al umbral de
  **400 ms** (margen: **367.109 ms**), con 20 respuestas HTTP 200 y stock final
  80; la evidencia detallada está en
  [el experimento S10](../retos/corte-2-experimento.md). También se incorporan
  como deuda explícita la persistencia en memoria, la falta de autenticación y
  autorización por roles, la ausencia de identidad del actor en auditoría y la
  limitación de idempotencia a una sola instancia. Estas capacidades no se
  presentan como implementadas y requieren los cambios arquitectónicos
  descritos en sus ADR y evidencias.

### Seguimiento de observaciones de pares

| Observación | Estado | Evidencia y decisión |
|---|---|---|
| Contrastar explícitamente la medición con el umbral del escenario y hacer visibles sus riesgos | Corregido | Se documentan el p95 histórico de 32.891 ms frente a 400 ms, las ejecuciones actuales y las deudas de persistencia, autenticación, identidad e idempotencia en [el experimento S10](../retos/corte-2-experimento.md). |

No se conserva en el historial revisado un listado separado de otros
señalamientos individuales. Por tanto, no se marcan observaciones adicionales
como corregidas, asumidas o pendientes sin evidencia.

### Riesgos después de S15

La prueba del perfil durable cubre autorización, actor y restauración en un proceso nuevo. Continúan como riesgos la pérdida del volumen sin copia externa, la disponibilidad del servidor SMTP, la rotación manual de secretos y la contención del escritor SQLite. En S16 el equipo confirmó el envío por SMTP y la recuperación fuera del host. Operaciones aún debe documentar la política de retención, redacción y acceso a los logs. La API opera con una instancia. Antes de habilitar varias réplicas, el equipo debe validar la coordinación de escrituras e idempotencia entre ellas. [Evidencia y límites](../verificacion-final.md).

### Deudas y riesgos del perfil inicial (registro histórico de S15)

| Deuda o riesgo | Estado registrado en S15 |
|---|---|
| Autenticación y autorización por roles | Pendiente; las rutas de negocio permanecen deshabilitadas en producción. |
| Persistencia durable, copias de seguridad y restauración | Pendiente; el MVP usa repositorios en memoria. |
| Coordinación entre réplicas | Pendiente; locks e idempotencia solo cubren una instancia. |
| Identidad del actor en movimientos | Pendiente; no existe autenticación de usuarios. |
| Retención, redacción y acceso restringido a logs | Pendiente de política y controles operativos. |
| Outbox o mensajería durable | Pendiente; el broker y la DLQ son volátiles. |
| Escaneo de imagen Docker | Ejecutado; encontró 45 vulnerabilidades y requiere actualización de la imagen base/dependencias. |

### Estado final de las deudas (S16)

| Deuda o riesgo | Estado final | Evidencia |
|---|---|---|
| Autenticación y autorización por roles | Resuelto: credencial individual revocable y roles admin/operador/lector | [ADR-0019](../adr/0019-autenticar-usuarios-y-autorizar-por-rol.md), pruebas en tests/test_perfil_durable.py |
| Persistencia durable, respaldo y restauración | Resuelto en el perfil durable con SQLite; restauración verificada | [ADR-0020](../adr/0020-persistir-inventario-y-auditoria-en-sqlite.md), [ADR-0021](../adr/0021-serializar-escrituras-sqlite.md) |
| Identidad del actor en movimientos | Resuelto: el evento y el movimiento guardan el actor | ADR-0019, ADR-0020 |
| Coordinación entre réplicas y base compartida | Aplazado: una sola instancia y un escritor SQLite hasta que haya más de un negocio o la carga supere lo medido. Migrar exige otro servicio, bloqueo e idempotencia compartidos y repetir las mediciones | [ADR-0021](../adr/0021-serializar-escrituras-sqlite.md), [ADR-0026](../adr/0026-aplazar-base-compartida-y-multinegocio.md) |
| Operación multinegocio | Aplazado: ninguna tabla identifica a qué negocio pertenece una fila y el piloto es de una sola PYME | [ADR-0026](../adr/0026-aplazar-base-compartida-y-multinegocio.md) |
| Outbox o mensajería durable | Parcial: con SQLite el evento y el aviso se guardan en la transacción del movimiento. El broker y la DLQ en memoria quedan solo en la demo | [ADR-0025](../adr/0025-limitar-el-broker-simulado-a-la-demostracion.md), [ADR-0022](../adr/0022-entregar-alertas-de-stock-desde-sqlite.md) |
| SHA servido por Dokploy y recuperación pública medida | Aplazado: hace falta acceso al despliegue activo y una restauración acordada en la infraestructura institucional con respaldo externo. Hoy solo se mide la recuperación local con copia (1,738 s) | [Verificación](../verificacion-final.md), [matriz de cierre](../../correcciones.md#retroalimentación-del-cierre) |
| Retención y acceso a logs | Pendiente de política operativa | docs/evidencia-seguridad-s13.md |
| Escaneo de imagen Docker (45 vulnerabilidades) | Pendiente: actualizar imagen base | Dockerfile |

- **Volatilidad de la demostración.** Los repositorios en memoria y sus bloqueos por SKU pertenecen a un proceso. Reiniciarlo descarta los datos de ensayo. [ADR-0012](../adr/0012-mantener-repositorios-en-memoria-en-el-mvp.md).
- **Recuperación del perfil durable.** SQLite conserva los datos al reiniciar el contenedor con el mismo volumen. Recuperarse de la pérdida del volumen requiere restaurar una copia externa. [ADR-0020](../adr/0020-persistir-inventario-y-auditoria-en-sqlite.md) · [Pruebas de restauración](../verificacion-final.md).

- **Inmutabilidad de ADRs Previos:** Los ADRs 0002, 0004 y 0005 sufrieron ediciones posteriores en iteraciones anteriores. Esto se zanja formalmente mediante el **ADR-0009**, decretando la inmutabilidad estricta de cualquier ADR aceptado a partir de la fecha.
- **Alcance del cliente Android.** La aplicación consulta el catálogo y el inventario, registra movimientos y ofrece proveedores, usuarios y cierres según el rol. [Operaciones por pantalla](../../frontend/README.md#catálogo-y-acceso). La demostración usa memoria y el perfil SQLite exige una credencial. Los despliegues con negocio cerrado responden `503`.

## Tabla histórica de modos de fallo y mitigaciones del perfil en memoria

La siguiente tabla conecta fallos previsibles con la respuesta implementada, la
mitigación operativa o la deuda explícitamente aceptada. No presenta como
implementadas las capacidades que permanecen fuera del MVP.

| Modo de fallo | Efecto | Mitigación | Evidencia / estado |
|---|---|---|---|
| Cantidad de entrada o salida igual a cero o negativa | La entrada inválida podría alcanzar el dominio y producir un error interno no contractual. | Validación `Field(gt=0)` en el borde HTTP; FastAPI responde `422` antes de invocar el caso de uso. | [Router](../../app/inventario/infrastructure/router.py), [pruebas HTTP](../../tests/inventario/test_inventario.py), contrato OpenAPI. Implementado. |
| Stock insuficiente para una salida | El inventario podría quedar negativo o la operación podría aplicarse parcialmente. | `StockInsuficienteError` se traduce a `409`; el lock protege la lectura y actualización del stock. | [Caso de uso](../../app/inventario/application/registrar_movimiento.py), [prueba de inventario](../../tests/inventario/test_inventario.py). Implementado. |
| Espera del lock superior a 2 segundos | Una petición queda retenida durante una contención excesiva. | Timeout por SKU y respuesta `503 Service Unavailable`; el contexto libera el lock en `finally`. | [ADR-0002](../adr/0002-control-concurrencia-memoria-inventario.md), [prueba de degradación](../../tests/inventario/test_degradacion_lock.py). Implementado. |
| Reinicio del proceso o múltiples réplicas | Se pierde o diverge el estado almacenado en memoria. | Mantener una instancia para el MVP; evaluar persistencia relacional compartida y lock distribuido antes de escalar horizontalmente. | [ADR-0012](../adr/0012-mantener-repositorios-en-memoria-en-el-mvp.md), deuda aceptada. Pendiente post-MVP. |
| Arranque tras un redespliegue | La primera solicitud puede superar el umbral de latencia mientras se inicia la API. | Calentar la instancia antes de medir y separar la sonda `/health` de la medición de negocio. | [ADR-0005](../adr/0005-eleccion-plataforma-despliegue.md), [experimento S10](../retos/corte-2-experimento.md). Mitigación operativa. |
| Reintento de una entrada o salida después de un timeout de red | Dentro de una instancia, la misma clave y payload devuelve el resultado guardado; tras reinicio o en otra réplica la clave puede no existir. | `InMemoryIdempotencyStore` reserva la clave antes del caso de uso; una clave con payload diferente devuelve `409`. Migrar a almacenamiento durable antes de escalar. | [ADR-0017](../adr/0017-idempotencia-http-en-comandos-de-inventario.md) y [pruebas HTTP](../../tests/inventario/test_inventario.py). |
| Acceso sin autenticación o rol insuficiente | Un usuario podría acceder a operaciones administrativas sin autorización. | Mantener autenticación y roles fuera del MVP declarado; no presentar ESC-05 como implementado y exigir un cambio arquitectónico antes de habilitar usuarios reales. | [Contrato API](../api/inventrack-contrato.md), ESC-05. Pendiente de alcance. |
| Dependencia con vulnerabilidad conocida | Un defecto publicado en una dependencia puede afectar la superficie HTTP o el entorno de ejecución. | Mantener versiones fijadas, hashes completos y ejecutar `pip-audit` en CI; actualizar ante nuevos avisos. | [Evidencia S13](../evidencia-seguridad-s13.md). Lock vigente y auditoría del 1 nov 2026 sin vulnerabilidades conocidas. |
| Exposición de `/metrics` o `/docs` | Un tercero obtiene información útil para reconocimiento operacional. | Restringir `/metrics` y documentación en producción con token interno; conservar `/health` mínimo. | [Evidencia S13](../evidencia-seguridad-s13.md). Mitigación preventiva vigente; sin token responde `404`. |
| Falta de identidad del actor en auditoría | No se puede demostrar qué usuario ejecutó un movimiento ni aplicar responsabilidad por rol. | Implementar identidad autenticada, autorización por rol, `actor_id` en eventos y política de retención de logs. | [Evidencia S13](../evidencia-seguridad-s13.md). Pendiente junto con el módulo `usuarios`. |
| Datos personales en identificadores o logs | Un cliente puede enviar datos personales en cabeceras o la plataforma puede conservar datos de acceso. | Prohibir datos personales en cabeceras técnicas, minimizar logs, restringir acceso y definir retención y política de privacidad. | [Evidencia S13](../evidencia-seguridad-s13.md). Mitigación pendiente. |
| Contenedor o imagen base comprometida | Un proceso comprometido puede acceder a código o memoria con privilegios innecesarios. | Mantener usuario no root, imagen mínima, permisos mínimos y escaneo de imagen/base. | [Dockerfile](../../Dockerfile), [Evidencia S13](../evidencia-seguridad-s13.md). Usuario no root implementado; el escaneo encontró 45 vulnerabilidades y requiere remediación. |

---

# 12. Glossary

| Término | Definición |
|---|---|
| Aspecto | Porción del sistema con valor propio, recorrible de punta a punta, de la necesidad a la evidencia (Aspecto → Requisito → C4 → ADR → Código → Pruebas → Evidencia). |
| Atributo de calidad | Dimensión medible de "qué tan bien" funciona el sistema (ej. rendimiento, disponibilidad), distinta de lo que el sistema hace funcionalmente. |
| Restricción | Condición impuesta desde fuera que acota el espacio de solución antes de diseñar; no se negocia con el diseño, se acata o se escala. |
| Escenario de calidad | Fuente + estímulo + artefacto + entorno + respuesta + medida verificable; es lo que convierte un atributo de calidad en algo que se puede probar. |
| Árbol de utilidad | Estructura que prioriza escenarios de calidad por impacto en el negocio y riesgo técnico, de la utilidad general del sistema hacia los escenarios concretos. |
| Trade-off | Tensión entre dos atributos de calidad, donde mejorar uno con una táctica concreta puede afectar al otro; se resuelve con evidencia, no con reglas absolutas. |
| ADR | Architecture Decision Record: registro de una decisión arquitectónica, su contexto, las alternativas consideradas y sus consecuencias. |
| Decisión arquitectónica | Aquella cuyo costo de reversión es alto; cambiarla obliga a tocar varias partes del sistema, migrar datos o renegociar con terceros. |
| Monolito Modular | Aplicación desplegada como una única unidad, pero organizada internamente en módulos funcionales con responsabilidades y límites explícitos. |
| Arquitectura Hexagonal | Organización arquitectónica aplicada dentro de cada módulo para separar la lógica del negocio de los detalles externos, distinguiendo Domain, Application e Infrastructure. |
| Domain | Parte del módulo que contiene los conceptos y reglas propias del negocio y no depende de frameworks, HTTP, bases de datos concretas u otros detalles externos. |
| Application | Parte del módulo que contiene y coordina los casos de uso entre el dominio y los puertos o adaptadores necesarios. |
| Infrastructure | Parte del módulo que contiene los adaptadores y detalles técnicos que conectan la aplicación con elementos externos, como HTTP o mecanismos de acceso a datos. |
| Corte vertical | Incremento que recorre de punta a punta las partes necesarias de la arquitectura para demostrar un flujo funcional completo, desde una solicitud externa hasta su respuesta. |
| Concurrencia | Situación en la que dos o más operaciones pueden ejecutarse o afectar simultáneamente un mismo recurso del sistema, como el inventario de un producto. |
| SKU | Identificador de producto al que pertenecen el saldo y sus movimientos. |
| Actor | Usuario individual autenticado que origina un movimiento. |
| Clave de idempotencia | Identificador que permite a un actor repetir un comando y recuperar su resultado. |
| p95 | Valor de rango ceil(0,95 × N) al ordenar las N latencias de menor a mayor. |
| WAL | Registro de escritura anticipada utilizado por SQLite para confirmar cambios. |

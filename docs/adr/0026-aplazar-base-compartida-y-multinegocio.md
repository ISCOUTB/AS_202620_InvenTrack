# ADR-0026: Aplazar la base compartida y la operación multinegocio

- **Estado:** Aceptado
- **Fecha:** 2026-11-29
- **Decisores:** Equipo InvenTrack
- **Complementa:** [ADR-0020](0020-persistir-inventario-y-auditoria-en-sqlite.md) y [ADR-0021](0021-serializar-escrituras-sqlite.md).

## Contexto y alternativas

El jurado recomendó reemplazar SQLite por una base con más capacidad y operar con varios usuarios y varios negocios. El sistema ya atiende a varios usuarios dentro de una instancia: cada uno tiene credencial individual y rol ([ADR-0019](0019-autenticar-usuarios-y-autorizar-por-rol.md)), y la prueba de calidad lanza 50 ventas simultáneas sobre 40 unidades con 40 aceptadas, 10 conflictos 409 y saldo cero. Lo que no admite es más de una instancia ni más de un negocio: el escritor es único ([ADR-0021](0021-serializar-escrituras-sqlite.md)) y ninguna de las nueve tablas identifica a qué negocio pertenece una fila.

Alternativas evaluadas:

1. Migrar ahora a una base relacional compartida. Obliga a operar otro servicio, a rediseñar el bloqueo por producto, la idempotencia y la copia de seguridad entre instancias, y a repetir las mediciones de p95, que se hicieron sobre el escritor único.
2. Añadir ahora una columna de negocio a todas las tablas. Cambia el modelo de datos, el control de acceso y cada consulta, sin que el piloto de una sola PYME tenga un escenario de calidad que lo exija.
3. Mantener SQLite con una instancia y declarar el límite.

## Decisión

Se mantiene SQLite con una instancia y un escritor. La base compartida y la separación por negocio se aplazan hasta que exista más de un negocio o la carga supere lo medido.

## Consecuencias y reversión

Se conservan los resultados medidos (p95 de escritura entre 98,1 y 102,2 ms con umbral de 400 ms) y la recuperación local verificada. No se puede escalar a varias réplicas ni compartir una instancia entre negocios, y esas dos deudas quedan declaradas en la sección 11 de arc42.

Para revertir, se escribiría un adaptador relacional compartido detrás de los puertos de repositorio existentes ([ADR-0001](0001-usar-monolito-modular-con-hexagonal-por-modulo.md), [ADR-0003](0003-integracion-productos-inventario-via-puertos-de-aplicacion.md)), sin tocar el dominio. Habría que migrar los datos, reemplazar el bloqueo por producto por uno compartido y repetir las mediciones de rendimiento y recuperación.

## Trazabilidad

Aspectos de consistencia de datos y de control de concurrencia e inventario: [ASP-01 y ASP-02](../aspectos.md).
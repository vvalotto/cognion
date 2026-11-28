# ADR-002 — Event Sourcing + CQRS en BC Sesiones (vs. CRUD estándar)

**Estado:** Aceptado
**Fecha:** 2026-07-08

---

## Contexto

El BC Sesiones es el Core Domain del sistema. Tiene requerimientos de observabilidad
(reconstruir qué pasó en una sesión), confiabilidad (persistencia atómica de respuestas) y
ciclo de vida complejo (dos modos con transiciones de estado). El RNF de Observabilidad ya
define event sourcing como decisión tomada.

## Opciones Consideradas

- **CRUD estándar** con logging adicional para lograr trazabilidad. Descartada: el logging
  adicional duplica esfuerzo para llegar al mismo nivel de trazabilidad que event sourcing
  entrega naturalmente, y no resuelve por sí solo la reconstrucción de estado ni las
  proyecciones de Analytics.
- **Event Sourcing + CQRS** — los commands modifican el estado mediante eventos inmutables; los
  read models (Analytics) se proyectan desde el event store. Elegida.

## Decisión

Event Sourcing como mecanismo de persistencia en BC Sesiones, combinado con CQRS.

## Justificación

Event sourcing entrega naturalmente el audit trail requerido por Observabilidad, la
trazabilidad de sesiones, y el historial de respuestas. Los read models de Analytics son una
consecuencia directa del mismo stream de eventos, sin duplicar lógica de persistencia.

## Impacto en Configuración

- Tabla append-only `events` (JSONB) en PostgreSQL — migraciones Alembic del BC Sesiones.
- `src/sesiones/entities/` — el aggregate se reconstruye por replay de eventos, no por lectura
  directa de un modelo relacional mutable.
- `src/analytics/` — sus read models leen del event store de Sesiones vía puerto, nunca por
  import directo entre BCs.

## Consecuencias

- ✅ Trazabilidad completa de cualquier sesión sin logging adicional
- ✅ Read models generados desde el mismo stream de eventos
- ✅ Reconstrucción del estado del aggregate desde eventos (event replay)
- ⚠️ Mayor complejidad conceptual que CRUD
- ⚠️ Consultas ad-hoc sobre el estado actual requieren proyecciones

---

## Enmienda 2026-11-28 — hasta dónde llega el patrón, quién arma los eventos y cómo se versionan

**Estado:** Propuesta (pendiente de aprobación de Víctor)
**Origen:** hallazgos `DM-01`, `DM-02`, `DM-03`, `DM-06` y `DM-07` de la revisión de diseño, confirmados en el paso 1 de la Iteración 3 del Incremento 12. Lo implementan `US-12.3.1` y `US-12.3.2`.

La decisión original (event sourcing en el contexto Core) se mantiene. No decía quién arma los eventos ni cómo se versionan. El contexto hoy es `src/actividad_evaluativa/` (las rutas `src/sesiones/` de arriba son anteriores a `ADR-015`).

### Situación verificada (`v1.0.1`)

- Hay 18 clases de evento tipadas, pero 18 casos de uso arman a mano el diccionario que se persiste y los 4 agregados lo leen por clave. El esquema se escribe en una capa y se lee en otra sin nada que las una.
- La tabla `events` no tiene versión de esquema, y ya hay lecturas defensivas por eventos anteriores a un campo.
- Cada hecho lleva dos marcas de tiempo: `ocurrido_en` (en el payload, reconstruye estado del dominio) y `occurred_at` (columna, la usan las consultas y Analytics), tomada aparte por el event store.

### Decisión propuesta

**1. Se completa el patrón (no se degrada a "registro de eventos").** El agregado decide, **emite** el evento y se lo **aplica a sí mismo** con la misma función que usa al reconstruir. El caso de uso no arma eventos: recibe los que el agregado emitió y los persiste.

**2. El formato de un evento se conoce en un solo módulo por agregado,** en `entities/`: cada evento sabe pasar a su forma persistida y volver de ella. Los eventos no importan a los agregados (hoy `eventos.py` los importa; las fábricas pasan al agregado). `reconstruir` recibe eventos tipados, y la traducción desde `EventoAlmacenado` queda en un solo lugar.

**3. Cada evento persistido lleva su versión de esquema, en una columna `schema_version` de `events`.** Los eventos ya guardados reciben la versión **1**, que designa todas las formas que existen hoy (incluidas las anteriores a un campo opcional). El almacén es append-only: **un evento guardado nunca se reescribe**. Cuando una forma cambie de manera incompatible, sube la versión y el módulo de eventos convierte la forma vieja a la nueva **al leer**.

**4. Un solo instante por hecho.** El caso de uso toma la hora de un puerto `Reloj` (en `shared/`) y se la pasa al agregado; el evento la lleva y el event store guarda **esa misma** en `occurred_at`. Los eventos ya guardados conservan sus dos marcas.

**5. Los identificadores no se inyectan.** `uuid4` se queda en las fábricas de los agregados: no hay una regla ni un test que dependa de su valor.

**6. Alcance:** Actividad Evaluativa, que es el único contexto con eventos persistidos. Los eventos de Identidad y Banco que no se guardan quedan como están.

### Opciones consideradas

| Opción | Qué es | Por qué sí o no |
|---|---|---|
| **A. Completar el patrón** (propuesta) | Puntos 1 a 4 | Cierra `DM-01`, `DM-02`, `DM-03` y `DM-07`: la reconstrucción y el cambio de estado pasan por el mismo código. Es el cambio más grande (toca 4 agregados y 18 casos de uso) |
| B. Tipar solo la serialización | Los eventos se serializan y leen en `entities/`, pero el agregado sigue mutando por un lado y el caso de uso emitiendo por otro | Menos trabajo, pero nada garantiza que reproducir los eventos dé el estado que produjo la mutación: queda el defecto central de `DM-01` |
| C. Declararlo "registro de eventos con reconstrucción" | Solo documentar y agregar la versión | Barato. Acepta los límites; contradice la trazabilidad que justificó la decisión original y complica `RF-18` |

Para la versión: se prefiere la **columna** a un campo dentro del payload porque se puede consultar y exigir sin interpretar el JSON, y los eventos existentes la reciben con el valor por defecto de la migración, sin reescribir sus datos.

### Guardas

- Un test falla si un evento se persiste sin versión de esquema.
- Un test falla si un payload se arma o se lee fuera del módulo de eventos del agregado. Los repositorios de consulta y Analytics quedan como **excepciones declaradas** que resuelve la Iteración 4 (`AC-03`).

### Consecuencias

- ✅ Reproducir un stream da por construcción el mismo estado que la operación que lo escribió.
- ✅ Un cambio de forma de un evento tiene un solo lugar y una política escrita.
- ⚠️ `US-12.3.2` es grande y toca el camino de respuesta en vivo; se protege con la suite completa y Playwright, y los payloads persistidos **no cambian de forma**.
- ⚠️ Analytics y las consultas siguen leyendo el JSON por clave hasta la Iteración 4: un cambio de forma antes de eso las alcanza.

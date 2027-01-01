# 03 Bounded Contexts

## Propósito

Catalogar los Bounded Contexts (BC) de Cognión: su responsabilidad, tipo estratégico DDD y
lenguaje ubicuo. Es el punto de entrada para entender cómo se descompone el dominio antes de
profundizar en cada uno.

## Alcance

Incluye:

- el catálogo completo de los 6 BC (los 5 identificados en `ARQ_v1.md` y Trabajos Prácticos,
  `ADR-044`), con su responsabilidad y fronteras a alto nivel;
- la clasificación estratégica DDD (Core / Supporting / Generic) de cada uno;
- el lenguaje ubicuo propio de cada BC.

No incluye el modelo de dominio detallado por BC (agregados, invariantes, eventos — eso vive en
`docs/design/domain/`, uno por BC, a medida que se modela en su propia Iteración 0) ni el detalle
de cómo colaboran en runtime (eso vive en `20-context-map-integrations.md`).

## Fuentes

- `docs/rf/ARQ_v1.md` — tabla de BCs y lenguaje ubicuo (histórica, no se modifica).
- `docs/adr/ADR-001-monolito-modular-clean-architecture.md` — los BC son módulos de un mismo
  proceso, no servicios independientes.
- `docs/adr/ADR-015-renombrar-bc-sesiones-actividad-evaluativa.md` — el BC "Sesiones" de
  `ARQ_v1.md` se llama, desde el 2026-07-16, **Actividad Evaluativa**.

## Catálogo de Bounded Contexts

| BC | Tipo DDD | Estado de modelado | Incremento(s) |
|----|----------|---------------------|------------|
| **Identidad** | Generic | Implementado — RF-01, RF-02, RF-03, RF-19, RF-24, RF-25 `Validado`; amplía RF-01 (portal de entrada, gestión de Comisiones) y autoservicio de contraseña en incrementos posteriores | Incremento 1; ampliado en 3-ADJ, 4-ADJ, 5-ADJ, 6-ADJ |
| **Banco de Preguntas** | Supporting | Implementado — RF-04 a RF-07 `Validado` (RF-07 importa desde JSON, `ADR-036`) | Incremento 2; ampliado en 4-ADJ, 6-ADJ |
| **Actividad Evaluativa** | Core Domain | Implementado (antes "Sesiones", ver `ADR-015`) — RF-11/RF-11b/RF-12/RF-13 (período abierto) `Validado`; RF-08/RF-09/RF-10 (modo en vivo, agregado hermano `ActividadEvaluativaPeriodoAbierto`/`ActividadEvaluativaEnVivo`) `Validado` | Incremento 3 (período abierto); Incremento 6 + 6-ADJ (modo en vivo) |
| **Analytics** | Supporting | Implementado — RF-15 a RF-17 y RF-20 a RF-23 `Validado`; RF-18 `Planificado` | Incremento 4; ampliado en 5-ADJ, 6-ADJ |
| **Notificaciones** | Generic | Implementado — RF-14 `Validado`, primer BC puramente reactivo (sin aggregate ni persistencia propia) | Incremento 5 |
| **Trabajos Prácticos** | Supporting | En construcción (`ADR-044`) — RF-27 a RF-34 `Implementado` en la rama del incremento | Incremento 14 |

Estado de madurez por RF: ver `docs/traceability/matrix.md` (fuente de verdad de trazabilidad —
esta tabla resume el estado del BC como módulo, no reemplaza la matriz).

### Identidad

**Responsabilidad:** gestión de usuarios, roles y autenticación. Registro de estudiantes por
autoregistro y alta directa de cuentas (RF-25, RF-03), inscripciones del estudiante en comisiones (RF-26, `ADR-042`), distinción de tres roles fijos — administrador, docente, estudiante (RF-02), comisiones y asignación de docentes, bloqueo de cuenta y recuperación de contraseña, y emisión del JWT.

**Lenguaje ubicuo:** Usuario, Rol, Credencial, Token, Inscripción.

**Frontera:** es el único BC que autentica y emite el JWT. La verificación del token y los roles (RBAC) viven en `shared/` (`ADR-019`) y cada router de los demás BC la aplica con sus dependencias; ningún otro BC implementa su propia autenticación. Los demás BC consultan a Identidad por datos (comisiones, usuarios) a través de puertos propios (ver `20-context-map-integrations.md`).

### Banco de Preguntas

**Responsabilidad:** carga, tipificación y metadatos de preguntas (RF-04, RF-05, RF-06).
Provee el catálogo de `PreguntaPlantilla` que el BC Actividad Evaluativa selecciona al armar
una actividad.

**Lenguaje ubicuo:** PreguntaPlantilla, TipoPregunta, UnidadTemática, Dificultad, Importancia.

**Frontera:** no conoce el ciclo de vida de una actividad evaluativa ni las respuestas de los
estudiantes — solo expone el catálogo de preguntas disponibles y sus metadatos de filtrado.

### Actividad Evaluativa

*(Antes "Sesiones" — renombrado el 2026-07-16 por ambigüedad del término, ver `ADR-015`.)*

**Responsabilidad:** Core Domain del sistema. Ciclo de vida de actividades evaluativas en vivo
y de período abierto, ranking, persistencia de respuestas respuesta a respuesta (RF-11 a RF-13,
RF-08 a RF-10). Modelado con Event Sourcing + CQRS (`ADR-002`).

**Lenguaje ubicuo:** ActividadEvaluativa, PreguntaAsignada, Respuesta, Ranking,
ActividadEvaluativaEnVivo, ActividadEvaluativaPeriodoAbierto.

**Frontera:** es el único BC con event store propio (tabla append-only `events`). Selecciona
preguntas del Banco de Preguntas y desencadena notificaciones, pero su propio ciclo de vida
(commands, eventos, invariantes) es interno y no se expone a otros BC salvo a través del event
store (consumido por Analytics) y de la integración directa con Notificaciones (`ADR-006`).

### Analytics

**Responsabilidad:** proyecciones de solo lectura sobre el event store de Actividad Evaluativa
— desempeño individual del estudiante (RF-15), seguimiento por alumno y por curso/tema (RF-16,
RF-17).

**Lenguaje ubicuo:** ReadModel, Proyección, MétricaDeActividadEvaluativa.

**Frontera:** los reportes se calculan al consultar. Lo único que escribe son las fotos del resultado final de una comisión cerrada y sus parámetros de cálculo (`ADR-038`). Lee el event store y los read models de Actividad Evaluativa y los metadatos de pregunta de Banco directamente por sus modelos ORM (excepción de `ADR-026`, solo en adaptadores de lectura), y a Identidad por sus gateways. No modifica el estado de ningún otro BC.

### Notificaciones

**Responsabilidad:** envío de comunicaciones — hoy, email de apertura/cierre de actividad
evaluativa de período abierto (RF-14); extensible a otros canales.

**Lenguaje ubicuo:** Notificación, Canal, Evento de integración.

**Frontera:** no conoce el dominio de Actividad Evaluativa más allá del evento puntual que
dispara cada notificación. Recibe la orden de notificar por su interfaz pública, desde Actividad
Evaluativa (`ADR-006`) y desde Identidad (recuperación de contraseña), no consume el event store completo.

**Nota:** Identidad envía el correo de recuperación por `notificaciones.publico`; el envío es el de
`shared/frameworks/smtp.py` (`ADR-023`).

### Trabajos Prácticos

**Responsabilidad:** evaluación de trabajos prácticos por grupos con rúbricas y varios docentes (RF-27 a
RF-34). Hoy cubre la definición (entregas, criterios, pesos de la nota y comisiones donde se usa), los grupos con su
reparto entre docentes, la evaluación de cada docente, la nota de cada entrega y la nota final, con sus cierres, el
resumen de la comisión con su PDF y lo que ve cada estudiante.

**Lenguaje ubicuo:** TrabajoPractico, Entrega, Rúbrica, Criterio, Peso, Aplicación, Anulación, Grupo, Evaluación,
Confirmación, Nota, Cierre, Reapertura.

**Frontera:** está al mismo nivel que Actividad Evaluativa y ninguno conoce al otro. Consulta comisiones e inscripciones a
Identidad y materias a Banco; esos dos le preguntan, a través de `src/composicion/`, si hay un trabajo
práctico antes de borrar una comisión o una materia.

## Regla de comunicación entre BCs

Ningún BC importa código de otro fuera de `frameworks/adapters/`. Toda comunicación cruza por puertos definidos en `entities/ports/` del BC consumidor, y su implementación es un adaptador en `frameworks/adapters/`. Las capas dentro de cada BC (`entities ← use_cases ← interface_adapters ← frameworks`) y este aislamiento **los hace cumplir `import-linter` en el CI** (`uv run lint-imports`, 13 contratos en `pyproject.toml`); el detalle está en `20-context-map-integrations.md`.

Excepciones documentadas:
- Actividad Evaluativa → Notificaciones por llamada directa a sus casos de uso (`ADR-006`).
- Analytics lee modelos ORM de otros BC (`ADR-026`): es el único BC con ese permiso. Desde el Incremento 9 (`BL-015`) ya no queda ninguna otra excepción puntual.
- Todos los repositorios SQL viven en `frameworks/repositories/` de su BC (`ADR-030`, `US-12.2.3`) y pueden importar los modelos de `frameworks/db/models.py` de su propio BC; un contrato de `import-linter` por contexto les prohíbe importar de otro.

`shared/` es la excepción transversal para tipos y utilidades sin lógica de negocio de un BC: `shared/entities/` (tipos, JWT y RBAC, `ADR-019`), `shared/frameworks/` (engine y sesión async de SQLAlchemy, `ADR-017` y `ADR-018`; SMTP; logging; versión). Cada BC arma su propio composition root en `frameworks/dependencies.py`, importando de `shared`, nunca de otro BC.

## Siguiente paso

El detalle de cada BC por dentro está en `10` a `15-componentes-<bc>.md`; las relaciones entre ellos, en `20-context-map-integrations.md`; el modelo de dominio, en `docs/design/domain/`.

# Revisión técnica — Resumen y plan consolidado

> Commit `78b9179`, 2026-12-08.
> **Plan aprobado por Víctor el 2026-12-08** (tandas y orden). Las decisiones del final siguen abiertas.
> Los esfuerzos son estimaciones. La ejecución no forma parte de la revisión.

## Resumen

| Unidad | Críticas | Mayores | Menores | Descartadas |
|---|---|---|---|---|
| Notificaciones | 2 | 12 | 11 | 6 |
| Identidad | 5 | 10 | 39 | 32 |
| Banco de Preguntas | 1 | 5 | 24 | 26 |
| Actividad Evaluativa | 3 | 7 | 44 | 44 |
| Analytics | 1 | 4 | 19 | 10 |
| Transversal | 0 | 1 | 14 | 19 |
| Aplicación | 0 | 2 | 7 | 0 |
| **Total** | **12** | **41** | **158** | **137** |

Incluye repeticiones del mismo problema vistas desde distintos controles.

**La arquitectura se sostiene:** capas, dirección entre contextos y errores están bien y los hace
cumplir el CI. **Los problemas son de comportamiento.** Los 12 críticos salieron de leer el código y
reproducirlos; ninguno de las tres herramientas, y la suite (3450 tests, 97 % de cobertura) pasa con
todos.

## Patrones que se repiten

| Patrón | Ejemplos |
|---|---|
| La regla se comprueba al crear o al listar, no al hacer | `ACT-DI-01`, `02`, `03`; `IDE-DI-03`, `06`; `BAN-DI-03`; `TRA-DI-01` |
| Se cambia o borra algo que otro está usando | `BAN-DI-01`, `ACT-DI-03`, `IDE-DI-05`, `APP-DI-01`, `02` |
| Leer, decidir y escribir sin proteger la concurrencia | `IDE-DI-01`, `02`; `ACT-DI-02`, `09` |
| La misma regla copiada en varios lugares | `NOT-DI-04`; `IDE-DI-09`, `12`; `BAN-DI-04`; `ACT-DI-05`; `ANA-SO-01` |
| Trabajo lento o sin tiempo límite dentro del request | `NOT-DI-02`, `03`; `IDE-DI-11` |

Los tests cubren líneas, no secuencias: faltan casos donde el estado cambia entre un paso y otro, o
dos pedidos llegan juntos. Conviene que cada corrección entre con el test de su reproducción.

## Mientras no se corrija

- No editar las opciones de preguntas ya usadas (`BAN-DI-01`).
- No dar de baja preguntas de una materia con actividades abiertas (`ACT-DI-03`).
- Cerrar actividades a mano cuando nadie esté respondiendo (`ACT-DI-02`).
- Antes de cerrar una comisión, eliminar las actividades programadas y revisar la vista previa
  (`ANA-DI-01`).
- No borrar comisiones con actividades o sesiones, ni estudiantes que solo hayan jugado en vivo
  (`APP-DI-01`, `02`).
- Para cortar una cuenta en el acto: cambiar `SECRET_KEY` y reiniciar (`TRA-DI-01`).

## Plan en cuatro tandas

Todo toca `src/`: va por US-IEDD. El detalle de cada paso está en el plan de su unidad.

### 1. Antes de usarlo con una comisión real (47 h)

| Orden | Paso | Qué resuelve | h |
|---|---|---|---|
| 1 | `BAN-PR-01` | Editar una pregunta no reescribe evaluaciones. **Ya decidido: se corrige al terminar la revisión** | 6 |
| 2 | `ACT-PR-01` + `ANA-PR-03` | Comisión obligatoria y una sola regla de visibilidad | 13 |
| 3 | `ACT-PR-02` | Cierre que no queda a medias | 5 |
| 4 | `ACT-PR-03` | No dar de baja una pregunta en uso | 5 |
| 5 | `ANA-PR-01` | Qué actividades entran en la nota (antes del primer cierre) | 6 |
| 6 | `IDE-PR-01` y `02` | Bloqueo que no se saltea; contraseñas largas | 5 |
| 7 | `IDE-PR-06` | Correo validado y en minúsculas (la migración es más fácil sin datos reales) | 5 |
| 8 | `NOT-PR-01` | Tiempo límite al enviar correo | 2 |

### 2. Defectos concretos y baratos (25 h)

| Paso | Qué resuelve | h |
|---|---|---|
| `IDE-PR-09`, `03`, `05` | Tests que faltan, alta en comisiones cerradas, invitación de un solo uso | 8 |
| `IDE-PR-04` + `APP-PR-01` | Bajas de comisión y de estudiante que miran todo lo que las usa | 6 |
| `BAN-PR-02`, `05` | Verdadero/falso que cambia solo; tests de materias | 3 |
| `NOT-PR-05`, `02`, `03` | Avisos: cuentas deshabilitadas, fallas, texto y fechas | 8 |

`APP-PR-01` (nuevo, 4 h, riesgo bajo): antes de borrar una comisión o un estudiante, preguntar a
Actividad Evaluativa por actividades, sesiones y participaciones; si hay, baja lógica. Va por la
`Conexion` que ya existe.

### 3. Antes de publicarlo fuera de la red local (16 h)

| Paso | Qué resuelve | h |
|---|---|---|
| `TRA-PR-01` | La baja de una cuenta corta la sesión | 4 |
| `ACT-PR-05`, `04` | Cada docente ve solo lo suyo | 7 |
| `IDE-PR-08`, `NOT-PR-04` | Límite a la recuperación y envío fuera del request | 5 |

### 4. Consistencia, cuando convenga (15 h)

`BAN-PR-03`, `04`, `06` (este último solo si se agrega un tipo de pregunta), `IDE-PR-07`,
`ANA-PR-02`.

**Total: 103 h.**

## Decisiones que faltan

| Decisión | Propuesta | Bloquea |
|---|---|---|
| ¿Qué actividades entran en la nota final? | Las abiertas antes del cierre; no cerrar la comisión con alguna abierta o programada | `ANA-PR-01` |
| ¿Los informes cuentan lo no respondido como incorrecto? | Sí, igual que la nota | `ANA-PR-02` |
| ¿La baja de una cuenta corta la sesión al instante? | Sí | `TRA-PR-01` |
| Al eliminar una comisión con invitaciones, ¿se borran o la baja es lógica? | Baja lógica | `IDE-PR-04` |
| ¿Qué admite una materia dada de baja? | Consultar sí; crear preguntas, comisiones o actividades no | `BAN-PR-03` |
| ¿El correo sale del request? | Decidir después de medir con 60 destinatarios | `NOT-PR-04` |

## Menores

Quedan en el plan de cada unidad; no se planifican. Las que son solo de documentación ya están
corregidas.

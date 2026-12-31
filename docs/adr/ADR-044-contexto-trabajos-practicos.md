# ADR-044 — Trabajos prácticos es un contexto acotado nuevo

**Estado:** Aceptado (aprobado por Víctor, 2026-12-31)
**Fecha:** 2026-12-31
**Origen:** Incremento 14, Iteración 0, paso 4 ([plan](../plans/inc14/inc14-trabajos-practicos-plan.md)); [modelo de dominio](../design/domain/BC-trabajos-practicos-modelo.md), aprobado el 2026-12-31. Aplica `ADR-033` y no lo modifica.

---

## Contexto

Cognión evalúa cuestionarios individuales que se corrigen solos. `RF-27` a `RF-34` agregan otra forma de evaluar: varios docentes califican con rúbricas el trabajo de un grupo a lo largo de la cursada. Hay que decidir dónde vive, de qué contextos depende y cómo se guarda para poder responder un reclamo meses después, que es un atributo de prioridad alta.

## Opciones consideradas

**Dónde vive**

- **A. Un contexto nuevo, `src/trabajos_practicos/`.** Hay que darlo de alta en los contratos de arquitectura.
- **B. Dentro de Actividad Evaluativa.** Comparte la palabra «evaluación» y nada más: allí un estudiante responde preguntas y el sistema corrige; acá un docente califica a un grupo. Agrandaría el contexto más complejo del proyecto.
- **C. Los grupos en Identidad y el resto en un contexto nuevo.** Los grupos solo existen por el trabajo práctico y nadie más los usa.

**Cómo se guarda el historial**

- **A. Estado actual en tablas, más una tabla `historial` de solo agregar.** Las consultas son directas. El historial depende de que cada cambio escriba su renglón.
- **B. Guardar solo eventos, como Actividad Evaluativa.** El historial sale solo, pero cada consulta (grupos que me faltan, resumen de la comisión) necesita reconstruir o proyectar.
- **C. Fecha y autor de la última modificación.** Lo más simple, pero pierde los valores anteriores: no alcanza para un reclamo.

**Cómo se entera de una baja en Identidad**

- **A. Identidad le avisa** con un puerto conectado en `src/composicion/`. Hay que hacerlo en cada camino que da de baja.
- **B. Se consulta a Identidad al leer.** Sin aviso ni dato duplicado.

## Decisión

1. **Contexto nuevo `trabajos_practicos`** (A), con las cuatro capas, sus cuatro agregados y sus propias tablas.
2. **Orden:** al mismo nivel que `actividad_evaluativa`, sin conocerse entre sí: `analytics` → `actividad_evaluativa` y `trabajos_practicos` → `banco_preguntas` → `identidad` → `notificaciones`. Lee materias de `banco_preguntas.publico` y comisiones, docentes e inscriptos de `identidad.publico`. No usa Notificaciones ni Analytics.
3. **Historial:** estado en tablas más `historial` de solo agregar (A). Cada renglón lleva qué cambió, valor anterior, valor nuevo, quién y cuándo, y se escribe en la misma transacción que el cambio (`ADR-028`). La aplicación no lo modifica ni lo borra.
4. **Bajas:** se consulta al leer (B). Integra el grupo quien figura en él **y** tiene la inscripción activa. `RetirarDelGrupo`, del modelo, es esta regla y no un proceso aparte. Si el estudiante vuelve a la comisión, vuelve a su grupo.
5. **Aviso al cerrar la comisión:** la pantalla de cierre pregunta a `trabajos_practicos` qué falta evaluar y lo muestra. Es informativo y no impide cerrar, así que Identidad no necesita saberlo. Con la comisión cerrada, este contexto rechaza todo cambio; si se reabre, se puede seguir.
6. **Eliminaciones:** acá sí hace falta una conexión al revés. Identidad y Banco borran de verdad lo que nadie usa, y hoy no sabrían que un trabajo práctico lo usa. Cada uno declara un puerto en su `frameworks/conexiones.py`, y `src/composicion/` lo conecta:

| Pregunta | La hace | Si la respuesta es sí |
|---|---|---|
| ¿La cuenta (estudiante o docente) figura en algún trabajo práctico? | Identidad, al eliminar una cuenta | Se deshabilita, no se borra |
| ¿La comisión tiene un trabajo práctico aplicado? | Identidad, al eliminar una comisión | Se deshabilita, no se borra |
| ¿La materia tiene trabajos prácticos? | Banco, al eliminar una materia | Se deshabilita, no se borra |

7. **Dos docentes a la vez:** toda escritura sobre una `EvaluacionDeEntrega` o una `EvaluacionFinal` bloquea antes su fila (`SELECT … FOR UPDATE`), como la inscripción en `ADR-042`.

## Justificación

El lenguaje es distinto y las reglas no se cruzan con las de los cuestionarios; separarlo deja a Actividad Evaluativa como está. El historial en tabla da lo que pide un reclamo sin el costo de proyectar cada consulta. El modelo preveía dos conexiones al revés, por las bajas y por el aviso de cierre: consultar al leer y preguntar desde la pantalla evitan las dos. La de las eliminaciones no se puede evitar: sin ella, eliminar la cuenta de un estudiante que solo hizo trabajos prácticos borraría a la persona y dejaría sus notas sin dueño.

## Impacto en Configuración

- `pyproject.toml` (`[tool.importlinter]`): sumar el contexto a los contratos que nombran a los demás (capas, aislamiento, repositorios de `ADR-030`, orden, composición, `ADR-029`, `ADR-031`, `shared` y `ADR-026`).
- `migrations/env.py`: importar sus modelos. `src/app.py`: registrar sus routers. `src/composicion/`: los dos puertos de eliminación.
- Tests de guarda que listan los contextos (`tests/unit/inc9/test_guarda_arquitectura.py`, `tests/unit/inc12/test_guardas_con_excepciones.py`, entre otros) y `scripts/diagramas_bc.py`.
- `CLAUDE.md` y `docs/architecture/` (mapa de contexto): al cerrar la primera historia.

- Modelo de dominio: §3 (`RetirarDelGrupo`), §5 y §7 corregidos según esta decisión. Los diagramas del event storming quedan como se acordaron.

## Consecuencias

- ✅ Actividad Evaluativa no cambia.
- ✅ Una sola conexión al revés por contexto, solo para las eliminaciones.
- ⚠️ Un cambio que no escriba su renglón de historial pasaría inadvertido: un test tiene que comprobarlo para cada comando que modifica una evaluación.
- ⚠️ Las notas de trabajos prácticos y las de cuestionarios no se combinan (fuera de alcance en `RF_v1`). Si algún día se hace, le toca a Analytics.
- ⚠️ El aviso de cierre depende de la pantalla: quien cierre por la API directa no lo ve.

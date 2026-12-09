# US-RT-01: Una pregunta en uso no se reescribe ni se da de baja

**Estado**: `Aprobada` (Víctor, 2026-12-09); el gate UX sigue pendiente
**Iteración / Sprint**: Iteración correctiva — Revisión técnica, historia 1 de 4
**Tipo**: `feature` (backend; frontend mínimo, ver «Fuente de verdad UX»)
**Bounded Context**: `Banco de Preguntas` (consulta a `Actividad Evaluativa`)
**Agregados afectados**: `PreguntaPlantillaOpcionMultiple`, `PreguntaPlantillaVerdaderoFalso`
**Hallazgos**: `BAN-DI-01` (crítica) y `ACT-DI-03` (crítica) de la [revisión técnica](../../revision-tecnica-2026-12/aplicacion/resumen-y-plan-consolidado.md)
**Pasos del plan**: `BAN-PR-01` y `ACT-PR-03`
**Issue**: [#766](https://github.com/vvalotto/cognion/issues/766)

---

## Fuente de verdad UX

Pendiente. La edición no cambia de pantalla, pero la baja y la edición pasan a poder responder un rechazo
con motivo, y hoy la pantalla de baja no maneja errores. Antes del código hay que producir y aprobar:

- ampliación de [`wireframes-banco-preguntas.md`](../../design/ux/wireframes-banco-preguntas.md) con el estado
  «rechazada porque la necesita una actividad» en la baja y en la edición;
- prototipo `docs/design/ux/prototipos/banco-pregunta-en-uso.html`.

Si el prototipo contradice a este texto, manda el prototipo y se corrige el texto.

---

## Descripción (lenguaje de negocio)

Como **docente**,
quiero **que editar una pregunta ya usada no cambie lo que vieron los estudiantes, y que no se pueda dar de
baja una pregunta que una actividad necesita**,
para **que las evaluaciones hechas conserven su resultado y ninguna actividad quede sin poder iniciarse**.

---

## Especificación del comportamiento

### A. Editar crea una versión nueva (`BAN-PR-01`)

- **Toda** edición (texto, opciones, respuesta correcta, unidad temática, tema, dificultad o importancia) crea
  una pregunta nueva y deja la anterior inactiva, en una sola unidad de trabajo.
- La nueva es del mismo banco y tipo, queda activa, tiene id nuevo y **conserva la `fecha_creacion` de la
  original**: en el listado ocupa el mismo lugar.
- La anterior no se modifica en nada salvo `activa = false`. Las evaluaciones y sesiones que la usaron
  siguen leyéndola por su id: la revisión muestra lo que el estudiante vio.
- Se versiona siempre, haya sido usada o no: no hace falta preguntarle a Actividad Evaluativa si se usó, y no
  hay carrera entre «ver si se usó» y «editar».
- Una edición que no cambia ningún dato no crea versión: responde la misma pregunta.
- **Concurrencia:** dos ediciones simultáneas de la misma pregunta producen una versión nueva; la otra recibe
  `409` (pregunta inactiva). Nunca quedan dos versiones activas.
- La respuesta de `PUT /preguntas/{id}` devuelve la pregunta nueva, con su id. La pantalla de edición vuelve al
  listado y no usa el id: no cambia.
- El evento `PreguntaEditada` lleva el id de la nueva y el de la anterior.

### B. Una pregunta que una actividad necesita no se da de baja (`ACT-PR-03`)

Una pregunta **está en uso** si ocurre alguna de estas dos cosas:

1. Una **actividad de período abierto que todavía puede iniciarse** (programada o abierta; no cerrada, vencida
   ni eliminada) sortea de un conjunto que contiene a la pregunta (materia, y unidad y tema si los fija) y, sin
   ella, quedarían menos preguntas activas que `cantidad_preguntas`.
2. Una **sesión en vivo sin terminar** (en espera o en curso; no finalizada, cancelada ni eliminada) la tiene en
   su conjunto de preguntas.

| Operación | Regla |
|---|---|
| Eliminar una pregunta | Se rechaza si está en uso |
| Editar cambiando la unidad temática o el tema | La versión anterior sale del conjunto de la unidad y tema viejos: se rechaza si eso la deja en uso |
| Editar sin cambiar unidad ni tema | La nueva reemplaza a la anterior y el conjunto no cambia: no se consulta |

- El rechazo es `409` con un mensaje que nombra la actividad o sesión que la necesita y por qué («sortea 5
  preguntas del tema X y quedarían 4», o «está en la sesión en vivo "…" sin terminar»).
- Es un error de dominio nuevo, `PreguntaEnUso`, de la categoría de conflicto: lo traduce el manejador único
  (`ADR-029`).
- Cantidades y estados se evalúan al pedir la operación. Si una actividad se crea o cambia después, rige lo que
  el sistema ya hace al crearla (valida contra el banco, `INV-AE-01`).

### C. Resguardo al iniciar una evaluación (`ACT-PR-03`)

Si al iniciar una evaluación el conjunto activo tiene menos preguntas que `cantidad_preguntas` (por una baja
anterior a esta historia o por cualquier otra causa), responde `409` con el error `PreguntasInsuficientes` que ya
usa la sesión en vivo, en lugar de `500`. No se crea ninguna evaluación.

### Cómo se consulta a Actividad Evaluativa

- Actividad Evaluativa ya consume a Banco (`PreguntaConsultaPort`). Esta consulta va en el sentido contrario:
  la declara Banco en `frameworks/conexiones.py` y la registra `src/composicion/`; Banco no importa de
  Actividad Evaluativa (`ADR-033`).
- Actividad Evaluativa publica en `publico.py`: las actividades de período abierto de una materia que pueden
  iniciarse, con su criterio (unidad, tema, cantidad, título), y las sesiones en vivo sin terminar que tienen una
  pregunta en su conjunto.
- La decisión «¿queda en uso?» la toma Banco: cuenta sus preguntas activas contra cada criterio.

---

## Criterios de aceptación

```gherkin
Escenario: Editar una pregunta ya respondida no cambia la revisión
  Dado un estudiante que eligió «París» en una pregunta y quedó correcta
  Cuando el docente reordena las opciones de la pregunta
  Entonces la revisión del estudiante sigue mostrando «París» y correcta

Escenario: La edición crea una versión nueva
  Dado una pregunta activa
  Cuando el docente cambia su texto
  Entonces existe una pregunta nueva, activa, con otro id y la misma posición en el listado
  Y la anterior queda inactiva con su contenido original

Escenario: Edición sin cambios
  Dado una pregunta activa
  Cuando el docente guarda sin cambiar nada
  Entonces no se crea ninguna versión y se devuelve la misma pregunta

Escenario: Evaluación en curso durante la edición
  Dado un estudiante con una evaluación iniciada que incluye la pregunta
  Cuando el docente reordena las opciones y el estudiante responde
  Entonces su respuesta se corrige contra las opciones que él vio

Escenario: El sorteo no usa la versión anterior
  Dado una pregunta editada
  Cuando un estudiante inicia una evaluación
  Entonces el sorteo incluye la versión nueva y no la anterior

Escenario: Ediciones simultáneas
  Dado una pregunta activa
  Cuando llegan dos ediciones a la vez
  Entonces una crea la versión nueva y la otra recibe 409
  Y hay una sola versión activa

Escenario: Baja de una pregunta que una actividad necesita
  Dado una actividad abierta que sortea 5 preguntas de un tema con exactamente 5 activas
  Cuando el docente da de baja una de ellas
  Entonces se rechaza con 409 que nombra la actividad
  Y la pregunta sigue activa

Escenario: Baja con margen
  Dado una actividad abierta que sortea 5 preguntas de un tema con 6 activas
  Cuando el docente da de baja una
  Entonces se da de baja

Escenario: Actividad que ya no puede iniciarse
  Dado una actividad cerrada, vencida o eliminada que sortearía todas las preguntas del tema
  Cuando el docente da de baja una pregunta del tema
  Entonces se da de baja

Escenario: Baja de una pregunta de una sesión en vivo sin terminar
  Dado una sesión en vivo en espera o en curso que incluye la pregunta
  Cuando el docente intenta darla de baja
  Entonces se rechaza con 409 que nombra la sesión

Escenario: Sesión en vivo terminada
  Dado una sesión en vivo finalizada o cancelada que incluyó la pregunta
  Cuando el docente da de baja la pregunta
  Entonces se da de baja

Escenario: Cambiar el tema deja a una actividad sin preguntas
  Dado una actividad abierta que sortea 5 preguntas del tema X con exactamente 5 activas
  Cuando el docente edita una de ellas pasándola al tema Y
  Entonces se rechaza con 409 y no se crea ninguna versión

Escenario: Cambiar solo el texto con el conjunto justo
  Dado una actividad abierta con el conjunto justo
  Cuando el docente cambia solo el texto de una pregunta del conjunto
  Entonces se crea la versión nueva

Escenario: Iniciar sin preguntas suficientes
  Dado una actividad abierta cuyo conjunto activo tiene menos preguntas que las que sortea
  Cuando un estudiante la inicia
  Entonces recibe 409 con el motivo y no se crea ninguna evaluación

Escenario: Sin autorización
  Dado un docente sin la materia de la pregunta
  Cuando intenta editarla o darla de baja
  Entonces recibe 403, como hoy
```

Además: el test de integración de cada reproducción de la revisión (`BAN-DI-01` y `ACT-DI-03`, guiones en
`docs/revision-tecnica-2026-12/corridas/2026-12-08-78b9179/reproducciones/`) con una base descartable, y los
estados de pantalla del prototipo.

---

## Impacto arquitectónico

| Capa | Cambio |
|---|---|
| `entities` (Banco) | Operación de la pregunta que produce su versión siguiente; error `PreguntaEnUso`; puerto de uso de preguntas; evento `PreguntaEditada` con el id anterior |
| `use_cases` (Banco) | Editar (versiona, verifica unidad y tema) y eliminar (verifica el uso) usan un servicio común «¿queda en uso?» |
| `interface_adapters` | Controllers y presenter sin cambios de forma; separar por comando y consulta si el CBO lo exige (`max_cbo = 12`) |
| `frameworks` (Banco) | Repositorio: alta de la nueva y baja de la anterior en la misma unidad de trabajo, con baja condicionada a `activa` para la concurrencia; `conexiones.py` |
| Actividad Evaluativa | `publico.py` con las dos consultas; `iniciar_evaluacion` rechaza con `PreguntasInsuficientes` |
| `src/composicion/` | Registra la conexión nueva |
| `frontend` | Los dos rechazos con motivo en la baja y en la edición (ver UX) |

- Sin migración: no se agregan columnas. Se agrega una `Conexion` y un contrato de `import-linter` no debe
  permitir otra dirección.
- La API cambia (códigos de respuesta, id devuelto por la edición): regenerar la instantánea de OpenAPI y
  `npm run tipos`.
- Decisión de diseño que requiere ADR: `ADR-039`, versionado de preguntas (enmienda de `INV-BP-04` en
  `BC-banco-preguntas-modelo.md`).
- Riesgo: cambia el id de una pregunta al editar. Revisar frontend, tasa de error por tema e importación
  (la revisión no encontró dependencias del id en la edición, pero hay que verificarlo con tests y en navegador).

---

## Artefactos a modificar

| Artefacto | Cambio |
|---|---|
| `src/banco_preguntas/`, `src/actividad_evaluativa/`, `src/composicion/` | Según la tabla anterior |
| `frontend/src/pages/banco-preguntas/EditarPregunta.tsx`, `EliminarPregunta.tsx` | Mostrar el motivo del rechazo |
| `tests/<nivel>/banco_preguntas/…` y `tests/<nivel>/actividad_evaluativa/…` | Tests nuevos con `pytest.mark.historia("US-RT-01")` |
| `docs/adr/ADR-039-…`, `docs/design/domain/BC-banco-preguntas-modelo.md`, `docs/traceability/matrix.md`, `CHANGELOG.md` | Entradas |

---

## Fuera de alcance

- `BAN-DI-02` (verdadero/falso editado sin respuesta) y `BAN-DI-03` (qué admite una materia dada de baja):
  van en `US-RT-07` y `US-RT-10`.
- Ver el historial de versiones de una pregunta o unir sus tasas de error.
- Reparar evaluaciones que ya fueron reescritas por ediciones anteriores: el dato original no se conserva.
- Reactivar una versión anterior.
- Que una actividad pueda sortear de varios bancos.

---

## Notas para `/implement-us`

- Rama: `feature/US-RT-01-preguntas-en-uso`. Specs, planes y reportes en `correctiva-rt/` de `docs/specs/`,
  `docs/plans/` y `docs/reports/`.
- Correr el trinquete de DesignReviewer y el CBO apenas estén los casos de uso y controllers.
- Probar en navegador real: editar una pregunta con una evaluación abierta, y dar de baja una necesitada.
- Interpretación de «en uso» a confirmar: es la que se acordó el 2026-12-08 (la necesita una actividad que puede
  iniciarse, o está en una sesión en vivo sin terminar).

## Referencias

`ADR-002`, `ADR-014`, `ADR-028`, `ADR-029`, `ADR-031`, `ADR-033`; `INV-BP-04`, `INV-AE-01`; Issue #766.

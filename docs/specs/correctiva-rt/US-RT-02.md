# US-RT-02: Una actividad la rinden solo los estudiantes de sus comisiones

**Estado**: `Borrador` (pendiente de aprobación de Víctor)
**Iteración / Sprint**: Iteración correctiva — Revisión técnica, historia 2 de 4
**Tipo**: `feature` (backend, migración de datos y frontend)
**Bounded Context**: `Actividad Evaluativa` (Analytics consume la regla)
**Agregados afectados**: `ActividadEvaluativaPeriodoAbierto`, `Evaluacion` (solo su inicio)
**Hallazgos**: `ACT-DI-01` (crítica), `ACT-DOC-02` y `ACT-DR-02` de Actividad Evaluativa; `ANA-SO-01` de Analytics, de la [revisión técnica](../../revision-tecnica-2026-12/aplicacion/resumen-y-plan-consolidado.md)
**Pasos del plan**: `ACT-PR-01` y `ANA-PR-03`
**Issue**: [#767](https://github.com/vvalotto/cognion/issues/767)

---

## Fuente de verdad UX

A completar tras la aprobación de esta spec (gate de UX): el formulario de nueva actividad y el texto de las
listas dejan de admitir «sin comisión». Wireframe y prototipo: `docs/design/ux/` (pendientes).

---

## Descripción (lenguaje de negocio)

Como **docente**,
quiero **que cada actividad se asigne a una o más de mis comisiones y que solo sus estudiantes puedan rendirla**,
para **que nadie vea las preguntas ni resuelva una actividad que no le corresponde, y que los resultados
cuenten solo a quienes debían rendirla**.

---

## Especificación del comportamiento

Decidido por Víctor (2026-12-08 y 2026-12-10): la comisión es obligatoria; las actividades existentes se
migran con un evento; quien ya había iniciado una evaluación sin pertenecer a la actividad tampoco puede
retomarla.

### A. La comisión es obligatoria al crear (`ACT-PR-01`)

- Crear una actividad de período abierto exige **al menos una comisión**. Sin ninguna, `422` (regla violada).
- Sigue valiendo lo de hoy: cada comisión debe ser una comisión de la materia a la que el docente está asignado
  (`US-ADJ-57`) y no estar cerrada (`US-MF-04a`).
- Una materia sin comisiones no admite actividades de período abierto: el rechazo lo dice.
- `ActividadEvaluativaPeriodoAbierto` mantiene la invariante (nueva, en el modelo): una actividad siempre
  tiene al menos una comisión. No se puede construir ni reconstruir una nueva sin ellas.

### B. Solo rinde quien es de una de sus comisiones (`ACT-PR-01`)

- Iniciar una evaluación (que incluye retomar la ya iniciada) exige que el estudiante pertenezca a una de las
  comisiones de la actividad. Si no, `403` con un mensaje genérico («Esta actividad no es de tu comisión»), sin
  revelar de qué comisiones es.
- Un estudiante sin comisión no rinde ninguna.
- La comprobación va después de verificar que el estudiante y la actividad existen y **antes** de mirar el
  período, la comisión cerrada o una evaluación previa: quien no corresponde no obtiene ni siquiera «fuera de
  período».
- Responder, finalizar y la revisión no cambian: siguen exigiendo ser dueño de la evaluación. Quien ya tiene una
  evaluación de una actividad que no es de su comisión (por el defecto) conserva lo respondido pero no puede
  retomarla; el resto de los accesos de esas rutas se revisa en `ACT-PR-02` y `ACT-PR-05`.

### C. Actividades ya creadas sin comisiones (`ACT-PR-01`)

El almacén de eventos es append-only: no se reescribe lo guardado (`ADR-002`).

- Evento nuevo `ComisionesAsignadas` de la actividad (versión de esquema 1) con las comisiones. La actividad
  lo aplica y pasa a tener esas comisiones.
- **Migración de datos** (`cognion.sh migrar`): a cada actividad de período abierto sin comisiones le agrega ese
  evento con **todas las comisiones de su materia al momento de migrar**, que es lo que ve hoy. Es idempotente
  (solo las que siguen sin comisiones) y no envía avisos.
- Una actividad cuya materia no tiene comisiones queda sin comisiones: nadie puede rendirla. La migración las
  lista en su salida.
- Las actividades eliminadas se migran igual (el stream completo mantiene su forma).
- La bajada de la migración borra los eventos que agregó.
- Después de migrar, «sin comisiones» ya no significa «todas» en ninguna parte.

### D. Una sola regla de visibilidad (`ACT-PR-01` y `ANA-PR-03`)

Hoy la regla «una actividad es de esta comisión» está copiada en siete lugares.

- La regla vive en la actividad: «¿es de esta comisión?» y «¿está abierta ahora?». Actividad Evaluativa la
  publica en `publico.py` y la consumen la lista del estudiante, el inicio de la evaluación, Analytics (actividades
  abiertas de una comisión, actividades de una comisión para el resultado final, roster de completitud) y las
  comisiones del docente.
- Se eliminan las copias, incluida la del frontend (`ComisionesDeMateria.tsx`).
- Sin `comisiones_ids` vacío como «todas»: una actividad sin comisiones no es de ninguna.
- El resultado final, las listas y la completitud de actividades migradas dan lo mismo que antes (se prueba
  contra los datos migrados).

### E. Pantallas

- **Nueva actividad:** hay que marcar al menos una comisión; el botón no guarda sin ninguna y dice por qué. Se
  quita el texto «Ninguna marcada: la actividad queda visible para todas las comisiones de la materia». Si la
  materia no tiene comisiones, no se puede crear y se explica.
- **Lista de actividades del docente por comisión:** muestra solo las de esa comisión, sin la lectura «vacío =
  todas».
- El estudiante que abre por enlace una actividad que no es de su comisión ve un mensaje claro (el `403`), no un
  error genérico.

---

## Criterios de aceptación

```gherkin
Escenario: Crear sin comisiones
  Dado un docente asignado a una materia con comisiones
  Cuando crea una actividad sin marcar ninguna comisión
  Entonces recibe 422 y no se crea la actividad

Escenario: Crear en una materia sin comisiones
  Dado una materia sin comisiones
  Cuando se intenta crear una actividad
  Entonces se rechaza y no se crea

Escenario: Crear con una comisión ajena o cerrada
  Dado una comisión de otra materia, o cerrada
  Cuando el docente la incluye al crear una actividad
  Entonces se rechaza, como hoy

Escenario: Un estudiante de otra comisión no inicia
  Dado una actividad de la comisión A
  Cuando un estudiante de la comisión B la inicia
  Entonces recibe 403 y no se crea ninguna evaluación

Escenario: Un estudiante de otra materia no inicia
  Dado una actividad de una materia
  Cuando un estudiante de otra materia la inicia
  Entonces recibe 403 y no ve preguntas

Escenario: Un estudiante sin comisión no inicia
  Dado un estudiante sin comisión
  Cuando inicia cualquier actividad
  Entonces recibe 403

Escenario: Un estudiante de la comisión inicia
  Dado una actividad de las comisiones A y B
  Cuando un estudiante de la comisión B la inicia
  Entonces se crea su evaluación

Escenario: Quien no corresponde no se entera del período
  Dado una actividad cerrada de la comisión A
  Cuando un estudiante de la comisión B la inicia
  Entonces recibe 403 y no «fuera de período»

Escenario: Retomar una evaluación de una actividad ajena
  Dado un estudiante con una evaluación iniciada de una actividad que no es de su comisión
  Cuando intenta retomarla
  Entonces recibe 403

Escenario: Migración de actividades sin comisiones
  Dado actividades creadas sin comisiones, de una materia con dos comisiones
  Cuando se corre la migración
  Entonces cada una pasa a tener las dos comisiones y sigue siendo visible para sus estudiantes

Escenario: La migración se puede repetir
  Dado una migración ya corrida
  Cuando se vuelve a correr
  Entonces no agrega eventos

Escenario: Materia sin comisiones al migrar
  Dado una actividad sin comisiones de una materia sin comisiones
  Cuando se corre la migración
  Entonces se informa y la actividad queda sin comisiones

Escenario: Analytics usa la misma regla
  Dado una actividad de la comisión A
  Cuando se piden las actividades abiertas, el resultado final y la completitud de la comisión B
  Entonces la actividad no figura en ninguna

Escenario: Formulario de nueva actividad
  Dado el formulario con comisiones disponibles
  Cuando no se marca ninguna
  Entonces no se puede guardar y se indica que hace falta una comisión
```

Además: el test de integración de la reproducción de `ACT-DI-01` (guion en
`docs/revision-tecnica-2026-12/corridas/2026-12-08-78b9179/reproducciones/actividad-evaluativa.py.txt`) contra una
base descartable, la prueba de la migración sobre una base con datos anteriores (arriba y abajo), y los estados
de pantalla del prototipo.

---

## Impacto arquitectónico

| Capa | Cambio |
|---|---|
| `entities` (AE) | Invariante de al menos una comisión; evento `ComisionesAsignadas`; operaciones «es de esta comisión» y «está abierta ahora»; error `EstudianteFueraDeLaActividad` (no autorizado) |
| `use_cases` (AE) | `crear_actividad_periodo_abierto` rechaza vacío; `iniciar_evaluacion` comprueba la pertenencia (tras separar sus validaciones, `ACT-DR-02`); `listar_actividades_visibles` usa la regla |
| `interface_adapters` | `ComisionConsultaPort`/`EstudianteConsultaPort`: la comisión del estudiante ya existe; sin cambio de forma |
| `frameworks` | Esquema de la API con `comisiones_ids` obligatorio y no vacío; migración de datos; repositorios de consulta usan la regla |
| `publico.py` (AE) | Publica «actividades de la comisión» y «abiertas ahora» |
| Analytics | Los adaptadores y el caso de uso de completitud dejan sus copias y usan lo publicado (`ADR-026`, `ADR-033`) |
| `frontend` | `NuevaActividad.tsx`, `ComisionesDeMateria.tsx` y textos |

- **Migración de datos** (Alembic, revisión nueva): agrega eventos; no cambia columnas.
- La API cambia (campo obligatorio, `403` al iniciar): regenerar la instantánea de OpenAPI y `npm run tipos`.
- Decisión de diseño: **`ADR-040`**, comisión obligatoria y evento de asignación (enmienda de `ADR-002` en lo que
  respecta a corregir datos sin reescribirlos), y una nota en `BC-actividad-evaluativa-modelo.md` con la regla de
  quién rinde (`ACT-DOC-02`).
- Riesgo: la migración asigna a las actividades todas las comisiones de la materia **de hoy**; una comisión
  creada después no las ve (y es lo correcto: el docente debe crear actividades nuevas para ella).
- Riesgo: el listado y los resultados dependen de la regla: se compara su salida antes y después con datos
  migrados.

---

## Artefactos a modificar

| Artefacto | Cambio |
|---|---|
| `src/actividad_evaluativa/`, `src/analytics/`, `migrations/versions/` | Según la tabla anterior |
| `frontend/src/pages/actividad-evaluativa/NuevaActividad.tsx`, `ComisionesDeMateria.tsx` | Comisión obligatoria; sin «todas» |
| `tests/<nivel>/actividad_evaluativa/…` y `…/analytics/…` | Tests con `pytest.mark.historia("US-RT-02")` |
| `docs/adr/ADR-040-…`, `docs/design/domain/BC-actividad-evaluativa-modelo.md`, `docs/traceability/matrix.md`, `CHANGELOG.md` | Entradas |

---

## Fuera de alcance

- Editar las comisiones de una actividad existente (agregar o quitar): no hay pantalla ni endpoint hoy.
- `ACT-PR-02` (cerrar), `ACT-PR-04` y `ACT-PR-05` (accesos de docentes y una sola regla de autorización) y
  `ANA-PR-01` y `ANA-PR-02` (nota final).
- Que los accesos a responder, finalizar y revisión comprueben pertenencia a la actividad.
- Reasignar evaluaciones ya iniciadas por estudiantes de otra comisión.

---

## Notas para `/implement-us`

- Rama: `feature/US-RT-02-quien-puede-rendir`.
- Antes de codificar: pasar el gate de UX (prototipo del formulario y de los mensajes).
- Correr el trinquete de DesignReviewer y el CBO apenas estén `iniciar_evaluacion` y los consumidores de la regla.
- Probar la migración con una copia de una base con actividades sin comisiones.
- Probar en navegador real el formulario y el mensaje del estudiante.
- Aviso para el despliegue: **incluye una migración de datos**; documentarlo en `CHANGELOG.md` («correr
  `cognion.sh migrar`»).

## Referencias

`ADR-002`, `ADR-026`, `ADR-028`, `ADR-029`, `ADR-033`; `INV-AE-01`; Issue #767.

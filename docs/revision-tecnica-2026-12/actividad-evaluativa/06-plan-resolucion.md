# Actividad Evaluativa — Plan de resolución

> Propuesta, sin aprobar. Cubre los hallazgos críticos y mayores. Los esfuerzos son estimaciones.
> Todos los pasos tocan `src/`: van por US-IEDD.

| Paso | Cambio | Resuelve | Esfuerzo | Riesgo |
|---|---|---|---|---|
| **ACT-PR-01** | Comisión obligatoria al crear; al iniciar, exigir que el estudiante sea de una de ellas; asignar las actividades existentes; escribir la regla en el modelo | `DI-01`, `DOC-02`, `DR-02` | 8 h | **Medio:** cambia API, formulario y datos existentes (UX y ADR o enmienda del modelo) |
| **ACT-PR-02** | Responder y reanudar rechazan una actividad cerrada; el cierre termina las evaluaciones que pueda y se puede repetir; el verificador recoge las que queden | `DI-02`, `DR-01`, `DI-10` | 5 h | **Medio:** cambia el ciclo de cierre (INV-AE-04b) |
| **ACT-PR-03** | Impedir la baja de una pregunta en uso y, como resguardo, responder un error claro si al iniciar no alcanzan | `DI-03` | 5 h | **Medio:** Banco tiene que consultar a Actividad Evaluativa; va por `conexiones.py` y `composicion/` (`ADR-033`) |
| **ACT-PR-04** | La revisión y el listado de sesiones se limitan a las comisiones del docente | `DI-04` | 3 h | Bajo |
| **ACT-PR-05** | Una sola regla de acceso (`VerificarAutorizacionComisionService` y una para el estudiante), sin omisión por `docente_id` vacío | `DI-05`, `SO-01` | 4 h | Bajo |

## Orden

1. **`ACT-PR-01`**: es el que permite ver preguntas y respuestas a quien no corresponde.
2. **`ACT-PR-02`**. Mientras tanto, **cerrar actividades a mano cuando nadie esté respondiendo**.
3. `ACT-PR-03`. Mientras tanto, no dar de baja preguntas de una materia con actividades abiertas.
4. `ACT-PR-05` y `04` juntos: con la regla en un solo lugar, `04` es más corto.

## Decisiones (Víctor, 2026-12-08)

- **La comisión es obligatoria:** no se crea una actividad sin al menos una comisión. Solo la rinden
  los estudiantes de sus comisiones (`ACT-PR-01`). Implica además:
  - el formulario (`NuevaActividad.tsx`) y la lista (hoy muestra «Todas») dejan de admitir el vacío;
  - las actividades ya creadas sin comisiones necesitan que se les asignen (migración de datos o una
    pantalla para hacerlo: no se puede cambiar las comisiones de una actividad existente);
  - un estudiante sin comisión no rinde ninguna;
  - Analytics trata el vacío como «todas»: revisarlo en la iteración 5.
- **Pregunta en uso:** **se impide darla de baja** (`ACT-PR-03`). Se interpreta «en uso» como: la
  necesita una actividad todavía abierta (la baja dejaría menos preguntas de las que sortea) o está en
  el set de una sesión en vivo sin terminar. Cambiarle la unidad temática o el tema reduce igual el
  conjunto y entra en la misma regla.

## Menores, sin planificar

`ACT-CG-01`, `02`, `ACT-DI-06` a `09`, `ACT-SO-02` a `04`, `ACT-DOC-03` a `08` (ya corregidas) y las menores de
[`02-designreviewer.md`](02-designreviewer.md).

# Plan de Implementación — US-MF-04a

**Patrón:** `clean-architecture-bc` · **Spec:** `docs/specs/mejoras-v1.2.0/US-MF-04a.md` · **Issue:** #619 · **ADR:** revisa `ADR-034`

## Diseño

```
Docente ─> comisiones_router ─> ComisionCierreController ─> CerrarComision / ReabrirComision ─> ComisionRepositoryPort
                                                                  │
                                                                  └─> EvaluacionConsultaPort.trabajo_en_curso(comisión, estudiantes)
                                                                        (puerto de Identidad, conectado en `src/composicion/`)
                                                                          └─> EvaluacionesDeActividad.trabajo_en_curso (publico.py de AE)

Actividad Evaluativa ─> ComisionConsultaPort.esta_cerrada ─> ComisionesDeIdentidad.esta_cerrada (publico.py de Identidad)
Notificaciones ─> ComisionesDesdeIdentidad.listar_comisiones_por_materia: no devuelve las cerradas
```

**El estado vive en `Comision`** (`ADR-034`): `cerrada`, `cerrada_por`, `cerrada_en`, `reabierta_por`, `reabierta_en`
(cinco columnas, nulas o falsas por defecto: las comisiones existentes quedan abiertas). `cerrar` y `reabrir` validan
sus propias reglas (activa, no cerrada o ya cerrada); el caso de uso agrega la autorización y el trabajo en curso.

**Trabajo en curso, sin que Identidad importe de Actividad Evaluativa.** Identidad ya declara
`EvaluacionConsultaPort` (conectado en `src/composicion/`, `ADR-033`). Se le suma `trabajo_en_curso(comision_id,
estudiantes_ids)`: Identidad conoce a los estudiantes de su comisión y se los pasa; Actividad Evaluativa cuenta las
evaluaciones no finalizadas de esos estudiantes y las sesiones en vivo de esa comisión en espera o en curso. No hay
`ignore_imports` nuevo.

**Evaluaciones por comisión.** `EvaluacionActivaResumen` suma `estudiante_id` (ya está en el payload de
`EvaluacionIniciada`); el repositorio sigue agrupando en memoria, a esta escala (`US-3.2.4`). Las sesiones usan el
`SesionesEnVivoQueryPort.listar(comision_id, estados)` existente.

**Bloqueos en Actividad Evaluativa.** `ComisionConsultaPort.esta_cerrada(comision_id)` y un error `ComisionCerrada`
(regla violada, 422). Cinco puntos: crear actividad (si alguna comisión indicada está cerrada), iniciar evaluación
(comisión del estudiante), crear sesión, iniciar sesión y unirse (la comisión *de la sesión*; es igual a la del
estudiante cuando entra por su pantalla). En iniciar evaluación el chequeo va **después** de retomar una evaluación ya
iniciada, para que una evaluación que quedó abierta justo mientras se cerraba pueda terminar.

**Carrera cierre / inicio.** Cerrar cuenta el trabajo y, si no hay, confirma en la unidad de trabajo; una evaluación
que se inicie en ese instante queda en curso y puede terminarse. Se acepta: es un acto deliberado del docente, con
30 a 60 estudiantes y un solo proceso, y el efecto es benigno (la evaluación se finaliza sola al vencer su actividad).
No se agregan bloqueos de fila. Queda dicho en el reporte.

**Frontend.** `ComisionDetalleDocente` suma la tarjeta de estado, las dos confirmaciones y el aviso de trabajo en
curso; deshabilita «Nueva sesión en vivo» y el link de invitación; `ComisionesDeMateria` muestra el estado al
administrador; `MisActividades` avisa al estudiante y deshabilita «Iniciar». El estudiante sabe que su comisión está
cerrada por un campo nuevo en cada actividad del listado (`comision_cerrada`), que arma Actividad Evaluativa con el
mismo puerto.

## Tareas

| # | Tarea | Archivos |
|---|---|---|
| T1 | `Comision` con el estado de cierre y sus reglas; errores de dominio | `identidad/entities/comision.py`, `errors.py` |
| T2 | Persistencia: columnas, mapeo y migración | `identidad/frameworks/db/models.py`, `repositories/comision_repository.py`, `migrations/versions/` |
| T3 | Puerto `trabajo_en_curso` y valor `TrabajoEnCurso` | `identidad/entities/ports/evaluacion_consulta_port.py` |
| T4 | Casos de uso `CerrarComision` y `ReabrirComision` | `identidad/use_cases/` |
| T5 | Presentador, controller propio, rutas y dependencias | `identidad/interface_adapters/`, `frameworks/api/comisiones_router.py`, `frameworks/dependencies.py` |
| T6 | `publico.py` de Identidad: `esta_cerrada` y `cerrada` en la comisión publicada | `identidad/publico.py` |
| T7 | Actividad Evaluativa: `esta_cerrada` en el puerto, adaptador y error `ComisionCerrada` | `entities/ports/comision_consulta_port.py`, `frameworks/adapters/`, `entities/errors.py` |
| T8 | Los cinco bloqueos y `comision_cerrada` en el listado de actividades | `use_cases/` (crear actividad, iniciar evaluación, crear / iniciar sesión, unirse, listar visibles) |
| T9 | `trabajo_en_curso` en Actividad Evaluativa y conexión en `composicion` | `actividad_evaluativa/publico.py`, `evaluacion_activa_query_repository.py`, `composicion/adaptadores.py` |
| T10 | Link grupal, invitación individual y autorregistro rechazados si está cerrada | `identidad/use_cases/generar_invitacion_grupal.py`, `generar_invitacion.py`, `autoregistrar_estudiante.py` |
| T11 | Notificaciones no avisa a una comisión cerrada | `composicion/adaptadores.py` |
| T12 | Instantánea de OpenAPI y tipos del frontend | `tests/unit/inc12/golden/openapi.json`, `api-schema.d.ts` |
| T13 | Cliente de API y detalle de la comisión del docente | `frontend/src/lib/identidad-comisiones-api.ts`, `ComisionDetalleDocente.tsx` |
| T14 | Estado en la lista del administrador y aviso del estudiante | `ComisionesDeMateria.tsx`, `MisActividades.tsx` |

Los fakes de `ComisionConsultaPort` (Actividad Evaluativa), `EvaluacionConsultaPort` (Identidad) y
`ComisionRepositoryPort` se actualizan con T3 y T7. Los tests van en las fases 4 a 6.

## Riesgos

- **`max_cbo = 12`:** los casos de uso de Actividad Evaluativa ya tienen varios colaboradores; el chequeo se hace con
  el puerto de comisiones que algunos ya reciben. Si el trinquete lo marca, se separa por responsabilidad, no se tipa
  `object`.
- **Migración:** aditiva (cinco columnas con valor por defecto); se ensaya con respaldo (`ADR-035`). Una guarda de
  los `commit()` o de las excepciones no puede crecer.
- **Rendimiento del conteo:** agrupar los eventos de evaluaciones en memoria recorre todos; es lo que ya hace
  `listar_no_finalizadas` y es una acción rara (cerrar una comisión).
- **Quién puede entrar a una comisión cerrada:** la spec bloquea el link grupal. El **link individual** y el
  **autorregistro con comisión** también dan de alta estudiantes y no están en la spec (ver «A confirmar»).

## Decisiones confirmadas (Víctor, 2026-12-06)

1. **Invitación individual y autorregistro** también se rechazan en una comisión cerrada (mismo error, 422); la spec
   se amplió con su fila y su escenario.
2. **Sesión en vivo:** iniciar y unirse chequean la comisión *de la sesión*, que en el uso normal es la del estudiante.

## Cambios respecto del plan aprobado (al implementar)

- **«Comisión del estudiante», no de la sesión.** Iniciar evaluación, unirse a una sesión y el listado de
  actividades preguntan por la comisión *del estudiante* con `EstudianteConsultaPort.comision_esta_cerrada`
  (como dice la spec); crear sesión, iniciar sesión y crear actividad usan la comisión indicada. Así `Unirse` no
  suma un séptimo parámetro.
- **Nombres de quien cierra y reabre.** La pantalla muestra «Cerrada por {nombre}»: `ObtenerComision`,
  `CerrarComision` y `ReabrirComision` resuelven los nombres con `NombreUsuarioQueryPort` y devuelven
  `ComisionConNombres`.
- **Rutas separadas.** `comision_cierre_router.py` (solo docente), para no mezclarlas con las del administrador.
- **Quedó fuera:** el registro con una invitación ya emitida antes del cierre (un link grupal vigente sigue
  sirviendo hasta que vence, hasta 24 h). Se anota en el reporte.

**Estado:** aprobado (Víctor, 2026-12-06) · T1 a T14 implementadas; los tests van en las fases 4 a 6

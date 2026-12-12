# Plan de Implementación — US-RT-06

**Patrón:** `clean-architecture-bc` · **Spec:** `docs/specs/correctiva-rt/US-RT-06.md` · **Issue:** #771

## Diseño

**A. Destinatarios habilitados** (`NOT-PR-05`)
- `SQLAlchemyComisionQueryRepository.listar_estudiantes_con_email` agrega `UsuarioModel.deshabilitada.is_(False)`.
  `listar_estudiantes` no se toca. Test de integración con un estudiante deshabilitado.

**B. Un solo caso de uso** (`NOT-PR-02`)
- `entities/aviso_de_actividad.py` (Notificaciones): `TipoDeAviso` (apertura, cierre, eliminación) y
  `AvisoDeActividad` (dataclass frozen: tipo, actividad_id, materia_id, materia_nombre, titulo, comisiones_ids,
  fecha_apertura/fecha_cierre opcionales).
- `entities/mensaje_de_aviso.py`: función pura `redactar(aviso, ahora) -> (asunto, cuerpo)`, con las fechas en
  `hora_argentina` y la variante «programada» cuando `fecha_apertura > ahora`.
- `use_cases/avisar_actividad.py`: `AvisarActividadUseCase(comision_consulta, canal_envio, reloj)`;
  `execute(aviso)` con **un** `try` por fuera (resolución) y uno por destinatario (envío), ambos con `warning`.
  Resolución única: comisiones indicadas o las de la materia; sin comisiones → no envía.
- Se borran los tres casos de uso anteriores. `publico.AvisosDeNotificaciones` conserva sus tres métodos y arma el
  aviso; el adaptador de Actividad Evaluativa no cambia.

**C. Redacción** (`NOT-PR-03`): dentro de `redactar`; el correo no lleva el id de la actividad.

## Tareas

| # | Tarea | Archivos |
|---|---|---|
| 1 | Filtro de cuentas deshabilitadas | `src/identidad/frameworks/repositories/comision_query_repository.py` |
| 2 | Aviso, redacción y caso de uso único; `publico.py` | `src/notificaciones/entities/`, `use_cases/avisar_actividad.py`, `publico.py` |
| 3 | Borrar los tres casos de uso viejos y migrar sus tests | `tests/unit/inc5/`, `tests/unit/notificaciones/` |
| 4 | Unitarios: redacción, fallas en cada punto, destinatarios iguales, sin comisiones | `tests/unit/notificaciones/` |
| 5 | Integración: cuenta deshabilitada, y avisos por `publico` con falla de la consulta | `tests/integration/notificaciones/` |
| 6 | Steps BDD de los 9 escenarios | `tests/step_defs/notificaciones/test_us_rt_06_steps.py` |
| 7 | Quality gates | — |
| 8 | Modelo de Notificaciones, `14-componentes-notificaciones.md`, matriz, `CHANGELOG` | `docs/` |

## Cuidados

- Test de reproducción de `NOT-DI-01` primero contra el código actual (propaga la excepción).
- Actualizar el test que exige fechas ISO y los que importan los casos de uso viejos; revisar `docs/architecture/14-componentes-notificaciones.md`.
- CBO ≤ 12 y trinquete de DesignReviewer en 164: el caso de uso queda chico; si sube, se separa `redactar`.
- Bases: integración y BDD solo con `cognion_mf04b_test` inline.

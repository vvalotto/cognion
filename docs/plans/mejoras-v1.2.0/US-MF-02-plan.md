# Plan de Implementación — US-MF-02

**Patrón:** `clean-architecture-bc` · **Spec:** `docs/specs/mejoras-v1.2.0/US-MF-02.md` · **Issue:** #617

## Diseño

```
eliminacion_router ─> eliminacion_controller ─> use case (período abierto | sesión) ─> agregado ─> event store
                                                        └─> NotificacionPort ─> Notificaciones
```

**La condición «eliminada» vive en la reconstrucción de cada agregado.** `reconstruir` levanta
`ActividadNoExiste` / `SesionNoExiste` si el stream tiene el evento de eliminación. Los 7 casos de uso que cargan
una actividad y los 7 puntos que cargan una sesión quedan cubiertos sin tocarlos, y un lector nuevo no puede ver
una eliminada por olvido.

**Los lectores que recorren muchos streams la omiten antes de reconstruir**, con una función pura del mismo
módulo (`fue_eliminada`). Si no, una sola eliminada les haría fallar toda la consulta:

| Lector | Por qué importa |
|---|---|
| Lista y detalle de actividades | Dejan de mostrarla |
| Lista de sesiones | Deriva el estado de los nombres de evento, sin reconstruir |
| Verificador de vencimientos | Una evaluación suelta (coincidencia aceptada) no puede cortar el job |
| Analytics, evaluaciones | Actividades abiertas, títulos, resumen, estadísticas |
| Analytics, sesiones en vivo | Reconstruye toda sesión a la que el estudiante se unió: **quien esperaba en una sala eliminada vería fallar su desempeño** |

**Eliminar**
- Período abierto: carga el stream, autoriza como al cerrar, cuenta las evaluaciones con `ActividadQueryPort`,
  emite `ActividadEvaluativaEliminada` y, si se pidió y la actividad no está cerrada ni vencida, notifica.
- Sesión en vivo: como cancelar (autorización, un reintento ante concurrencia), emite `SesionEnVivoEliminada`
  desde `EnEspera` o `Cancelada` y publica `sesion_cancelada`.

**API** (`204` sin cuerpo):
- `POST /actividades/{id}/eliminar` con `{avisar_estudiantes: bool = false}`
- `POST /sesiones-en-vivo/{id}/eliminar`

Rechazos: `403` sin autorización, `404` inexistente o ya eliminada, `422` con evaluaciones o ya iniciada.
Router y controller propios, para no acercar los actuales a `max_cbo`.

## Tareas

| # | Tarea | Archivos |
|---|---|---|
| T1 | Eventos, registro, regla de eliminar, `fue_eliminada` y error `ActividadConEvaluaciones` | `entities/eventos.py`, `eventos_en_vivo.py`, `eventos_registro.py`, los dos agregados, `errors.py` |
| T2 | Casos de uso de eliminación | `use_cases/eliminar_actividad.py`, `eliminar_sesion_en_vivo.py` |
| T3 | Omitir las eliminadas en los lectores de Actividad Evaluativa | `repositories/actividad_query_repository.py`, `sesiones_en_vivo_query_repository.py`, `use_cases/verificar_vencimientos.py` |
| T4 | Omitirlas en Analytics | `analytics/frameworks/adapters/*_desempeno_consulta_port_in_process.py` |
| T5 | Aviso de eliminación | `entities/ports/notificacion_port.py`, adaptador, `notificaciones/use_cases/notificar_eliminacion.py`, `publico.py` |
| T6 | Controller, router, esquemas y dependencias | `interface_adapters/controllers/eliminacion_controller.py`, `frameworks/api/eliminacion_router.py`, `schemas.py`, `dependencies.py`, `src/app.py` |
| T7 | Instantánea de OpenAPI y tipos del frontend | `tests/unit/inc12/golden/openapi.json`, `api-schema.d.ts` |
| T8 | Período abierto en el frontend: botón, confirmación y aviso en la lista | `lib/`, `ActividadDetalle.tsx`, `EliminarActividad.tsx`, `Actividades.tsx`, `router.tsx` |
| T9 | Sesiones en el frontend: comisión, sala y confirmación | `ComisionDetalleDocente.tsx`, `SalaEsperaDocente.tsx`, `EliminarSesionEnVivo.tsx`, `router.tsx` |

Los tests del frontend van con T8 y T9; los de backend, en las fases 4 a 6. `FakeNotificacionPort` se actualiza
con T5.

## Riesgos

- **Analytics:** el filtro agrega una consulta. Si hay tests que cuentan consultas (`ADR-032`), hay que
  revisarlos; si el presupuesto no alcanza, se resuelve en la misma sentencia.
- **Un lector que no use `reconstruir` ni esté en la tabla** seguiría viendo la eliminada: la fase 5 lleva un
  test por lector.
- **Estudiante que recarga** después del aviso: la sesión responde que no existe. Se verifica en el navegador qué
  pantalla queda.

**Estado:** aprobado (Víctor, 2026-12-05) · T1 a T9 implementadas, con tests y calidad en verde

## Desvíos respecto del plan

- La regla de eliminar quedó en `entities/eliminacion.py` y la condición «eliminada» en `entities/vigencia.py`,
  no dentro de cada agregado: así no se acercan a `max_cbo`.
- Las pantallas nuevas cargan con `useConsulta` (`FE-02`).
- Para no subir el tope de DesignReviewer se tocó código anterior: base `HechoSinDatos` para los seis eventos sin
  datos y un parámetro menos en `_persistir` (respuesta en vivo). El tope bajó de 166 a 163.
- `scripts/metricas_de_proceso.py` aprendió a agrupar las historias `US-MF`.

## Lecciones

- Quien reconstruye muchos streams necesita omitir las eliminadas antes: un test por lector.

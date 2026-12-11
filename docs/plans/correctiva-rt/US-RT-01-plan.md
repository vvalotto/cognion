# Plan de Implementación — US-RT-01

**Patrón:** `clean-architecture-bc` · **Spec:** `docs/specs/correctiva-rt/US-RT-01.md` · **Issue:** #766

## Diseño

```
preguntas_router ─> PreguntasEdicionController ─> EditarPregunta / EliminarPregunta ─> PreguntaEnUsoService
                                                                                            │
                                  UsoDePreguntasPort (puerto de Banco) <── Conexion ── composicion ──> publico de Actividad Evaluativa
```

**Editar versiona.** La pregunta produce su versión siguiente (`nueva_version`): mismo banco y tipo, id nuevo,
`fecha_creacion` de la original, activa; y queda ella misma inactiva. Si nada cambia devuelve la misma y no se
guarda nada. El repositorio la persiste con `reemplazar(anterior, nueva)`: un `UPDATE … SET activa = false WHERE
id = :id AND activa` que debe tocar una fila (si no, `PreguntaInactiva` → `409`) y el alta de la nueva, en la
misma unidad de trabajo. Eso resuelve la concurrencia sin bloqueos explícitos.

**Una sola regla de «en uso»** en `PreguntaEnUsoService` (casos de uso de Banco):

- *Actividades:* pide al puerto las actividades de la materia que todavía pueden iniciarse. Una actividad se ve
  afectada si la pregunta está en su conjunto (unidad y tema, `None` = cualquiera) y **sale** de él. Cuenta las
  preguntas activas del conjunto con `PreguntaRepositoryPort.filtrar(...).total`; si quedan menos que
  `cantidad_preguntas`, la nombra.
- *Sesiones:* pide las sesiones sin terminar que tienen la pregunta; cualquiera la deja en uso.
- *Baja:* la pregunta sale de todos los conjuntos donde estaba. *Edición:* solo se consulta si cambia la unidad o
  el tema, y sale de los conjuntos del valor viejo que no contienen al nuevo.
- Si hay motivos, levanta `PreguntaEnUso(Conflicto)` con un mensaje que los enumera.

**Banco consulta a Actividad Evaluativa por una `Conexion`** (`ADR-033`): `banco_preguntas/frameworks/conexiones.py`
declara `USO_DE_PREGUNTAS`; `src/composicion/` la registra con un adaptador sobre una clase nueva de
`actividad_evaluativa/publico.py`, que usa lo que ya existe: `ActividadQueryPort.listar_por_materia` (ya omite las
eliminadas) y una consulta nueva de sesiones. Banco no importa de Actividad Evaluativa.

**Cuándo «puede iniciarse»:** el estado derivado de `estado_de_actividad` (presenter) pasa a un método de
`ActividadResumen` (`cerrada(ahora)`), que usan el presenter y la consulta; la regla no se copia.

**Resguardo al iniciar:** `IniciarEvaluacionUseCase` compara el conjunto activo con `cantidad_preguntas` y levanta
un error nuevo, `ActividadSinPreguntasSuficientes(Conflicto)` → `409`. No se reutiliza `PreguntasInsuficientes`
porque es una `ReglaViolada` (`422`) y cambiarle la categoría cambiaría la respuesta de la sesión en vivo.

**Frontend:** las dos pantallas muestran el mensaje del servidor en una alerta; la baja suma el estado de rechazo
(hoy no maneja errores) y la edición distingue el rechazo por uso (`409` con el conjunto) del de pregunta ya
modificada (`409` por pregunta inactiva). Los dos códigos llevan `codigo` en el detalle para distinguirlos
(`ErrorDeDominio.codigo`), sin interpretar el texto.

**Una diferencia con el wireframe.** Las sesiones en vivo no tienen nombre, así que el mensaje las identifica por
su fecha de creación («una sesión en vivo creada el 3/12 que todavía no terminó»). Se corrige el texto de §2.10
(«con el nombre de la sesión» → «con su fecha de creación»); el prototipo ya decía que el texto lo arma el
servidor.

## Tareas

| # | Tarea | Archivos |
|---|---|---|
| T1 | Entidades de Banco: `nueva_version` en los dos tipos (reemplaza a `editar`), error `PreguntaEnUso` con código, `PreguntaEditada.version_anterior_id` | `entities/pregunta_plantilla.py`, `errors.py`, `eventos.py` |
| T2 | Puerto de uso de preguntas con sus tipos de salida y `reemplazar` en el puerto del repositorio | `entities/ports/uso_de_preguntas_port.py`, `pregunta_repository_port.py` |
| T3 | `PreguntaEnUsoService` | `use_cases/verificar_pregunta_en_uso.py` |
| T4 | Casos de uso editar (versiona y verifica) y eliminar (verifica) | `use_cases/editar_pregunta.py`, `eliminar_pregunta.py` |
| T5 | Repositorio: `reemplazar` con baja condicionada | `frameworks/repositories/pregunta_repository.py` |
| T6 | Actividad Evaluativa: `ActividadResumen.cerrada(ahora)`, consulta de sesiones sin terminar con una pregunta, clase nueva en `publico.py` | `entities/ports/actividad_query_port.py`, `sesiones_en_vivo_query_port.py`, `frameworks/repositories/sesiones_en_vivo_query_repository.py`, `publico.py`, `presenters/actividad_presenter.py` |
| T7 | Resguardo al iniciar: `ActividadSinPreguntasSuficientes` | `use_cases/iniciar_evaluacion.py`, `entities/errors.py` |
| T8 | Conexión: declararla, usarla en `dependencies.py` y registrarla con su adaptador | `banco_preguntas/frameworks/conexiones.py`, `dependencies.py`, `src/composicion/adaptadores.py`, `conectar.py` |
| T9 | Router: respuestas documentadas; instantánea de OpenAPI y tipos del frontend | `frameworks/api/preguntas_router.py`, `tests/unit/inc12/golden/openapi.json`, `api-schema.d.ts` |
| T10 | Frontend: rechazos en la baja y en la edición | `lib/banco-preguntas-api.ts`, `EliminarPregunta.tsx`, `EditarPregunta.tsx` |

Los tests van en las fases 4 a 6 (con el test de integración de cada reproducción de la revisión); los `Fake*` de
`tests/unit/` que implementen los puertos tocados se actualizan con T2 y T6.

## Riesgos

- **Id nuevo al editar:** verificar que nada guarde el id de una pregunta editada (tasa de error, ranking de
  falladas, importación) y probarlo en navegador.
- **CBO:** `EditarPreguntaUseCase` suma dependencias; si el pre-push lo marca, se separa por comando y consulta.
  Correr el trinquete de DesignReviewer apenas estén los casos de uso.
- **Costo de la consulta de sesiones:** agrupa eventos en memoria como las demás consultas de Actividad
  Evaluativa; con el tamaño previsto no se nota.
- **Datos viejos:** las evaluaciones ya reescritas por ediciones anteriores no se recuperan (fuera de alcance).

**Estado:** 0/10 tareas completadas

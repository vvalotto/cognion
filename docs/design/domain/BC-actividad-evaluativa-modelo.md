# BC Actividad Evaluativa — Modelo de Dominio (Event Storming)

> Estado documental: **§§1-9 (modo período abierto) vigentes — aprobado por Víctor en el
> comentario de cierre del Issue #137 (US-3.0.1, Iteración 0, Incremento 3, cerrado
> 2026-08-25). Incremento 3 completo y validado (`BL-004`) — actualizado 2026-09-16 durante la
> revisión documental transversal del Incremento 5-ADJ.**
> **§§10+ (modo en vivo) — vigente, aprobado por Víctor 2026-09-17 en el comentario de cierre
> del Issue [#379](https://github.com/vvalotto/cognion/issues/379) (US-6.0.1, Iteración 0,
> Incremento 6), tras confirmar los 4 hot spots de §17 en una única ronda.**
> Alcance de §§1-9: exclusivamente el modo **período abierto** (RF-11, RF-11b, RF-12, RF-13).
> Alcance de §§10+: el modo **en vivo** (RF-08, RF-09, RF-10) — mismo BC (`ADR-015`), agregado
> nuevo. Las notificaciones (RF-14) siguen fuera de este documento —
> `docs/design/domain/BC-notificaciones-modelo.md`.
>
> Fuente: `docs/rf/RF_v1.md` (RF-11, RF-11b, RF-12, RF-13), `docs/rf/RNF_v1.md` (Confiabilidad
> — escenario de interrupción durante sesión de período abierto), `ADR-002` (Event Sourcing +
> CQRS, Aceptado), `ADR-009` (Unit of Work por Use Case, Aceptado), `ADR-015` (BC renombrado de
> "Sesiones" a "Actividad Evaluativa" — el agregado y los eventos de dominio también se
> renombran, Aceptado), `docs/architecture/03-bounded-contexts.md` §Actividad Evaluativa.
> Modelado en conversación con Víctor, 2026-08-25.
> Diagramas complementarios (estructura de aggregates + ciclo de vida de `Evaluacion` y de
> `ActividadEvaluativaPeriodoAbierto`, en Mermaid): `BC-actividad-evaluativa-modelo-diagramas.html`.
> Event storming en línea de tiempo (comandos/eventos por actor, incluida la Policy
> `VerificadorDeVencimientos`): `BC-actividad-evaluativa-modelo-event-storming.html`.
>
> **Nota de terminología (corrige el Issue #137):** el Issue lista los eventos `SesionCreada` y
> `SesionCerrada`, redactados antes del renombre. `ADR-015` ya estableció que el agregado
> administrado por el docente se llama `ActividadEvaluativaPeriodoAbierto` y sus eventos
> `ActividadEvaluativaCreada`/`ActividadEvaluativaCerrada` — este documento usa la terminología
> del ADR, no la del Issue original.

> **Nota de vigencia (Incremento 10.1, 2026-11-12, contrastada con la `1.0.0`).** Los eventos de dominio coinciden con el código (`eventos.py` y `eventos_en_vivo.py`) y las 22 invariantes (`INV-AE-*`, `INV-AEV-*`) están referenciadas en código o tests. Los nombres `SesionCreada`, `SesionCerrada` e `IntentoRespuestaRegistrado` que aparecen en el texto son anteriores al renombre de `ADR-015` y se conservan solo en notas históricas; en el código son `ActividadEvaluativaCreada`, `ActividadEvaluativaCerrada` y `RespuestaRegistrada`. Los eventos del modo en vivo son `SesionEnVivoCreada`, `EstudianteUnido`, `SesionEnVivoIniciada`, `OpcionesEnVivoMostradas`, `RespuestaEnVivoRegistrada`, `PreguntaEnVivoCerrada`, `SiguientePreguntaPresentada`, `SesionEnVivoFinalizada` y `SesionEnVivoCancelada`. No se listan los puertos de consulta de solo lectura (CQRS) que se fueron agregando: `ActividadQueryPort`, `EvaluacionEstudianteQueryPort`, `EstudianteEvaluacionesQueryPort`, `ProyeccionesEnVivoQueryPort`, `SesionesEnVivoQueryPort` y otros; están en `src/actividad_evaluativa/entities/ports/`. `ADR-026` permite a Analytics leer `events` y `ranking_por_sesion`. Vista de componentes: `docs/architecture/12-componentes-actividad-evaluativa.md`; flujos: `docs/architecture/30-runtime-interactions.md`.

> **Revisión técnica (2026-12-08, contrastada con `78b9179`).** Además de los eventos de la nota anterior, existen `TituloActividadModificado`, `ActividadEvaluativaEliminada` y `SesionEnVivoEliminada` (20 eventos en total). Donde este documento habla de los read models `evaluaciones_activas_por_actividad`, `participantes_por_sesion` y `evaluacion_detalle`: **no son tablas**; las dos primeras son consultas sobre `events` y la tercera no existe (la revisión se arma reconstruyendo la `Evaluacion`). Las únicas proyecciones guardadas son `ranking_por_sesion` y `distribucion_por_pregunta`. Los diagramas y el event storming en HTML cubren **solo el modo período abierto**. Diferencias entre las reglas escritas y el comportamiento: `docs/revision-tecnica-2026-12/actividad-evaluativa/04-diseno.md`.

---

## 1. Actores

| Actor | Rol en el BC |
|---|---|
| Docente | Crea la actividad de período abierto (materia, ventana de disponibilidad, cantidad de preguntas, cantidad de intentos por respuesta), y puede extender el plazo mientras está vigente |
| Estudiante | Inicia su propia `Evaluacion` dentro de una actividad, responde preguntas (con reintentos si la actividad lo permite), puede suspenderla y reanudarla, y la finaliza |
| Sistema | Suspende automáticamente una `Evaluacion` `EnCurso` sin actividad por un tiempo configurable, y finaliza automáticamente lo que sigue `EnCurso`/`Suspendida` al llegar `fecha_cierre` (§8) |

---

## 2. Concepto central — dos aggregates, no uno

Hot spot resuelto en la sesión de modelado: inicialmente se consideró un único aggregate por
actividad que acumulara el estado de todos los estudiantes. Se descartó — con 30 a 60 alumnos
respondiendo, ese aggregate crecería sin límite y cada respuesta individual tocaría el mismo
stream de eventos que el resto de la clase (mismo criterio que separó `PreguntaPlantilla` de
`Banco` en `BC-banco-preguntas-modelo.md` §5, punto 3).

El modelo tiene **dos aggregates independientes, cada uno con su propio stream de eventos**:

1. **`ActividadEvaluativaPeriodoAbierto`** (dueño: Docente) — la ventana de disponibilidad y sus
   parámetros. Un aggregate por actividad creada.
2. **`Evaluacion`** (dueño: Estudiante) — el recorrido de un estudiante particular dentro de una
   actividad: el set de preguntas que le tocó y sus respuestas. Un aggregate por
   `(actividad_id, estudiante_id)`.

**Relación entre ambos:** `Evaluacion` referencia `actividad_id`, pero no hay invariante que se
verifique cargando ambos aggregates juntos en memoria — el único invariante cruzado (RF-11b, no
acortar el período con evaluaciones en curso) se resuelve consultando un **read model** de
"evaluaciones en curso por actividad" antes de aceptar el comando, no cargando el aggregate
`Evaluacion` de cada estudiante (CQRS, `ADR-002`).

**Terminología:**
- **`Evaluacion`** — término **nuevo**, introducido en este modelado (a incorporar al lenguaje
  ubicuo de `docs/architecture/03-bounded-contexts.md` cuando se apruebe). El recorrido de un
  estudiante dentro de una actividad de período abierto. Deliberadamente no se llama "Sesión"
  (`ADR-015`).
- **`Respuesta`** — término **ya existente** en el lenguaje ubicuo
  (`docs/architecture/03-bounded-contexts.md` §Actividad Evaluativa lo lista desde antes de
  este modelado; `ADR-015` ya fijó el nombre del evento `RespuestaRegistrada` sin cambios). Es
  **Entity, no Value Object** (corrección de una versión previa de este documento, a pedido de
  Víctor): cada confirmación de una respuesta a una `PreguntaAsignada` es un hecho único e
  irrepetible del dominio — tiene identidad propia (`id`), es inmutable una vez creada, y vive
  en una colección de primer nivel dentro de `Evaluacion` (§5), no anidada dos niveles adentro.
  Un estudiante puede tener varias `Respuesta` para la misma `PreguntaAsignada` si la actividad
  permite más de un intento (RF-11, `cantidad_intentos_permitidos`) — cada una es una `Respuesta`
  distinta con su propio `id`, no una edición de la anterior.

---

## 3. Línea de tiempo — Eventos de dominio

Orden narrativo, no técnico. 🟧 evento de dominio · 🟦 comando · 🟨 aggregate.

```
[Docente]
   |
🟦 CrearActividadPeriodoAbierto(materia_id, fecha_apertura, fecha_cierre,
                                 cantidad_preguntas, cantidad_intentos_permitidos)
   |
🟧 ActividadEvaluativaCreada                              🟨 ActividadEvaluativaPeriodoAbierto
   |
🟦 ModificarPeriodoDisponibilidad(actividad_id, nueva_fecha_cierre)
   |
🟧 PeriodoDisponibilidadModificado                         🟨 ActividadEvaluativaPeriodoAbierto
   |
🟦 CerrarActividad(actividad_id)          — opcional, decisión del docente, antes de fecha_cierre
   |
🟧 ActividadEvaluativaCerrada             (terminal — finaliza en cascada las Evaluacion
   |                                        activas, §6b Regla 2 ampliada)  🟨 ActividadEvaluativaPeriodoAbierto

[Estudiante]
   |
🟦 IniciarEvaluacion(actividad_id, estudiante_id)
   |
🟧 EvaluacionIniciada          (fija el set de PreguntaAsignada — RF-12)   🟨 Evaluacion
   |
🟦 RegistrarRespuesta(evaluacion_id, pregunta_id, respuesta)
   |
🟧 RespuestaRegistrada          (persistencia atómica, respuesta a respuesta —      🟨 Evaluacion
   |                             crea una nueva Respuesta, entidad con id propio)
   |                            (se repite por cada pregunta, y más de una vez
   |                             por pregunta si cantidad_intentos_permitidos > 1 —
   |                             cada repetición es una Respuesta distinta, no una edición)
   |
🟦 SuspenderEvaluacion(evaluacion_id)              — Estudiante o Sistema (inactividad)
   |
🟧 EvaluacionSuspendida                                                    🟨 Evaluacion
   |
🟦 ReanudarEvaluacion(evaluacion_id)                — Estudiante, explícito
   |
🟧 EvaluacionReanudada          (vuelve a EnCurso, mismo set y respuestas) 🟨 Evaluacion
   |
🟦 FinalizarEvaluacion(evaluacion_id)                — Estudiante, o Sistema al llegar fecha_cierre
   |
🟧 EvaluacionFinalizada         (habilita la revisión — RF-13)             🟨 Evaluacion


[⏰ VerificadorDeVencimientos — Policy, no es un aggregate, ver §6b]
   |
   (corre periódicamente, sin comando de un actor humano — dispara sobre lo que encuentra
    vencido en los read models)
   |
   Regla 1 — inactividad: Evaluacion EnCurso sin actividad hace > umbral configurado
   |
🟦 SuspenderEvaluacion(evaluacion_id)   — emitido por la Policy, actor = Sistema
   |
🟧 EvaluacionSuspendida
   |
   Regla 2 — vencimiento del período: ActividadEvaluativaPeriodoAbierto con fecha_cierre pasada
   |
🟦 FinalizarEvaluacion(evaluacion_id)   — emitido por la Policy, una vez por cada Evaluacion
   |                                      EnCurso/Suspendida de esa actividad
🟧 EvaluacionFinalizada
```

**Reconexión simple (RNF Confiabilidad) vs. suspensión (deliberada):** son dos mecanismos
distintos. `IniciarEvaluacion` sigue siendo idempotente — si ya existe una `Evaluacion`
`EnCurso`, una reconexión que no pasó por `Suspendida` la retoma sin eventos adicionales, mismo
set de `PreguntaAsignada` visible. `SuspenderEvaluacion`/`EvaluacionSuspendida` en cambio
registra explícitamente una pausa (por decisión del estudiante o por inactividad detectada por
el Sistema) — queda en el event store como parte de la trazabilidad de la evaluación (RNF
Observabilidad), y requiere `ReanudarEvaluacion` explícito antes de poder volver a
`RegistrarRespuesta` (§8).

**Los eventos `EvaluacionSuspendida`/`EvaluacionFinalizada` son el mismo hecho de dominio sin
importar quién lo disparó** (estudiante o `VerificadorDeVencimientos`) — el payload distingue el
actor (`estudiante` vs `sistema`) para trazabilidad, pero no son eventos distintos: es el mismo
invariante (INV-AE-11/12, INV-AE-04) el que se cumple en ambos casos. Lo que faltaba modelar era
el disparador automático — ver §6b.

**`CerrarActividad` es una medida opcional del docente, no un paso obligatorio del ciclo de
vida** — la mayoría de las actividades probablemente nunca lo usan y simplemente llegan a
`fecha_cierre` naturalmente (disparando la Regla 2 del `VerificadorDeVencimientos`, §6b). Existe
para el caso en que el docente quiere terminar la actividad antes de lo planeado (ej. ya
respondieron todos, o se decidió invalidarla). A diferencia de llegar pasivamente a
`fecha_cierre`, es una decisión deliberada y terminal: finaliza en cascada las `Evaluacion`
activas de inmediato (mismo efecto que la Regla 2) y no admite reabrir con
`ModificarPeriodoDisponibilidad` después (INV-AE-04b, §5). **`US-RT-03` (`ADR-041`):** repetir el cierre no falla ni agrega eventos, y termina las evaluaciones que hayan quedado; una actividad cerrada a mano no admite responder ni reanudar (`FueraDePeriodo`) y el verificador de vencimientos también finaliza sus evaluaciones.

---

## 4. Comandos → Eventos

| Comando | Actor | Aggregate | Evento(s) | Excepciones |
|---|---|---|---|---|
| `CrearActividadPeriodoAbierto(materia_id, fecha_apertura, fecha_cierre, cantidad_preguntas, cantidad_intentos_permitidos)` | Docente | `ActividadEvaluativaPeriodoAbierto` (crea) | `ActividadEvaluativaCreada` | `MateriaNoExiste`, `ComisionesRequeridas` (INV-AE-13), `PeriodoInvalido` (INV-AE-02), `CantidadIntentosInvalida` (INV-AE-03), `PreguntasInsuficientes` (INV-AE-01) |
| `ModificarPeriodoDisponibilidad(actividad_id, nueva_fecha_cierre)` | Docente | `ActividadEvaluativaPeriodoAbierto` (modifica) | `PeriodoDisponibilidadModificado` | `ActividadNoExiste`, `PeriodoInvalido`, `NoSePuedeAcortarConEvaluacionesActivas` (INV-AE-04, RF-11b), `ActividadYaCerrada` (INV-AE-04b) |
| `CerrarActividad(actividad_id)` — **opcional** | Docente | `ActividadEvaluativaPeriodoAbierto` (cierra, terminal) | `ActividadEvaluativaCerrada` (solo la primera vez; repetible, `US-RT-03`, `ADR-041`) | `ActividadNoExiste` |
| `IniciarEvaluacion(actividad_id, estudiante_id)` | Estudiante | `Evaluacion` (crea, o retoma si ya existe una en curso — idempotente) | `EvaluacionIniciada` | `ActividadNoExiste`, `FueraDePeriodo` (antes de `fecha_apertura`, después de `fecha_cierre` vigente, o actividad cerrada manualmente) |
| `RegistrarRespuesta(evaluacion_id, pregunta_id, respuesta)` | Estudiante | `Evaluacion` (agrega una `Respuesta` nueva a la colección) | `RespuestaRegistrada` | `EvaluacionNoExiste`, `EvaluacionYaFinalizada`, `EvaluacionSuspendida` (INV-AE-12), `PreguntaNoAsignada` (INV-AE-07), `IntentosAgotados` (INV-AE-08), `FueraDePeriodo` |
| `SuspenderEvaluacion(evaluacion_id)` | Estudiante, o Sistema tras un período de inactividad configurable | `Evaluacion` (suspende) | `EvaluacionSuspendida` | `EvaluacionNoExiste`, `EvaluacionYaFinalizada`, `EvaluacionYaSuspendida` |
| `ReanudarEvaluacion(evaluacion_id)` | Estudiante | `Evaluacion` (reanuda) | `EvaluacionReanudada` | `EvaluacionNoExiste`, `EvaluacionYaFinalizada` (INV-AE-11), `EvaluacionNoSuspendida`, `FueraDePeriodo` |
| `FinalizarEvaluacion(evaluacion_id)` | Estudiante, o Sistema al llegar `fecha_cierre` sobre lo que siga `EnCurso`/`Suspendida` | `Evaluacion` (finaliza) | `EvaluacionFinalizada` | `EvaluacionNoExiste`, `EvaluacionYaFinalizada` |

**Query — sin comando ni evento de dominio:**

| Query | Actor | Fuente | Resultado |
|---|---|---|---|
| `ObtenerRevisionEvaluacion(evaluacion_id)` | Estudiante | `Evaluacion` finalizada (read model) | Detalle por pregunta: respuesta propia, correcta/incorrecta, respuesta correcta si falló (RF-13) |
| `ContarEvaluacionesActivas(actividad_id)` | — (uso interno de `ModificarPeriodoDisponibilidad`) | read model `evaluaciones_activas_por_actividad` | Cantidad de `Evaluacion` en `EnCurso` o `Suspendida` (no `Finalizada`) para esa actividad — sostiene INV-AE-04 |
| `ListarEvaluacionesInactivasDesde(umbral)` | — (uso interno del `VerificadorDeVencimientos`, §6b) | read model `evaluaciones_activas_por_actividad` | `Evaluacion` en `EnCurso` cuya `ultima_actividad_en` supera el umbral configurado |
| `ListarEvaluacionesDeActividadesVencidas()` | — (uso interno del `VerificadorDeVencimientos`, §6b) | read model `evaluaciones_activas_por_actividad` + `ActividadEvaluativaPeriodoAbierto.fecha_cierre` | `Evaluacion` en `EnCurso`/`Suspendida` cuya actividad ya tiene `fecha_cierre` pasada |

---

## 5. Aggregates

### `ActividadEvaluativaPeriodoAbierto` (Aggregate Root)

| Atributo | Tipo | Notas |
|---|---|---|
| `id` | UUID | |
| `materia_id` | referencia a `Materia` (BC Banco de Preguntas) | vía puerto propio, sin import directo (`CLAUDE.md`) |
| `fecha_apertura` | datetime | |
| `fecha_cierre` | datetime | mutable — cambia con `ModificarPeriodoDisponibilidad` mientras no esté cerrada manualmente |
| `cantidad_preguntas` | int | tamaño del set que recibe cada estudiante (RF-11, RF-12) |
| `cantidad_intentos_permitidos` | int | por defecto 1 (RF-11) — tope de `Respuesta` por `PreguntaAsignada`, no de reintentos de la evaluación completa |
| `cerrada_manualmente` | bool | `false` por defecto; `true` tras `ActividadEvaluativaCerrada` — terminal, ver INV-AE-04b |
| `titulo` | string | `""` por defecto (opcional al crear); editable en cualquier estado, incluso cerrada, vía `ModificarTituloActividad` — evento `TituloActividadModificado` (`US-ADJ-10`), sin invariante de dominio propia |
| `comisiones_ids` | `frozenset[UUID]` | Comisiones cuyos estudiantes pueden ver y rendir la actividad — **al menos una** (INV-AE-13, `US-RT-02`, `ADR-040`); antes, vacío significaba "todas las Comisiones de la Materia" (consumido por Analytics para RF-20/RF-23, `BC-analytics-modelo.md` §8.2) |
| `unidad_tematica` | string \| null | restringe el set aleatorio de preguntas a una unidad temática del banco — `None` (default) = cualquier unidad, combinable (AND) con `tema` (mismo PR que `comisiones_ids`) |
| `tema` | string \| null | restringe el set aleatorio a un tema puntual, combinado con `unidad_tematica` — `None` (default) = cualquier tema |

**Quién puede rendirla (`US-RT-02`, `ADR-040`):** solo los estudiantes de una de sus Comisiones.
`IniciarEvaluacion` —que también retoma— lo comprueba antes que cualquier otra regla (el período, la
comisión cerrada, una evaluación previa) y rechaza con `EstudianteFueraDeLaActividad` (403); un estudiante
sin comisión no rinde ninguna. La regla vive en la actividad (`es_de_comision`, `esta_abierta`) y la usan el
listado del estudiante, el inicio de la evaluación y Analytics. Las actividades anteriores, creadas sin
comisiones, recibieron `ComisionesAsignadas` por una migración de datos con todas las comisiones de su materia.

**Invariantes:**
- **INV-AE-01:** `cantidad_preguntas` ≤ cantidad de `PreguntaPlantilla` activas de la materia al
  momento de crear la actividad (consulta a BC Banco de Preguntas vía puerto).
- **INV-AE-13:** una actividad de período abierto tiene al menos una Comisión (`ComisionesRequeridas`, 422 al crearla)
  y solo la rinden los estudiantes de ellas (`EstudianteFueraDeLaActividad`, 403). `ComisionesAsignadas` solo
  completa una actividad que no tenía ninguna (`ComisionesYaAsignadas`).
- **INV-AE-02:** `fecha_apertura` < `fecha_cierre` (se revalida en cada modificación, contra la
  `nueva_fecha_cierre`).
- **INV-AE-03:** `cantidad_intentos_permitidos` ≥ 1.
- **INV-AE-04:** `ModificarPeriodoDisponibilidad` con `nueva_fecha_cierre` < `fecha_cierre`
  actual (acortar) se rechaza si existe alguna `Evaluacion` **activa** (`EnCurso` o
  `Suspendida` — no `Finalizada`) para esta actividad (`NoSePuedeAcortarConEvaluacionesActivas`,
  RF-11b caso límite). Una `Suspendida` sigue siendo "estudiante activo" a este efecto — puede
  reanudar y seguir respondiendo, `ReanudarEvaluacion` (INV-AE-11) no genera un intento nuevo de
  `IniciarEvaluacion`. Extender (`nueva_fecha_cierre` > actual) no tiene esta restricción.
- **INV-AE-04b:** `CerrarActividad` es terminal — una vez `cerrada_manualmente = true`,
  `ModificarPeriodoDisponibilidad` se rechaza (`ActividadYaCerrada`) y `CerrarActividad` de
  nuevo también (no reemite el evento). A diferencia de INV-AE-04, `CerrarActividad` **no**
  requiere ausencia de `Evaluacion` activas — es justamente la vía para terminar la actividad
  con estudiantes todavía respondiendo (§6b, Regla 2 ampliada la finaliza en cascada). No admite
  reabrir: es una decisión deliberada del docente, a diferencia de llegar pasivamente a
  `fecha_cierre` (que sí admite extensión — cubre el escenario de caída del sistema, §8.2).

**Sin estado propio de las evaluaciones de los estudiantes** — ver §2. El aggregate no crece con
la cantidad de alumnos ni de respuestas.

**Nota de implementación (`US-3.3.1`, 2026-08-28):** `ModificarPeriodoDisponibilidad`
(INV-AE-02/04/04b) implementada — primer comando que agrega un segundo evento posible
(`PeriodoDisponibilidadModificado`) al stream de esta actividad, que hasta acá siempre tenía un
único evento (`ActividadEvaluativaCreada`). Introduce `ActividadEvaluativaPeriodoAbierto.
reconstruir()` (replay real, mismo patrón de dispatch por `event_type` que
`Evaluacion.reconstruir()`/`_aplicar_evento`, `US-3.2.2`) — consecuencia obligatoria: los 4 Use
Case que hasta `US-3.2.4` leían `fecha_apertura`/`fecha_cierre`/`cantidad_preguntas` directamente
del primer evento del stream (`IniciarEvaluacion`, `RegistrarRespuesta`, `ReanudarEvaluacion`, y
la Regla 2 del `VerificadorDeVencimientos`) pasan a usar `reconstruir()`, para que una extensión
o acortamiento del plazo sea visible en el resto del BC. `CerrarActividad` (INV-AE-04b, Regla 3)
implementada en `US-3.3.2` (nota abajo, §6b) — cierra la Iteración 3 del Incremento 3 (backend).

**Nota de implementación (`US-3.3.2`, 2026-08-28):** `CerrarActividad` implementada —
tercer evento posible del stream (`ActividadEvaluativaCerrada`), rama nueva en `_aplicar_evento`
(`cerrada_manualmente = True`) y `validar_para_cerrar()` (INV-AE-04b, sin otra restricción: a
diferencia de INV-AE-04 no requiere ausencia de `Evaluacion` activas). La cascada síncrona
(Regla 3, §6b) vive en `CerrarActividadUseCase`: emite el evento y, en la misma invocación,
reutiliza `FinalizarEvaluacionUseCase` con `actor="sistema"` (mecanismo introducido en
`US-3.2.4`) por cada `Evaluacion` activa de la actividad, sin esperar la próxima pasada del job
periódico. **La cascada no es atómica:** el event store confirma cada evento por separado, de modo
que el cierre puede quedar guardado con evaluaciones sin finalizar (`ACT-DI-02`).

### `Evaluacion` (Aggregate Root)

| Atributo | Tipo | Notas |
|---|---|---|
| `id` | UUID | |
| `actividad_id` | referencia a `ActividadEvaluativaPeriodoAbierto` | |
| `estudiante_id` | referencia a `Usuario` (BC Identidad) | vía puerto propio, mismo criterio que `materia_id` |
| `preguntas_asignadas` | lista de `PreguntaAsignada` (Value Object) | fijada por completo en `EvaluacionIniciada` — inmutable en cantidad y orden (INV-AE-05) |
| `respuestas` | colección de `Respuesta` (**Entity**, id propio) | crece con cada `RespuestaRegistrada` — nunca se edita ni se borra una `Respuesta` existente, solo se agregan nuevas (§2, corrección de nomenclatura) |
| `estado` | `EnCurso \| Suspendida \| Finalizada` | |
| `iniciada_en` | datetime | |
| `finalizada_en` | datetime \| None | |

**Invariantes:**
- **INV-AE-05:** el set de `PreguntaAsignada` es fijo desde `EvaluacionIniciada` — reconectarse
  retoma la `Evaluacion` existente, nunca genera un set nuevo (RNF Confiabilidad, "el estudiante
  no puede obtener un nuevo set reconectándose").
- **INV-AE-06:** a lo sumo una `Evaluacion` en curso por `(actividad_id, estudiante_id)` —
  `IniciarEvaluacion` es idempotente si ya existe una en curso para ese par.
- **INV-AE-07:** `RegistrarRespuesta` requiere que `pregunta_id` pertenezca al set de
  `preguntas_asignadas`, que la `Evaluacion` esté `EnCurso`, y que la actividad esté dentro de
  su período vigente (`fecha_apertura` ≤ ahora ≤ `fecha_cierre` vigente — incluida cualquier
  extensión de RF-11b).
- **INV-AE-08:** la cantidad de `Respuesta` ya registradas para una `PreguntaAsignada` (mismo
  `pregunta_id`) no puede superar `cantidad_intentos_permitidos` de la actividad
  (`IntentosAgotados` si se excede).
- **INV-AE-09 (persistencia atómica, RNF Confiabilidad):** cada `Respuesta` se crea y persiste
  en su propia transacción al momento de la confirmación (`ADR-009`, Unit of Work por Use Case)
  — cero pérdida ante desconexión inmediatamente después de confirmar. Es una entidad
  **inmutable**: una vez creada, ninguna `Respuesta` se modifica ni se borra. La **más reciente**
  (`confirmada_en` mayor) de cada `pregunta_id` es la que cuenta como respuesta vigente de esa
  pregunta, tanto para el puntaje como para la revisión (RF-13) — las anteriores quedan en la
  colección y en el event store (auditables, cada una con su propio `id`), pero no participan
  del resultado.
- **INV-AE-10:** la corrección (`es_correcta`) de cada `Respuesta` se calcula y graba en el
  momento en que se crea esa entidad, comparando contra el estado de la `PreguntaPlantilla` (BC
  Banco de Preguntas) en ese instante — es inmutable a ediciones posteriores de esa pregunta en
  el banco (consistente con que `Respuesta` nunca se modifica, INV-AE-09). Sin esto, editar una
  pregunta después de que un estudiante ya respondió alteraría retroactivamente evaluaciones ya
  cerradas.
- **INV-AE-11:** `ReanudarEvaluacion` solo es válido sobre una `Evaluacion` `Suspendida` — una
  `Finalizada` no se puede reanudar (`EvaluacionYaFinalizada`), ni una `EnCurso`
  (`EvaluacionNoSuspendida`, no hay nada que reanudar).
- **INV-AE-12:** `RegistrarRespuesta` requiere `estado = EnCurso` — sobre una
  `Suspendida` se rechaza con `EvaluacionSuspendida`; el estudiante debe `ReanudarEvaluacion`
  primero (INV-AE-11).

**Sin feedback inmediato (hot spot resuelto):** `RegistrarRespuesta` no informa al
estudiante si acertó — coherente con RF-13 ("el detalle completo es visible inmediatamente al
finalizar, no antes"). El estudiante solo sabe cuáles preguntas falló al `FinalizarEvaluacion`.

### Entities / Value Objects internos de `Evaluacion`

**`PreguntaAsignada`** (Value Object, dentro de `preguntas_asignadas`) — sin identidad propia,
solo referencia qué preguntas le tocaron a este estudiante y en qué orden; no acumula estado
propio (a diferencia de una versión previa de este documento, que anidaba ahí los intentos):

| Atributo | Tipo | Notas |
|---|---|---|
| `pregunta_id` | referencia a `PreguntaPlantilla` (BC Banco de Preguntas) | |
| `orden` | int | posición dentro del set — RF-12 no exige un orden fijo de presentación, se conserva por trazabilidad |

**`Respuesta`** (**Entity**, colección de primer nivel dentro de `Evaluacion` — `respuestas`,
no anidada bajo `PreguntaAsignada`): término del lenguaje ubicuo ya existente, ahora modelado
con identidad propia, un hecho único e irrepetible por cada confirmación del estudiante (§2):

| Atributo | Tipo | Notas |
|---|---|---|
| `id` | UUID | identidad propia — lo que la hace Entity y no Value Object |
| `pregunta_id` | referencia a `PreguntaPlantilla` (BC Banco de Preguntas) | debe estar en `preguntas_asignadas` de la misma `Evaluacion` (INV-AE-07) |
| `numero_intento` | int (1..N) | 1ra, 2da, ... confirmación para ese `pregunta_id` — sostiene INV-AE-08 junto con el conteo por `pregunta_id` |
| `contenido` | forma según tipo de pregunta (opción elegida / verdadero-falso) | mismo shape que la `PreguntaPlantilla` correspondiente |
| `es_correcta` | bool | calculada al momento de crear esta `Respuesta` (INV-AE-10) — inmutable después |
| `confirmada_en` | datetime | determina cuál `Respuesta` es la vigente por `pregunta_id` (INV-AE-09) |

---

## 6. Diseño del event store append-only (CQRS)

Extiende `ADR-002` (decisión ya tomada de usar Event Sourcing + CQRS para este BC) con el
diseño concreto que pide el Issue #137:

- **Tabla única `events`** (JSONB, PostgreSQL — `ADR-004`), compartida por ambos tipos de
  aggregate de este BC. Columnas: `id` (PK), `aggregate_type`
  (`"ActividadEvaluativaPeriodoAbierto" | "Evaluacion"`), `aggregate_id` (UUID),
  `sequence_number` (int, orden dentro del stream del aggregate), `event_type` (str), `payload`
  (JSONB), `occurred_at` (timestamptz).
- **Stream = `(aggregate_type, aggregate_id)`.** Cada aggregate se reconstruye reproduciendo
  (replay) los eventos de su propio stream en orden de `sequence_number` — nunca se lee el
  stream de otro aggregate para reconstruir el estado actual.
- **Escritura:** cada Use Case ejecuta dentro de una Unit of Work (`ADR-009`) que hace `append`
  de exactamente los eventos que produce esa invocación (uno en los comandos de este modelo,
  también `EvaluacionIniciada`, que lleva dentro el set de preguntas) — el propio event store
  confirma cada `append`; no usa la unidad de trabajo del request (`ADR-028`).
- **Concurrencia optimista:** `sequence_number` esperado se valida al escribir (evita que un
  doble submit del estudiante — ej. reconexión con reintento de red — duplique una `Respuesta`
  con `RespuestaRegistrada`).
- **Read models (CQRS), actualizados síncronamente en la misma transacción del evento** (a esta
  escala — 30 a 60 alumnos — no se justifica la complejidad de proyección asíncrona):
  - `evaluaciones_activas_por_actividad` — `(evaluacion_id, actividad_id, estado, ultima_actividad_en)`
    para toda `Evaluacion` que no esté `Finalizada`. Sostiene INV-AE-04 (RF-11b) y las dos
    queries del `VerificadorDeVencimientos` (§6b). `ultima_actividad_en` se actualiza con cada
    `RespuestaRegistrada` y `EvaluacionReanudada`.
  - `evaluacion_detalle` — **no se implementó**: la revisión (RF-13) reconstruye la `Evaluacion` y
    pide a Banco de Preguntas el enunciado, las opciones y la respuesta correcta vigentes
    (`BAN-DI-01`: editar una pregunta ya usada cambia lo que muestra la revisión).
- **Frontera con Analytics:** Analytics (BC separado, RF-15 a RF-17, fuera de este incremento)
  consume este mismo event store en modo solo-lectura vía puerto — no se diseña en este
  documento, pero el event store queda preparado para eso desde el inicio (`ADR-002`).

---

## 6b. Disparo automático por tiempo — `VerificadorDeVencimientos`

Componente que faltaba explicitar: **no es un aggregate** (no tiene invariantes de dominio
propias ni stream de eventos) — es una **Policy/Process Manager** que reacciona al paso del
tiempo, no a un comando de un actor humano. Es el mecanismo concreto detrás de los dos puntos
que quedaban solo mencionados como "Sistema" en §3/§8 antes de esta revisión.

**Disparador:** ejecución periódica (job en background). **Resuelto en `US-3.2.4`:** `asyncio`
background task en el `lifespan` de FastAPI, cadencia de 120 segundos configurable
(`verificador_vencimientos_cadencia_segundos`) — polling simple, a esta escala de 30-60
alumnos no justificó un mecanismo más fino ni la alternativa de chequeo perezoso considerada
originalmente (no es un caso donde la exactitud al segundo importe, a diferencia del ranking
en vivo, `RNF_v1.md` Escenario 1, que sí tiene ese requisito y no aplica a este BC).

**Regla 1 — inactividad (nuevo, a pedido de Víctor):**
```
Para cada Evaluacion en evaluaciones_activas_por_actividad con estado = EnCurso:
  si (ahora - ultima_actividad_en) > UMBRAL_INACTIVIDAD:
    emitir SuspenderEvaluacion(evaluacion_id)   -- actor: Sistema
```
`UMBRAL_INACTIVIDAD` es un parámetro de configuración (no invariante de dominio) — valor
concreto pendiente, ver §8. La ejecución repetida de esta regla sobre la misma `Evaluacion` ya
`Suspendida` no reemite el evento: `SuspenderEvaluacion` disparado por la Policy sobre una
`Evaluacion` ya `Suspendida` es un no-op silencioso, a diferencia del pedido manual del
estudiante sobre una ya suspendida, que sí puede recibir `EvaluacionYaSuspendida` como feedback
de UI (mismo comando, la excepción se trata distinto según si el emisor es la Policy o un
actor humano).

**Regla 2 — vencimiento del período, pasivo (ya existía como hot spot §8.1, ahora con mecanismo
explícito):**
```
Para cada ActividadEvaluativaPeriodoAbierto con fecha_cierre < ahora y cerrada_manualmente = false:
  para cada Evaluacion en evaluaciones_activas_por_actividad de esa actividad
      (estado = EnCurso o Suspendida):
    emitir FinalizarEvaluacion(evaluacion_id)   -- actor: Sistema
```
Corre después de cualquier `ModificarPeriodoDisponibilidad` que extienda el plazo — una
actividad extendida a tiempo dentro de esta misma pasada del job nunca llega a finalizar
evaluaciones que en realidad siguen vigentes (la regla lee `fecha_cierre` vigente en el momento
de la ejecución, no un valor cacheado).

**Regla 3 — cierre manual del docente (`CerrarActividad`, §3/§4/§5): cascada síncrona, no vía
Policy.** A diferencia de las Reglas 1 y 2, esta no espera la próxima pasada del job — el
docente quiere terminar la actividad ahora (ej. "la clase ya terminó"), no dentro de 1–5
minutos. El propio Use Case de `CerrarActividad`, después de guardar
`ActividadEvaluativaCerrada` (en confirmaciones separadas, no en una sola unidad de trabajo), consulta `evaluaciones_activas_por_actividad` para esa
actividad y emite `FinalizarEvaluacion(evaluacion_id)` para cada una — mismo efecto que la
Regla 2, disparado de forma inmediata y no periódica. La Regla 2 queda igual acotada a
`cerrada_manualmente = false` (arriba) para no pisar ni duplicar este camino.

**Idempotencia:** las tres reglas son seguras de re-ejecutar — si el job corre dos veces sobre
el mismo estado (ej. quedó a mitad de una pasada), el segundo intento sobre una `Evaluacion` que
ya cambió de estado por una pasada anterior (o por la cascada síncrona de la Regla 3) no tiene
efecto (los invariantes INV-AE-11/INV-AE-12 del propio aggregate `Evaluacion` lo protegen — el
Use Case que ejecuta cada comando emitido por la Policy sigue las mismas reglas que si lo
llamara un actor humano).

**Nota de implementación (`US-3.2.4`, confirmada con Víctor 2026-08-27) — dos decisiones que se
apartan de lo escrito arriba, documentadas en `docs/specs/inc3/US-3.2.4.md`:**
1. `evaluaciones_activas_por_actividad` **no** se implementó como tabla sincronizada en cada
   evento — se implementó como una query de lectura sobre la tabla `events` existente
   (`EvaluacionActivaQueryPort`/`SQLAlchemyEvaluacionActivaQueryRepository`), para no tocar los
   4 Use Case ya cerrados de `US-3.1.3` a `US-3.2.3` ni sumar una migración nueva. A esta escala
   el propio párrafo de arriba ya admite que "no justifica un mecanismo más fino que polling" —
   mismo criterio aplicado acá.
2. El disparador es un `asyncio.create_task` en el `lifespan` de `src/app.py` (cadencia 120s),
   no un job externo — el proyecto no tiene APScheduler/Celery.

Las Reglas 1, 2 y 3 (`SuspenderEvaluacion`/`FinalizarEvaluacion` con `actor="sistema"`, y la
cascada síncrona de `CerrarActividad`) están implementadas tal como se describen arriba —
Regla 3 en `US-3.3.2` (`CerrarActividadUseCase`). **Diferencia con lo modelado (`ACT-DI-02`):** si
una evaluación recibe una respuesta mientras se cierra, la cascada se corta con un 409; las que
faltaban siguen aceptando respuestas y volver a cerrar da 422. La Regla 2 no las recoge, porque
excluye las actividades cerradas a mano.

---

## 7. Integraciones con otros BC (vía puertos, sin imports directos)

Mismo patrón que `MateriaPort` (BC Identidad → BC Banco de Preguntas, `US-2.1.2`) — cada puerto
se define y consume dentro de `src/actividad_evaluativa/entities/ports/`, implementado por un
adapter in-process propio en `src/actividad_evaluativa/frameworks/adapters/`, contra la interfaz
`publico.py` del proveedor (`ADR-033`):

| Puerto (consumido, hacia otro BC) | Consumido por | Resuelve |
|---|---|---|
| `PreguntaConsultaPort` → BC Banco de Preguntas (`banco_preguntas.publico`) | `CrearActividadPeriodoAbierto` (INV-AE-01), `IniciarEvaluacion` (arma el set aleatorio, RF-12), `RegistrarRespuesta` (INV-AE-10) | Contar preguntas activas de la materia, samplear `cantidad_preguntas` al azar, consultar la respuesta correcta vigente |
| `MateriaConsultaPort` → BC Banco de Preguntas | `CrearActividadPeriodoAbierto` | Validar que `materia_id` existe |
| `EstudianteConsultaPort` → BC Identidad | `IniciarEvaluacion` | Validar que `estudiante_id` existe y tiene rol Estudiante |
| `ComisionConsultaPort` → BC Identidad | Sesión en vivo, creación de actividades y autorización del docente | Materia de la comisión, docentes asignados y si está cerrada |

El sampleo aleatorio de RF-12 se resuelve en el propio Use Case de `IniciarEvaluacion`
(`random.sample` sobre el resultado de `PreguntaConsultaPort`) — no requiere ensanchar el puerto
de Banco de Preguntas con un método de muestreo aleatorio, mismo criterio de "no ensanchar
puertos existentes" ya aplicado en `US-2.1.9`.

**Puerto propio, en la dirección inversa (agregado en Incremento 5, `US-5.1.1`):**
`NotificacionPort` lo define y posee este BC — no lo consume de otro, sino que otro BC
(Notificaciones) presta el servicio (`notificaciones.publico`) y el adaptador `NotificacionPortInProcess`,
de este BC, lo conecta, para que
`CrearActividadPeriodoAbiertoUseCase`/`CerrarActividadUseCase` disparen un email sin importar
`src.notificaciones` directamente. Detalle completo:
`docs/design/domain/BC-notificaciones-modelo.md` §5.

---

## 8. Hot spots — resueltos con Víctor (2026-08-25)

Estos puntos no estaban cubiertos literalmente por el texto de RF-11/RF-11b:

1. **¿`FinalizarEvaluacion` es siempre una acción explícita del estudiante, o el sistema
   finaliza automáticamente las evaluaciones que siguen `EnCurso`/`Suspendida` cuando
   `fecha_cierre` pasa?** Resuelto — ambas: el estudiante puede finalizar antes de responder
   todo, y el sistema finaliza automáticamente lo que quedó activo al llegar `fecha_cierre`
   (para que RF-13 quede disponible sin depender de que el estudiante vuelva a entrar).
   Mecanismo explícito: `VerificadorDeVencimientos`, Regla 2 (§6b).
2. **¿`ModificarPeriodoDisponibilidad` se permite después de que `fecha_cierre` ya pasó** (no
   solo "mientras está activa")? Resuelto — sí, en cualquier momento, **mientras la actividad no
   haya sido cerrada manualmente** (matiz agregado en el punto 5): no hay un estado "cerrada
   definitivamente" por el solo paso del tiempo que lo bloquee — cubre el escenario de RF-11b
   donde la caída del sistema duró hasta después del horario de cierre original. La única forma
   de llegar a un estado terminal que sí lo bloquea es la decisión deliberada del docente
   (`CerrarActividad`, INV-AE-04b).
3. **Nomenclatura:** este documento usa `Evaluacion` como término nuevo del lenguaje ubicuo
   (§2) — falta incorporarlo a `docs/architecture/03-bounded-contexts.md` §Actividad Evaluativa
   cuando se apruebe. `Respuesta` y `PreguntaAsignada` ya estaban en ese lenguaje ubicuo desde
   antes de este modelado — no se agregan, solo se les da estructura concreta (§5, punto 6).

4. **Suspensión de `Evaluacion` — manual y automática por inactividad (agregado a pedido de
   Víctor, ronda de revisión posterior a la primera aprobación pendiente):** el modelo original
   no tenía estado intermedio entre `EnCurso` y `Finalizada`. Se agrega `Suspendida` (§5),
   comandos `SuspenderEvaluacion`/`ReanudarEvaluacion` (§3, §4), invariantes INV-AE-11/12, y el
   mecanismo explícito que detecta la inactividad y dispara la suspensión automática:
   `VerificadorDeVencimientos`, Regla 1 (§6b) — mismo componente que ya resolvía el punto 1.
5. **Cierre manual de la actividad por el docente, como medida opcional (agregado a pedido de
   Víctor, tercera ronda de revisión):** comando `CerrarActividad` (§3/§4), evento
   `ActividadEvaluativaCerrada` — nombre ya establecido por `ADR-015` para el renombre de
   `SesionCerrada`, ahora sí modelado con su comando y sus invariantes. Resuelto: (a) finaliza en
   cascada las `Evaluacion` activas de inmediato, no espera la próxima pasada del
   `VerificadorDeVencimientos` (Regla 3, §6b); (b) es terminal — no admite reabrir con
   `ModificarPeriodoDisponibilidad` (INV-AE-04b), a diferencia de la expiración pasiva de
   `fecha_cierre` (punto 2).
6. **`Respuesta` es Entity, no Value Object (corrección a pedido de Víctor, cuarta ronda de
   revisión):** una versión previa de este documento anidaba "intentos" como Value Objects
   anónimos dentro de `PreguntaAsignada`. Corregido: `Respuesta` (término ya existente en el
   lenguaje ubicuo, punto 3) es una Entity con `id` propio — cada confirmación de una respuesta
   es un hecho único e irrepetible, no un valor transitorio dentro de otra estructura. Vive como
   colección de primer nivel `respuestas` directamente en `Evaluacion` (§5), no anidada bajo
   `PreguntaAsignada`. Efecto en cascada de este cambio: comando `RegistrarIntentoRespuesta`
   renombrado a `RegistrarRespuesta`, evento `IntentoRespuestaRegistrado` renombrado a
   `RespuestaRegistrada` — este último ya era el nombre fijado por `ADR-015` (columna "sin
   cambio" de su tabla de renombres), que la versión previa de este documento no había
   respetado.

**Pendiente de definir en la spec de implementación (no bloquea la aprobación del modelo):**
- **Duración del período de inactividad** (`UMBRAL_INACTIVIDAD`, §6b) que dispara
  `SuspenderEvaluacion` automático — ej. 15/30 minutos sin `RespuestaRegistrada` ni
  `EvaluacionReanudada`. Parámetro de configuración, no invariante de dominio.
- **Cadencia del job** del `VerificadorDeVencimientos` (§6b) — ej. cada 1–5 minutos, o chequeo
  perezoso al consultar.
- `ReanudarEvaluacion` es explícito (decisión ya tomada arriba) — la UX de US-3.0.2 debe cubrir
  la pantalla/estado de "evaluación suspendida, tocá para continuar" tanto para suspensión
  manual como automática.

---

## 9. Próximo paso

Modelo completo, sin hot spots abiertos (§8) — pasa a aprobación explícita de Víctor en el
comentario de cierre del Issue #137 (DoD tipo `Modelado`, `WORKFLOW-DESARROLLO.md` §2). Una vez
aprobado, es el input de las specs US-IEDD de las Iteraciones 1 a 3
(`docs/plans/inc3/inc3-candidatas.md`) y del prototipo UX de US-3.0.2 (Issue #138).

---
---

# Modo en vivo — `ActividadEvaluativaEnVivo` (RF-08, RF-09, RF-10)

> Modelado en conversación con Víctor, 2026-09-17 (Incremento 6, Issue
> [#379](https://github.com/vvalotto/cognion/issues/379), US-6.0.1). Primera ronda —
> pendiente de aprobación explícita en el comentario de cierre de ese Issue.
> Fuente adicional a la de §§1-9: `docs/rf/RF_v1.md` RF-08/RF-09/RF-10, `docs/rf/RNF_v1.md`
> Rendimiento Escenario 1 (≤100ms server-side, hasta 60 alumnos simultáneos),
> `docs/plans/inc6/inc6-candidatas.md` §Spike RF-10 (algoritmo de puntaje, ya cerrado con
> Víctor antes de este modelado).

## 10. Actores (extensión)

| Actor | Rol en el modo en vivo |
|---|---|
| Docente | Crea la sesión en vivo (materia, unidad temática/tema opcionales, cantidad de preguntas, tiempo límite por pregunta), la inicia cuando los estudiantes ya se unieron, controla el avance (cierra cada pregunta, avanza a la siguiente), la finaliza |
| Estudiante | Se une a la sesión desde su portal mientras está en espera (o durante la sesión, unión tardía), responde cada pregunta dentro del tiempo límite configurado |
| Sistema | Calcula el puntaje de cada respuesta y mantiene el ranking incremental al momento de cada respuesta — no hay disparo automático por tiempo equivalente al `VerificadorDeVencimientos` de §6b: el cierre de cada pregunta es siempre una acción del Docente (confirmado por `RNF_v1.md`, "Estímulo: El docente cierra una pregunta") |

## 11. Concepto central — mismo patrón de dos aggregates que el modo período abierto, por el mismo motivo agravado

El hot spot de §2 (un solo aggregate que acumula el estado de todos los estudiantes crece sin
límite y genera contención de stream) se agrava en modo en vivo: en período abierto los 30-60
estudiantes responden de forma asíncrona a lo largo de días; en modo en vivo, hasta 60
estudiantes pueden responder la **misma pregunta dentro de la misma ventana de segundos** —
la probabilidad de dos escrituras concurrentes sobre el mismo stream (y el consiguiente
conflicto de concurrencia optimista, `ADR-009`) es ordenes de magnitud mayor que en período
abierto. Mismo criterio de §2, aplicado con más razón:

1. **`ActividadEvaluativaEnVivo`** (dueño: Docente) — la sesión en sí: configuración, estado
   (`EnEspera | EnCurso | Finalizada`), progreso (pregunta actual). Un aggregate por sesión
   creada, un evento por cada acción del Docente (crear, iniciar, cerrar pregunta, avanzar,
   finalizar) — nunca un evento por respuesta de estudiante.
2. **`ParticipacionEnVivo`** (dueño: Estudiante) — la participación de un estudiante particular
   dentro de una sesión: cuándo se unió y sus respuestas. Un aggregate por
   `(sesion_id, estudiante_id)`, mismo criterio que `Evaluacion` en §2.

**El ranking en tiempo real (RF-09, RNF Rendimiento Escenario 1) no se calcula cargando los N
aggregates `ParticipacionEnVivo` de una sesión** — se sostiene con un read model
(`ranking_por_sesion`, §12) actualizado de forma síncrona en la misma transacción que cada
`RespuestaEnVivoRegistrada` (mismo patrón CQRS de §6, `ADR-002`). Esto es lo que hace viable el
presupuesto de ≤100ms server-side al cerrar una pregunta: el puntaje de cada respuesta ya se
calculó y ya está sumado al ranking en el momento en que se registró — cerrar la pregunta es
solo dejar de aceptar respuestas nuevas y **leer** un read model ya materializado, no agregar
sobre la marcha.

**Terminología nueva de este modelado** (a incorporar a `docs/architecture/03-bounded-contexts.md`
cuando se apruebe): `ParticipacionEnVivo`, `RespuestaEnVivo` (VO, no Entity — ver §13, a
diferencia de `Respuesta` en §5), `ranking_por_sesion`.

## 12. Línea de tiempo — Eventos de dominio (modo en vivo)

Orden narrativo, no técnico. 🟧 evento de dominio · 🟦 comando · 🟨 aggregate.

```
[Docente]
   |
🟦 CrearSesionEnVivo(comision_id, unidad_tematica?, tema?,
                      cantidad_preguntas, tiempo_limite_por_pregunta_segundos)
   — materia_id se resuelve internamente a partir de comision_id (ComisionConsultaPort)
   |
🟧 SesionEnVivoCreada          (fija el set de PreguntaAsignada al azar —         🟨 ActividadEvaluativaEnVivo
   |                            mismo criterio que EvaluacionIniciada, RF-12 —
   |                            estado: EnEspera)
   |
🟦 IniciarSesionEnVivo(sesion_id)             — cuando el Docente decide arrancar
   |
🟧 SesionEnVivoIniciada         (estado: EnCurso, pregunta_actual = 0,            🟨 ActividadEvaluativaEnVivo
   |                             se presenta el ENUNCIADO de la primera
   |                             pregunta — sin opciones todavía, §17
   |                             segunda ronda)
   |
   ┌─── se repite por cada pregunta del set ───────────────────────────────────┐
   |
🟦 MostrarOpcionesDeLaPregunta(sesion_id)      — Docente, decisión manual,
   |                                              agregado en la ronda de
   |                                              wireframing (`US-6.0.2`)
🟧 OpcionesEnVivoMostradas      (revela las 4 opciones + arranca el             🟨 ActividadEvaluativaEnVivo
   |                             temporizador — es el punto de referencia
   |                             real de `tiempo_respuesta`, no
   |                             SesionEnVivoIniciada/SiguientePreguntaPresentada)
   |
🟦 CerrarPreguntaActual(sesion_id)            — Docente, decisión manual
   |
🟧 PreguntaEnVivoCerrada        (dispara: histograma de respuestas              🟨 ActividadEvaluativaEnVivo
   |                             (`distribucion_por_pregunta`, §15) seguido,
   |                             tras unos segundos en el cliente de
   |                             proyección, del ranking —
   |                             `ranking_por_sesion`, §15 — RF-09)
   |
🟦 AvanzarSiguientePregunta(sesion_id)         — Docente, si quedan preguntas
   |                                              — omitido si era la última
🟧 SiguientePreguntaPresentada  (pregunta_actual += 1, mismo estado inicial      🟨 ActividadEvaluativaEnVivo
   |                             que SesionEnVivoIniciada: solo el enunciado,
   |                             opciones ocultas hasta el próximo
   |                             MostrarOpcionesDeLaPregunta)
   |
   └────────────────────────────────────────────────────────────────────────────┘
   |
🟦 FinalizarSesionEnVivo(sesion_id)            — Docente, en cualquier etapa (US-ADJ-58)
   |
🟧 SesionEnVivoFinalizada       (estado: Finalizada, ranking final)              🟨 ActividadEvaluativaEnVivo

   — o, si nunca se inició —
🟦 CancelarSesionEnVivo(sesion_id)             — Docente, solo EnEspera (US-ADJ-58)
   |
🟧 SesionEnVivoCancelada        (estado: Cancelada, terminal)                    🟨 ActividadEvaluativaEnVivo

[Estudiante]
   |
🟦 UnirseASesionEnVivo(sesion_id, estudiante_id)     — desde el portal, mientras
   |                                                    la sesión no esté Finalizada
🟧 EstudianteUnido              (crea ParticipacionEnVivo, o no-op si ya          🟨 ParticipacionEnVivo
   |                             existe — idempotente, INV-AEV-06)
   |
🟦 ResponderPreguntaEnVivo(sesion_id, estudiante_id, pregunta_id, respuesta)
   |
🟧 RespuestaEnVivoRegistrada    (tiempo_respuesta medido server-side desde        🟨 ParticipacionEnVivo
   |                             OpcionesEnVivoMostradas de esa pregunta —
   |                             no desde que se presentó el enunciado;
   |                             puntaje calculado ahora con la fórmula del
   |                             spike RF-10 — nunca lo envía el cliente;
   |                             actualiza ranking_por_sesion y
   |                             distribucion_por_pregunta en la misma
   |                             transacción, §15)
```

**Sin disparo automático por tiempo equivalente al `VerificadorDeVencimientos` de §6b.** El
`tiempo_limite_por_pregunta_segundos` (dato de la sesión, fijado en `CrearSesionEnVivo`, mismo
valor usado como `tiempo_límite_sesión` en la fórmula del spike RF-10) actúa como **corte de
aceptación de respuestas por estudiante**, contado desde `OpcionesEnVivoMostradas` —
`ResponderPreguntaEnVivo` se rechaza si `tiempo_respuesta > tiempo_limite_por_pregunta_segundos`
aunque el Docente todavía no haya emitido `CerrarPreguntaActual` (`TiempoAgotado`, INV-AEV-08).
**Tres momentos, los tres decisión manual del Docente** (confirmado por `RNF_v1.md` para el
cierre, y con Víctor en la ronda de wireframing para mostrar opciones y avanzar — no hay
ninguna Policy que dispare sola ningún paso de la dinámica en vivo, a diferencia de
`VerificadorDeVencimientos` en período abierto): presentar el enunciado, revelar las opciones
(arranca el timer), y cerrar la pregunta. El Docente controla el ritmo completo de la sesión.

## 13. Comandos → Eventos (modo en vivo)

| Comando | Actor | Aggregate | Evento(s) | Excepciones |
|---|---|---|---|---|
| `CrearSesionEnVivo(comision_id, unidad_tematica?, tema?, cantidad_preguntas, tiempo_limite_por_pregunta_segundos)` | Docente | `ActividadEvaluativaEnVivo` (crea) | `SesionEnVivoCreada` | `ComisionNoExiste`, `PreguntasInsuficientes` (INV-AEV-01), `TiempoLimiteInvalido` (INV-AEV-02, > 0) |
| `IniciarSesionEnVivo(sesion_id)` | Docente | `ActividadEvaluativaEnVivo` (inicia) | `SesionEnVivoIniciada` | `SesionNoExiste`, `SesionYaIniciada`, `SesionYaCancelada`, `SinParticipantes` (INV-AEV-11, `US-ADJ-58`) |
| `CancelarSesionEnVivo(sesion_id)` | Docente | `ActividadEvaluativaEnVivo` (cancela) | `SesionEnVivoCancelada` | `SesionNoExiste`, `SesionYaIniciada`, `SesionYaCancelada` (INV-AEV-10, `US-ADJ-58`) |
| `MostrarOpcionesDeLaPregunta(sesion_id)` | Docente | `ActividadEvaluativaEnVivo` (revela opciones, arranca el timer) | `OpcionesEnVivoMostradas` | `SesionNoExiste`, `SesionNoEnCurso`, `OpcionesYaMostradas` |
| `CerrarPreguntaActual(sesion_id)` | Docente | `ActividadEvaluativaEnVivo` (avanza estado interno) | `PreguntaEnVivoCerrada` | `SesionNoExiste`, `SesionNoEnCurso`, `OpcionesNoMostradasTodavia` (INV-AEV-09), `PreguntaYaCerrada` |
| `AvanzarSiguientePregunta(sesion_id)` | Docente | `ActividadEvaluativaEnVivo` (avanza `pregunta_actual`) | `SiguientePreguntaPresentada` | `SesionNoExiste`, `PreguntaActualNoCerrada` (INV-AEV-03), `NoQuedanPreguntas` |
| `FinalizarSesionEnVivo(sesion_id)` | Docente | `ActividadEvaluativaEnVivo` (finaliza) | `SesionEnVivoFinalizada` | `SesionNoExiste`, `SesionYaFinalizada`, `SesionNoEnCurso` — desde `US-ADJ-58` ya no `PreguntaActualNoCerrada` (INV-AEV-03 modificado) |
| `UnirseASesionEnVivo(sesion_id, estudiante_id)` | Estudiante | `ParticipacionEnVivo` (crea, o no-op si ya existe — idempotente) | `EstudianteUnido` | `SesionNoExiste`, `SesionYaFinalizada` |
| `ResponderPreguntaEnVivo(sesion_id, estudiante_id, pregunta_id, respuesta)` | Estudiante | `ParticipacionEnVivo` (agrega una `RespuestaEnVivo`) | `RespuestaEnVivoRegistrada` | `ParticipacionNoExiste` (no se unió), `PreguntaNoActual`, `OpcionesNoMostradasTodavia` (INV-AEV-09 — no se puede responder antes de que el Docente las revele), `PreguntaYaCerrada`, `TiempoAgotado` (INV-AEV-08, medido desde `OpcionesEnVivoMostradas`), `RespuestaYaRegistrada` (INV-AEV-07, un solo intento) |

**Resultado devuelto por `ResponderPreguntaEnVivo` (tercera ronda de wireframing, `US-6.0.2`,
2026-09-17):** el propio Use Case responde de forma síncrona con `es_correcta`, `puntaje`
(de esta pregunta) y `puntaje_acumulado` (leído de `ranking_por_sesion` para ese estudiante,
ya actualizado en la misma transacción, §15) — **no requiere esperar `PreguntaEnVivoCerrada`
ni un mensaje de WebSocket aparte**: es la respuesta directa (HTTP o ack de WS, según lo que
defina la Iteración 1) al propio comando del Estudiante, no un broadcast al canal `sesion_id`.
Es lo que sostiene el feedback personal inmediato de `#est-resultado-pregunta`, sin ranking —
el ranking completo de todos los estudiantes sigue reservado para `PreguntaEnVivoCerrada`
(broadcast, §16) y `SesionEnVivoFinalizada`.

**Query — sin comando ni evento de dominio:**

| Query | Actor | Fuente | Resultado |
|---|---|---|---|
| `ObtenerRankingDeSesion(sesion_id)` | Docente (proyección, tras cada pregunta), Estudiante (recién al finalizar la sesión, §17 punto 10) | read model `ranking_por_sesion` | Puntaje acumulado por estudiante, ordenado descendente — lo que se transmite por WebSocket tras `PreguntaEnVivoCerrada` (Docente/proyección, RF-09) y tras `SesionEnVivoFinalizada` (Estudiante) |
| `ListarParticipantesDeSesion(sesion_id)` | Docente | read model `participantes_por_sesion` | Estudiantes unidos, para la sala de espera antes de `IniciarSesionEnVivo` |
| `ObtenerDistribucionDeRespuestas(sesion_id)` | Docente (proyección) | read model `distribucion_por_pregunta` (§15) | Cantidad de respuestas por opción de la pregunta recién cerrada — histograma que se transmite junto con el ranking tras `PreguntaEnVivoCerrada` (agregado en `US-6.0.2`) |

## 14. Aggregates (modo en vivo)

### `ActividadEvaluativaEnVivo` (Aggregate Root)

| Atributo | Tipo | Notas |
|---|---|---|
| `id` | UUID | |
| `comision_id` | referencia a `Comision` (BC Identidad) | **única y obligatoria** — corrección de la ronda anterior (que tenía `comisiones_ids` opcional/múltiple, igual que período abierto). Confirmado con Víctor: la sesión en vivo se crea entrando primero a una Comisión puntual (pantalla `ComisionDetalleDocente.tsx`, ya existente), nunca desde la Materia en general — no hay "todas las Comisiones" para este modo |
| `materia_id` | referencia a `Materia` (BC Banco de Preguntas) | **resuelta internamente** a partir de `comision_id` (puerto `ComisionConsultaPort` nuevo, Actividad Evaluativa → Identidad, dirección inversa de `MateriaConsultaPort` — mismo patrón que el puerto homónimo ya existente en Banco de Preguntas/Analytics/Notificaciones), no un parámetro que el Docente elige. Una vez resuelta, `MateriaConsultaPort`/`PreguntaConsultaPort` (§7) se usan igual que en período abierto |
| `unidad_tematica` / `tema` | string \| null | mismo criterio que `ActividadEvaluativaPeriodoAbierto` (§5) — filtros opcionales combinables del set aleatorio |
| `preguntas` | lista de `PreguntaAsignada` (VO, mismo tipo que §5) | fijada por completo en `SesionEnVivoCreada` — inmutable en cantidad y orden, RF-08 ("todos reciben el mismo set") |
| `tiempo_limite_por_pregunta_segundos` | int | fijo para toda la sesión (spike RF-10) — inmutable después de creada |
| `estado` | `EnEspera \| EnCurso \| Finalizada \| Cancelada` | `Cancelada` (`US-ADJ-58`): terminal, solo desde `EnEspera`; no aparece en los listados de sesiones activas ni la cuenta Analytics como sesión jugada |
| `pregunta_actual_indice` | int \| null | `null` en `EnEspera`; posición dentro de `preguntas` mientras `EnCurso` |
| `opciones_mostradas` | bool | `false` al presentar cada pregunta (`SesionEnVivoIniciada`/`SiguientePreguntaPresentada`); `true` tras `MostrarOpcionesDeLaPregunta` (INV-AEV-09) — agregado en la ronda de wireframing (`US-6.0.2`) |
| `pregunta_actual_cerrada` | bool | controla `AvanzarSiguientePregunta` (INV-AEV-03) |

**Invariantes:**
- **INV-AEV-01:** `cantidad_preguntas` ≤ cantidad de `PreguntaPlantilla` activas que matchean
  `materia_id`/`unidad_tematica`/`tema` al momento de crear la sesión — mismo criterio que
  INV-AE-01.
- **INV-AEV-02:** `tiempo_limite_por_pregunta_segundos` > 0.
- **INV-AEV-03:** `AvanzarSiguientePregunta` requiere `pregunta_actual_cerrada = true` — no
  se puede pasar a la siguiente pregunta con la actual todavía abierta a respuestas.
  **Modificado por `US-ADJ-58` (2026-09-27):** `FinalizarSesionEnVivo` ya no lo exige — el
  Docente termina la sesión en cualquier etapa. Una pregunta abierta al finalizar queda sin
  cerrar (no se emite `PreguntaEnVivoCerrada`, no hay histograma) y las respuestas que ya
  recibió cuentan para el ranking, que se actualiza al responder, no al cerrar.
- **INV-AEV-09:** `ResponderPreguntaEnVivo` y `CerrarPreguntaActual` requieren
  `opciones_mostradas = true` de la pregunta actual — no se puede responder ni cerrar una
  pregunta cuyas opciones el Docente todavía no reveló (`OpcionesNoMostradasTodavia`).
  `MostrarOpcionesDeLaPregunta` sobre una pregunta que ya las tiene mostradas se rechaza
  (`OpcionesYaMostradas`, no reemite el evento) — mismo criterio de no-op silencioso que
  `PreguntaYaCerrada`.

- **INV-AEV-10 (`US-ADJ-58`):** `CancelarSesionEnVivo` solo en `EnEspera` — una sesión
  iniciada se termina con `FinalizarSesionEnVivo` (`SesionYaIniciada`); una ya cancelada no se
  cancela de nuevo (`SesionYaCancelada`). Una sesión `Cancelada` rechaza unirse e iniciar con
  `SesionYaCancelada`.
- **INV-AEV-11 (`US-ADJ-58`):** `IniciarSesionEnVivo` requiere al menos una
  `ParticipacionEnVivo` (`SinParticipantes`). Lo valida el Use Case, no el aggregate: las
  participaciones viven en `ParticipacionEnVivo` y se consultan por
  `ParticipantesSesionQueryPort` — mismo criterio que INV-AEV-01. Reemplaza el "no exige
  participantes" de `US-6.1.4`, decidido en la revisión manual de 2026-09-26.

**Sin estado propio de las participaciones de los estudiantes** — mismo criterio que §5, el
aggregate no crece con la cantidad de alumnos ni de respuestas.

### `ParticipacionEnVivo` (Aggregate Root)

| Atributo | Tipo | Notas |
|---|---|---|
| `id` | UUID | |
| `sesion_id` | referencia a `ActividadEvaluativaEnVivo` | |
| `estudiante_id` | referencia a `Usuario` (BC Identidad) | vía `EstudianteConsultaPort`, ya existente (§7) |
| `unido_en` | datetime | |
| `respuestas` | colección de `RespuestaEnVivo` (Value Object — ver nota) | a lo sumo una por `pregunta_id` (INV-AEV-07) |

**Invariantes:**
- **INV-AEV-06:** a lo sumo una `ParticipacionEnVivo` por `(sesion_id, estudiante_id)` —
  `UnirseASesionEnVivo` es idempotente si ya existe (mismo patrón que INV-AE-06).
- **INV-AEV-07:** a lo sumo una `RespuestaEnVivo` por `pregunta_id` — a diferencia de
  `Evaluacion` (INV-AE-08, permite reintentos configurables), el modo en vivo es de **un solo
  intento por pregunta** (estilo Kahoot, ver hot spot 3 más abajo).
- **INV-AEV-08:** `ResponderPreguntaEnVivo` se rechaza con `TiempoAgotado` si
  `tiempo_respuesta` (server-side, medido contra `OpcionesEnVivoMostradas` de esa pregunta —
  no contra `SiguientePreguntaPresentada`/`SesionEnVivoIniciada`, corregido en la ronda de
  wireframing, `US-6.0.2`) supera `tiempo_limite_por_pregunta_segundos` de la sesión —
  independiente de si el Docente ya cerró la pregunta o no (§12).

**`RespuestaEnVivo` es Value Object, no Entity — a diferencia de `Respuesta` (§5, §8 punto 6).**
Diferencia deliberada: en el modo en vivo hay **un solo intento por pregunta** (INV-AEV-07), no
hace falta distinguir "la más reciente entre varias" — no hay ambigüedad que resolver con una
identidad propia. Si más adelante se permitiera más de un intento en vivo, este VO debería
revisarse hacia Entity, mismo razonamiento que ya está documentado en §8 punto 6.

| Atributo (`RespuestaEnVivo`) | Tipo | Notas |
|---|---|---|
| `pregunta_id` | referencia a `PreguntaPlantilla` | debe ser la pregunta actual de la sesión al momento de responder |
| `contenido` | según tipo de pregunta | mismo shape que `Respuesta` (§5) |
| `es_correcta` | bool | calculada al registrar, mismo criterio que INV-AE-10 |
| `tiempo_respuesta_segundos` | float | medido server-side (§12) — insumo de `FactorTiempo` |
| `puntaje` | int | calculado con la fórmula del spike RF-10 al momento de registrar — inmutable después |

## 15. Extensión del event store y de los read models

Misma tabla `events` de §6 (JSONB, PostgreSQL, `ADR-004`) — se agregan dos valores nuevos de
`aggregate_type`: `"ActividadEvaluativaEnVivo"` y `"ParticipacionEnVivo"`. Mismo mecanismo de
Unit of Work por Use Case (`ADR-009`) y de concurrencia optimista por `sequence_number` que en
§6 — acá es el que evita que un doble submit de `ResponderPreguntaEnVivo` (reconexión con
reintento de red, mismo caso que `RespuestaRegistrada` en §6) duplique una `RespuestaEnVivo`.

**Read models nuevos (CQRS, actualizados síncronamente en la misma transacción del evento):**
- `ranking_por_sesion` — `(sesion_id, estudiante_id, puntaje_acumulado, ultima_actualizacion)`.
  Se incrementa con cada `RespuestaEnVivoRegistrada` (§11) — es lo que sostiene el presupuesto
  de ≤100ms al cerrar una pregunta (`RNF_v1.md`), y lo que se transmite por WebSocket.
- `participantes_por_sesion` — `(sesion_id, estudiante_id, unido_en)`. **No es una tabla:** se
  deriva de los eventos `EstudianteUnido`. Sostiene la sala de espera del Docente antes de
  `IniciarSesionEnVivo` y la validación de unión tardía.
- `distribucion_por_pregunta` — `(sesion_id, pregunta_id, opcion, cantidad)`. **Agregado en la
  ronda de wireframing con Víctor, 2026-09-17** (`US-6.0.2`): cuántos estudiantes eligieron
  cada opción de la pregunta actual — sostiene el histograma de respuestas que ve la
  proyección al cerrar la pregunta (`docs/design/ux/wireframes-actividad-evaluativa-en-vivo.md`
  §2.4). Se incrementa con cada `RespuestaEnVivoRegistrada`, mismo patrón síncrono que
  `ranking_por_sesion` — el histograma también entra en el presupuesto de ≤100ms al cerrar,
  por lo que no puede depender de una agregación calculada recién en ese momento.
  Deliberadamente no expuesto mientras la pregunta sigue abierta (solo el conteo total lo está,
  §16) — evita el efecto "todos eligen lo que ya va ganando" antes de que todos respondieron.

## 16. Capa de tiempo real (WebSockets) — alcance de este modelado

Este documento fija el **contrato de eventos que la capa de `frameworks/` debe transmitir**, no
su diseño técnico (eso es alcance de la Iteración 1, "infraestructura WebSockets",
`docs/plans/inc6/inc6-candidatas.md`). Cada evento de dominio de §12 que afecta lo que ven los
participantes dispara un mensaje broadcast por canal `sesion_id` inmediatamente después de
persistirse (mismo patrón que un outbox, sin tabla de outbox propia a esta escala — 30-60
conexiones concurrentes, mismo criterio de "no sobre-diseñar para el volumen real" ya aplicado
en `VerificadorDeVencimientos`, §6b):

| Evento de dominio | Mensaje transmitido | A quién |
|---|---|---|
| `SesionEnVivoIniciada` / `SiguientePreguntaPresentada` | Solo el **enunciado** de la pregunta actual — sin opciones todavía (§17, segunda ronda) | Todos los conectados al canal `sesion_id` |
| `OpcionesEnVivoMostradas` | Las 4 opciones (texto, con color sólido de fondo por opción — sin ícono, ver wireframes §1.1) — sin indicar la correcta; arranca el temporizador visible; conteo total de respuestas recibidas, actualizado en vivo a medida que llegan (sin desglose por opción, §15) | Todos los conectados |
| `PreguntaEnVivoCerrada` | Un único payload con la respuesta correcta + `distribucion_por_pregunta` (histograma, §15) + `ranking_por_sesion` (§15) — **la secuencia histograma → ranking es puramente de presentación**: el cliente de proyección muestra primero el histograma y, tras unos segundos (temporizador local, sin round-trip al servidor — confirmado con Víctor, no es un comando de dominio nuevo), pasa solo a la vista de ranking con los mismos datos ya recibidos | Todos los conectados |
| `SesionEnVivoFinalizada` | Ranking final | Todos los conectados |
| `SesionEnVivoCancelada` | `{"tipo": "sesion_cancelada"}`, sin datos (`US-ADJ-58`) | Todos los conectados (en la práctica, los Estudiantes en la sala de espera) |
| `EstudianteUnido` | Conteo/lista de participantes actualizada | Docente (vista de sala de espera) |

**Nota de UX (`US-6.0.2`, 2026-09-17, segunda ronda con Víctor):** la presentación de cada
pregunta en la proyección queda en **dos pasos manuales del Docente**, no uno: primero el
enunciado solo (`SesionEnVivoIniciada`/`SiguientePreguntaPresentada`), después
`MostrarOpcionesDeLaPregunta` revela las 4 opciones y recién ahí arranca el temporizador — la
primera ronda de este documento asumía que las opciones aparecían junto con el enunciado. Las
opciones se muestran como **cajas de color sólido** (rojo/azul/amarillo/verde, texto de la
opción dentro de la caja), **sin ícono de forma** — corrige la primera ronda, que proponía una
marca `▲◆●■` combinada con color.

**Nota de UX (tercera ronda con Víctor, mismo día) — corrige el alcance de la nota anterior:**
el color sólido por opción **no es exclusivo de la proyección** — el dispositivo del Estudiante
también lo usa, en tarjetas grandes táctiles (`.tap-card`, mismos 4 colores que
`OpcionesEnVivoMostradas`), pensadas para tocar con el pulgar en un celular. Cambia además la
interacción: **tocar la tarjeta dispara `ResponderPreguntaEnVivo` de inmediato**, sin un paso
de selección + confirmación separado — el comando en sí no cambia de forma (mismos
parámetros), solo el gesto de UI que lo invoca. Coherente con INV-AEV-07 (un solo intento): no
hace falta un paso de confirmación cuando no hay nada que reconsiderar antes de responder.

**Autorización del canal (`US-12.1.1`, 2026-11-16).** Una conexión al canal `sesion_id` se acepta solo si el usuario pertenece a la comisión de la sesión: el Docente asignado a ella, un Estudiante de ella (aunque todavía no se haya unido) o un Administrador. Cualquier otro caso, incluida una sesión inexistente, se cierra con `1008`. **Autorización HTTP (`US-12.1.2`, 2026-11-16).** La misma regla se exige en `unirse`, `GET /{id}` y `GET /{id}/ranking`: quien no pertenece a la comisión recibe 403 y una sesión inexistente, 404. Un Estudiante sin comisión en Identidad queda fuera (403).

## 17. Hot spots — resueltos con Víctor (2026-09-17), única ronda

1. **Sala de espera (`EnEspera`) antes de iniciar — confirmado.** El Docente crea la sesión
   (fija el set de preguntas), los estudiantes se van uniendo mientras está en espera, y recién
   cuando el Docente decide `IniciarSesionEnVivo` arranca la primera pregunta — mismo flujo que
   Kahoot real. Descartado: crear = iniciar directo, sin estado intermedio.
2. **Unión tardía — confirmado, permitida.** Un estudiante puede unirse
   (`UnirseASesionEnVivo`) en cualquier momento mientras la sesión no esté `Finalizada` —
   incluso ya `EnCurso`, en cuyo caso participa recién desde la pregunta en la que se unió (las
   anteriores quedan sin `RespuestaEnVivo` para él, puntaje 0 en esas). Descartado: restringir
   la unión a la sala de espera únicamente — cubre al alumno que llega tarde a clase.
3. **Un solo intento por pregunta (INV-AEV-07) — confirmado.** Estilo Kahoot estándar, sin
   `cantidad_intentos_permitidos` equivalente al de `ActividadEvaluativaPeriodoAbierto`. RF-08 a
   RF-10 no mencionan reintentos en modo en vivo, a diferencia de RF-11 que sí los define
   explícitamente para período abierto.
4. **Avance de pregunta en dos pasos (`CerrarPreguntaActual` + `AvanzarSiguientePregunta`) —
   confirmado.** Le da al Docente una pausa deliberada entre mostrar el ranking/respuesta
   correcta de una pregunta y arrancar la siguiente, para comentarla en el aula — mismo ritmo
   que Kahoot real ("Next"). Descartado: un único comando `CerrarYAvanzar` sin esa pausa.
5. **`RespuestaEnVivo` como Value Object, no Entity (§14) — se mantiene.** Consecuencia directa
   del punto 3 (un solo intento, confirmado) — sin ambigüedad de "cuál es la vigente" que
   resolver con identidad propia, a diferencia de `Respuesta` (§8 punto 6).
6. **Terminología a incorporar al lenguaje ubicuo** (`docs/architecture/03-bounded-contexts.md`
   §Actividad Evaluativa), pendiente como tarea de actualización documental, no como decisión
   abierta: `ParticipacionEnVivo`, `RespuestaEnVivo`, `ranking_por_sesion` — mismo criterio que
   §8 punto 3.

**Segunda ronda (2026-09-17, durante el wireframing de `US-6.0.2`) — dos correcciones a la
primera ronda, ambas con impacto en el modelo, no solo en la UI:**

7. **Mostrar opciones es un paso manual separado, no simultáneo con presentar la pregunta —
   confirmado.** La primera ronda asumía que `SesionEnVivoIniciada`/`SiguientePreguntaPresentada`
   ya traían las opciones. Corregido: nuevo comando `MostrarOpcionesDeLaPregunta` (§12, §13),
   nuevo campo `opciones_mostradas` e invariante INV-AEV-09 (§14) — el Docente decide cuándo
   arranca el timer, después de leer el enunciado en voz alta si quiere. Consecuencia en
   cascada: el punto de referencia de `tiempo_respuesta` (INV-AEV-08) pasa de
   `SesionEnVivoIniciada`/`SiguientePreguntaPresentada` a `OpcionesEnVivoMostradas` — la
   fórmula del spike RF-10 no cambia, solo el evento contra el que se mide.
8. **Opciones en color sólido, sin ícono de forma — confirmado.** La primera ronda proponía
   una marca `▲◆●■` combinada con color (§1 de los wireframes, versión anterior). Corregido:
   cada caja de opción es un color sólido (rojo/azul/amarillo/verde) con el texto completo
   dentro — sin ícono aparte.

**Tercera ronda (2026-09-17, mismo día) — una corrección más, sobre el alcance del punto 8:**

9. **El color sólido se comparte entre proyección y celular del Estudiante — corrige el punto
   8.** La segunda ronda había acotado el color a "solo proyección" ("todo es para el
   docente"). Corregido: la pantalla de responder (`#est-pregunta`) pasa a 4 tarjetas grandes
   táctiles (`.tap-card`), mismos 4 colores que la proyección, pensadas para tocar con el
   pulgar. Además, **tocar la tarjeta responde al instante** — sin paso de selección +
   confirmación separado, coherente con INV-AEV-07 (un solo intento). El comando
   `ResponderPreguntaEnVivo` no cambia de forma, solo el gesto de UI que lo dispara.
10. **Feedback personal inmediato, sin ranking — el ranking queda reservado para el final de
    la sesión.** Confirmado con Víctor: tras responder, el Estudiante ve al instante si acertó
    y cuántos puntos lleva acumulados (`puntaje_acumulado`, propio, ver nota debajo de la
    tabla de §13) — pero **no** el ranking de la sesión (posiciones de sus compañeros). El
    ranking completo (`ObtenerRankingDeSesion`) solo se le muestra al Estudiante en
    `SesionEnVivoFinalizada` (resultado final), nunca pregunta por pregunta — a diferencia de
    la proyección, que sí lo muestra tras cada `PreguntaEnVivoCerrada` (RF-09, para el aula
    completa). Elimina la pantalla intermedia `#est-esperando` ("esperando cierre") de las
    rondas anteriores: como el resultado personal no depende de que el Docente cierre la
    pregunta, no hay nada que esperar.
11. **La sesión en vivo se crea desde una Comisión puntual, no desde la Materia — corrige una
    primera respuesta de esta misma ronda que había propuesto `comisiones_ids` opcional/
    múltiple (mismo campo que período abierto).** Confirmado con Víctor: a diferencia de
    `ActividadEvaluativaPeriodoAbierto` (que sí admite "todas las Comisiones de la Materia"
    como default razonable para un examen asíncrono), una sesión en vivo se da en el momento,
    en la clase de una Comisión concreta — no tiene sentido "todas" como opción. El campo pasa
    a `comision_id` **única y obligatoria** (§14), resuelta por el contexto de navegación
    (igual que `materia_id` ya es implícito en "Nueva actividad" hoy), y `materia_id` se
    deriva de ahí vía un puerto nuevo, `ComisionConsultaPort` (Actividad Evaluativa →
    Identidad) — mismo patrón que el puerto homónimo ya existente en Banco de
    Preguntas/Analytics/Notificaciones, dirección inversa de `MateriaConsultaPort`.
    **Punto de entrada confirmado en la UI:** el Docente entra al detalle de una Comisión
    puntual (`ComisionDetalleDocente.tsx`, pantalla ya existente y aprobada) y ahí aparece
    "+ Nueva sesión en vivo" — no hay cambio en la pantalla "Actividades" (que sigue siendo
    exclusivamente el listado de período abierto, sin un botón nuevo). Para el Estudiante, las
    sesiones en vivo de su propia Comisión aparecen junto a las actividades de período abierto
    que ya ve, en la misma pantalla — un solo lugar donde mirar.

**Pendiente de definir en la spec de implementación (no bloquea la aprobación del modelo):**
- Formato exacto del canal WebSocket por `sesion_id` (§16) — protocolo de mensajes, manejo de
  reconexión de un cliente ya unido (no debería perder su `ParticipacionEnVivo`, solo re-
  suscribirse al canal).
- Valor por defecto sugerido (no impuesto) de `tiempo_limite_por_pregunta_segundos` en la UI de
  creación de sesión — el spike RF-10 ya cerró que el campo es obligatorio sin default a nivel
  de dominio (`docs/plans/inc6/inc6-candidatas.md`).

## 18. Eliminar una actividad que nadie inició (`US-MF-02`, 2026-12-05)

| Comando | Actor | Aggregate | Evento | Rechazos |
|---|---|---|---|---|
| `EliminarActividad(actividad_id, avisar_estudiantes)` | Docente | `ActividadEvaluativaPeriodoAbierto` | `ActividadEvaluativaEliminada` | `ActividadNoExiste`, `DocenteNoAutorizado`, `ActividadConEvaluaciones` |
| `EliminarSesionEnVivo(sesion_id)` | Docente | `ActividadEvaluativaEnVivo` | `SesionEnVivoEliminada` | `SesionNoExiste`, `ComisionNoAutorizada`, `SesionYaIniciada` |

- Una actividad o sesión **eliminada no existe**: `reconstruir` la rechaza y los lectores que recorren muchos
  streams la omiten. No hay restaurar ni se borran eventos.
- Se elimina un período abierto sin ninguna `Evaluacion`, en cualquier estado, y una sesión `EnEspera` o
  `Cancelada`. Cancelar y eliminar son acciones distintas.
- `ActividadEvaluativaEliminada` avisa por correo solo si se pidió y la actividad no está cerrada ni vencida.
  `SesionEnVivoEliminada` difunde `sesion_cancelada` a la sala.
- Aceptado: si un estudiante inicia en el mismo instante en que se elimina un período abierto, queda una
  evaluación sin efecto.

## 19. Constancia de una evaluación en PDF (`US-MF-03`, 2026-12-06)

Es una consulta: no hay comandos ni eventos nuevos y no se guarda nada.

- La **constancia** es un valor con todo el texto ya resuelto; `ConstanciaPdfPort` solo lo dibuja. Se arma a partir
  de `RevisionEvaluacion`, que ahora trae `actividad_id`, `estudiante_id` y `finalizada_en` (la hora del evento
  `EvaluacionFinalizada`, sea por el estudiante o por vencimiento) y, por pregunta, `texto_propio` y
  `texto_correcto`.
- Quien escribe una respuesta como texto es **Banco de Preguntas** (`regla.texto_de_respuesta`); este contexto no
  nombra las claves del contenido (`DM-05`).
- Solo se exporta una evaluación finalizada y del estudiante que la pide; las demás reglas (la respuesta
  correcta solo si falló) son las de la revisión.
- Las horas van en UTC-3 con desplazamiento fijo. Faltantes (materia, estudiante, horario): se imprime «—».

## 20. Estudiantes con varias inscripciones (`US-13.1.2`, `ADR-042`, 2026-12-16)

Este contexto ya no pregunta por «la comisión del estudiante». `EstudianteConsultaPort.inscripciones`
devuelve `InscripcionesDelEstudiante`, un objeto de valor que concentra las reglas:

| Pregunta | Regla |
|---|---|
| ¿Ve la actividad o la sesión? | Tiene una inscripción **activa** en alguna de sus comisiones |
| ¿Puede empezarla? | Además, alguna de esas comisiones está **abierta** |
| ¿Puede retomarla? | La había empezado y **estuvo** inscripto en alguna de sus comisiones, aunque después la haya dejado |
| ¿Qué comisión imprime la constancia? | Entre las de la actividad: activa antes que de baja, abierta antes que cerrada |

El docente abre la revisión de una evaluación si está asignado a una comisión de la actividad en la
que el estudiante tiene o tuvo inscripción. El intento sigue siendo uno por actividad: cambiar de
comisión no habilita otro.

## 20. Próximo paso

**Ampliación de `US-ADJ-58` (`Incremento 6-ADJ`, 2026-09-27):** comando `CancelarSesionEnVivo`, evento
`SesionEnVivoCancelada`, estado `Cancelada`, INV-AEV-10 e INV-AEV-11 nuevos e INV-AEV-03
modificado (§§12-14, §16). Decisiones de Víctor: estado propio (no `Finalizada` con marca),
sin cancelar una sesión `EnCurso`, sin email a los Estudiantes, y al finalizar con la pregunta
abierta esta no se cierra.

Modelo completo, sin hot spots abiertos (§17, resueltos en una única ronda) — aprobado por
Víctor 2026-09-17 en el comentario de cierre del Issue
[#379](https://github.com/vvalotto/cognion/issues/379). Es el input de las specs US-IEDD de
las Iteraciones 1 y 2 (`docs/plans/inc6/inc6-candidatas.md`) y del prototipo UX de US-6.0.2.

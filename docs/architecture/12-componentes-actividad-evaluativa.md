# 12 Componentes — Actividad Evaluativa (C4 nivel 3)

> Vista contrastada con el código de la versión `1.0.0` (Incremento 10.1, Fase 2). Plantilla: `_plantilla-vista.md`. Corregida contra `78b9179` en la revisión técnica del 2026-12-08.

## Propósito
Mostrar cómo está armado por dentro el BC central de Cognión: el ciclo de vida de las actividades evaluativas, el event store y el tiempo real.

## Interesados
**Mantenedor** (dónde tocar una regla de la actividad, el ranking o el canal en vivo) y **materia** (ejemplo de Event Sourcing con CQRS en un monolito modular).

## Para leer esta vista
Es el **Core Domain**. Sus agregados no se guardan como filas: se reconstruyen desde **eventos** en una tabla `events` que solo se agrega (`ADR-002`). Para consultas rápidas hay **read models** (`ranking_por_sesion`, `distribucion_por_pregunta`) que se actualizan en la misma transacción que el evento. Hay dos modalidades: **período abierto** y **en vivo**.

## Alcance
Estructura interna, API pública, event store y tiempo real. El modelo de dominio (eventos, invariantes, secuencias) está en `docs/design/domain/BC-actividad-evaluativa-modelo.md`; las tablas, en `24c-modelo-datos-actividad-evaluativa.md`.

## Fuentes
`src/actividad_evaluativa/`, `ADR-002`, `005`, `006`, `015`, `026`, `pyproject.toml` (`[tool.importlinter]`), `docs/design/domain/BC-actividad-evaluativa-modelo.md`.

## Diagrama
```mermaid
flowchart TB
    subgraph fw["frameworks"]
        r["Routers
        /actividades · /evaluaciones
        /sesiones-en-vivo"]
        ws["websockets/
        ConnectionManager
        WebSocketCanalTiempoReal"]
        es["event_store/
        SQLAlchemyEventStore"]
        qr["repositories/
        consultas y proyecciones"]
        ad["adapters/
        otros BC y PDF"]
        db["db/models.py
        events · ranking_por_sesion
        distribucion_por_pregunta"]
    end
    subgraph ia["interface_adapters"]
        ctl["controllers (14)
        presenters"]
    end
    subgraph uc["use_cases (36)"]
        u["período abierto · evaluación
        sesión en vivo · ranking
        verificar_vencimientos"]
    end
    subgraph en["entities"]
        e["ActividadEvaluativaPeriodoAbierto
        Evaluacion
        ActividadEvaluativaEnVivo
        ParticipacionEnVivo"]
        p["ports/ (15)"]
    end
    banco["Banco de Preguntas"]
    idn["Identidad"]
    notif["Notificaciones"]
    an["Analytics (lee events)"]

    r --> ctl --> u --> p
    u --> e
    es -. implementa .-> p
    ws -. implementa .-> p
    qr -. implementa .-> p
    es --> db
    qr --> db
    ad -. implementa .-> p
    ad --> banco
    ad --> idn
    ad --> notif
    an -. lee .-> db
    cliente["Navegadores"] -->|"WebSocket /canal"| ws
    cliente -->|"REST"| r
```

## Elementos

| Capa | Elemento | Responsabilidad |
|---|---|---|
| entities | `ActividadEvaluativaPeriodoAbierto` | Actividad con apertura y cierre; se puede modificar el período y el título, y cerrar |
| entities | `Evaluacion` (+ `PreguntaAsignada`, `RevisionEvaluacion`), `constancia`, `nombre_de_archivo` (`US-MF-03`) | Intento de un estudiante: iniciar, responder, suspender, reanudar, finalizar y revisar |
| entities | `ActividadEvaluativaEnVivo`, `ParticipacionEnVivo`, `puntaje_en_vivo` | Sesión conducida por el docente, participantes, respuestas y puntaje (RF-10) |
| entities | `ConduccionDePregunta` | Iniciar, avanzar, mostrar las opciones y cerrar la pregunta actual de una sesión (`US-12.3.2`) |
| entities | `eventos`, `eventos_en_vivo`, `eventos_base`, `eventos_registro` | Los 20 eventos tipados, cada uno con su forma persistida, y la única traducción con el event store según `event_type` y `schema_version`. Cada operación de un agregado valida, emite su evento, lo aplica con la misma función que reconstruye y lo devuelve (`ADR-002`) |
| entities/ports | `EventStorePort`, `ProyeccionesEnVivoPort`, `CanalTiempoRealPort` | Event store, read models del ranking y difusión |
| entities/ports | `MateriaConsultaPort`, `PreguntaConsultaPort`, `ComisionConsultaPort`, `EstudianteConsultaPort`, `NotificacionPort` | Cruces hacia Banco, Identidad y Notificaciones |
| entities/ports | `ConstanciaPdfPort` (`US-MF-03`) | Dibuja la constancia en PDF; lo implementa `fpdf2` (`ADR-037`) |
| entities/ports | `ActividadQueryPort`, `EvaluacionActivaQueryPort`, `EvaluacionEstudianteQueryPort`, `EstudianteEvaluacionesQueryPort`, `ParticipantesSesionQueryPort`, `SesionesEnVivoQueryPort` | Consultas de solo lectura (CQRS) |
| use_cases | `crear_actividad_periodo_abierto`, `modificar_periodo_disponibilidad`, `modificar_titulo_actividad`, `cerrar_actividad`, `eliminar_actividad` (`US-MF-02`), `listar_actividades[_visibles]`, `obtener_actividad` | Actividades de período abierto |
| use_cases | `iniciar_evaluacion`, `registrar_respuesta`, `suspender_evaluacion`, `reanudar_evaluacion`, `finalizar_evaluacion`, `obtener_revision_evaluacion`, `obtener_constancia_evaluacion` y `obtener_encabezado_de_constancia` (`US-MF-03`) | Intento del estudiante |
| use_cases | `crear_sesion_en_vivo`, `eliminar_sesion_en_vivo` (`US-MF-02`), `iniciar_sesion_en_vivo`, `unirse_a_sesion_en_vivo`, `mostrar_opciones_en_vivo`, `responder_pregunta_en_vivo`, `cerrar_pregunta_actual`, `avanzar_siguiente_pregunta`, `finalizar_sesion_en_vivo`, `cancelar_sesion_en_vivo`, `obtener_ranking`, `obtener_estado_sesion`, `autorizar_acceso_sesion_en_vivo`, `autorizar_conexion_canal`, `listar_participantes`, `listar_sesiones_en_vivo` | Sesión en vivo |
| use_cases | `verificar_vencimientos`, `verificar_autorizacion_comision` | Cierre automático por vencimiento; el docente debe estar asignado |
| use_cases | `_comision_abierta` (`US-MF-04a`) | Rechaza con `ComisionCerrada` (422) crear actividades, iniciar evaluaciones y crear, iniciar o unirse a sesiones en una comisión cerrada; `ComisionConsultaPort.esta_cerrada` y `EstudianteConsultaPort.comision_esta_cerrada` lo consultan a Identidad. `EvaluacionesDeActividad.trabajo_en_curso` cuenta lo que impide cerrar (`publico.py`) |
| use_cases | `sesiones_en_vivo` | Carga y guarda el stream de una sesión, compartido por sus siete casos de uso de conducción. Los casos de uso que emiten eventos toman la hora del puerto `Reloj` (`shared/`) |
| interface_adapters | 14 controllers y 4 presenters (`actividad`, `evaluacion`, `sesion_en_vivo`, `constancia`) | Delegan en casos de uso y devuelven tipos de salida; `EvaluacionesController` y `EvaluacionesEstadoController` enriquecen la evaluación con el contenido de sus preguntas (`ADR-031`) |
| frameworks | `SQLAlchemyEventStore` | Guarda y lee eventos de la tabla `events` |
| frameworks | `ConnectionManager`, `WebSocketCanalTiempoReal` | Difusión por sesión a los navegadores conectados |
| frameworks | 7 repositorios (`repositories/`) | Consultas y proyecciones propias sobre `events` y las dos tablas del modo en vivo |
| frameworks | 6 adaptadores (`adapters/`) | 5 cruces con otros BC (`*_port_in_process`: comisión, estudiante, materia, pregunta y notificación) y el PDF de la constancia |

## Rutas públicas
Bajo `/api`.

| Ruta | Rol |
|---|---|
| `GET /actividades`, `GET /actividades/{id}`, `POST /actividades`, `PATCH /actividades/{id}/{periodo,titulo}`, `POST /actividades/{id}/cerrar` | Docente |
| `GET /actividades/mis-actividades` | Estudiante |
| `POST /evaluaciones`, `POST /evaluaciones/{id}/{respuestas,suspender,reanudar,finalizar}` | Estudiante |
| `GET /evaluaciones/{id}/revision` | Estudiante o docente |
| `GET /evaluaciones/{id}/constancia` (`US-MF-03`) | Estudiante dueño de una evaluación finalizada; PDF. Docente 403, ajena o inexistente 404, sin finalizar 422 |
| `POST /sesiones-en-vivo`, `…/{id}/{iniciar,cancelar,mostrar-opciones,cerrar-pregunta,avanzar,finalizar}`, `GET …/{id}/participantes` | Docente |
| `POST /actividades/{id}/eliminar`, `POST /sesiones-en-vivo/{id}/eliminar` (`US-MF-02`) | Docente |
| `POST /sesiones-en-vivo/{id}/{unirse,responder}` | Estudiante; `unirse` exige además pertenecer a la comisión de la sesión (`US-12.1.2`, 403) |
| `GET /sesiones-en-vivo`, `GET …/{id}`, `GET …/{id}/ranking` | Estudiante o docente; `…/{id}` y `…/{id}/ranking` exigen además pertenecer a la comisión de la sesión (`US-12.1.2`, 403; 404 si no existe) |
| `WebSocket /sesiones-en-vivo/{id}/canal?token=…` | JWT válido y pertenencia a la comisión de la sesión (`US-12.1.1`): docente asignado a ella, estudiante de ella o administrador; si no, cierre `1008`. Docente y estudiante comparten el canal de lectura |

## Relaciones con otros BC
| Hacia | Qué | Mecanismo |
|---|---|---|
| Banco de Preguntas | Materia y preguntas para armar una actividad; corrección de las respuestas, con el tipo, la forma válida y la clave del histograma que decide Banco: este BC trata la respuesta como un valor opaco (`US-12.3.3`) | `MateriaConsultaPort`, `PreguntaConsultaPort`, implementados sobre `banco_preguntas.publico` (`ADR-033`) |
| Identidad | Comisiones, asignación de docentes, estudiantes y nombres | `ComisionConsultaPort`, `EstudianteConsultaPort`, implementados sobre la interfaz pública `identidad.publico` (`US-12.4.2`) |
| Notificaciones | Aviso al abrir y cerrar una actividad de período abierto | `NotificacionPort` → interfaz pública `notificaciones.publico` (`ADR-006`, `ADR-033`, `US-12.4.3`) |
| **Lo consumen** Analytics e Identidad | Analytics lee `events` y `ranking_por_sesion` (`ADR-026`); Identidad consulta evaluaciones por estudiante | Modelos ORM (Analytics) / interfaz pública `actividad_evaluativa.publico`, que conecta `src/composicion/` (Identidad, `US-12.4.3`) |

## Decisiones reflejadas
`ADR-002` (event sourcing y CQRS), `ADR-005` (WebSocket), `ADR-006` (notificación directa), `ADR-015` (nombre del BC), `ADR-026`.

## Restricciones y calidad
- **Tiempo real:** el ranking se actualiza al responder (read model síncrono), sin esperar el cierre de la pregunta; la difusión por WebSocket es en proceso, sin broker.
- **Vencimientos:** el `VerificadorDeVencimientos` corre en el ciclo de vida de la aplicación (`src/app.py`) con una cadencia configurable (`verificador_vencimientos_cadencia_segundos`); aplica dos reglas con actor `sistema`: suspende las evaluaciones inactivas (regla 1) y finaliza las que superaron el vencimiento del período (regla 2). Reutiliza `SuspenderEvaluacion` y `FinalizarEvaluacion`.
- **Capas y aislamiento:** los cruces a otros BC viven solo en `frameworks/adapters/` (`import-linter`).
- **Continuidad:** reiniciar el proceso corta los WebSockets; el cliente reconecta y consulta el estado por HTTP (`RNF_v1.md`, continuidad).

## Control de acceso: lo que hoy no se comprueba
Detalle y reproducciones en `docs/revision-tecnica-2026-12/actividad-evaluativa/04-diseno.md`.

- `POST /evaluaciones` no comprueba que el estudiante sea de la materia ni de las comisiones de la actividad (`ACT-DI-01`).
- `GET /evaluaciones/{id}/revision` y `GET /sesiones-en-vivo` no limitan al docente a sus comisiones (`ACT-DI-04`).

## Cómo verificar esta vista contra el código
- `ls src/actividad_evaluativa/{entities,entities/ports,use_cases,interface_adapters/controllers,frameworks/adapters,frameworks/repositories}`.
- `grep -n "@router" src/actividad_evaluativa/frameworks/api/*_router.py`.
- `grep -n "^from src" src/actividad_evaluativa/frameworks/adapters/*.py` y `uv run lint-imports`.

## Cuándo hay que actualizarla
Un agregado, evento, caso de uso, ruta o puerto nuevo; cambios en el event store o en los read models; o un cruce nuevo con otro BC.

## Sin verificar
- ⚠ El cierre de pregunta con 60 conexiones simuladas cumplió el criterio de 100 ms (p95 de 79 ms, `US-6.2.9`), pero en una Mac, no en un servidor ni con navegadores reales conectados.
- ⚠ El modelo de dominio y el diagrama de estados de la sesión en vivo no se contrastaron: auditoría de `docs/design/domain/` en la Fase 3.

# 20 Mapa de contexto — integraciones entre Bounded Contexts

> Vista contrastada con el código de la versión `1.2.0` (revisión técnica, 2026-12-08, commit `78b9179`) y ampliada con Trabajos Prácticos (`US-14.1.1` y `US-14.1.2`, 2027-01-01). Plantilla: `_plantilla-vista.md`. Reemplaza a la v0 del 2026-09-29. Columna «Patrón» revisada el 2026-11-30 contra los adaptadores.

## Propósito
Documentar cómo colaboran los seis BC en tiempo de ejecución: quién depende de quién, por qué puerto y con qué patrón de *context mapping* de DDD.

## Interesados
**Mantenedor** (antes de agregar un cruce entre BC) y **materia** (ejemplo real de context map con reglas verificadas por herramienta).

## Para leer esta vista
Todo cruce entre BC vive en un **adaptador** de `src/<bc_consumidor>/frameworks/adapters/`. Es lo único que `import-linter` permite importar de otro BC. Cada fila de la tabla es un adaptador real; la columna "Cómo lee" dice si usa un caso de uso, un gateway (repositorio) del proveedor o, solo en Analytics, el modelo ORM.

## Alcance
Relaciones entre BC. La estructura interna de cada uno está en `10` a `15-componentes-*.md`.

## Fuentes
`src/*/frameworks/adapters/`, `pyproject.toml` (`[tool.importlinter]`), `ADR-002`, `006`, `012`, `019`, `026`, `027`.

## Diagrama
```mermaid
flowchart LR
    identidad["Identidad
    (Generic)"]
    banco["Banco de Preguntas
    (Supporting)"]
    actividad["Actividad Evaluativa
    (Core)"]
    analytics["Analytics
    (Supporting)"]
    notif["Notificaciones
    (Generic)"]
    tp["Trabajos Prácticos
    (Supporting)"]
    shared["shared/
    JWT · RBAC · SMTP · DB"]

    identidad -->|"MateriaPort"| banco
    identidad -->|"EvaluacionConsultaPort
    (US-9.4.3)"| actividad
    identidad -->|"canal de recuperación
    (recuperación)"| notif

    banco -->|"ComisionConsultaPort
    (US-9.4.1)"| identidad

    actividad -->|"MateriaConsultaPort
    PreguntaConsultaPort"| banco
    actividad -->|"ComisionConsultaPort
    EstudianteConsultaPort
    (US-9.4.2)"| identidad
    actividad -->|"NotificacionPort
    (ADR-006)"| notif

    analytics -->|"ComisionConsultaPort
    EstudianteConsultaPort"| identidad
    analytics -->|"MateriaConsultaPort"| banco
    analytics -.->|"lee EventoModel y
    RankingPorSesionModel
    (ADR-026)"| actividad
    analytics -.->|"lee PreguntaPlantillaModel
    (ADR-026)"| banco

    notif -->|"ComisionConsultaPort"| identidad

    tp -->|"ComisionesPort"| identidad
    tp -->|"MateriasPort"| banco
    identidad -->|"UsoEnTrabajosPort"| tp
    banco -->|"UsoDeMateriaPort"| tp

    identidad -.-> shared
    actividad -.-> shared
    banco -.-> shared
    analytics -.-> shared
    notif -.-> shared
    tp -.-> shared
```
Línea punteada con texto: lectura de un modelo ORM ajeno (solo Analytics) o de `shared/`.

## Relaciones (una fila por adaptador)

| Consumidor | Proveedor | Puerto del consumidor | Cómo lee | Patrón | Adaptador |
|---|---|---|---|---|---|
| Identidad | Banco de Preguntas | `MateriaPort` | **Interfaz pública** `banco_preguntas.publico`, conectada desde `src/composicion/` (`US-12.4.3`) | Customer-Supplier | `composicion/adaptadores.py` (`MateriasDesdeBanco`) |
| Identidad | Actividad Evaluativa | `EvaluacionConsultaPort` | **Interfaz pública** `actividad_evaluativa.publico`, conectada desde `src/composicion/` (`US-12.4.3`) | Customer-Supplier | `composicion/adaptadores.py` (`EvaluacionesDesdeActividad`) |
| Identidad | Notificaciones | `CanalRecuperacionPort` | **Interfaz pública** `notificaciones.publico` (`US-12.4.3`) | Customer-Supplier | `identidad/…/canal_recuperacion_port_in_process.py` |
| Banco | Identidad | `ComisionConsultaPort` | **Interfaz pública** `identidad.publico` (`US-12.4.2`) | Customer-Supplier | `banco_preguntas/…/comision_consulta_port_in_process.py` |
| Actividad Evaluativa | Banco | `MateriaConsultaPort`, `PreguntaConsultaPort` | **Interfaz pública** `banco_preguntas.publico` (`US-12.4.1`) | Customer-Supplier; además ACL en `PreguntaConsultaPort` | `actividad_evaluativa/…/materia_consulta_…`, `pregunta_consulta_…` |
| Actividad Evaluativa | Identidad | `ComisionConsultaPort`, `EstudianteConsultaPort` | **Interfaz pública** `identidad.publico` (`US-12.4.2`) | Customer-Supplier | `actividad_evaluativa/…/comision_consulta_…`, `estudiante_consulta_…` |
| Actividad Evaluativa | Notificaciones | `NotificacionPort` | **Interfaz pública** `notificaciones.publico` (`US-12.4.3`) | Customer-Supplier (`ADR-006`) | `actividad_evaluativa/…/notificacion_port_in_process.py` |
| Analytics | Identidad | `ComisionConsultaPort`, `EstudianteConsultaPort` | **Interfaz pública** `identidad.publico` (`US-12.4.2`) | Customer-Supplier | `analytics/…/comision_consulta_…`, `estudiante_consulta_…` |
| Analytics | Actividad Evaluativa | `EvaluacionDesempenoConsultaPort`, `SesionEnVivoDesempenoConsultaPort` | **Modelo ORM** `EventoModel`, `RankingPorSesionModel`, y **entidades del dominio** para reconstruir los agregados | Conformist, por datos y modelo (`ADR-002`, `ADR-026`, `ADR-032`) | `analytics/…/evaluacion_desempeno_…`, `sesion_en_vivo_desempeno_…` |
| Analytics | Banco | `MateriaConsultaPort` | **Interfaz pública** `banco_preguntas.publico` | Customer-Supplier | `analytics/…/materia_consulta_…` |
| Analytics | Banco | `PreguntaMetadatoConsultaPort` | **Modelo ORM** `PreguntaPlantillaModel` | Conformist, por datos (`ADR-026`) | `analytics/…/pregunta_metadato_…` |
| Notificaciones | Identidad | `ComisionConsultaPort` | **Interfaz pública** `identidad.publico`, conectada desde `src/composicion/` (`US-12.4.3`) | Customer-Supplier | `composicion/adaptadores.py` (`ComisionesDesdeIdentidad`) |
| Trabajos Prácticos | Identidad | `ComisionesPort` | **Interfaz pública** `identidad.publico` | Customer-Supplier | `trabajos_practicos/…/comisiones_port_in_process.py` |
| Trabajos Prácticos | Identidad | `ParticipantesPort` | **Interfaz pública** `identidad.publico` | Customer-Supplier | `trabajos_practicos/…/participantes_port_in_process.py` |
| Trabajos Prácticos | Identidad | `InscripcionesPort` | **Interfaz pública** `identidad.publico` (`US-14.3.3`) | Customer-Supplier | `trabajos_practicos/…/inscripciones_port_in_process.py` |
| Trabajos Prácticos | Banco | `MateriasPort` | **Interfaz pública** `banco_preguntas.publico` | Customer-Supplier | `trabajos_practicos/…/materias_port_in_process.py` |
| Identidad | Trabajos Prácticos | `UsoEnTrabajosPort` | **Interfaz pública** `trabajos_practicos.publico`, conectada desde `src/composicion/` (`US-14.1.1`; cuentas, `US-14.1.2`) | Customer-Supplier | `composicion/adaptadores.py` (`UsoDesdeTrabajos`) |
| Banco | Trabajos Prácticos | `UsoDeMateriaPort` | **Interfaz pública** `trabajos_practicos.publico`, conectada desde `src/composicion/` (`US-14.1.1`) | Customer-Supplier | `composicion/adaptadores.py` (`UsoDeMateriaDesdeTrabajos`) |

### Cómo se asigna el patrón

Todos los cruces usan un puerto del consumidor y un adaptador. Eso es inversión de dependencia (Clean Architecture), el **mecanismo** común, y no define el patrón de la relación.

| Patrón | Criterio | Relaciones |
|---|---|---|
| **ACL** (Anticorruption Layer) | El adaptador traduce conceptos de otro modelo para que no entren en el del consumidor | 1: Actividad Evaluativa → Banco, en las preguntas (corrección, contenido, niveles y errores propios). Es además Customer-Supplier |
| **Conformist** | El consumidor depende del modelo del proveedor tal como es | 2: Analytics → Actividad Evaluativa (tablas, formato de eventos y agregados) y Analytics → Banco (modelo ORM) |
| **Customer-Supplier** | El proveedor atiende lo que el consumidor necesita y cruzan datos simples | 14: las trece restantes y la del ACL |

Cada contexto publica una interfaz (`publico.py`, `ADR-033`) y los demás solo usan eso; la excepción es la lectura de datos de Analytics (`ADR-026`). Las dependencias siguen un orden: `analytics → actividad_evaluativa | trabajos_practicos → banco_preguntas → identidad → notificaciones` (los dos del medio, sin conocerse). Las cinco que van al revés (Identidad → Banco, Identidad → Actividad Evaluativa, Notificaciones → Identidad, y las de Identidad y Banco hacia Trabajos Prácticos) las declara el consumidor en `frameworks/conexiones.py` y las registra `src/composicion/` al armar la aplicación (`src/app.py`): para saber quién contesta un puerto invertido hay que mirar ahí. `shared/` es el Shared Kernel.

**Transversal (`shared/`, `ADR-019`):** la validación del JWT y los roles, el acceso a base y el envío SMTP viven en `src/shared/` y no son una relación entre BC. Identidad emite el token; el resto solo lo verifica con `shared`.

Sin servicio externo aparte del SMTP, que usa Notificaciones a través de `shared/frameworks/smtp.py`.

**Referencias entre contextos.** No hay claves foráneas entre contextos: una actividad guarda los identificadores de materia, comisiones y preguntas. Que no queden apuntando a algo borrado depende de que el proveedor pregunte antes de borrar, y hoy no siempre pregunta (`APP-DI-01` y `02`, `ACT-DI-03`).

## Qué impone el CI
`import-linter` (`uv run lint-imports`, 13 contratos en `pyproject.toml`; los principales):
1. **Capas dentro de cada BC:** `frameworks → interface_adapters → use_cases → entities`. Sin excepciones desde `US-12.2.3`: los repositorios SQL viven en `frameworks/repositories/` (`ADR-030`) y un contrato por contexto (Identidad, Banco, Actividad Evaluativa y Trabajos Prácticos) les prohíbe importar de otro.
2. **Aislamiento entre BC:** solo `frameworks/adapters/` puede importar de otro BC (`ADR-006`).
3. **`shared` no importa de ningún BC.**
4. **`ADR-026`:** ningún BC salvo Analytics importa los modelos ORM de otro. Desde el Incremento 9 (`BL-015`) no queda ninguna excepción puntual.
5. **`ADR-033`:** el orden entre contextos (sin excepciones), ningún contexto importa `src/composicion/` y la composición solo importa interfaces públicas y los puertos que conecta.

## Decisiones reflejadas
`ADR-002`, `ADR-006` (llamada directa a Notificaciones), `ADR-019` (JWT y RBAC en `shared`), `ADR-026` (acoplamiento por datos).

## Restricciones y calidad
- Los BC comparten una sola base (`02-container-view.md`): el aislamiento es de código, no de infraestructura.
- Ya no hay ciclos entre contextos: lo que iba al revés pasa por `src/composicion/`, que ningún contexto importa. Un puerto invertido sin registrar falla al usarse con un error que lo nombra (`ConexionNoRegistrada`).

## Cómo verificar esta vista contra el código
- `grep -n "^from src" src/*/frameworks/adapters/*.py` (qué importa cada adaptador de otro BC).
- `uv run lint-imports` y `tests/unit/inc9/test_guarda_arquitectura.py`.

## Cuándo hay que actualizarla
Un adaptador nuevo o un puerto nuevo entre BC, una conexión nueva en `src/composicion/`, una excepción nueva de `ADR-026`, o un cambio en los contratos de `pyproject.toml`.

## Sin verificar
- ⚠ Los adaptadores de Actividad Evaluativa que no cruzan a otro BC (`*_query_repository.py`) sirven consultas de su propio BC a otros; no se listaron como relaciones propias.
- ⚠ Un comentario de `pyproject.toml` sobre el contrato de `ADR-026` aún dice que tres adaptadores figuran como excepciones; desde `BL-015` ya no hay ninguna (el comentario quedó desactualizado; se corrige en un cambio de `pyproject.toml`, fuera de este incremento).

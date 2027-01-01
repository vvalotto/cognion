# 15 Componentes — Trabajos Prácticos (C4 nivel 3)

> Vista escrita con el código de `US-14.1.1` y `US-14.1.2` (Incremento 14, 2027-01-01, sin baseline todavía). Crece con cada historia del incremento: por ahora cubre la definición del trabajo y los grupos, no la evaluación. Plantilla: `_plantilla-vista.md`.

## Propósito
Mostrar cómo está armado por dentro el BC Trabajos Prácticos: capas, casos de uso, puertos, tablas y rutas.

## Interesados
**Mantenedor** (dónde tocar para cambiar una regla del trabajo práctico) y **materia** (un BC agregado a un sistema en uso sin que los demás lo conozcan).

## Para leer esta vista
Hay dos agregados. `TrabajoPractico` reúne entregas, criterios, pesos y las comisiones donde se aplica; `Grupo`, sus integrantes y los docentes que lo evalúan. Todo cambio, también de un grupo, bloquea la fila del trabajo: las reglas entre grupos («un solo grupo», la numeración) se comprueban con todos a la vista, en `GruposDeLaComision`. Los cambios de un grupo quedan en un historial que solo se agrega. El modelo de dominio y sus invariantes están en `docs/design/domain/BC-trabajos-practicos-modelo.md`.

## Alcance
Estructura interna, API y dependencias. Las tablas están en `24d-modelo-datos-trabajos-practicos.md`.

## Fuentes
`src/trabajos_practicos/`, `src/composicion/`, `pyproject.toml` (`[tool.importlinter]`), `ADR-001`, `ADR-028`, `ADR-030`, `ADR-033`, `ADR-044`.

## Diagrama
```mermaid
flowchart TB
    subgraph fw["frameworks (y publico.py)"]
        r["Routers FastAPI
        /trabajos-practicos · /grupos"]
        ad["adapters/
        comisiones · materias · participantes"]
        repo["repositories/
        trabajo_practico · grupo · uso_query"]
        db["db/models.py (10 tablas)"]
        pub["publico.py
        UsoDeTrabajosPracticos"]
    end
    subgraph ia["interface_adapters"]
        ctl["controllers/
        trabajos · entregas · aplicaciones
        grupos · reparto"]
        pre["presenters/"]
    end
    subgraph uc["use_cases"]
        u["consultar · definir · cambiar
        entregas · usar en otra comisión
        armar y repartir grupos"]
        per["permisos · GruposService"]
    end
    subgraph en["entities"]
        e["TrabajoPractico
        Entrega · Criterio · Pesos
        Aplicacion · Anulacion
        Grupo · GruposDeLaComision"]
        p["ports/ (5)"]
    end
    comp["src/composicion"]
    otros["BC Identidad
    BC Banco de Preguntas"]

    r --> ctl --> u --> e
    ctl --> pre
    u --> per --> p
    u --> p
    repo -. implementa .-> p
    ad -. implementa .-> p
    repo --> db
    ad --> otros
    comp --> pub --> repo
```

## Elementos

| Capa | Elemento | Responsabilidad | Archivo |
|---|---|---|---|
| entities | `TrabajoPractico`, `Entrega`, `Criterio`, `Pesos`, `Aplicacion`, `Anulacion` | Reglas del trabajo: pesos que suman 100, rúbrica fija, un trabajo por comisión, copia y anulación | `entities/trabajo_practico.py` |
| entities | `Grupo`, `Asignacion`, `Renglon` | Integrantes, docentes del grupo y de una sola entrega, y qué cambió | `entities/grupo.py` |
| entities | `GruposDeLaComision`, `Participantes` | Reglas entre los grupos de una comisión y quienes la cursan hoy | `entities/grupos_de_la_comision.py`, `participantes.py` |
| entities/ports | `TrabajoPracticoRepositoryPort`, `GrupoRepositoryPort`, `ComisionesPort`, `ParticipantesPort`, `MateriasPort` | Contratos hacia la persistencia, Identidad y Banco | `entities/ports/` |
| use_cases | `PermisosDeComision`, `PermisosDeTrabajo` | Quién consulta (docente con una comisión en la materia), quién modifica (docente de una comisión donde se aplica) y si admite cambios | `use_cases/permisos.py` |
| use_cases | `GruposService` | Abre los grupos para un docente de la comisión, con autor y hora, y los guarda | `use_cases/grupos_service.py` |
| use_cases | Armar, sumar, cambiar de grupo, asignar docentes | Una operación por caso de uso; devuelven todos los grupos | `use_cases/armar_grupos.py`, `repartir_grupos.py` |
| use_cases | Consultar, definir, cambiar, entregas, aplicar, copiar y anular | Una operación por caso de uso | `use_cases/` |
| interface_adapters | Cinco controllers y dos presenters | Delegan en los casos de uso y arman las salidas (`ADR-031`) | `interface_adapters/` |
| frameworks | Repositorios SQL | Guardan cada agregado entero; traducen las restricciones únicas a `comision_con_trabajo` y `ya_tiene_grupo` | `frameworks/repositories/` |
| (raíz del BC) | `publico.py`: `UsoDeTrabajosPracticos` | Dice si una comisión o una materia tiene trabajo práctico, y si una cuenta figura en alguno | `publico.py` |

## Rutas públicas
Todas bajo `/api` y solo para el Docente.

| Ruta | Qué hace |
|---|---|
| `GET /trabajos-practicos` | Los de una comisión o los de una materia |
| `POST /trabajos-practicos` | Define uno para una comisión |
| `GET`, `PATCH /trabajos-practicos/{id}` | Lo consulta; cambia su nombre o sus pesos |
| `POST /trabajos-practicos/{id}/entregas`, `PUT …/entregas/{entrega_id}` | Agrega o cambia una entrega con su rúbrica |
| `POST /trabajos-practicos/{id}/aplicaciones`, `POST …/copias` | Lo aplica a otra comisión, o crea una copia para ella |
| `POST /trabajos-practicos/{id}/aplicaciones/{comision_id}/anulaciones` | Anula una entrega en esa comisión |
| `GET`, `POST /trabajos-practicos/{id}/comisiones/{comision_id}/grupos` | Los grupos de la comisión y quiénes no tienen; arma uno |
| `POST /grupos/{id}/integrantes`, `POST …/cambios-de-grupo` | Suma estudiantes; pasa a uno a otro grupo |
| `PUT /grupos/{id}/docentes` | Quiénes lo evalúan |
| `PUT`, `DELETE /grupos/{id}/entregas/{entrega_id}/docentes` | Quiénes evalúan solo esa entrega |

## Relaciones con otros BC

| BC | Qué | Mecanismo |
|---|---|---|
| Identidad | Estado, horario, materia y docentes de una comisión | `ComisionesPort` → `identidad.publico` |
| Identidad | Estudiantes y docentes de una comisión, con su nombre | `ParticipantesPort` → `identidad.publico` |
| Banco de Preguntas | Nombre de la materia | `MateriasPort` → `banco_preguntas.publico` |
| Identidad y Banco | Preguntan si hay un trabajo práctico antes de borrar una comisión, una materia o una cuenta: si lo hay, se deshabilita | `trabajos_practicos.publico`, conectado por `src/composicion/` |
| Actividad Evaluativa | Ninguna: están al mismo nivel y no se conocen (`ADR-044`) | Contrato de `import-linter` |

## Decisiones reflejadas
`ADR-044` (contexto propio, estado en tablas), `ADR-028` (unidad de trabajo), `ADR-030` (repositorios en `frameworks/`), `ADR-033` (interfaz pública).

## Restricciones y calidad
- Dos pedidos simultáneos no dejan dos trabajos en una comisión: lo impide una restricción única.
- Un estudiante figura en un solo grupo de la comisión: lo sostiene otra restricción única. Quien se da de baja sigue figurando pero no se muestra, y si vuelve, vuelve a su grupo.
- Una entrega con la rúbrica fija no se modifica. La marca se respeta desde ahora; la pone la primera evaluación confirmada, que llega en `US-14.2.1`.

## Cómo verificar esta vista contra el código
- Estructura: `ls src/trabajos_practicos/{entities,entities/ports,use_cases,interface_adapters,frameworks}`.
- Rutas: `grep -n "@router" src/trabajos_practicos/frameworks/api/*_router.py`.
- Reglas de capas y de contextos: `uv run lint-imports`.

## Cuándo hay que actualizarla
Con cada historia del Incremento 14 que sume un agregado, un puerto, una ruta o una relación con otro BC.

## Sin verificar
- ⚠ El rendimiento con un trabajo real (cantidad de entregas y comisiones de una cursada) no está medido.

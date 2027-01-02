# 15 Componentes — Trabajos Prácticos (C4 nivel 3)

> Vista escrita con el código de `US-14.1.1`, `US-14.1.2`, `US-14.2.1`, `US-14.2.2`, `US-14.3.1`, `US-14.3.2` y `US-14.3.3` (Incremento 14, 2027-01-01, sin baseline todavía). Cubre la definición del trabajo, los grupos, la evaluación de cada docente, la nota de cada entrega, la nota final, el resumen de la comisión con su PDF y lo que ve el estudiante. Plantilla: `_plantilla-vista.md`.

## Propósito
Mostrar cómo está armado por dentro el BC Trabajos Prácticos: capas, casos de uso, puertos, tablas y rutas.

## Interesados
**Mantenedor** (dónde tocar para cambiar una regla del trabajo práctico) y **materia** (un BC agregado a un sistema en uso sin que los demás lo conozcan).

## Para leer esta vista
Hay cuatro agregados. `TrabajoPractico` reúne entregas, criterios, pesos y las comisiones donde se aplica; `Grupo`, sus integrantes y los docentes que lo evalúan; `EvaluacionDeEntrega`, lo que marcó cada docente de un grupo en una entrega; `EvaluacionFinal`, el material de un grupo y el oral de cada integrante. Todo cambio, también de un grupo, bloquea la fila del trabajo: las reglas entre grupos («un solo grupo», la numeración) se comprueban con todos a la vista, en `GruposDeLaComision`. Marcar un criterio toma el trabajo en modo compartido y bloquea la fila de esa evaluación: dos docentes evalúan a la vez sin pisarse, pero nadie cambia la rúbrica ni el reparto en el medio. Con la evaluación final pasa lo mismo: cargar un oral no hace esperar a nadie, cerrar sí. Confirmar sí bloquea el trabajo, porque deja fija la rúbrica. Los cambios de un grupo y las correcciones a una evaluación confirmada quedan en historiales que solo se agregan. El modelo de dominio y sus invariantes están en `docs/design/domain/BC-trabajos-practicos-modelo.md`.

## Alcance
Estructura interna, API y dependencias. Las tablas están en `24d-modelo-datos-trabajos-practicos.md`.

## Fuentes
`src/trabajos_practicos/`, `src/composicion/`, `pyproject.toml` (`[tool.importlinter]`), `ADR-001`, `ADR-028`, `ADR-030`, `ADR-033`, `ADR-044`.

## Diagrama
```mermaid
flowchart TB
    subgraph fw["frameworks (y publico.py)"]
        r["Routers FastAPI
        /trabajos-practicos · /grupos
        /mis-trabajos-practicos"]
        ad["adapters/
        comisiones · materias
        participantes · inscripciones"]
        repo["repositories/
        trabajo_practico · grupo
        evaluacion · final · uso_query"]
        db["db/models.py (19 tablas)"]
        pdf["resumen_pdf.py"]
        pub["publico.py
        UsoDeTrabajosPracticos"]
    end
    subgraph ia["interface_adapters"]
        ctl["controllers/
        trabajos · entregas · aplicaciones
        grupos · reparto
        evaluaciones · tablero
        revision · final · resumen
        mis_trabajos"]
        pre["presenters/"]
    end
    subgraph uc["use_cases"]
        u["consultar · definir · cambiar
        entregas · usar en otra comisión
        armar y repartir grupos
        evaluar · tablero
        revisar · cerrar · reabrir
        evaluar y cerrar la final
        resumen · pendientes
        los trabajos del estudiante"]
        per["permisos · GruposService
        EvaluacionesService · FinalesService
        GuardaDeNotaFinal"]
    end
    subgraph en["entities"]
        e["TrabajoPractico
        Entrega · Criterio · Pesos
        Aplicacion · Anulacion
        Grupo · GruposDeLaComision
        EvaluacionDeEntrega
        EvaluacionAbierta · Tablero
        NotaDelGrupo · Revision
        EvaluacionFinal · FinalDelGrupo
        DocenteDeFinal
        ResumenDeLaComision
        NotasDelEstudiante"]
        p["ports/ (9)"]
    end
    comp["src/composicion"]
    otros["BC Identidad
    BC Banco de Preguntas"]

    r --> ctl --> u --> e
    ctl --> pre
    r --> pdf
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
| entities | `EvaluacionDeEntrega`, `EvaluacionDeDocente`, `Cierre` | Lo que marcó y anotó cada docente, si confirmó, y el cierre: para quiénes vale la nota y qué docentes contaron | `entities/evaluacion_de_entrega.py` |
| entities | `RenglonDeEvaluacion`, `Revision` | El historial, desde la primera confirmación, y lo que se mira para decidir el cierre | `entities/historial_de_evaluacion.py`, `revision.py` |
| entities | Funciones de `notas` | El cálculo, con fracciones: nota del docente, de la entrega y del criterio, nivel, redondeo, y cuál le cuenta a un estudiante | `entities/notas.py` |
| entities | `NotaDelGrupo` | Qué docentes hacen la nota, quién la ve, cerrarla y reabrirla | `entities/nota_del_grupo.py` |
| entities | `EvaluacionFinal`, `RenglonFinal` | El material, los orales, las ausencias y las notas guardadas al cerrar, con su historial | `entities/evaluacion_final.py` |
| entities | `EntregasDeLaComision` | Qué nota le cuenta a cada estudiante en cada entrega, aunque sea de un grupo anterior, y cuáles le faltan | `entities/entregas_de_la_comision.py` |
| entities | `calcular_final` | Cuánto aporta cada parte, el total, el nivel y la nota entera; o qué falta | `entities/calculo_final.py` |
| entities | `FinalDelGrupo`, `DocenteDeFinal`, `RevisionFinal` | La nota de cada integrante; qué ve, qué carga y cuándo cierra un docente; qué parte del historial se le muestra | `entities/final_del_grupo.py`, `docente_de_final.py`, `revision_final.py` |
| entities | `ResumenDeLaComision`, `pendientes_en` | En qué está cada grupo en cada entrega, los promedios, y cuántos grupos falta cerrar | `entities/resumen.py` |
| entities | `NotasDelEstudiante`, `MiGrupo` | Lo que un estudiante puede saber: su grupo, y una nota solo si está cerrada | `entities/notas_del_estudiante.py` |
| entities | `EvaluacionAbierta`, `Tablero` | Las reglas que miran la rúbrica y el reparto: a quién le toca, entrega anulada, criterio que ya no existe; y el estado de cada grupo | `entities/evaluacion_abierta.py`, `tablero.py` |
| entities/ports | `TrabajoPracticoRepositoryPort`, `GrupoRepositoryPort`, `EvaluacionRepositoryPort`, `TodasLasEvaluacionesPort`, `FinalRepositoryPort`, `ComisionesPort`, `ParticipantesPort`, `InscripcionesPort`, `MateriasPort` | Contratos hacia la persistencia, Identidad y Banco | `entities/ports/` |
| use_cases | `PermisosDeComision`, `PermisosDeTrabajo` | Quién consulta (docente con una comisión en la materia), quién modifica (docente de una comisión donde se aplica) y si admite cambios | `use_cases/permisos.py` |
| use_cases | `GruposService` | Abre los grupos para un docente de la comisión, con autor y hora, y los guarda | `use_cases/grupos_service.py` |
| use_cases | `EvaluacionesService` | Abre la evaluación de un grupo, con los bloqueos en orden: primero el trabajo, después la evaluación | `use_cases/evaluaciones_service.py` |
| use_cases | Consultar, marcar, anotar, confirmar y ver el tablero | Una operación por caso de uso | `use_cases/evaluar.py`, `consultar_tablero.py` |
| use_cases | Revisar, cerrar y reabrir | El cierre bloquea el trabajo y la evaluación, y compara la nota con la que vio el docente | `use_cases/cerrar_entrega.py` |
| use_cases | `FinalesService` | Abre la evaluación final con las entregas de toda la comisión; primero bloquea el trabajo, después la fila de la final | `use_cases/finales_service.py` |
| use_cases | Cargar el material, los orales y las ausencias; revisar, cerrar y reabrir la final | Una operación por caso de uso; al cerrar se comparan las notas con las que vio el docente | `use_cases/evaluar_final.py`, `cerrar_final.py` |
| use_cases | Consultar el resumen y los pendientes | El resumen es de una comisión y un trabajo; los pendientes se piden solo con la comisión, y son una lista vacía si no tiene trabajo | `use_cases/consultar_resumen.py` |
| use_cases | Listar los trabajos del estudiante y ver uno | Solo los de sus inscripciones activas; uno ajeno se trata como inexistente | `use_cases/mis_trabajos.py` |
| use_cases | `GuardaDeNotaFinal` | Con una nota final cerrada no cambian los pesos, las entregas que cuentan, los grupos ni las notas de las que sale | `use_cases/guarda_de_nota_final.py` |
| use_cases | Armar, sumar, cambiar de grupo, asignar docentes | Una operación por caso de uso; devuelven todos los grupos | `use_cases/armar_grupos.py`, `repartir_grupos.py` |
| use_cases | Consultar, definir, cambiar, entregas, aplicar, copiar y anular | Una operación por caso de uso | `use_cases/` |
| interface_adapters | Doce controllers y nueve presenters | Delegan en los casos de uso y arman las salidas (`ADR-031`). El de la evaluación deja afuera los valores y las observaciones de los demás docentes; el del estudiante, todo lo que no es suyo o no está cerrado | `interface_adapters/` |
| frameworks | `resumen_pdf` | Dibuja el PDF con la misma salida que recibe la pantalla | `frameworks/resumen_pdf.py` |
| frameworks | Repositorios SQL | Guardan cada agregado entero; traducen las restricciones únicas a `comision_con_trabajo` y `ya_tiene_grupo` | `frameworks/repositories/` |
| (raíz del BC) | `publico.py`: `UsoDeTrabajosPracticos` | Dice si una comisión o una materia tiene trabajo práctico, y si una cuenta figura en alguno | `publico.py` |

## Rutas públicas
Todas bajo `/api` y solo para el Docente, salvo `/mis-trabajos-practicos`, que es solo para el Estudiante.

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
| `GET /trabajos-practicos/{id}/comisiones/{comision_id}/entregas/{entrega_id}/tablero` | Los grupos de una entrega, cuáles le tocan a quien consulta y en qué está cada uno |
| `GET /grupos/{id}/entregas/{entrega_id}/evaluacion` | La rúbrica con lo que marcó quien consulta y quiénes confirmaron |
| `PUT …/evaluacion/criterios/{criterio_id}`, `PUT …/evaluacion/observacion` | Marca un criterio; guarda la observación. Se pueden repetir |
| `POST …/evaluacion/confirmacion` | Da por terminada la evaluación de quien consulta |
| `GET /grupos/{id}/entregas/{entrega_id}/revision` | La nota, de dónde sale y el historial; sin notas para quien todavía no las puede ver |
| `POST …/cierre`, `POST …/reapertura` | Da por buena la nota que se vio; permite volver a corregir |
| `GET /trabajos-practicos/{id}/comisiones/{comision_id}/final/tablero` | Cómo va la nota final de cada grupo y a cuántos les falta algo |
| `GET /grupos/{id}/final` | El material, el oral y la nota de cada integrante, y el historial; sin lo que quien consulta todavía no puede ver |
| `PUT …/final/material`, `PUT …/final/orales/{estudiante_id}` | Califica el material; pone la nota del oral de quien consulta |
| `PUT`, `DELETE …/final/ausencias/{estudiante_id}` | Marca que no se presentó al oral; lo deshace |
| `POST …/final/cierre`, `POST …/final/reapertura` | Da por buenas las notas que se vieron; permite volver a corregir |
| `GET /trabajos-practicos/{id}/comisiones/{comision_id}/resumen`, `GET …/resumen.pdf` | Todas las notas de la comisión, en pantalla o en PDF |
| `GET /trabajos-practicos/comisiones/{comision_id}/pendientes` | Cuántos grupos falta cerrar por entrega y en la nota final; se muestra antes de cerrar la comisión |
| `GET /mis-trabajos-practicos`, `GET /mis-trabajos-practicos/{id}` | Los trabajos que cursa quien consulta; su grupo, sus notas cerradas y su nota final |

## Relaciones con otros BC

| BC | Qué | Mecanismo |
|---|---|---|
| Identidad | Estado, horario, materia y docentes de una comisión | `ComisionesPort` → `identidad.publico` |
| Identidad | Estudiantes y docentes de una comisión, con su nombre | `ParticipantesPort` → `identidad.publico` |
| Identidad | En qué comisiones está inscripto un estudiante | `InscripcionesPort` → `identidad.publico` |
| Banco de Preguntas | Nombre de la materia | `MateriasPort` → `banco_preguntas.publico` |
| Identidad y Banco | Preguntan si hay un trabajo práctico antes de borrar una comisión, una materia o una cuenta: si lo hay, se deshabilita | `trabajos_practicos.publico`, conectado por `src/composicion/` |
| Actividad Evaluativa | Ninguna: están al mismo nivel y no se conocen (`ADR-044`) | Contrato de `import-linter` |

## Decisiones reflejadas
`ADR-044` (contexto propio, estado en tablas), `ADR-028` (unidad de trabajo), `ADR-030` (repositorios en `frameworks/`), `ADR-033` (interfaz pública).

## Restricciones y calidad
- Dos pedidos simultáneos no dejan dos trabajos en una comisión: lo impide una restricción única.
- Un estudiante figura en un solo grupo de la comisión: lo sostiene otra restricción única. Quien se da de baja sigue figurando pero no se muestra, y si vuelve, vuelve a su grupo.
- Una entrega con la rúbrica fija no se modifica. La marca la pone la primera evaluación confirmada, en cualquier comisión.
- Antes del cierre, lo que marcó o anotó otro docente solo lo ve quien ya confirmó la suya (`RNF-SEG-3`).
- Una entrega cerrada no se modifica sin reabrirla, ni cambia de docentes. Al volver a cerrar se conservan los integrantes y el orden del primer cierre.
- El oral que puso otro docente, y la nota que sale de él, se ven después de poner el propio o al cerrar.
- Con la nota final de un grupo cerrada no cambia nada de lo que depende: el rechazo dice qué grupo hay que reabrir.
- La nota se calcula siempre en el servidor y sin punto flotante (`RNF-EXAC-1`); viaja redondeada y con su nivel.
- El estudiante sale siempre de la sesión: ningún pedido suyo recibe un estudiante ni un grupo, y no recibe observaciones, autores, historial ni el oral de un compañero (`RNF-SEG-2`).
- Editar una rúbrica que no quedó fija borra lo marcado con los criterios que cambiaron.

## Cómo verificar esta vista contra el código
- Estructura: `ls src/trabajos_practicos/{entities,entities/ports,use_cases,interface_adapters,frameworks}`.
- Rutas: `grep -n "@router" src/trabajos_practicos/frameworks/api/*_router.py`.
- Reglas de capas y de contextos: `uv run lint-imports`.

## Cuándo hay que actualizarla
Con cada historia que sume un agregado, un puerto, una ruta o una relación con otro BC.

## Sin verificar
- ⚠ El rendimiento con un trabajo real (cantidad de entregas y comisiones de una cursada) no está medido.

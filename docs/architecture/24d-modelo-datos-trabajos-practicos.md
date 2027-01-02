# Modelo de datos — BC Trabajos Prácticos

Ver principios generales y aislamiento cross-BC en `24-modelo-datos-postgresql.md`.

## Tablas

| Tabla | Rol |
|-------|-----|
| `trabajo_practico` | Raíz del agregado: materia, nombre, pesos, quién lo definió y cuándo |
| `trabajo_practico_entrega` | Entregas en orden, con su consigna y la marca de rúbrica fija |
| `trabajo_practico_criterio` | Criterios de la rúbrica de una entrega, en orden |
| `trabajo_practico_aplicacion` | Comisiones donde se usa el trabajo |
| `trabajo_practico_anulacion` | Entregas que no cuentan en una comisión, con quién las anuló y cuándo |
| `trabajo_practico_grupo` | Raíz del agregado `Grupo`: su comisión y su número («Grupo N») |
| `trabajo_practico_integrante` | Estudiantes que figuran en un grupo |
| `trabajo_practico_grupo_docente` | Docentes que evalúan al grupo |
| `trabajo_practico_entrega_docente` | Docentes que lo evalúan solo en una entrega, en lugar de los del grupo |
| `trabajo_practico_historial` | Qué cambió en un grupo, con el valor anterior y el nuevo, quién y cuándo. Solo se agrega |
| `trabajo_practico_evaluacion` | Raíz del agregado `EvaluacionDeEntrega`: un grupo en una entrega. Su fila se bloquea para evaluar. Tiene el estado y la fecha del primer cierre |
| `trabajo_practico_evaluacion_docente` | La evaluación de cada docente: su observación, si la confirmó y si contó en el último cierre |
| `trabajo_practico_evaluacion_integrante` | Quiénes integraban el grupo en el primer cierre: para ellos vale la nota |
| `trabajo_practico_evaluacion_valor` | Con qué calificó un docente cada criterio |
| `trabajo_practico_evaluacion_historial` | Confirmaciones, correcciones, cierres y reaperturas, con el valor anterior y el nuevo, la nota que quedó, quién y cuándo. Solo se agrega |
| `trabajo_practico_final` | Raíz del agregado `EvaluacionFinal`: el material de un grupo y si la nota final está cerrada. Su fila se bloquea para cargar |
| `trabajo_practico_final_estudiante` | De cada estudiante, si faltó al oral y la nota que quedó guardada en el último cierre |
| `trabajo_practico_final_oral` | La nota que puso cada docente al oral de un estudiante, de 1 a 10 |
| `trabajo_practico_final_historial` | Qué cambió en la evaluación final, con el valor anterior y el nuevo, quién y cuándo. Solo se agrega |

## Diagrama ER

```mermaid
erDiagram
    TRABAJO_PRACTICO ||--o{ TRABAJO_PRACTICO_ENTREGA : tiene
    TRABAJO_PRACTICO_ENTREGA ||--|{ TRABAJO_PRACTICO_CRITERIO : evalua
    TRABAJO_PRACTICO ||--|{ TRABAJO_PRACTICO_APLICACION : "se aplica en"
    TRABAJO_PRACTICO_APLICACION ||--o{ TRABAJO_PRACTICO_ANULACION : anula
    TRABAJO_PRACTICO_ENTREGA ||--o{ TRABAJO_PRACTICO_ANULACION : "anulada en"
    TRABAJO_PRACTICO_APLICACION ||--o{ TRABAJO_PRACTICO_GRUPO : "se divide en"
    TRABAJO_PRACTICO_GRUPO ||--o{ TRABAJO_PRACTICO_INTEGRANTE : reune
    TRABAJO_PRACTICO_GRUPO ||--o{ TRABAJO_PRACTICO_GRUPO_DOCENTE : "lo evalua"
    TRABAJO_PRACTICO_GRUPO ||--o{ TRABAJO_PRACTICO_ENTREGA_DOCENTE : "lo evalua en una entrega"
    TRABAJO_PRACTICO_ENTREGA ||--o{ TRABAJO_PRACTICO_ENTREGA_DOCENTE : "con otros docentes"
    TRABAJO_PRACTICO_GRUPO ||--o{ TRABAJO_PRACTICO_HISTORIAL : registra
    TRABAJO_PRACTICO_GRUPO ||--o{ TRABAJO_PRACTICO_EVALUACION : "se evalua en"
    TRABAJO_PRACTICO_ENTREGA ||--o{ TRABAJO_PRACTICO_EVALUACION : "de cada grupo"
    TRABAJO_PRACTICO_EVALUACION ||--o{ TRABAJO_PRACTICO_EVALUACION_DOCENTE : "de cada docente"
    TRABAJO_PRACTICO_EVALUACION_DOCENTE ||--o{ TRABAJO_PRACTICO_EVALUACION_VALOR : marca
    TRABAJO_PRACTICO_CRITERIO ||--o{ TRABAJO_PRACTICO_EVALUACION_VALOR : "calificado con"
    TRABAJO_PRACTICO_EVALUACION ||--o{ TRABAJO_PRACTICO_EVALUACION_INTEGRANTE : "se cerro con"
    TRABAJO_PRACTICO_EVALUACION ||--o{ TRABAJO_PRACTICO_EVALUACION_HISTORIAL : registra
    TRABAJO_PRACTICO_GRUPO ||--o| TRABAJO_PRACTICO_FINAL : "entrega final"
    TRABAJO_PRACTICO_FINAL ||--o{ TRABAJO_PRACTICO_FINAL_ESTUDIANTE : "de cada estudiante"
    TRABAJO_PRACTICO_FINAL_ESTUDIANTE ||--o{ TRABAJO_PRACTICO_FINAL_ORAL : "de cada docente"
    TRABAJO_PRACTICO_FINAL ||--o{ TRABAJO_PRACTICO_FINAL_HISTORIAL : registra

    TRABAJO_PRACTICO {
        uuid id PK
        uuid materia_id "de Banco, sin FK"
        string nombre
        int peso_entregas
        int peso_oral
        int peso_material
        uuid creado_por "de Identidad, sin FK"
        datetime creado_en
    }
    TRABAJO_PRACTICO_ENTREGA {
        uuid id PK
        uuid trabajo_id "FK, UK con orden"
        int orden
        string nombre
        string consigna
        bool rubrica_fija
    }
    TRABAJO_PRACTICO_CRITERIO {
        uuid id PK
        uuid entrega_id FK
        int orden
        string texto
    }
    TRABAJO_PRACTICO_APLICACION {
        uuid trabajo_id "PK, FK"
        uuid comision_id "PK, UK, de Identidad, sin FK"
    }
    TRABAJO_PRACTICO_ANULACION {
        uuid trabajo_id "PK, FK"
        uuid comision_id "PK, FK"
        uuid entrega_id "PK, FK"
        uuid docente_id "de Identidad, sin FK"
        datetime anulada_en
    }
    TRABAJO_PRACTICO_GRUPO {
        uuid id PK
        uuid trabajo_id "FK, UK con comision y numero"
        uuid comision_id FK
        int numero
    }
    TRABAJO_PRACTICO_INTEGRANTE {
        uuid grupo_id "PK, FK"
        uuid estudiante_id "PK, UK con comision, sin FK"
        uuid comision_id
    }
    TRABAJO_PRACTICO_GRUPO_DOCENTE {
        uuid grupo_id "PK, FK"
        uuid docente_id "PK, de Identidad, sin FK"
    }
    TRABAJO_PRACTICO_ENTREGA_DOCENTE {
        uuid grupo_id "PK, FK"
        uuid entrega_id "PK, FK"
        uuid docente_id "PK, de Identidad, sin FK"
    }
    TRABAJO_PRACTICO_HISTORIAL {
        bigint id PK
        uuid grupo_id FK
        uuid entrega_id "FK, opcional"
        string hecho
        jsonb anterior
        jsonb nuevo
        uuid docente_id "de Identidad, sin FK"
        datetime en
    }
    TRABAJO_PRACTICO_EVALUACION {
        uuid grupo_id "PK, FK"
        uuid entrega_id "PK, FK"
        string estado
        datetime primer_cierre_en "opcional"
    }
    TRABAJO_PRACTICO_EVALUACION_DOCENTE {
        uuid grupo_id "PK, FK"
        uuid entrega_id "PK, FK"
        uuid docente_id "PK, de Identidad, sin FK"
        string observacion
        bool confirmada
        bool conto_al_cerrar
    }
    TRABAJO_PRACTICO_EVALUACION_INTEGRANTE {
        uuid grupo_id "PK, FK"
        uuid entrega_id "PK, FK"
        uuid estudiante_id "PK, de Identidad, sin FK"
    }
    TRABAJO_PRACTICO_EVALUACION_VALOR {
        uuid grupo_id "PK, FK"
        uuid entrega_id "PK, FK"
        uuid docente_id "PK, FK"
        uuid criterio_id "PK, FK en cascada"
        string valor
    }
    TRABAJO_PRACTICO_EVALUACION_HISTORIAL {
        bigint id PK
        uuid grupo_id FK
        uuid entrega_id FK
        string hecho
        uuid criterio_id "FK, opcional"
        string anterior
        string nuevo
        decimal nota "opcional"
        uuid docente_id "de Identidad, sin FK"
        datetime en
    }
    TRABAJO_PRACTICO_FINAL {
        uuid grupo_id "PK, FK"
        string estado
        string material "opcional"
    }
    TRABAJO_PRACTICO_FINAL_ESTUDIANTE {
        uuid grupo_id "PK, FK"
        uuid estudiante_id "PK, de Identidad, sin FK"
        bool ausente
        int nota "opcional"
    }
    TRABAJO_PRACTICO_FINAL_ORAL {
        uuid grupo_id "PK, FK"
        uuid estudiante_id "PK, FK"
        uuid docente_id "PK, de Identidad, sin FK"
        int nota
    }
    TRABAJO_PRACTICO_FINAL_HISTORIAL {
        bigint id PK
        uuid grupo_id FK
        string hecho
        uuid estudiante_id "opcional, sin FK"
        string anterior
        string nuevo
        uuid docente_id "de Identidad, sin FK"
        datetime en
    }
```

## Notas de implementación

- `trabajo_practico_aplicacion.comision_id` es único: sostiene INV-TP-16 (a lo sumo un trabajo por comisión) aunque lleguen
  dos pedidos a la vez.
- `trabajo_practico_integrante` es único por comisión y estudiante: sostiene INV-TP-05. Es por comisión y no por trabajo
  porque quien se cambia a otra comisión sigue figurando en su grupo anterior.
- Los identificadores de otros contextos no tienen clave foránea (`ADR-044`). Que no apunten a algo borrado lo cuida la
  eliminación: una comisión o una materia con trabajo práctico se deshabilita en vez de borrarse, y también la cuenta de quien figure en uno.
- El orden de los cierres sale de la fecha del primero: al cerrar, el trabajo está bloqueado.
- `trabajo_practico_evaluacion_valor` se borra en cascada con su criterio: así, editar una rúbrica que no quedó fija borra lo
  marcado con los criterios que cambiaron. Con la rúbrica fija los criterios no se borran, y el historial los referencia sin cascada.
- La nota final se calcula siempre al consultarla. `trabajo_practico_final_estudiante.nota` guarda la del último cierre para dejar en el historial si cambió al volver a cerrar.
- Que los pesos sumen 100 lo valida el dominio, no el esquema.

## Fuente de verdad

`src/trabajos_practicos/frameworks/db/models.py`.

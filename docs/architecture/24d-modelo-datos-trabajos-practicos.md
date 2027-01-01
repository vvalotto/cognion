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

## Diagrama ER

```mermaid
erDiagram
    TRABAJO_PRACTICO ||--o{ TRABAJO_PRACTICO_ENTREGA : tiene
    TRABAJO_PRACTICO_ENTREGA ||--|{ TRABAJO_PRACTICO_CRITERIO : evalua
    TRABAJO_PRACTICO ||--|{ TRABAJO_PRACTICO_APLICACION : "se aplica en"
    TRABAJO_PRACTICO_APLICACION ||--o{ TRABAJO_PRACTICO_ANULACION : anula
    TRABAJO_PRACTICO_ENTREGA ||--o{ TRABAJO_PRACTICO_ANULACION : "anulada en"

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
```

## Notas de implementación

- `trabajo_practico_aplicacion.comision_id` es único: sostiene INV-TP-16 (a lo sumo un trabajo por comisión) aunque lleguen
  dos pedidos a la vez.
- Los identificadores de otros contextos no tienen clave foránea (`ADR-044`). Que no apunten a algo borrado lo cuida la
  eliminación: una comisión o una materia con trabajo práctico se deshabilita en vez de borrarse.
- Que los pesos sumen 100 lo valida el dominio, no el esquema.

## Fuente de verdad

`src/trabajos_practicos/frameworks/db/models.py`.

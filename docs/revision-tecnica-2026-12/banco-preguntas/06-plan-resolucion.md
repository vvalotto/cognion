# Banco de Preguntas — Plan de resolución

> Propuesta, sin aprobar. Cubre los hallazgos críticos y mayores. Los esfuerzos son estimaciones.
> Todos los pasos tocan `src/`: van por US-IEDD.
>
> **Decisión (2026-12-08):** `BAN-DI-01` se corrige al final de la revisión, no ahora.

| Paso | Cambio | Resuelve | Esfuerzo | Riesgo |
|---|---|---|---|---|
| **BAN-PR-01** | Editar una pregunta crea una versión nueva y deja la anterior inactiva (ADR) | `DI-01` | 6 h | **Medio:** cambia el id; revisar frontend, tasa de error e importación |
| **BAN-PR-02** | Rechazar la edición de un verdadero/falso sin respuesta correcta | `DI-02` | 1 h | Bajo |
| **BAN-PR-03** | Decidir qué admite una materia dada de baja y aplicarlo | `DI-03` | 3 h | Bajo; toca también Identidad y Actividad Evaluativa |
| **BAN-PR-04** | Usar `VerificarAutorizacionMateriaService` en los cinco casos que la repiten, sin omisión por `docente_id` vacío | `DI-04` | 2 h | Bajo |
| **BAN-PR-05** | Tests de integración de editar, activar y eliminar materias | `AA-04` | 2 h | Ninguno |
| **BAN-PR-06** | Base común para los dos tipos de pregunta y un solo punto de despacho por tipo | `SO-01`, `SO-02` | 6 h | Medio; solo conviene si se va a agregar un tipo |

## Orden

1. **`BAN-PR-01`**: es el que altera resultados de evaluaciones. Mientras tanto, **no editar
   opciones de preguntas ya usadas**.
2. `BAN-PR-02` y `05`, luego `03` y `04`.
3. `BAN-PR-06`, cuando se pida un tipo nuevo. Si se hace antes que `01`, abarata el cambio.

## Menores, sin planificar

`BAN-CG-01`, `02`, `BAN-DI-05` a `09`, `BAN-SO-02`, `BAN-DOC-01`, `02` y las menores de
[`02-designreviewer.md`](02-designreviewer.md).

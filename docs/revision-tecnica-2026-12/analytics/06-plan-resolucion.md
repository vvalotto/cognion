# Analytics — Plan de resolución

> Propuesta, sin aprobar. Cubre los hallazgos críticos y mayores. Los esfuerzos son estimaciones.
> Todos los pasos tocan `src/`: van por US-IEDD.

| Paso | Cambio | Resuelve | Esfuerzo | Riesgo |
|---|---|---|---|---|
| **ANA-PR-01** | Definir qué actividades entran en la nota, aplicarlo en el cálculo y en la vista previa, y avisar o impedir el cierre con actividades abiertas o programadas (enmienda de `ADR-038`) | `DI-01`, `DI-02`, `DOC-03` | 6 h | **Medio:** cambia la regla de la nota; las fotos ya guardadas no cambian |
| **ANA-PR-02** | Un solo criterio para las preguntas sin responder en informes y nota, y rotularlo en pantalla | `DI-03` | 3 h | Bajo; cambia los porcentajes que se ven hoy |
| **ANA-PR-03** | Que las reglas de visibilidad, actividad abierta y respuesta vigente las publique Actividad Evaluativa y Analytics las use | `SO-01` | 5 h | Bajo; conviene hacerlo junto con `ACT-PR-01` |

## Orden

1. **`ANA-PR-01`**, antes de cerrar la primera comisión real. Mientras tanto: **antes de cerrar, eliminar
   las actividades programadas y revisar la vista previa**.
2. `ANA-PR-03` junto con `ACT-PR-01` (comisión obligatoria), que toca las mismas reglas.
3. `ANA-PR-02`.

## Decisiones que faltan

- ¿Qué actividades entran en la nota final? Propuesta: las que se abrieron antes del cierre; y que no se
  pueda cerrar la comisión mientras alguna siga abierta o programada.
- ¿Los informes cuentan las preguntas sin responder como incorrectas, igual que la nota?

## Menores, sin planificar

`ANA-CG-01` a `03`, `ANA-DI-04` a `06`, `ANA-SO-02` a `04`, `ANA-DOC-01`, `02`, `04`, `05` (ya corregidas) y las menores de
[`02-designreviewer.md`](02-designreviewer.md).

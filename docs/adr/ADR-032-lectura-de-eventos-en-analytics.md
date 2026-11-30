# ADR-032 — Analytics lee solo los eventos que cada reporte necesita

**Estado:** Aceptado (Víctor, 2026-11-30)
**Fecha:** 2026-11-30
**Origen:** hallazgos `AC-03` y `AQ-03` de la revisión de diseño; Iteración 4 del Incremento 12. Se apoya en `ADR-026` (excepción de Analytics) y `ADR-002` (event store).

---

## Contexto

Analytics arma sus reportes leyendo los eventos de Actividad Evaluativa. Hoy trae **todos** los eventos de `Evaluacion` de la base y filtra en Python, y los reportes por comisión (desempeño y evolución temporal) lo repiten **una vez por estudiante**. El de desempeño, con 60 alumnos:

| Evaluaciones guardadas | Tiempo |
|---|---|
| 600 | 10,6 s |
| 1.800 | 38,2 s |
| 3.600 | 85,3 s |

No hay un escenario de calidad que diga cuánto historial hay que soportar ni cuánto puede tardar un reporte (`AQ-03`).

## Opciones consideradas

Medido el 2026-11-30 en la Mac de desarrollo, con PostgreSQL local y un historial sintético de 10.800 evaluaciones (129.780 eventos: 3 materias, 6 cuatrimestres, comisiones de 60). Es el tiempo de traer los eventos que necesita un reporte de comisión, el mejor de tres:

| Forma de leer | Filas traídas | Tiempo |
|---|---|---|
| Todos los eventos, una sola vez por reporte | 129.600 | 4,17 s |
| Filtrados en la base por los estudiantes de la comisión, sin índice | 7.200 | 0,17 s |
| Lo mismo, con un índice sobre `payload->>'estudiante_id'` | 7.200 | 0,21 s |

- **A. Leer una sola vez, sin filtrar.** El cambio más chico. Saca el factor 60, pero el costo sigue creciendo con todo el historial.
- **B. Filtrar en la base y leer una vez por reporte.** El costo depende de la comisión consultada. No cambia el esquema ni a Actividad Evaluativa.
- **C. Proyección de desempeño** mantenida al registrar cada respuesta, como `ranking_por_sesion`. Es lo más rápido y la base de `RF-18`, pero suma una tabla, una migración que reconstruya la historia y una escritura más en el camino de la respuesta; el event store confirma solo (`ADR-028`), así que además hay que resolver cómo no desincronizarse.

## Decisión

**Opción B:** cada reporte hace una lectura filtrada en la base por los estudiantes o las actividades que consulta. No se construye la proyección ahora y no se agrega un índice.

1. `EvaluacionDesempenoConsultaPort` ofrece la consulta por **varios estudiantes a la vez**; ningún caso de uso consulta de a uno dentro de un ciclo.
2. Los adaptadores de Analytics filtran en SQL por las claves del `payload` (`estudiante_id`, `actividad_id`, `materia_id`, `sesion_id`), también en las sesiones en vivo.
3. Las claves que Analytics lee quedan fijadas por un test de contrato: si Actividad Evaluativa las renombra, falla el CI y no el reporte.
4. **Escenario de calidad (`AQ-03`):** con 10.800 evaluaciones guardadas, cualquier reporte de Analytics de una comisión de 60 responde en menos de 2 segundos. Se verifica con datos sembrados.

La excepción de `ADR-026` no cambia: Analytics lee los mismos modelos y entidades que hoy.

## Justificación

B baja la lectura de decenas de segundos a décimas sin tocar el camino de la respuesta ni los datos guardados, que es lo que corresponde en un incremento sin funcionalidad nueva. La proyección resolvería un problema que con esta escala la consulta filtrada no tiene. Sin índice la medición ya cumple de sobra; se agrega si el escenario deja de cumplirse.

Las 10.800 evaluaciones del escenario son una **estimación de unos tres años** (3 materias, 2 comisiones de 60 por año y 10 actividades), no un dato medido de uso.

## Impacto en Configuración

- Sin cambios en `pyproject.toml`, migraciones ni despliegue.
- `docs/architecture/` (runtime y trazabilidad de RNF): reflejar la lectura filtrada y el escenario.
- `docs/traceability/matrix.md`: agregar el escenario de `AQ-03`.

## Consecuencias

- ✅ El tiempo de un reporte depende del tamaño de la comisión, no del historial acumulado.
- ✅ El formato de los eventos que Analytics usa queda verificado en el CI.
- ⚠️ Analytics sigue acoplado a la forma del `payload`: el test avisa, pero no desacopla.
- ⚠️ La base sigue recorriendo la tabla de eventos para filtrar; con mucho más historial habrá que indexar o proyectar.
- ⚠️ `RF-18` (KPIs históricos) probablemente necesite la proyección: **se vuelve a decidir antes de implementarlo**, o si el escenario deja de cumplirse.
- ⚠️ Las mediciones son de la lectura de eventos, no del reporte completo con HTTP ni en el servidor previsto.

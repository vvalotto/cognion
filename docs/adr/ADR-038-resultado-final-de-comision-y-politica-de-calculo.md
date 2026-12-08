# ADR-038 — El resultado final de una comisión lo calcula Analytics con una política versionada y se congela al cierre

**Estado:** Aceptado (Víctor, 2026-12-07)
**Fecha:** 2026-12-07
**Origen:** Issue [#749](https://github.com/vvalotto/cognion/issues/749) (`US-MF-04b`); decisiones de cálculo cerradas con
Víctor el 2026-12-06 ([plan de mejoras](../plans/mejoras-v1.2.0/plan.md) §4.4). Se apoya en `ADR-026`, `ADR-032`,
`ADR-033`, `ADR-034` y `ADR-037`.

---

## Contexto

Al cerrar una comisión (`US-MF-04a`) el docente necesita una nota final por estudiante y un reporte para volcarla.
La nota combina lo hecho en las evaluaciones de período abierto con lo hecho en las sesiones en vivo, y el criterio
puede cambiar entre cuatrimestres y entre comisiones (`US-MF-04c`). Tres tensiones:

- **Quién calcula.** Analytics ya lee ambos orígenes (`ADR-026`, `ADR-032`) y está al final del orden entre
  contextos; Identidad, dueña del cierre, no puede llamarlo (`ADR-033`).
- **Qué se entrega como evidencia.** Un reporte de cierre tiene que dar lo mismo hoy y dentro de un año, aunque
  después cambie el criterio o el código.
- **Mantenimiento.** Las reglas de ponderación son lo más probable que cambie; no pueden quedar dispersas.

## Reglas de cálculo (decididas el 2026-12-06)

- **Evaluaciones:** promedio de `10 × correctas / total` sobre las actividades de período abierto visibles a la
  comisión. Una evaluación no realizada cuenta 0. Al cerrar no quedan evaluaciones sin finalizar (`US-MF-04a` lo
  impide), y una pregunta sin respuesta ya cuenta como incorrecta en la revisión, de modo que «vencida a medias»
  cuenta lo respondido sin regla extra.
- **En vivo:** puntos acumulados de todas las sesiones finalizadas de la comisión. El máximo recibe 10 y los demás
  `10 × puntos / máximo`; quien falta a una sesión suma 0 en ella. Es relativo al grupo.
- **Final:** `p × evaluaciones + (1 − p) × en vivo`, `p = 0,5`. Si falta un componente (sin actividades de período
  abierto, o sin sesiones), su peso pasa al otro. Sin umbral ni mínimos. Un decimal, redondeado una sola vez al final.

## Opciones consideradas

**Dónde se guarda el resultado**

- **A. Calcular siempre al pedir el reporte.** Sin tabla nueva, pero el resultado cambiaría si cambia el criterio o
  el código, y no hay evidencia de lo que se entregó.
- **B. Foto congelada en Analytics**, con la versión de la política y los parámetros usados. El reporte se arma
  desde la foto.
- **C. Foto guardada por Identidad al cerrar.** Exige que Identidad conozca el cálculo o llame a Analytics: invierte el
  orden de `ADR-033`.

**Cuándo se toma la foto (con B)**

- **B1. Al primer pedido del reporte después del cierre.** Idempotente por `(comision_id, cerrada_en)`.
- **B2. Al cerrar**, por un puerto que Identidad declare y Analytics implemente. Agrega una dependencia invertida
  (`frameworks/conexiones.py` + `src/composicion/`) y que el cierre falle si el cálculo falla.

## Decisión

**B con B1:** Analytics guarda una foto inmutable del resultado, que toma al primer pedido tras el cierre.

1. **Motor puro en `src/analytics/entities/`**, sin base ni librerías. Dos capas:
   - *Calculadores de componente* (`evaluaciones`, `en_vivo`): reciben datos ya leídos y devuelven un valor por
     estudiante, o ninguno si el componente no existe.
   - *Política de combinación*: recibe los valores y los parámetros y devuelve el resultado final.
2. **Política con identificador y versión inmutable** (`ponderada-v1`). Un cambio de regla es una versión nueva
   que se agrega al **registro único** de políticas; la anterior no se toca, porque hay fotos que la citan.
3. **Parámetros como datos** (`p`, tratamiento de la evaluación no realizada): un valor de la comisión con los
   defectos de la política. En `US-MF-04b` rigen los defectos; `US-MF-04c` los hace editables por comisión.
4. **Foto:** tabla `resultado_de_cierre` de Analytics. Una fila por cierre: `comision_id`, `cerrada_en`, política y
   versión, parámetros, `calculado_en` y el resultado por estudiante (JSONB, con los dos componentes y el final).
   Reabrir y volver a cerrar produce otro `cerrada_en` y otra foto; las anteriores se conservan como historial.
5. **Lectura:** el reporte solo existe para una comisión cerrada (409 si está abierta). Analytics obtiene `cerrada_en`
   de Identidad por su puerto de comisiones y usa los puertos de lectura que ya tiene, con consultas por varios
   estudiantes a la vez (`ADR-032`); sin `ignore_imports` nuevos.
6. **PDF:** puerto propio en `entities/ports/` y adaptador `fpdf2` en `frameworks/adapters/`, en hilo aparte
   (`ADR-037`). Se compara con el de `US-MF-03` al implementar y, si el segundo uso lo justifica, se extrae la pieza
   común a `shared/` (decisión que `ADR-037` dejó para esta historia).
7. **Escenario de calidad:** con 10.800 evaluaciones guardadas, tomar la foto de una comisión de 60 y generar el
   PDF tarda menos de 2 s en la primera vez y menos de 1 s desde la foto. Se verifica con datos sembrados, a pedido
   (`MEDIR_RENDIMIENTO=1`), no en el CI.

## Justificación

La opción A no sirve como evidencia. La C rompe el orden de dependencias para guardar un dato que Analytics ya sabe
calcular. B2 resolvería el «cuándo» con más piezas y acoplaría el éxito del cierre al del cálculo; B1 es posible
porque, con la comisión cerrada, los datos no cambian: el cálculo es determinista y el primer pedido produce la
misma foto que habría producido el cierre. La separación en calculadores y política deja un solo lugar para cambiar
un criterio sin tocar lo ya entregado.

## Impacto en Configuración

- Migración nueva: tabla `resultado_de_cierre` (Analytics deja de ser solo lectura, con una escritura propia).
- `ComisionResumen` de Analytics suma `cerrada_en`; `publico.py` de Identidad lo publica.
- Dependencia de ejecución: ninguna nueva (`fpdf2`, `ADR-037`).
- Se regeneran la instantánea de OpenAPI y los tipos del frontend.
- `docs/architecture/` (componentes de Analytics y modelo de datos) y la matriz de trazabilidad.

## Consecuencias

- ✅ El reporte entregado se puede regenerar idéntico, aun si cambia el criterio.
- ✅ Un criterio nuevo es una versión nueva de la política, sin migrar datos.
- ✅ Identidad y el cierre no dependen del cálculo.
- ⚠️ Analytics pasa a tener una tabla propia y una escritura; `BC-analytics-modelo.md` («sin aggregate ni
  persistencia») se enmienda.
- ⚠️ Si el primer pedido falla a mitad, no queda foto y se reintenta; la idempotencia por `(comision_id, cerrada_en)`
  evita duplicados.
- ⚠️ El cálculo en vivo es relativo al grupo: un estudiante que se suma o se va de la comisión antes del cierre
  mueve las notas de los demás. La foto congela el resultado, pero no lo hace estable ante cambios de padrón previos
  al cierre.

## Enmienda — dónde viven los parámetros (`US-MF-04c`, 2026-12-07)

El punto 3 de la decisión se concreta así:

- Los parámetros se guardan en Analytics, dueño del cálculo, en la tabla `parametros_de_calculo` (una fila por
  comisión). Identidad no los conoce: guardarlos junto a la comisión le habría hecho saber de la política.
- Solo se cambian con la comisión abierta, por un docente asignado. La foto copia los que usó.
- Guardar mientras otro docente cierra puede quedar de un lado u otro del cierre; se acepta, porque la foto
  registra siempre los parámetros con que se calculó.
- Con «no se promedia», quien no hizo ninguna evaluación no tiene dato de ese componente y su final sale solo del
  componente en vivo (decisión de Víctor). La política sigue siendo `ponderada-v1`.

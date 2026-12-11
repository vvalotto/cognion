# US-RT-03: El cierre de una actividad no queda a medias y la nota final cuenta lo correcto

**Estado**: `Aprobada` (Víctor, 2026-12-10)
**Iteración / Sprint**: Iteración correctiva — Revisión técnica, historia 3 de 4
**Tipo**: `feature` (backend y frontend mínimo)
**Bounded Context**: `Actividad Evaluativa` (cierre) y `Analytics` (nota final); `Identidad` (cierre de la comisión)
**Agregados afectados**: `ActividadEvaluativaPeriodoAbierto` (consulta de estado), `Evaluacion` (solo cómo se finaliza)
**Hallazgos**: `ACT-DI-02` (crítica), `ACT-DR-01`, `ACT-DI-10` de Actividad Evaluativa; `ANA-DI-01` (crítica) y `ANA-DOC-03` de Analytics, de la [revisión técnica](../../revision-tecnica-2026-12/aplicacion/resumen-y-plan-consolidado.md)
**Pasos del plan**: `ACT-PR-02` y `ANA-PR-01`
**Issue**: [#768](https://github.com/vvalotto/cognion/issues/768)

---

## Fuente de verdad UX

- `docs/design/ux/prototipos/identidad-cierre-comision.html`, pantalla `#bloqueado`: línea nueva con las actividades abiertas o programadas.
- `docs/design/ux/prototipos/identidad-parametros-del-calculo.html`, pantalla `#s2`: el aviso de la vista previa dice que solo cuentan las actividades terminadas.
- `docs/design/ux/wireframes-identidad.md` §6.2 y §8.2.

Aprobados junto con la spec (gate de UX, 2026-12-10).

---

## Descripción (lenguaje de negocio)

Como **docente**,
quiero **que cerrar una actividad la cierre de verdad, aunque haya estudiantes respondiendo en ese momento, y que la nota final de una comisión cuente solo actividades que ya terminaron**,
para **que nadie siga respondiendo una actividad cerrada y que ningún estudiante tenga cero en una actividad que todavía no pudo rendir**.

---

## Especificación del comportamiento

Decidido por Víctor (2026-12-10): no se puede cerrar una comisión con actividades abiertas o programadas; entran en la nota las que ya terminaron.

### A. Una actividad cerrada no recibe respuestas (`ACT-PR-02`)

- «Abierta» es una sola idea: no cerrada a mano y con la fecha de hoy dentro de su período (la regla `esta_abierta` de la actividad).
- Registrar una respuesta y reanudar una evaluación exigen que la actividad esté abierta; si no, el mismo rechazo de hoy por fuera de período (`FueraDePeriodo`, 422). Antes miraban solo las fechas, así que una actividad cerrada a mano seguía aceptando respuestas hasta su fecha de cierre original.
- Finalizar y la revisión no cambian: finalizar siempre se puede.

### B. El cierre no queda a medias y se puede repetir (`ACT-PR-02`)

- Cerrar guarda el cierre y después finaliza las evaluaciones en curso o suspendidas de la actividad, una por una. Si una finalización choca con otra operación del estudiante (conflicto de concurrencia), **no corta el resto**: sigue con las demás y el cierre responde bien.
- **Cerrar una actividad ya cerrada se puede repetir:** no agrega eventos ni vuelve a avisar por correo, pero vuelve a finalizar las evaluaciones que hayan quedado. Responde 200 como el primer cierre (hoy 422 `ActividadYaCerrada`; esa regla de `INV-AE-04b` cambia para el cierre y se mantiene para modificar el período).
- **El verificador de vencimientos recoge lo que quede:** finaliza toda evaluación en curso o suspendida de una actividad cerrada a mano, igual que las de una actividad vencida. Un choque de concurrencia con una evaluación no corta la pasada: pasa a la siguiente y la reintenta en la corrida que sigue (`ACT-DI-10`).
- La finalización de una evaluación por el sistema ya es idempotente (la repetida es un no-op).

### C. Qué actividades entran en la nota final (`ANA-PR-01`)

Una actividad de la comisión está **terminada** si no fue eliminada y está cerrada a mano o su fecha de cierre ya pasó. Una abierta o una programada no está terminada.

- El resultado final (la foto al cerrar) y la vista previa cuentan **solo actividades terminadas** de la comisión. Antes contaban todas las de la comisión sin mirar sus fechas, y una actividad de la que nadie pudo rendir daba cero.
- Los informes de Analytics (desempeño, completitud, ranking) no cambian.
- Las fotos ya guardadas no se recalculan.

### D. No se cierra una comisión con actividades sin terminar (`ANA-PR-01`)

- Cerrar la comisión se rechaza (422 `comision_con_trabajo_en_curso`, el mismo código de hoy) si alguna actividad no eliminada de la comisión está **abierta o programada**. La respuesta suma `actividades` (cuántas) a `evaluaciones` y `sesiones`.
- El mensaje de error nombra las tres cuentas; la pantalla muestra una línea por cada una que sea mayor que cero.
- Una actividad de la comisión y de otras comisiones también la bloquea: la comisión no puede cerrarse hasta que termine, se cierre o se elimine (si nadie la inició, `US-MF-02`).

### E. Pantallas

- **Detalle de la comisión, aviso de cierre bloqueado:** además de evaluaciones y sesiones, una línea «N actividades abiertas o programadas: esperá a que terminen, cerralas o eliminalas».
- **Vista previa del resultado final:** el aviso ámbar agrega «Solo cuentan las actividades terminadas».

---

## Criterios de aceptación

```gherkin
Escenario: Responder una actividad cerrada
  Dado una evaluación en curso de una actividad que el docente cerró a mano
  Cuando el estudiante responde una pregunta
  Entonces se rechaza como fuera de período y no se registra la respuesta

Escenario: Reanudar una actividad cerrada
  Dado una evaluación suspendida de una actividad cerrada a mano
  Cuando el estudiante intenta reanudarla
  Entonces se rechaza como fuera de período

Escenario: Cierre con un choque de concurrencia
  Dado una actividad con tres evaluaciones en curso y una de ellas choca al finalizarse
  Cuando el docente la cierra
  Entonces el cierre responde bien y las otras dos quedan finalizadas

Escenario: Repetir el cierre
  Dado una actividad cerrada que dejó una evaluación sin finalizar
  Cuando el docente vuelve a cerrarla
  Entonces responde bien, finaliza la que quedó, no agrega eventos y no vuelve a avisar por correo

Escenario: El verificador termina lo que quedó
  Dado una actividad cerrada a mano con una evaluación en curso
  Cuando corre el verificador de vencimientos
  Entonces la evaluación queda finalizada

Escenario: Un choque no corta el verificador
  Dado dos evaluaciones en curso de actividades vencidas y la primera choca al finalizarse
  Cuando corre el verificador
  Entonces la segunda queda finalizada y la primera se reintenta en la corrida siguiente

Escenario: La nota no cuenta actividades sin terminar
  Dado una comisión con una actividad terminada en la que una estudiante sacó 10 y otra programada para el mes que viene
  Cuando se calcula la vista previa
  Entonces la nota de la estudiante es 10, como si la programada no existiera

Escenario: Una actividad abierta tampoco cuenta
  Dado una actividad abierta que nadie inició
  Cuando se calcula la vista previa
  Entonces no figura en el resultado

Escenario: No se cierra con una actividad programada
  Dado una comisión con una actividad programada
  Cuando el docente intenta cerrarla
  Entonces recibe 422 con una actividad y la comisión sigue abierta

Escenario: No se cierra con una actividad abierta
  Dado una comisión con una actividad abierta
  Cuando el docente intenta cerrarla
  Entonces recibe 422 con una actividad

Escenario: Se cierra cuando todas terminaron
  Dado una comisión cuyas actividades están cerradas, vencidas o eliminadas
  Cuando el docente la cierra
  Entonces se cierra y el resultado cuenta las cerradas y las vencidas

Escenario: Una eliminada no bloquea ni cuenta
  Dado una actividad programada que el docente eliminó
  Cuando cierra la comisión
  Entonces se cierra y la actividad no figura en el resultado

Escenario: Aviso de cierre bloqueado @frontend
  Dado el cierre rechazado por 2 actividades sin terminar
  Cuando se muestra el aviso
  Entonces dice «2 actividades abiertas o programadas» con lo que se puede hacer

Escenario: Aviso de la vista previa @frontend
  Dado la vista previa calculada
  Cuando se muestra
  Entonces el aviso dice que solo cuentan las actividades terminadas
```

---

## Fuera de alcance

- `ANA-DI-02` (la foto se toma al primer pedido y no al cerrar), `ANA-PR-02` (preguntas sin responder en informes) y `ANA-PR-03` (publicar las reglas de actividad desde `publico.py`): otras historias.
- Notificar al estudiante que su evaluación se cerró: el aviso de cierre de la actividad ya existe.
- Cambiar las fechas de una actividad existente: no se modifica.

---

## Documentación a actualizar

- `ADR-041` (nuevo): cierre repetible y qué actividades entran en la nota; enmienda a `ADR-038`.
- `BC-actividad-evaluativa-modelo.md`: `INV-AE-04b`, cierre, verificador.
- `BC-analytics-modelo.md`: qué actividades entran (`ANA-DOC-03`).
- `docs/traceability/matrix.md` y `CHANGELOG.md`.

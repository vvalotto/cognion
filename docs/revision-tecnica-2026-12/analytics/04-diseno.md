# Analytics — Revisión de arquitectura y diseño detallado

> Commit `78b9179`, 2026-12-08. Leídos el motor de cálculo, los casos de uso, los adaptadores de
> lectura, los repositorios, los controllers y las rutas; presenters, esquemas y el PDF solo en
> parte. «Reproducido» significa: ejecutado contra la API en proceso y una base descartable
> ([guion](../corridas/2026-12-08-78b9179/reproducciones/analytics.py.txt)).

## Conclusión

**El motor de cálculo está bien diseñado; falla en qué actividades le entran.** Hay **1 hallazgo
crítico**: el resultado final de una comisión cuenta como 0 las actividades que nadie llegó a poder
rendir. Los tres defectos principales están reproducidos.

## Decisiones, una por una

| Tema | Evaluación |
|---|---|
| Lectura directa de datos de otros contextos (`ADR-026`) | Razonable a esta escala; el precio es repetir reglas ajenas (`ANA-SO-01`) |
| Motor de cálculo puro, con política versionada (`ADR-038`) | Acertado: aislado, con decimales y un solo redondeo |
| Foto inmutable del resultado | Acertada. Repetir el pedido no la duplica |
| Tomar la foto al primer pedido y no al cerrar | Su justificación («los datos no cambian») no se cumple (`ANA-DI-02`) |
| Parámetros por comisión | Se guardan solo con la comisión abierta y la foto los copia |
| Autorización | Todas las rutas exigen rol; los informes, docente de la materia o de la comisión |

## Críticas

### ANA-DI-01 — El resultado final cuenta como 0 actividades que nadie pudo rendir

El cálculo toma todas las actividades asignadas a la comisión sin mirar sus fechas
(`actividades_visibles`), y cerrar la comisión solo se impide si hay algo **empezado**.

- **Reproducido:** una estudiante con 10 en la única actividad disponible; se programa otra para el
  mes siguiente; la comisión se cierra sin aviso (`200`) y el resultado final es **5**.
- Pasa igual con una actividad abierta que todavía nadie empezó.
- **Efecto:** notas finales mal calculadas, congeladas en la foto y en el reporte.
- **Cómo salvarlo hoy:** antes de cerrar, eliminar las actividades programadas y mirar en la vista
  previa que las notas sean las esperadas. Si ya se cerró: reabrir, eliminar y volver a cerrar.

## Mayores

### ANA-DI-02 — El resultado de una comisión cerrada puede cambiar antes de la foto

Una actividad creada **sin comisiones** vale para todas, también para las ya cerradas: crearla solo
controla las comisiones que se nombran.

- **Reproducido:** comisión cerrada con nota 10; otro curso de la materia crea una actividad sin
  comisiones; el primer pedido del resultado da **5**. Reabrir no lo arregla si la otra comisión ya
  la rindió, porque no se puede eliminar.
- La pantalla pide el resultado apenas se cierra, así que ocurre solo si ese pedido falla o el cierre
  se hace por la API. La decisión «comisión obligatoria» (`ACT-PR-01`) lo corrige para las
  actividades nuevas, no para las ya creadas.

### ANA-DI-03 — Los informes y la nota final no cuentan lo mismo

Los porcentajes de desempeño, evolución, tasa de error y preguntas falladas miran solo lo
respondido. La nota final cuenta las preguntas sin responder como incorrectas.

- **Reproducido:** respondió bien 1 de 3: el desempeño de la comisión muestra **100 %** y la nota de
  evaluaciones es **3,3**.
- **Efecto:** el docente ve como alumno sin dificultades a quien dejó casi todo sin responder.

## Menores

- **ANA-DI-04:** cada informe lee y reconstruye en memoria todos los eventos involucrados. El
  escenario de calidad se midió solo para la foto del cierre.
- **ANA-DI-05:** unidad, tema y enunciado salen de la pregunta actual: editarla reclasifica las
  respuestas viejas (relacionado con `BAN-DI-01`).
- **ANA-DI-06:** los informes usan solo las comisiones activas: de una dada de baja no se pueden
  consultar los informes por comisión y las sesiones en vivo quedan sin horario. Visto en el código.

## Relacionado con otros contextos

- `ACT-DI-01`: las respuestas de estudiantes ajenos entran en la tasa de error y el ranking de
  preguntas cuando se pide la materia completa.
- `ACT-PR-01` (comisión obligatoria) deja sin sentido la regla «vacío = todas» en tres lugares de
  este contexto.

## Decisiones que conviene revisar

1. Qué actividades entran en la nota final. Propuesta: las que ya cerraron o se abrieron antes del
   cierre de la comisión y tuvieron tiempo de rendirse; y que no se pueda cerrar con actividades
   abiertas o programadas.
2. Enmendar `ADR-038` o tomar la foto al cerrar.
3. Si los informes deben contar las preguntas sin responder.

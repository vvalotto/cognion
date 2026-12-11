# Actividad Evaluativa — Revisión de arquitectura y diseño detallado

> Commit `78b9179`, 2026-12-08. Leídos agregados, event store, casos de uso, rutas, proyecciones y
> canal en vivo; eventos, presenters, constancia y consultas SQL solo en parte. «Reproducido»
> significa: ejecutado contra la API en proceso y una base descartable
> ([guion](../corridas/2026-12-08-78b9179/reproducciones/actividad-evaluativa.py.txt)).

## Conclusión

**El núcleo está bien modelado; fallan los controles alrededor de él.** Los agregados, el event
sourcing y la concurrencia optimista hacen su trabajo. Hay **3 hallazgos críticos**, los tres
reproducidos: cualquier estudiante puede rendir cualquier actividad; un cierre puede quedar a
medias y seguir recibiendo respuestas; y dar de baja una pregunta puede dejar una actividad sin
poder iniciarse.

## Decisiones, una por una

| Tema | Evaluación |
|---|---|
| Dos agregados por modalidad (actividad y evaluación; sesión y participación) | Acertado: evita que los estudiantes compitan por el mismo stream |
| Event sourcing (`ADR-002`) | Bien aplicado; los eventos están versionados y la eliminación es un evento |
| Concurrencia optimista | Protege cada stream. Las operaciones que tocan varios no la tratan (`ACT-DI-02`) |
| Proyecciones en vivo | Se escriben en la misma transacción que el evento: no quedan desfasadas |
| Reglas del agregado | Estados y transiciones bien protegidos. «Actividad cerrada» no se consulta al responder |
| Autorización | La del modo en vivo es sólida. En período abierto falta la del estudiante (`ACT-DI-01`) |
| Canal en tiempo real | Autorizado por comisión; un solo proceso (`ADR-005`, `IM-05`) |

## Críticas

### ACT-DI-01 — Cualquier estudiante puede rendir cualquier actividad

`iniciar_evaluacion.py` comprueba que el estudiante exista, no que la actividad sea de su materia
ni de su comisión. La restricción de comisiones solo filtra el listado.

- **Reproducido:** un estudiante de otra materia inició una actividad restringida a una comisión,
  respondió, la finalizó y vio la corrección.
- **Efecto:** quien reciba el identificador de una actividad puede ver sus preguntas y respuestas
  antes que sus destinatarios, y sus resultados entran en las métricas.

### ACT-DI-02 — Un cierre puede quedar a medias y seguir recibiendo respuestas

`cerrar_actividad.py` guarda el cierre y después finaliza las evaluaciones una por una. Si un
estudiante responde en ese momento, la finalización choca y se corta el resto. Además
`registrar_respuesta` y `reanudar_evaluacion` miran las fechas, no si la actividad fue cerrada.

- **Reproducido** (una de cuatro pruebas, con 8 estudiantes): el cierre devolvió `409` y después
  **6 de 8** siguieron respondiendo. Reintentar el cierre devuelve `422`: ya figura cerrada.
- **Efecto:** el docente cree que no cerró, no puede volver a intentarlo, no sale el aviso de cierre
  y las evaluaciones quedan abiertas hasta la fecha de cierre original.

### ACT-DI-03 — Dar de baja una pregunta puede dejar una actividad sin poder iniciarse

La cantidad de preguntas se valida al crear la actividad (INV-AE-01) y el sorteo se hace al
iniciar, con `random.sample`, sin volver a validar.

- **Reproducido:** actividad de 3 preguntas sobre un banco de 3; se dio de baja una; al iniciar,
  **error 500**. Les pasa a todos los estudiantes que todavía no empezaron.

## Mayores

### ACT-DI-04 — Cualquier docente puede leer cualquier evaluación

La ruta de revisión no verifica nada cuando quien pide es Docente, y el listado de sesiones en vivo
no verifica la comisión. **Reproducido** con un docente recién autoregistrado (`ADR-020`) y sin
comisión: vio la revisión de un estudiante y listó las sesiones de una comisión ajena. Necesita
conocer los identificadores. El modelo aprobado de Analytics (§8.4, punto 3) ya decidía que la
revisión fuera solo para el docente de la materia: no se implementó.

### ACT-DI-05 — La autorización está copiada

Existe `VerificarAutorizacionComisionService` (lo usan seis casos de uso), pero diez repiten la
comprobación a mano. Todos la omiten si `docente_id` llega vacío.

## Menores

- **ACT-DI-06:** el canal en vivo envía a los conectados de a uno y sin tiempo límite: uno lento
  demora al resto y al docente. No se midió.
- **ACT-DI-07:** buscar evaluaciones sin finalizar lee todos los eventos de todas las evaluaciones
  de la historia, y el verificador lo hace cada 2 minutos. Crece sin tope.
- **ACT-DI-08:** el token del canal en vivo viaja en la dirección, así que puede quedar en los
  registros del servidor. En los de la aplicación sale enmascarado (verificado en la iteración
  Transversal) y el `Caddyfile` no registra accesos. No se verificó en un servidor.
- **ACT-DI-09:** en vivo, una respuesta simultánea con el cierre de la pregunta puede aceptarse y no
  figurar en el ranking publicado. Visto en el código.
- **ACT-DI-10:** el verificador de vencimientos corta la pasada ante el primer choque de
  concurrencia; la siguiente lo reintenta. Visto en el código.

## Relacionado con otros contextos

- `BAN-DI-01` (editar una pregunta usada) afecta sobre todo a este contexto.
- `NOT-DI-01` a `03`: crear, cerrar y eliminar actividades envían los correos dentro del request.

## Decisiones que conviene revisar

1. Definir en el modelo **quién puede rendir** una actividad: hoy solo habla de visibilidad.
2. Que «cerrada» sea una condición que se comprueba al responder, de modo que el cierre no dependa
   de recorrer todas las evaluaciones con éxito.

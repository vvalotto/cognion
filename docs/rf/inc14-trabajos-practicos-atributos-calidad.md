# Incremento 14 — Evaluación de trabajos prácticos: atributos de calidad

> Fecha: 2026-12-31. Estado: escenarios validados con Víctor, que responde como Product Owner y como arquitecto.
> Complementa a [`RNF_v1.md`](RNF_v1.md), que no se modifica: acá está solo lo que este módulo cambia o agrega.
> Requerimientos: [`RF-27` a `RF-34`](inc14-trabajos-practicos-requerimientos.md).

## Qué cambia respecto de Cognión

El docente evalúa **desde el celular, durante la exposición de un grupo o después**. Hasta ahora sus tareas se pensaron
para una computadora.

## Atributos priorizados

| # | Atributo | Prioridad | Descripción breve | Respecto de `RNF_v1` |
|---|---|---|---|---|
| 1 | Seguridad | Alta | Nadie ve notas que no le corresponden | Se amplía: además del rol, importa el grupo y quién evaluó |
| 2 | Usabilidad | Alta | Evaluar con una mano mientras se escucha al grupo | Se amplía: tarea del docente en el celular |
| 3 | Trazabilidad | Alta | Poder responder un reclamo sobre cualquier nota anterior | Nuevo (se apoya en Observabilidad) |
| 4 | Confiabilidad | Media | Lo que figura como guardado no se pierde | Se aplica a la evaluación docente |
| 5 | Exactitud del cálculo | Media | La nota es correcta y se ve cómo se llegó a ella | Nuevo |

Rendimiento, disponibilidad, mantenibilidad y administrabilidad quedan como en `RNF_v1.md`.

## Escenarios

### Seguridad

**Escenario 1 — Un estudiante intenta ver notas ajenas**
- **Contexto:** estudiante con sesión iniciada; hay entregas cerradas de varios grupos.
- **Estímulo:** pide las notas de otro grupo, incluso cambiando la dirección a mano.
- **Respuesta esperada:** el sistema lo rechaza.
- **Medida:** ninguna consulta de la API le devuelve datos de otro grupo ni la nota oral de un compañero.

**Escenario 2 — Un docente mira lo de otro antes de confirmar**
- **Contexto:** varios docentes evalúan al mismo grupo; uno todavía no confirmó.
- **Estímulo:** abre la evaluación de ese grupo.
- **Respuesta esperada:** ve quiénes ya evaluaron, pero no qué pusieron.
- **Medida:** los valores ajenos no salen del servidor hasta que ese docente confirma (no alcanza con ocultarlos en pantalla).

### Usabilidad

**Escenario — Evaluar durante la exposición o después**
- **Contexto:** docente en el aula, con el celular en vertical y una mano.
- **Estímulo:** va marcando criterios mientras el grupo expone, o completa después.
- **Respuesta esperada:** puede marcar, dejar, retomar y corregir sin perder lo hecho.
- **Medida:** un toque por criterio, sin zoom ni teclado, salvo la observación. Se comprueba en el iPhone de Víctor.
  ⚠️ Abierto: tiempo máximo para evaluar un grupo; se mide con el prototipo.

### Trazabilidad

**Escenario — Un estudiante reclama una nota**
- **Contexto:** la entrega está cerrada, quizá hace meses.
- **Estímulo:** el estudiante reclama la nota de cualquier entrega anterior.
- **Respuesta esperada:** un docente de la comisión ve qué puso cada docente, cuándo, y qué se cambió.
- **Medida:** toda nota cerrada se puede reconstruir, incluidas las correcciones y reaperturas, con autor y fecha.

### Confiabilidad

**Escenario — Se corta la conexión mientras se marca**
- **Contexto:** docente evaluando; la conexión del aula normalmente es buena.
- **Estímulo:** se corta la red.
- **Respuesta esperada:** avisa que no se guardó y reintenta.
- **Medida:** cero pérdida de lo que figura como guardado.

### Exactitud del cálculo

**Escenario — Se calcula una cursada completa**
- **Contexto:** notas reales de una cursada ya evaluada en planilla, en una base local.
- **Estímulo:** se calculan las notas de entregas y las finales.
- **Respuesta esperada:** el resultado es el de la planilla (70/20/10) y se ve cómo se llegó a cada nota.
- **Medida:** coinciden los 12 grupos y los 31 estudiantes de esa planilla.

## Restricciones

- **Solo con conexión**, como el resto de Cognión.
- **Datos personales:** las planillas reales no se copian al repositorio ni a los datos de prueba.

## Compromisos

- **Confiabilidad y simplicidad:** no se evalúa sin conexión, porque la red del aula es buena. Si falla, se anota en papel y
  se carga después.
- **Independencia y visibilidad:** un docente no ve lo de los demás hasta confirmar, aunque eso impida coordinar en el sistema.

## Sin definir

- Tiempo máximo para evaluar un grupo.
- ~~Qué ve el estudiante mientras una entrega está reabierta~~: «En revisión», sin nota (event storming, 2026-12-31).

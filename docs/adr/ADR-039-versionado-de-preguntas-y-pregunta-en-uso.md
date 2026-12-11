# ADR-039 — Editar una pregunta crea una versión nueva y una pregunta en uso no se da de baja

**Estado:** Aceptado (Víctor, 2026-12-09)
**Fecha:** 2026-12-09
**Origen:** revisión técnica de 2026-12 ([`docs/revision-tecnica-2026-12/`](../revision-tecnica-2026-12/)); Issue [#766](https://github.com/vvalotto/cognion/issues/766) (`US-RT-01`). Enmienda `INV-BP-04` del modelo de Banco de Preguntas.

---

## Contexto

La revisión encontró tres fallas del mismo origen: una pregunta guardada se puede cambiar o dar de baja sin que nadie mire quién la usa.

- **Editar reescribía lo ya respondido.** `PUT /preguntas/{id}` mutaba la fila. Una evaluación finalizada guarda la respuesta del estudiante como el índice de la opción; la revisión y la constancia leen la pregunta *vigente*. Reordenar las opciones cambiaba, hacia atrás, qué había elegido el estudiante y si había acertado.
- **Una evaluación en curso se corregía contra otra pregunta.** El set se sortea al iniciar, pero el contenido se lee al responder.
- **La baja podía dejar una actividad sin poder iniciarse**, y entonces `random.sample` fallaba con `ValueError` (500) al primer estudiante.

## Opciones consideradas

**Cómo conservar lo que vio el estudiante**

- **A. Copiar la pregunta dentro de cada evaluación** (snapshot en `PreguntaAsignada`). Cambia el formato de los eventos (`ADR-002`, `DM-01`) y exige migrar o convivir con dos formatos.
- **B. Versionar la pregunta en Banco:** cada edición crea una fila nueva y deja la anterior inactiva. No toca los eventos ni a Actividad Evaluativa; las evaluaciones ya apuntan al `id` de la versión que sortearon.

**Cuándo rechazar una baja**

- **C. Rechazar siempre que haya actividades en la materia.** Bloquea demasiado: casi siempre hay alguna.
- **D. Rechazar solo si el conjunto que sortea una actividad que todavía puede iniciarse queda con menos preguntas activas que `cantidad_preguntas`, o si una sesión en vivo sin terminar la contiene.**

## Decisión

**B y D.**

1. **Toda edición que cambia algo crea una versión nueva.** Misma `banco_id` y tipo, `id` nuevo, `fecha_creacion` de la original (conserva su lugar en el listado); la anterior queda `activa = false` con su contenido intacto. Si nada cambia, se devuelve la misma y no se guarda nada. La entidad no se modifica a sí misma: devuelve la versión siguiente y el caso de uso da de baja la actual después de verificar el uso.
2. **Concurrencia.** El reemplazo es un `UPDATE … WHERE id = :anterior AND activa` y exige una fila afectada; si no, `PreguntaInactiva` (409). Dos ediciones simultáneas dejan una sola versión activa.
3. **Una sola regla de «en uso»** (`VerificarPreguntaEnUsoService`), para la baja y para el cambio de unidad o tema (las dos sacan la pregunta de un conjunto):
   - una actividad que todavía puede iniciarse (no cerrada, no vencida, no eliminada) sortea de un conjunto (materia, y unidad y tema si los fija); si la pregunta sale de él y quedarían menos activas que las que sortea, se rechaza;
   - solo en la baja: una sesión en vivo en espera o en curso que la contenga la bloquea, aunque sobren (su conjunto es fijo);
   - cambiar solo el texto, las opciones o los niveles no saca la pregunta de ningún conjunto y no se verifica.
   Rechazo: `PreguntaEnUso` (409, `detail.codigo = "pregunta_en_uso"`), con el motivo en el mensaje.
4. **Cómo lo ve Banco sin importar a Actividad Evaluativa** (`ADR-033`): puerto `UsoDePreguntasPort` en `entities/ports/` de Banco, declarado en `frameworks/conexiones.py` y conectado desde `src/composicion/` con `UsoDePreguntas` de `actividad_evaluativa/publico.py`. Son dos entradas más en el contrato de composición.
5. **Resguardo al iniciar** (defensa en profundidad, por datos anteriores): si el conjunto activo tiene menos preguntas que las que sortea, `iniciar_evaluacion` responde `ActividadSinPreguntasSuficientes` (409), no 500. Es un conflicto y no `PreguntasInsuficientes` (422, al crear), porque el estudiante no puede resolverlo.

## Impacto en Configuración

- Sin migración. `PreguntaEditada` suma `version_anterior_id` (opcional).
- El `id` de una pregunta cambia al editarla: el frontend ya navega al banco tras guardar y no conserva el `id` viejo.
- Se regeneran la instantánea de OpenAPI y los tipos del frontend (solo cambian las descripciones de las dos operaciones).
- `ignore_imports` del contrato de composición: +2 entradas, fijadas en `test_guardas_con_excepciones.py`.
- `BC-banco-preguntas-modelo.md` (`INV-BP-04`) y la matriz de trazabilidad.

## Consecuencias

- ✅ La revisión, la constancia y la corrección de una evaluación en curso no cambian por editar la pregunta.
- ✅ Ninguna actividad que puede iniciarse queda sin preguntas por una baja o por mover una pregunta de tema.
- ✅ No cambia el formato de los eventos ni hay que migrar.
- ⚠️ Las preguntas inactivas acumulan versiones (una fila por edición). El volumen es de decenas por materia.
- ⚠️ Analytics lee metadatos de `PreguntaPlantillaModel` por `id`: una evaluación vieja sigue mostrando los metadatos de la versión que sorteó, que es lo correcto.
- ⚠️ El docente puede quedar bloqueado si no entiende el motivo; el mensaje nombra la actividad o la sesión (por fecha de creación) y la salida (agregar preguntas, cerrar la actividad, esperar).
- ⚠️ Una actividad que ya estaba corta antes de esta regla no se corrige sola; el resguardo al iniciar la deja en 409.

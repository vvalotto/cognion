# Spike AQ-01 — ¿Cuánto cuesta agregar un tipo de pregunta?

> Fecha: 2026-11-28 · Paso 1 (Confirmar) de la Iteración 3 del Incremento 12 · Código base: `develop` en `02243fd` (`v1.0.1`)
> Hallazgos: [`AQ-01`](../../revision-diseno-2026-11/06-atributos-de-calidad.md) y [`DM-05`](../../revision-diseno-2026-11/04-dominio-y-event-sourcing.md)

## Qué se hizo

Se agregó un tercer tipo, **respuesta numérica con tolerancia**, **solo en backend**, en la rama local descartable `spike/aq-01-respuesta-numerica` (commit `0a2ee38`; no se empuja ni se mergea). Se probó de punta a punta contra una base descartable: alta, edición, listado, sesión en vivo (corrige con tolerancia y puntúa) y evaluación de período abierto con su revisión.

El escenario de `RNF_v1.md`: agregar un tipo en un día **sin tocar sesiones, puntaje ni analytics**.

## Resultado

**El escenario no se cumple: hay que tocar Actividad Evaluativa.**

| Contexto | Archivos | Cuáles |
|---|---|---|
| Banco de Preguntas | 15 | `entities/` 4 · `use_cases/` 3 (uno nuevo) · `interface_adapters/` 3 · `frameworks/` 5 |
| **Actividad Evaluativa** | **5** | `pregunta_consulta_port`, `pregunta_consulta_port_in_process`, `api/schemas`, `pregunta_presentada`, `responder_pregunta_en_vivo` |
| Puntaje | 0 | |
| Analytics | 0 | |
| Migraciones | 1 | dos columnas nuevas en `pregunta_plantilla` |
| **Total backend** | **21** | unas 300 líneas agregadas en `src/` |

**Frontend (estimado por lectura, no implementado):** unos 11 archivos existentes que dependen del tipo (`banco-preguntas-api`, `Banco`, `EditarPregunta`, `router`, `opciones-en-vivo`, tipos del canal y de la API en vivo, `PreguntaActiva`, `StagePreguntaOpciones`, `vista-estudiante`, `RendirEvaluacion`, `RevisionEvaluacionContenido`) más una pantalla de alta nueva.

**Tiempo:** 4 min 31 s del agente hasta tener el flujo funcionando. No mide el "día" del escenario para una persona, y el spike no incluyó frontend, tests propios, importación JSON ni carga inicial. El escenario se juzga por los archivos tocados.

## Lo que mostró ejecutarlo y no la lectura

1. **El tipo se deduce de la ausencia de opciones.** `opciones is None` significa "Verdadero/Falso" para todo lo que consume `ContenidoPregunta`. Hubo que agregar un `tipo` explícito en el puerto.
2. **Hay una validación de forma en la API de Actividad Evaluativa** que solo admite `{opcion_indice}` o `{valor}`: la respuesta en vivo numérica devolvía 422 hasta ampliarla. La lista del informe no la tenía.
3. **Período abierto no valida la forma:** acepta cualquier diccionario como respuesta. Es la inconsistencia inversa.
4. **El histograma agrupa por valor distinto** (`"10.3"`): para un tipo numérico no sirve, y es una decisión de diseño, no solo de código.
5. **`DesignReviewer` bloquearía el push:** `PreguntaConsultaPortInProcess` pasa a WMC 27 (tope 25) al sumar la tercera rama.

Guardas que fallaron, todas esperables: la instantánea de OpenAPI y cuatro tests del `PreguntasController` (su constructor recibe un caso de uso más). `mypy` y los 9 contratos de `import-linter` pasaron.

## Alcance que se propone para `DM-05` (`US-12.3.3`)

**Objetivo medible:** repetir este spike y tocar **0 archivos de Actividad Evaluativa**.

1. Cada tipo de pregunta de Banco sabe corregir una respuesta, describir su respuesta correcta y decir cuál es su `tipo`.
2. La respuesta del alumno deja de ser un `dict` sin tipo: Banco valida su forma, igual para período abierto y en vivo.
3. La clave del histograma la decide Banco.
4. Actividad Evaluativa deja de preguntar `isinstance` y de conocer las claves del contenido.

**Queda fuera:** la interfaz pública de Banco (`AC-01`, Iteración 4); el adaptador sigue importando sus internos. Tampoco se agrega el tipo numérico: es funcionalidad nueva.

## Segunda medición, después de `US-12.3.3` (2026-11-29)

Mismo tipo numérico, aplicado sobre la rama de la historia en `spike/aq-01-segunda-medicion` (commit `c788a7c`, local; no se empuja ni se mergea). Los cambios de Banco son los del primer spike más la clase `ReglaNumerica`.

| Contexto | Antes | Ahora |
|---|---|---|
| Banco de Preguntas | 15 | 16: `entities/` 5 · `use_cases/` 3 · `interface_adapters/` 3 · `frameworks/` 5 |
| **Actividad Evaluativa** | **5** | **0** |
| Puntaje, Analytics, `shared/` | 0 | 0 |
| Migraciones | 1 | 1 |

**Criterio de salida cumplido:** agregar el tipo no toca Actividad Evaluativa.

Probado de punta a punta contra una base descartable (2 tests del spike): en vivo (tipo, corrección con tolerancia, puntaje, histograma `"10.3"`, respuesta correcta) y período abierto (edición, listado, respuesta, finalización y revisión). `mypy` pasó. No se corrieron sobre el spike la suite completa, DesignReviewer ni `import-linter`, ni se tocó el frontend.

Sigue como estaba: el histograma por valor distinto no sirve para un tipo numérico (decisión de diseño pendiente si el tipo se agrega).

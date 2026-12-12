# US-RT-07: Edición de verdadero/falso y tests de materias

**Estado**: `Aprobada` (Víctor, 2026-12-12)
**Iteración / Sprint**: Iteración correctiva 2 — Revisión técnica, historia 1 de 3
**Tipo**: `fix` (backend; sin pantallas nuevas) y `test`
**Bounded Context**: `Banco de Preguntas`
**Agregados afectados**: `PreguntaPlantilla` (verdadero/falso) y `Materia` (solo tests)
**Hallazgos**: `BAN-DI-02` y `BAN-AA-04` de la [revisión técnica](../../revision-tecnica-2026-12/banco-preguntas/04-diseno.md)
**Pasos del plan**: `BAN-PR-02`, `BAN-PR-05` ([plan](../../plans/correctiva-rt-2/plan.md))
**Issue**: [#772](https://github.com/vvalotto/cognion/issues/772)

---

## Fuente de verdad UX

No cambia ninguna pantalla. El formulario de edición ya manda la respuesta correcta al guardar un verdadero/falso; el defecto está en la API, que acepta el pedido sin ella. El rechazo nuevo llega por el mismo canal de error que ya muestra el formulario.

---

## Descripción (lenguaje de negocio)

Como **docente**,
quiero **que una pregunta de verdadero/falso nunca cambie sola su respuesta correcta al editarla**,
para **que corregir un error de redacción no invierta, sin aviso, lo que cuenta como acierto**.

Como **responsable del sistema**,
quiero **que las operaciones que renombran, reactivan y borran materias tengan tests**,
para **poder tocarlas, o las que las rodean, sin romper en silencio una operación que borra datos**.

---

## Especificación del comportamiento

### A. Editar un verdadero/falso exige la respuesta correcta (`BAN-PR-02`)

- Hoy: si el pedido de edición no trae `respuesta_correcta` (falta o viene `null`), el caso de uso la convierte en `False`. Reproducido: una pregunta con «Verdadero», editada solo en su texto, respondió `200` con `respuesta_correcta: false`.
- Ahora: editar una pregunta de verdadero/falso sin `respuesta_correcta` se rechaza con **422** y el mensaje «Una pregunta de verdadero/falso necesita su respuesta correcta». No se crea versión nueva ni se toca la pregunta.
- `false` explícito sigue siendo una respuesta válida: la edición lo guarda como siempre.
- Una pregunta de opción múltiple no se ve afectada: sigue tomando `opciones` y no mira `respuesta_correcta`.
- La regla vive en el dominio (el error es una categoría de regla violada, `ReglaViolada`) y la traduce el manejador único a HTTP, sin código nuevo en el router.

### B. Tests de las operaciones de materias (`BAN-PR-05`)

No cambia ningún comportamiento. Se agregan tests de integración contra la API y la base, y del repositorio, de:

- **Renombrar** (`PATCH /materias/{id}`): el nombre nuevo se guarda; un nombre ya usado por otra materia da 409; repetir el nombre propio es válido; una materia que no existe da 404; un docente recibe 403.
- **Reactivar** (`POST /materias/{id}/activar`): una materia deshabilitada vuelve a listarse; una que no existe da 404; un docente recibe 403.
- **Eliminar** (`DELETE /materias/{id}`): sin preguntas ni comisiones se borra de verdad (204) y se borra también su banco; con preguntas o con comisiones queda deshabilitada (200, `activa = false`) y sus datos siguen ahí; una que no existe da 404; un docente recibe 403.
- **Repositorio:** `actualizar` guarda el nombre y `activa`; `eliminar` borra la materia y su banco y no toca otras materias.

---

## Criterios de aceptación

```gherkin
Escenario: Editar el texto de un verdadero/falso sin mandar la respuesta
  Dado una pregunta de verdadero/falso con respuesta correcta «Verdadero»
  Cuando el docente la edita cambiando solo el texto y sin respuesta correcta
  Entonces responde 422 con el mensaje de la respuesta faltante y la pregunta no cambia

Escenario: Editar un verdadero/falso mandando la respuesta
  Dado una pregunta de verdadero/falso con respuesta correcta «Verdadero»
  Cuando el docente la edita cambiando el texto y mandando «Verdadero»
  Entonces se crea la versión nueva con «Verdadero»

Escenario: Cambiar la respuesta a Falso a propósito
  Dado una pregunta de verdadero/falso con respuesta correcta «Verdadero»
  Cuando el docente la edita mandando «Falso»
  Entonces se crea la versión nueva con «Falso»

Escenario: Renombrar una materia
  Dado una materia existente
  Cuando el administrador la renombra con un nombre libre
  Entonces el nombre queda guardado

Escenario: Renombrar con el nombre de otra materia
  Dado dos materias
  Cuando el administrador renombra una con el nombre de la otra
  Entonces responde 409 y el nombre no cambia

Escenario: Reactivar una materia deshabilitada
  Dado una materia deshabilitada
  Cuando el administrador la reactiva
  Entonces vuelve a aparecer en los listados

Escenario: Eliminar una materia sin datos
  Dado una materia sin preguntas ni comisiones
  Cuando el administrador la elimina
  Entonces responde 204 y la materia y su banco ya no existen

Escenario: Eliminar una materia con datos
  Dado una materia con preguntas o con comisiones
  Cuando el administrador la elimina
  Entonces queda deshabilitada y sus datos siguen ahí

Escenario: Un docente no administra materias
  Dado un docente
  Cuando intenta renombrar, reactivar o eliminar una materia
  Entonces responde 403
```

---

## Fuera de alcance

- Qué admite una materia dada de baja (`BAN-PR-03`, `US-RT-10`) y el servicio único de autorización (`BAN-PR-04`).
- Cualquier cambio de pantalla.
- Validar que una pregunta de opción múltiple editada traiga sus opciones: ya se rechaza con `OpcionesInvalidas` (422).

## Riesgos y cuidados

- **Datos existentes:** ninguno; no hay migración. Lo ya guardado no cambia.
- **Compatibilidad:** un cliente que editaba un verdadero/falso sin mandar la respuesta recibía 200 y la dejaba en «Falso»; ahora recibe 422. La pantalla del proyecto siempre la manda, así que no se ve afectada. Se declara en el `CHANGELOG`.
- **API:** el contrato (`openapi.json`) no cambia: el 422 ya figura en la operación.

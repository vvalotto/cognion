# US-RT-10: Consistencia de reglas repetidas y criterio de los informes

**Estado**: `Aprobada` (Víctor, 2026-12-14, con el rótulo en los informes)
**Iteración / Sprint**: Iteración correctiva 3 — Revisión técnica, historia 3 de 3
**Tipo**: `fix` + `refactor` (backend; una línea de texto en pantallas de Analytics, ver «Fuente de verdad UX»)
**Bounded Context**: Banco de Preguntas, Identidad, Actividad Evaluativa y Analytics
**Hallazgos**: `BAN-DI-03` (`BAN-PR-03`), `BAN-DI-04` (`BAN-PR-04`), `IDE-DI-12` (`IDE-PR-07`), `ANA-DI-03` (`ANA-PR-02`) de la [revisión técnica](../../revision-tecnica-2026-12/)
**Issue**: [#775](https://github.com/vvalotto/cognion/issues/775)
**Decisiones aprobadas (Víctor, 2026-12-13)**: una materia dada de baja se consulta pero no admite crear; los informes cuentan lo no respondido como incorrecto, igual que la nota final.

---

## Fuente de verdad UX

Lo único que se ve en pantalla es **una frase de criterio** en los informes de Analytics (parte D). Los errores de la parte A los muestra el frontend con el mensaje que ya manda la API, sin pantallas nuevas.

La frase se agrega al wireframe `docs/design/ux/wireframes-analytics.md` y se muestra bajo el título de cada informe que calcula un porcentaje o una tasa. **Necesita tu aprobación antes de tocar `frontend/`** (gate de diseño UX); el texto propuesto está en la parte D.

---

## Descripción (lenguaje de negocio)

Como **docente**,
quiero **que una materia dada de baja no admita contenido nuevo, que las reglas de autorización se apliquen siempre igual y que los informes cuenten las preguntas sin responder como lo hace la nota final**,
para **no cargar cosas en una materia cerrada, no depender de que alguien haya copiado bien una regla y no ver como «sin dificultades» a quien dejó casi todo en blanco**.

---

## Especificación del comportamiento

Estado verificado contra `develop` (`f015e3ad`).

### A. Qué admite una materia dada de baja (`BAN-PR-03`)

Hoy se pudo cargar una pregunta, crear una actividad y crear una comisión sobre una materia deshabilitada (los tres `201`). Ningún documento decía qué corresponde.

- **Se consulta**: la materia, su banco, las preguntas, las comisiones, las actividades y los informes siguen disponibles para leer.
- **No se crea nada nuevo**: cargar una pregunta (opción múltiple o verdadero/falso), importar preguntas, crear una comisión, crear una actividad de período abierto y crear una sesión en vivo responden `422` con «La materia está dada de baja.».
- Editar, eliminar y activar la materia (o sus preguntas) quedan como hoy.
- La materia deja de ser un dato «oculto»: la interfaz pública de Banco (`MateriaPublicada`) y los dos puertos que la consultan (Identidad y Actividad Evaluativa) informan si está activa; no se agrega una consulta nueva.

### B. Un solo servicio de autorización de materia (`BAN-PR-04`)

- `VerificarAutorizacionMateriaService` es el único lugar donde Banco comprueba «el docente tiene una comisión en la materia del banco». Lo usan los cinco casos que hoy lo repiten a mano: cargar opción múltiple, cargar verdadero/falso, eliminar, filtrar y previsualizar la importación (`editar_pregunta` ya lo usa).
- Hoy todos omiten la comprobación si `docente_id` llega vacío. Pasa a ser un dato obligatorio: **un docente sin identificador se rechaza**. Las rutas de Banco ya exigen rol docente y siempre lo mandan, así que el comportamiento visible no cambia.
- La regla de la parte A (materia activa) vive en el mismo servicio, para cargar e importar.

### C. Un solo control de docente asignado (`IDE-PR-07`)

- Generar una invitación, obtener una comisión y listar sus estudiantes comparan a mano `docente_id in comision.docentes_asignados`. Pasan a usar el helper de `autorizacion_comision.py` (`exigir_docente_asignado`), que se amplía para el caso del administrador (sin filtro, por su rol y no por un dato vacío).
- No cambia ninguna respuesta: `403` para un docente no asignado, sin filtro para el administrador.

### D. Los informes cuentan lo no respondido como incorrecto (`ANA-PR-02`)

Hoy los informes miran solo lo respondido y la nota final cuenta lo no respondido como incorrecto. **Reproducido** (revisión): respondió bien 1 de 3 → el desempeño de la comisión muestra **100 %** y la nota de evaluaciones es **3,3**.

- Una pregunta asignada a una evaluación finalizada y sin respuesta vigente cuenta como **incorrecta** en: desempeño por comisión, desempeño del estudiante (y su resumen), evolución temporal (comisión y estudiante), tasa de error por tema y ranking de preguntas falladas.
- Se resuelve en **un solo punto**, donde el adaptador arma las respuestas vigentes de cada evaluación (le agrega las asignadas que quedaron sin responder), de modo que todos los informes y la nota usan el mismo dato. No se duplica la regla en cada caso de uso.
- Efecto visible: los porcentajes de los informes **bajan** para quien dejó preguntas en blanco y coinciden con la nota. En el ejemplo, el desempeño pasa de 100 % a 33,33 %.
- Las sesiones en vivo no cambian (su puntaje ya cuenta lo no respondido).
- **Rótulo en pantalla** (necesita tu aprobación, ver «Fuente de verdad UX»). Texto propuesto, una línea bajo el título de cada informe afectado:
  > Las preguntas sin responder cuentan como incorrectas.

---

## Criterios de aceptación

```gherkin
Escenario: No se carga una pregunta en una materia dada de baja
  Dado una materia dada de baja con su banco
  Cuando un docente asignado carga una pregunta
  Entonces responde 422 y no se crea nada

Escenario: No se importan preguntas a una materia dada de baja
  Dado una materia dada de baja con su banco
  Cuando un docente asignado importa un archivo de preguntas
  Entonces responde 422 y no se crea nada

Escenario: No se crea una comisión ni una actividad en una materia dada de baja
  Dado una materia dada de baja
  Cuando se intenta crear una comisión, una actividad o una sesión en vivo
  Entonces cada una responde 422

Escenario: Una materia dada de baja se sigue consultando
  Dado una materia dada de baja con preguntas y comisiones
  Cuando un docente asignado consulta su banco y sus comisiones
  Entonces recibe los datos

Escenario: Un docente sin identificador no esquiva la autorización de materia
  Dado un caso de uso de preguntas que recibe a un docente sin identificador
  Cuando se lo ejecuta
  Entonces se rechaza

Escenario: Un docente ajeno a la comisión no la ve ni lista sus estudiantes
  Dado un docente sin asignación a una comisión
  Cuando pide la comisión o sus estudiantes
  Entonces responde 403 y el administrador sí los ve

Escenario: El informe cuenta lo no respondido como incorrecto
  Dado un estudiante que respondió bien 1 de 3 preguntas de una actividad finalizada
  Cuando el docente pide el desempeño de la comisión
  Entonces el porcentaje es 33,33 y no 100

Escenario: Los informes y la nota final dicen lo mismo
  Dado una evaluación finalizada con preguntas sin responder
  Cuando se piden el desempeño, la tasa de error por tema y el ranking de falladas
  Entonces las preguntas sin responder figuran como incorrectas
```

---

## Fuera de alcance

- `BAN-PR-06` (base común de los tipos de pregunta): solo conviene si se agrega un tipo.
- `ANA-PR-03` (que Actividad Evaluativa publique las reglas de visibilidad) y `ANA-DI-04` a `06`.
- Impedir que se asigne a una comisión un docente deshabilitado (`IDE-DI-16`).
- Cambiar qué hace una comisión o actividad que ya existía en una materia que luego se dio de baja: siguen funcionando como hoy.

## Riesgos

- **Cambian los números que ven los docentes** (parte D). Se declara en el `CHANGELOG` y en el reporte; los tests que fijaban los porcentajes viejos se corrigen.
- `docente_id` obligatorio en Banco rompe los tests unitarios que lo omitían: se corrigen con un docente de prueba, como en `US-RT-08`.
- La materia deshabilitada no se podía distinguir de la activa desde Identidad ni Actividad Evaluativa: se agrega el dato a los puertos con valor por omisión «activa» para no romper los dobles de prueba.

# US-RT-10 — Consistencia de reglas repetidas y criterio de los informes

Issue #775 · Iteración correctiva 3 · Rama `feature/US-RT-10-informes-y-materias`

## Qué se hizo
- **Materia dada de baja (`BAN-DI-03`).** Se consulta, no admite crear: cargar y importar preguntas, crear comisión, actividad y sesión en vivo responden `422` (`MateriaDeshabilitada`, categoría `ReglaViolada`). La publicación de materias de Banco lleva `activa` y los puertos de Identidad y Actividad Evaluativa la reciben en su `MateriaDTO`; Actividad Evaluativa comparte `exigir_materia_activa`.
- **Un solo servicio de autorización en Banco (`BAN-PR-03`/`04`).** `VerificarAutorizacionMateriaService` tiene `verificar` (consulta) y `verificar_para_cargar` (suma la materia activa); los casos de uso de cargar, filtrar, eliminar, editar, importar y vista previa lo reciben en lugar de repetir banco + comisión. `docente_id` es obligatorio en todos y en los controllers: un docente sin identificador se rechaza.
- **Un solo control de comisión en Identidad (`IDE-PR-01`).** `obtener_comision_accesible` sirve a ver la comisión, listar estudiantes y generar invitación (administrador: sin filtro, explícito con `None`).
- **Criterio de los informes (`ANA-DI-01`).** Las respuestas vigentes de una evaluación parten de todas las preguntas asignadas como incorrectas y las respondidas las pisan: los seis informes y el resumen cuentan igual que la nota final. Rótulo «Las preguntas sin responder cuentan como incorrectas.» (`CriterioSinResponder`) en siete pantallas, según `wireframes-analytics.md` §7 aprobado.

## Evidencia
`quality/reports/correctiva-rt/US-RT-10-quality.json`. 8 escenarios BDD (`@US-RT-10`), 6 tests de integración de la materia dada de baja, 19 unitarios nuevos y 1 de Vitest del rótulo.

## Desviaciones del plan
- **Carga inicial de datos.** El comando del sistema no tiene docente: dejó de pasar por los casos de uso de cargar y guarda las plantillas por el repositorio.
- **Tests existentes.** Se agregó `crear_verificador` y `DOCENTE_DE_PRUEBA` a los dobles de Banco y `MateriaSiempreActiva` a los de Actividad Evaluativa; los tests que construían los casos de uso viejos se reescribieron con un reescritor por AST (sin `black` fuera de los archivos tocados).
- **Lecturas del payload.** El conteo fijado por `test_guardas_de_eventos.py` se mantuvo (12) reuniendo la lectura de `preguntas_asignadas` en una función.

## Fuera de alcance (sin cambios)
`BAN-PR-06` (decidido no tocar).

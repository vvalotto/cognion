# Incremento 13 — Un estudiante en varias materias

> Estado documental: **histórico — incremento cerrado** en `BL-024` (2026-12-21; plan escrito el 2026-12-16).
> Versión objetivo: `v1.3.0`, baseline `BL-024`.
> Milestone: [Incremento 13](https://github.com/vvalotto/cognion/milestone/25).

## Objetivo

Que un estudiante, con **una sola cuenta**, curse varias materias a la vez y pueda recursar en
otra comisión, conservando el historial de cada cursada. Reemplaza al Issue #764.

## Decisiones de producto (Víctor, 2026-12-15 y 2026-12-16)

- Una comisión abierta por materia. Recursar es anotarse en otra comisión cuando la anterior está
  cerrada.
- El registro no pide materia ni comisión. El estudiante se anota desde «Mis materias», solo en
  comisiones abiertas. La inscripción es libre; el docente puede dar de baja.
- Dejar la materia o cambiar de comisión no borra lo rendido, y **cambiar de comisión no da otro
  intento**: los intentos se cuentan por actividad.
- Un docente solo ve lo de su comisión.
- Reabrir una comisión se bloquea si algún estudiante ya cursa la materia en otra abierta.
- Se retira el link de invitación (RF-01). El alta directa del administrador (RF-03) sigue y crea
  la cuenta sin comisión.

## Iteraciones

| Iteración | Historias, en orden | Antes de arrancarla | Qué se prueba al cierre |
|---|---|---|---|
| 1. Modelo | [#807](https://github.com/vvalotto/cognion/issues/807) `US-13.1.1` Inscripción y migración · [#808](https://github.com/vvalotto/cognion/issues/808) `US-13.1.2` el resto del sistema lee inscripciones | Specs de `US-13.1.1` y `US-13.1.2` aprobadas | Que **nada cambió**: registrarse, rendir, informes, avisos y cierre de comisión como hoy |
| 2. Estudiante | [#809](https://github.com/vvalotto/cognion/issues/809) `US-13.2.1` registro sin materia · [#810](https://github.com/vvalotto/cognion/issues/810) `US-13.2.2` anotarse · [#811](https://github.com/vvalotto/cognion/issues/811) `US-13.2.3` dejar y cambiar · [#812](https://github.com/vvalotto/cognion/issues/812) `US-13.2.4` portal con varias comisiones | UX aprobada: `docs/design/ux/wireframes-identidad-mis-materias.md`; faltan las specs | Anotarse en dos materias, cambiar de comisión sin ganar otro intento, dejar una materia, recursar. En navegador y en el iPhone |
| 3. Docente y administrador | [#813](https://github.com/vvalotto/cognion/issues/813) `US-13.3.1` docente da de baja (suma el listado de estudiantes ordenado por nombre) · [#814](https://github.com/vvalotto/cognion/issues/814) `US-13.3.2` admin inscribe y da de baja · [#815](https://github.com/vvalotto/cognion/issues/815) `US-13.3.3` reapertura con conflicto · [#816](https://github.com/vvalotto/cognion/issues/816) `US-13.3.4` retiro de invitaciones | **Prototipo y wireframes aprobados** (gate de UX); specs | Dar de baja a un inscripto, inscribir desde administración, reabrir con conflicto, que no queden invitaciones |

Dependencia a respetar: **#808 se mergea antes que #810.** `US-13.1.1` deja en
`identidad/publico.py` un puente que supone una inscripción por estudiante, y `US-13.1.2` lo borra.

## Cierres

### Al terminar cada historia

1. PR a `develop` con el CI en verde; merge con el OK de Víctor.
2. Issue cerrado con los SHAs, rama borrada, `develop` sincronizado.
3. Reporte de la historia en `docs/reports/inc13/`.

### Al terminar cada iteración

1. Suite completa sobre una base descartable.
2. **DesignReviewer** (`scripts/calidad.sh --backend`): 0 críticos; si bajan las advertencias, se
   ajusta el trinquete.
3. Prueba en navegador real de lo que trajo la iteración, con datos sembrados.
4. Nota de cierre en este plan: qué quedó hecho, qué se movió y qué no se verificó.

Sin baseline ni tag.

### Al terminar el incremento

1. UAT formal, Capa 1 y Capa 2, incluida la migración sobre una copia con datos de `v1.2.x`, y la
   revisión funcional de Víctor de todo el incremento (decidido el 2026-12-18: no se hace por
   iteración). Hallazgo solo de `frontend/`: se corrige directo; si toca `src/`: spec y
   `/implement-us`.
2. DesignReviewer, con 0 críticos.
3. **ArchitectAnalyst**, con `--config pyproject.toml` y `coverage.json` generado antes. En el
   reporte se separa lo atribuible a `vvalotto/software_limpio#77` de los hallazgos reales.
4. Documentación: matriz de trazabilidad, RF afectados (RF-01), modelo de dominio de Identidad,
   guía de instalación, `CHANGELOG.md` y `CLAUDE.md`.
5. Baseline `BL-024` y cierre del Milestone.
6. Con autorización explícita de Víctor: `develop` a `main`, tag `v1.3.0` y release.

**Se publica una sola vez, al final.** Después de la iteración 2 conviven la inscripción libre y
el link de invitación, y el docente todavía no puede sacar a quien se anotó por error.

## Notas de cierre por iteración

### Iteración 1 — Modelo (2026-12-16)

**Hecho:** `US-13.1.1` ([#818](https://github.com/vvalotto/cognion/pull/818)) y `US-13.1.2`
([#819](https://github.com/vvalotto/cognion/pull/819)), mergeadas en `develop` (`54c5df45`).

**Verificado**

- Suite completa en verde en el CI de #819, sobre el mismo código que quedó en `develop`.
- DesignReviewer sobre `develop`: 0 críticos, 159 advertencias (en el tope).
- Migración sobre una copia de la base del UAT de `v1.2.3`: 389 estudiantes, 389 inscripciones activas.
- **Comparación con `v1.2.3`** sobre esa base (`comparar_versiones`, 5253 consultas de lectura): 31
  diferencias, todas clasificadas. 16 son el cambio buscado (un docente deja de ver lo de actividades
  dirigidas a comisiones que no son suyas, en completitud, tasa de error y preguntas más falladas), 10
  son solo el orden de un listado y 5 son el instante en que cada servidor autofinalizó la misma
  evaluación vencida. Dos agregados de esa base no se reconstruyen, igual que con `v1.2.3`.
- En navegador, sobre la base migrada: registrarse eligiendo comisión, aviso de actividad nueva al
  inscripto (correo en modo consola), rendir y ver la revisión, Mi desempeño, los cuatro informes del
  docente, el bloqueo del cierre con una actividad abierta y el cierre con su resultado final.

**Hallazgo menor:** el listado de estudiantes de una comisión (y el detalle de completitud) no tiene
`ORDER BY`. Ya era así en `v1.2.3`, pero con la tabla de inscripciones Postgres lo devuelve en otro
orden. Ordenarlo por nombre toca `src/`.

**Se movió:** quien deja la materia con una evaluación a medias puede terminarla pero no la ve en su
listado; queda para #811.

**No verificado:** sesión en vivo a mano en el navegador (la cubren los tests y el E2E del CI), celular
y envío real de correo.

**Revisión funcional de Víctor:** no se hizo en esta iteración; la hace al final del incremento (decisión
de Víctor, 2026-12-16).

### Iteración 2 — Estudiante (2026-12-18)

**Hecho:** `US-13.2.1` ([#821](https://github.com/vvalotto/cognion/pull/821)), `US-13.2.2`
([#822](https://github.com/vvalotto/cognion/pull/822)), `US-13.2.3`
([#823](https://github.com/vvalotto/cognion/pull/823)) y `US-13.2.4`
([#824](https://github.com/vvalotto/cognion/pull/824)), mergeadas en `develop` (`cad56a36`). Registro
sin materia, «Mis materias» (anotarse, cambiar de comisión, dejar la materia, cursadas anteriores) y
el portal con varias comisiones (Mis actividades por materia, Mi desempeño por materia y comisión).

**Verificado**

- Suite completa en verde en el CI de #824 (3984 de 3988 con 4 salteados, tras corregir el golden de
  reportes de `inc12`), sobre el mismo código que quedó en `develop`; E2E (Playwright) en verde con el
  sembrado nuevo.
- DesignReviewer sobre `develop`: 0 críticos, 159 advertencias (en el tope), 12 contratos de
  `import-linter` cumplidos.
- En navegador, contra bases descartables y por historia: registro e ingreso sin materia, anotarse
  con confirmación, cambiar de comisión, dejar la materia, cursadas anteriores, Mis actividades
  agrupada por materia, «Ver mi desempeño» y el selector de Mi desempeño entre cursando, cerrada y
  dejada. Sin errores de consola. Ancho de celular en el navegador para `US-13.2.2` y `US-13.2.3`.

**No verificado:** el celular real (iPhone); el bloqueo de dejar o cambiar con una evaluación a
medias, a mano (lo cubren BDD y Vitest); el recorrido completo de un estudiante en dos materias
de punta a punta en una sola sesión de navegador (cada tramo se probó por separado).

**Se movió:** el orden del listado de estudiantes de una comisión, detectado en la Iteración 1, pasa a
la Iteración 3 dentro de `US-13.3.1` (#813), que trabaja sobre ese listado: ordenarlo por nombre,
también en el detalle de completitud.

**Revisión funcional de Víctor:** al cierre del incremento. De esta iteración, en el iPhone: anotarse
en dos materias, cambiar de comisión sin ganar otro intento, dejar una materia y recursar.

### Iteración 3 — Docente y administrador (2026-12-20)

**Hecho:** `US-13.3.1` ([#827](https://github.com/vvalotto/cognion/pull/827)), `US-13.3.2`
([#828](https://github.com/vvalotto/cognion/pull/828)), `US-13.3.3`
([#829](https://github.com/vvalotto/cognion/pull/829)) y `US-13.3.4`
([#830](https://github.com/vvalotto/cognion/pull/830)), mergeadas en `develop` (`4e498057`). El docente y
el administrador dan de baja a un inscripto, el administrador gestiona las inscripciones desde la cuenta,
una comisión no se reabre si dejaría a alguien en dos, y se retiran las invitaciones (`ADR-043`, RF-01
retirado, migración `e6f8a0b2c4d7` que borra la tabla `invitacion`).

**Verificado**

- Suite completa en verde en el CI de #830 (7 de 7 chequeos, con E2E de Playwright). En local: unit 2165,
  BDD 848, integración 816 y Vitest 1021.
- DesignReviewer sobre `develop`: 0 críticos, 151 advertencias (el tope bajó de 159 a 151 con el retiro),
  12 contratos de `import-linter` cumplidos, `mypy` sin errores.
- En navegador, el aviso de `/registro?token=…` con «Crear cuenta» e «Ingresar». Las pantallas del
  docente y del administrador de las cuatro historias se vieron en sus iteraciones o se cubren con Vitest.

**No verificado:** el celular real (iPhone); la tarjeta del link ausente del docente y el detalle del
administrador sin el aviso, en navegador (los cubre Vitest); `alembic upgrade head` en la base de
desarrollo de Víctor y en las bases descartables de la Iteración 1; el envío real de correo.

**Se arrastra:** el detalle de «Eliminar» en «Sesiones en vivo» y «Volver» en el detalle de comisión
se ven mal en ancho de celular; una prueba de `RevisionEvaluacionDocente` falla de vez en cuando en la
suite completa y pasa sola.

**Revisión funcional de Víctor:** al cierre del incremento. De esta iteración: dar de baja a un inscripto
y que vuelva a anotarse, inscribir desde la cuenta del administrador, reabrir una comisión con conflicto,
y abrir un link de invitación viejo.

### Cierre del incremento (2026-12-21)

UAT sin hallazgos 🔴, DesignReviewer con 0 críticos, ArchitectAnalyst sin hallazgos reales, Milestone 25
cerrado y [`BL-024`](../../../.cm/baselines/BL-024-incremento-13-un-estudiante-en-varias-materias.md).
**Cambio respecto de lo planificado (decisión de Víctor):** la revisión funcional no precede a la baseline;
se hace en el período de pruebas con la versión empaquetada. `v1.3.0` todavía no se publicó.

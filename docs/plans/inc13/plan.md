# Incremento 13 — Un estudiante en varias materias

> Estado documental: **vigente — incremento abierto** (plan escrito el 2026-12-16).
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
| 1. Modelo | [#807](https://github.com/vvalotto/cognion/issues/807) `US-13.1.1` Inscripción y migración · [#808](https://github.com/vvalotto/cognion/issues/808) `US-13.1.2` el resto del sistema lee inscripciones | Spec de `US-13.1.1` aprobada; falta la de `US-13.1.2` | Que **nada cambió**: registrarse, rendir, informes, avisos y cierre de comisión como hoy |
| 2. Estudiante | [#809](https://github.com/vvalotto/cognion/issues/809) `US-13.2.1` registro sin materia · [#810](https://github.com/vvalotto/cognion/issues/810) `US-13.2.2` anotarse · [#811](https://github.com/vvalotto/cognion/issues/811) `US-13.2.3` dejar y cambiar · [#812](https://github.com/vvalotto/cognion/issues/812) `US-13.2.4` portal con varias comisiones | UX aprobada: `docs/design/ux/wireframes-identidad-mis-materias.md`; faltan las specs | Anotarse en dos materias, cambiar de comisión sin ganar otro intento, dejar una materia, recursar. En navegador y en el iPhone |
| 3. Docente y administrador | [#813](https://github.com/vvalotto/cognion/issues/813) `US-13.3.1` docente da de baja · [#814](https://github.com/vvalotto/cognion/issues/814) `US-13.3.2` admin inscribe y da de baja · [#815](https://github.com/vvalotto/cognion/issues/815) `US-13.3.3` reapertura con conflicto · [#816](https://github.com/vvalotto/cognion/issues/816) `US-13.3.4` retiro de invitaciones | **Prototipo y wireframes aprobados** (gate de UX); specs | Dar de baja a un inscripto, inscribir desde administración, reabrir con conflicto, que no queden invitaciones |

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
4. Revisión funcional de Víctor. Hallazgo solo de `frontend/`: se corrige directo; si toca `src/`:
   spec y `/implement-us`.
5. Nota de cierre en este plan: qué quedó hecho, qué se movió y qué no se verificó.

Sin baseline ni tag.

### Al terminar el incremento

1. UAT formal, Capa 1 y Capa 2, incluida la migración sobre una copia con datos de `v1.2.x`.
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

_Todavía ninguna._

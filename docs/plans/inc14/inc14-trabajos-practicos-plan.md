# Incremento 14 — Evaluación de trabajos prácticos: plan

> Estado documental: **propuesta para revisión de Víctor** (2026-12-31). Sin Issues ni Milestone creados.
> Versión objetivo: `v1.4.0`, baseline `BL-025`.
> Base: [descubrimiento](../../requirements/inc14-trabajos-practicos-descubrimiento.md) y
> [requerimientos](../../rf/inc14-trabajos-practicos-requerimientos.md) (`RF-27` a `RF-34`, aprobados).

## Objetivo

Que los docentes evalúen desde el celular los trabajos prácticos por grupo, que Cognión calcule las notas y que cada
estudiante vea las de su grupo. Reemplaza a la planilla.

## Rama

Todo el incremento se integra en `feature/inc-14-trabajos-practicos`, que sale de `develop` (acordado el 2026-12-31). Cada
historia sale de esa rama y vuelve a ella por PR. Así `develop` queda libre para correcciones `1.3.x`. Es distinto del
Incremento 13, donde cada historia iba directo a `develop`.

- El CI hoy solo corre para `develop`: hay que extenderlo a esta rama antes del primer PR.
- `develop` se trae a la rama con frecuencia, como mínimo al empezar cada iteración.
- Al cerrar el incremento, la rama se integra en `develop` y después en `main`.

## Iteración 0 — Modelado

Según `docs/plans/WORKFLOW-DESARROLLO.md`. Cada paso lo aprueba Víctor antes de seguir.

| Paso | Resultado | Dónde queda |
|---|---|---|
| 1. Requerimientos | Hecho: `RF-27` a `RF-34` aprobados (2026-12-31) | [`RF_v1.md`](../../rf/RF_v1.md) y [matriz](../../traceability/matrix.md) |
| 1b. Atributos de calidad | Hecho: [escenarios validados](../../rf/inc14-trabajos-practicos-atributos-calidad.md) (2026-12-31) | `docs/rf/` |
| 2. Event storming | Hecho: 8 dudas resueltas con Víctor (2026-12-31) | [Modelo](../../design/domain/BC-trabajos-practicos-modelo.md) §1 a §3 y §6, con sus diagramas en PDF y PNG |
| 3. Modelo de dominio | Hecho: aprobado por Víctor (2026-12-31) | [El mismo documento](../../design/domain/BC-trabajos-practicos-modelo.md), §4, §5 y §7 |
| 4. Contexto acotado | Hecho: aprobado por Víctor (2026-12-31) | [`ADR-044`](../../adr/ADR-044-contexto-trabajos-practicos.md) |
| 5. Maquetas | Hecho: aprobado por Víctor (2027-01-01). Sin registrar: la prueba en el iPhone real y el tiempo máximo para evaluar un grupo | [Wireframes](../../design/ux/wireframes-trabajos-practicos.md) y [prototipo](../../design/ux/prototipos/trabajos-practicos.html) |
| 6. Plan definitivo | Historias revisadas, especificaciones, Milestone e Issues | Este plan y `docs/specs/inc14/` |

Además, antes de la primera historia: actualizar `quality-agents` a `0.5.1` y calibrar umbrales, como se decidió para el
inicio de este incremento.

## Iteraciones de desarrollo (preliminares)

Se revisan en el paso 6 de la Iteración 0.

| Iteración | Historias, en orden | Qué se prueba al cierre |
|---|---|---|
| 1. Preparar | `US-14.1.1` definir el TP, sus entregas y rúbricas, y copiarlo (`RF-27`) · `US-14.1.2` armar grupos y repartirlos entre docentes (`RF-28`, `RF-29`) | Cargar el TP de Gestión de Proyectos con sus grupos |
| 2. Evaluar | `US-14.2.1` evaluar una entrega desde el celular (`RF-30`) · `US-14.2.2` calcular, cerrar y reabrir (`RF-31`) | Dos docentes evalúan un grupo, cada uno en su celular, y la nota coincide con la planilla |
| 3. Resultados | `US-14.3.1` entrega final y nota final (`RF-32`, `RF-33`) · `US-14.3.2` resumen de la comisión y PDF (`RF-33`) · `US-14.3.3` lo que ve el estudiante (`RF-34`) | Una cursada completa, comparada con la planilla con notas reales |

Son 7 historias. Cada una incluye backend y pantalla, para poder probarla entera.

## Resuelto en el diseño

Cierre de comisión, ausencias y reapertura se resolvieron en el event storming: [modelo](../../design/domain/BC-trabajos-practicos-modelo.md) §6.

## Cierres

Los mismos del [Incremento 13](../inc13/plan.md): por historia, por iteración (DesignReviewer y navegador real) y por
incremento (UAT, ArchitectAnalyst, revisión funcional de Víctor y baseline). Se publica una sola vez, al final.
Las notas reales se usan solo en bases locales y no se copian al repositorio.

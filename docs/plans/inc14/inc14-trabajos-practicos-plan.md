# Incremento 14 — Evaluación de trabajos prácticos: plan

> Estado documental: **cerrado en `BL-025`** (2027-01-02); plan definitivo aprobado por Víctor (2027-01-01).
> Milestone: [Incremento 14](https://github.com/vvalotto/cognion/milestone/26).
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
| 6. Plan definitivo | Hecho: aprobado por Víctor (2027-01-01), con las especificaciones y las decisiones D1 a D8 | Este plan y [`docs/specs/inc14/`](../../specs/inc14/) |

## Preparación técnica, antes de la primera historia

Un solo PR a la rama del incremento, sin historia ni Issue propios:

1. Subir `feature/inc-14-trabajos-practicos` a GitHub y extenderle el CI (`.github/workflows/ci.yml`: hoy solo `develop`).
2. Actualizar `quality-agents` a `0.5.1`, fijado por etiqueta, y calibrar los umbrales **[D8]**.
3. Corregir lo que describe como vigente el defecto de ArchitectAnalyst que esa versión arregla (`CLAUDE.md`, comentarios de `pyproject.toml`).

Hecha el 2027-01-01. Medido con la 0.5.1: 161 advertencias (las 10 nuevas son de los dos analizadores que suma la
versión) y 0 bloqueantes; los umbrales existentes quedan como están. Las specs `US-ADJ-13` y `US-ADJ-19` no se tocaron:
son evidencia de su fecha.

## Iteraciones de desarrollo

Al revisarlas contra el modelo, la maqueta y el código, **se mantienen las 7 historias y su orden**. Cada una incluye backend y
pantalla, para poder probarla entera.

| Iteración | Historias, en orden | Qué se prueba al cierre |
|---|---|---|
| 1. Preparar | [#850](https://github.com/vvalotto/cognion/issues/850) [`US-14.1.1`](../../specs/inc14/US-14.1.1.md) definir el trabajo, sus entregas y rúbricas, y copiarlo (`RF-27`) · [#851](https://github.com/vvalotto/cognion/issues/851) [`US-14.1.2`](../../specs/inc14/US-14.1.2.md) armar grupos y repartirlos entre docentes (`RF-28`, `RF-29`) | Cargar el trabajo práctico de Gestión de Proyectos con sus grupos |
| 2. Evaluar | [#852](https://github.com/vvalotto/cognion/issues/852) [`US-14.2.1`](../../specs/inc14/US-14.2.1.md) evaluar desde el celular (`RF-30`) · [#853](https://github.com/vvalotto/cognion/issues/853) [`US-14.2.2`](../../specs/inc14/US-14.2.2.md) calcular, cerrar y reabrir (`RF-31`) | Dos docentes evalúan un grupo, cada uno en su celular, y la nota coincide con la planilla |
| 3. Resultados | [#854](https://github.com/vvalotto/cognion/issues/854) [`US-14.3.1`](../../specs/inc14/US-14.3.1.md) entrega final y nota final (`RF-32`, `RF-33`) · [#855](https://github.com/vvalotto/cognion/issues/855) [`US-14.3.2`](../../specs/inc14/US-14.3.2.md) resumen, PDF y aviso al cerrar la comisión (`RF-33`) · [#856](https://github.com/vvalotto/cognion/issues/856) [`US-14.3.3`](../../specs/inc14/US-14.3.3.md) lo que ve el estudiante (`RF-34`) | Una cursada completa, comparada con la planilla con notas reales |

**Lo que no tenía historia y quedó ubicado**

| Tema | Dónde |
|---|---|
| Alta del contexto nuevo en los contratos de arquitectura (`ADR-044`) | `US-14.1.1` |
| Deshabilitar en vez de borrar: comisiones y materias / cuentas | `US-14.1.1` / `US-14.1.2` |
| Íconos en el menú general | `US-14.1.1` |
| Avisar qué falta evaluar al cerrar la comisión | `US-14.3.2` |

Dependencias: cada historia necesita la anterior, salvo `US-14.3.3`, que necesita `US-14.3.1` y no `US-14.3.2`.

### Cierre de la Iteración 1 (2027-01-01)

`US-14.1.1` y `US-14.1.2` terminadas. `RF-27` a `RF-29` quedan implementados en la rama del incremento.

| Control | Resultado |
|---|---|
| DesignReviewer | 161 advertencias de 161, 0 bloqueantes |
| Suite | 2276 unitarios, 858 de integración, 890 BDD, 1072 de Vitest; cobertura 98 % |
| Navegador real, contra el backend y una base descartable | Sin errores, en ancho de celular; una comisión cerrada, en ancho de escritorio |

**Recorrido en el navegador:** definir el trabajo, cargar dos entregas con su rúbrica, cambiar pesos, aplicarlo a otra comisión,
copiarlo y anular una entrega; armar dos grupos, sumar un estudiante, cambiar a otro de grupo, asignar docentes y cambiarlos en
una entrega; y ver un grupo de una comisión cerrada. Se ajustó un texto: un grupo sin docentes, pero con un cambio en una
entrega, decía «Todavía no lo evalúa nadie».

**Sin probar:** en un iPhone, y con el trabajo práctico y los grupos reales de Gestión de Proyectos; se usaron datos inventados.

### Cierre de la Iteración 2 (2027-01-01)

`US-14.2.1` y `US-14.2.2` terminadas. `RF-30` y `RF-31` quedan implementados en la rama del incremento.

| Control | Resultado |
|---|---|
| DesignReviewer | 161 advertencias de 161, 0 bloqueantes |
| Suite | 2337 unitarios, 878 de integración, 921 BDD, 1112 de Vitest; cobertura 98 % |
| Planilla real de un cuatrimestre | Coinciden las 60 notas: 12 grupos por 5 entregas |
| Navegador real, contra el backend y una base descartable | Sin errores, en ancho de celular; «Revisar», también en escritorio |

**Recorrido en el navegador:** evaluar un grupo, intentar confirmar con un criterio sin marcar, confirmar, revisar, cerrar y
reabrir. Otro docente confirmó con el diálogo de cierre abierto: no se cerró y mostró la nota nueva. Con el backend apagado, la
pantalla avisó, no dejó confirmar y guardó todo sola cuando volvió.

**Sin probar:** en un iPhone, y el tiempo que lleva evaluar un grupo (`RNF-USA-3`).

### Cierre de la Iteración 3 (2027-01-01)

`US-14.3.1`, `US-14.3.2` y `US-14.3.3` terminadas. `RF-32`, `RF-33` y `RF-34` quedan implementados en la rama del incremento, y con
ellos todos los del incremento.

| Control | Resultado |
|---|---|
| DesignReviewer | 161 advertencias de 161, 0 bloqueantes |
| Suite | 2402 unitarios, 905 de integración, 949 BDD, 1137 de Vitest; cobertura 98 % |
| Planilla real de un cuatrimestre | Coinciden las 31 notas finales de 12 grupos |
| Navegador real, contra el backend y una base descartable | Sin errores, en ancho de celular; «Resumen» y la vista del estudiante, también en escritorio |

**Recorrido en el navegador:** material, oral y una ausencia en un grupo; cerrar la nota final; resumen y PDF; diálogo de cierre de la
comisión con lo pendiente; las notas como estudiante, con todo cerrado y sin ninguna nota. Reabrir una entrega con la nota final
cerrada se rechazó y dijo qué grupo reabrir. Se corrigieron cuatro detalles de presentación.

**Sin probar:** en un iPhone, y el tiempo que lleva evaluar un grupo (`RNF-USA-3`).

### Cierre del incremento (2027-01-02)

UAT sin hallazgos 🔴 ([reporte](../../../quality/reports/uat/inc14/report.md)) y
[ArchitectAnalyst](../../../quality/reports/architectanalyst/BL-025-arquitectura.md) sin críticos nuevos. De la revisión de Víctor salieron
tres pedidos de pantalla: la tarjeta en los inicios y la entrada por materias, hechos acá; y llevar esta estética al resto de la
aplicación, que va en un incremento propio con su [maqueta aprobada](../../design/ux/wireframes-estetica-general.md).

## Decidido al especificar (Víctor, 2027-01-01)

Aparecieron al escribir las especificaciones: no estaban en el modelo ni en los requerimientos. De D1 a D7 son reglas del dominio y
están también en el [modelo](../../design/domain/BC-trabajos-practicos-modelo.md) §8.

| # | Pregunta | Decisión | Historia |
|---|---|---|---|
| D1 | ¿Cuántos trabajos prácticos puede tener una comisión? | Uno | `US-14.1.1` |
| D2 | ¿Se puede deshacer la anulación de una entrega? | No en esta versión; el diálogo lo advierte | `US-14.1.1` |
| D3 | ¿Cómo entra a un grupo ya armado alguien que quedó sin grupo? | Con «Sumar estudiantes», mientras no haya evaluaciones confirmadas | `US-14.1.2` |
| D4 | Si se quita a un docente que ya evaluó, ¿cuenta lo suyo? | No cuenta en las entregas sin cerrar; las cerradas no cambian. Su evaluación no se borra | `US-14.1.2` |
| D5 | ¿Se reabre una entrega con la nota final ya cerrada? | Sí, reabriendo primero la nota final | `US-14.2.2`, `US-14.3.1` |
| D6 | ¿Se cambian pesos, entregas o grupos con una nota final cerrada? | No; hay que reabrirla | `US-14.3.1` |
| D7 | ¿Ve sus notas quien dejó la comisión? | No las ve en Cognión; se conservan y las ven los docentes | `US-14.3.3` |
| D8 | `quality-agents` `0.5.1` suma 10 advertencias de análisis nuevos (151 → 161). ¿Se sube el tope? | Sí, a 161, con el motivo anotado. El código no empeora: se mide más | Preparación |

## Resuelto en el diseño

Cierre de comisión, ausencias y reapertura se resolvieron en el event storming: [modelo](../../design/domain/BC-trabajos-practicos-modelo.md) §6.

## Cierres

Los mismos del [Incremento 13](../inc13/plan.md): por historia, por iteración (DesignReviewer y navegador real) y por
incremento (UAT, ArchitectAnalyst, revisión funcional de Víctor y baseline). Se publica una sola vez, al final.
Las notas reales se usan solo en bases locales y no se copian al repositorio.

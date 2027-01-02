# Plan vigente — Cognión

> Estado documental: vigente
> Fuente de verdad para: qué es `1.x`, qué quedó del alcance original y qué sigue
> Última actualización: 2026-12-05

[`PLAN_v1.md`](PLAN_v1.md) definió siete incrementos (0 a 6) para el alcance original. Se conserva sin
cambios. Este documento solo dice dónde está el proyecto respecto de ese plan (`PR-06`).

## Dos cosas distintas que se llaman «v1»

| Nombre | Qué es |
|---|---|
| **Alcance v1** | Los requerimientos de [`RF_v1.md`](RF_v1.md) y [`RNF_v1.md`](RNF_v1.md) |
| **Versiones `1.x`** | Lo que se publica y se instala. `1.0.0` salió sin `RF-07` ni `RF-18` |

## Versiones

| Versión | Baseline | Contenido | Estado |
|---|---|---|---|
| `1.0.0` | `BL-016` | Release instalable | Publicada |
| `1.0.1` | `BL-018` | Incremento 12, Iteraciones 1 y 2: calidad de diseño | Publicada |
| `1.1.0` | `BL-019` | Incremento 12, Iteraciones 3 y 4, y transversales | Publicada; **estable** (decisión del 2026-12-05) |
| `1.2.0` | `BL-020` | [Plan de mejoras funcionales](../plans/mejoras-v1.2.0/plan.md): [#616](https://github.com/vvalotto/cognion/issues/616) a [#619](https://github.com/vvalotto/cognion/issues/619) | Publicada |
| `1.2.1` | `BL-021` | Correcciones de la [revisión técnica de diciembre de 2026](../revision-tecnica-2026-12/plan-maestro.md): `US-RT-01` a `US-RT-04` ([#766](https://github.com/vvalotto/cognion/issues/766) a [#769](https://github.com/vvalotto/cognion/issues/769)) | Publicada |
| `1.2.2` | `BL-022` | Segunda tanda de la revisión técnica ([plan](../plans/correctiva-rt-2/plan.md)): `US-RT-05` a `US-RT-07` ([#770](https://github.com/vvalotto/cognion/issues/770) a [#772](https://github.com/vvalotto/cognion/issues/772)) | Publicada |
| `1.2.3` | `BL-023` | Tercera tanda de la revisión técnica ([plan](../plans/correctiva-rt-3/plan.md)): `US-RT-08`, `US-RT-10` y `US-RT-11` ([#773](https://github.com/vvalotto/cognion/issues/773), [#775](https://github.com/vvalotto/cognion/issues/775), [#776](https://github.com/vvalotto/cognion/issues/776)) | Publicada |
| `1.3.0` | `BL-024` | Incremento 13, un estudiante en varias materias ([plan](../plans/inc13/plan.md), `RF-26`) | Publicada |
| `1.4.0` | `BL-025` | Incremento 14, evaluación de trabajos prácticos ([plan](../plans/inc14/inc14-trabajos-practicos-plan.md), `RF-27` a `RF-34`) | Preparada, sin publicar |
| Por definir | – | La estética de trabajos prácticos en el resto de Cognión ([maqueta aprobada](../design/ux/wireframes-estetica-general.md)) | Sin planificar |

La congelación funcional terminó el 2026-12-05. `1.2.0` no es un incremento del plan original: es un plan de
mejoras acotado sobre la línea base `1.1.0` (antes figuraba como «Incremento 11»).

## Del alcance v1 queda un requerimiento

| RF | Qué pasó |
|---|---|
| `RF-18` | KPIs históricos: diferido, sin incremento asignado |

`RF-07` se resolvió en `1.2.0` importando desde JSON en lugar de PDF (`ADR-036`).

El resto está en el estado que muestra la [matriz de trazabilidad](../traceability/matrix.md).

## Abierto, sin versión asignada

- Infraestructura definitiva y entrega continua (Incremento 8, Iteraciones 2 y 3): en espera del convenio
  institucional con Google ([Milestone diferido](https://github.com/vvalotto/cognion/milestone/17)).
- Verificación en un servidor real con dominio, certificado y firewall
  ([#624](https://github.com/vvalotto/cognion/issues/624)).

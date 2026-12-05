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
| `1.2.0` | `BL-020` (prevista) | [Plan de mejoras funcionales](../plans/mejoras-v1.2.0/plan.md): [#616](https://github.com/vvalotto/cognion/issues/616) a [#619](https://github.com/vvalotto/cognion/issues/619) | En curso |

La congelación funcional terminó el 2026-12-05. `1.2.0` no es un incremento del plan original: es un plan de
mejoras acotado sobre la línea base `1.1.0` (antes figuraba como «Incremento 11»).

## Del alcance v1 quedan dos requerimientos

| RF | Qué pasó |
|---|---|
| `RF-07` | La importación desde PDF se reemplazó por importación desde JSON; entra en el plan de mejoras (`US-MF-01`, #616) |
| `RF-18` | KPIs históricos: diferido, sin incremento asignado |

El resto está en el estado que muestra la [matriz de trazabilidad](../traceability/matrix.md).

## Abierto, sin versión asignada

- Infraestructura definitiva y entrega continua (Incremento 8, Iteraciones 2 y 3): en espera del convenio
  institucional con Google ([Milestone diferido](https://github.com/vvalotto/cognion/milestone/17)).
- Verificación en un servidor real con dominio, certificado y firewall
  ([#624](https://github.com/vvalotto/cognion/issues/624)).

# Mapa documental — Cognión

> Estado documental: vigente
> Fuente de verdad para: navegación documental y jerarquía de lectura
> Última actualización: 2026-11-29 (rev. /docs-audit — historial y notas desactualizadas)

## 1. Propósito

Guía mínima para saber qué documento consultar según la necesidad de lectura o trabajo. No
redefine autoridad — para eso ver
[`FUENTES-DE-VERDAD-DOCUMENTAL.md`](./FUENTES-DE-VERDAD-DOCUMENTAL.md).

---

## 2. Lectura rápida recomendada (orden pedagógico)

| Orden | Documento | Para qué leerlo |
|---|---|---|
| 1 | `README.md` | Qué es Cognión, stack y estado resumido. |
| 2 | `CLAUDE.md` | Estado operativo actual y reglas de trabajo con IA. |
| 3 | `docs/requirements/vision.md` | Problema, usuarios, alcance v1 y criterios de éxito. |
| 4 | `docs/rf/ARQ_v1.md` + `docs/adr/` | Arquitectura de referencia decidida y sus ADRs. |
| 5 | `docs/rf/PLAN_v1.md` | Los 7 incrementos, orden por riesgo, Iteración 0 — Modelado. |
| 6 | `docs/traceability/matrix.md` | Trazabilidad RF → BC → Incremento → US → estado. |

> Este es un orden *pedagógico* para un primer acercamiento — no es orden de autoridad. Ver
> `FUENTES-DE-VERDAD-DOCUMENTAL.md §2` para precedencia ante conflicto.

---

## 3. Precedencia en caso de conflicto

Código y tests › baselines (`.cm/baselines/`) › ADRs (`docs/adr/`) › matriz de trazabilidad ›
`CLAUDE.md` › `README.md`. Detalle completo en
[`FUENTES-DE-VERDAD-DOCUMENTAL.md §2`](./FUENTES-DE-VERDAD-DOCUMENTAL.md#2-principio-rector).

---

## 4. Fuentes de verdad por tema (entradas frecuentes)

> La tabla completa vive en
> [`FUENTES-DE-VERDAD-DOCUMENTAL.md §3`](./FUENTES-DE-VERDAD-DOCUMENTAL.md#3-fuentes-de-verdad-por-tema).
> Esto es solo un atajo para los temas más consultados.

| Tema | Fuente principal | Uso |
|---|---|---|
| Presentación breve | `README.md` | Entrada rápida, sin detalle completo. |
| Estado operativo actual | `CLAUDE.md` | Memoria operativa para desarrollo asistido por IA. |
| Historial de incrementos | `docs/historial/ESTADO-HISTORICO.md` | Detalle de incrementos, US y UAT ya cerrados; ante diferencia mandan las baselines. |
| Visión del producto | `docs/requirements/vision.md` | Problema, usuarios, alcance, criterios de éxito. |
| Workflow de desarrollo | `docs/plans/WORKFLOW-DESARROLLO.md` | Procedimiento vigente para US, incrementos, Iteración 0 — Modelado. |
| Procedimiento de UAT | `docs/plans/PROCEDIMIENTO-UAT.md` | Gate obligatorio antes de merge a main. |
| Checklist de instalación/entorno | `docs/plans/CHECKLIST-INSTALACION.md` | Pasos de setup del entorno local. |
| Guía de instalación de la versión | `docs/INSTALACION.md` | Instalar, actualizar y respaldar Cognión por servidor, local o GCP; va dentro del paquete de la Release. |
| Guía de despliegue local | `docs/plans/DESPLIEGUE-LOCAL.md` | Instalar, arrancar, respaldar y diagnosticar Cognión en una máquina propia expuesta a la red local. |
| Despliegue de prueba en GCP | `docs/plans/DESPLIEGUE-GCP.md` | Plan de instalación y prueba manual en una VM; los scripts vigentes están en `deploy/gcp/`. Nube en pausa. |
| Revisión de calidad de diseño | `docs/revision-diseno-2026-11/` | Informe de 60 hallazgos sobre la `1.0.0`, por vistas (conformidad, contextos, dominio, implementación, calidad, tests, instrumentos, frontend, despliegue, proceso, documentación) y plan priorizado. Foto del 2026-11-14. |
| Incremento 12 — Calidad de diseño | `docs/plans/inc12/` | Proceso del incremento y seguimiento por hallazgo; congelación funcional hasta `v1.1.0` estable. |
| Plan de incrementos | `docs/rf/PLAN_v1.md` | Los 7 incrementos y su orden por riesgo. |
| Modelo de dominio por BC | `docs/design/domain/BC-<bc>-modelo.md` (+ `-diagramas.html`/`-event-storming.html` opcionales) | Event storming aprobado — se crea en la Iteración 0 de cada incremento que introduce/extiende un BC. |
| Diseño UX aprobado | `docs/design/ux/` | Gate obligatorio antes de código en `frontend/`. |
| Trazabilidad | `docs/traceability/matrix.md` | Relación RF → BC → incremento → US → estado. |
| Specs de ajuste (US-ADJ) | `docs/specs/ajustes/` | Hallazgos de UAT, diferidos (`SP-ADJ`, `PLAN-CM.md` §12) o resueltos de inmediato en la misma iteración — ver `PLAN-CM.md` §14. |

---

## 5. Documentos de inventario y adecuación documental

| Documento | Rol |
|---|---|
| `docs/inventario/FUENTES-DE-VERDAD-DOCUMENTAL.md` | Jerarquía documental y autoridad por tema. |
| `docs/inventario/DOCUMENTATION-MAP.md` | Mapa mínimo de navegación (este documento). |

---

## 6. Documentos históricos (no se modifican retroactivamente)

| Documento | Observación |
|---|---|
| `docs/rf/RF_v1.md` | Elicitación funcional inicial. Fuente base para la matriz de trazabilidad. |
| `docs/rf/RNF_v1.md` | Atributos de calidad y escenarios validados. |
| `docs/rf/ARQ_v1.md` | Arquitectura de referencia inicial (histórica, no se modifica). La arquitectura vigente está en `docs/architecture/` (contexto, contenedores, componentes por BC, mapa de contexto, datos, runtime, transversal, desarrollo, despliegue y trazabilidad de RNF; índice en su `README.md`). Los ADR (`001` a `031`) viven en `docs/adr/`. |
| `docs/rf/PLAN_v1.md` | Plan de 7 incrementos. Ajustes de *proceso* (ej. Iteración 0 — Modelado) se documentan en `WORKFLOW-DESARROLLO.md`; el plan mismo no se reescribe salvo agregar la estructura de iteraciones. |

---

## 7. Documentos de evidencia

| Documento / carpeta | Tipo de evidencia |
|---|---|
| `.cm/baselines/` | Cierre formal de baselines. |
| `docs/aprendizajes/HITO-*.md` | Aprendizajes y decisiones emergentes del ensayo IEDD. |
| `quality/reports/` | Reportes de CodeGuard, DesignReviewer y ArchitectAnalyst. |
| `docs/reports/` | Reportes de cierre de `/implement-us` por US. |
| `tests/` | Evidencia ejecutable de validación técnica. |

---

## 8. Regla editorial básica

No duplicar el estado detallado del proyecto en varios documentos.

- El README resume.
- `CLAUDE.md` orienta el trabajo operativo.
- La matriz documenta trazabilidad.
- Las baselines evidencian cierres.
- Los ADRs registran decisiones.
- Los HITOs preservan aprendizajes.

Ante contradicción, consultar `docs/inventario/FUENTES-DE-VERDAD-DOCUMENTAL.md`.

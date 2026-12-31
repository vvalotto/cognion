# Mapa documental — Cognión

> Estado documental: vigente
> Fuente de verdad para: navegación documental y jerarquía de lectura
> Última actualización: 2026-12-31 (Incremento 14 en preparación)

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
| 4 | `docs/architecture/` + `docs/adr/` | Arquitectura vigente y las decisiones que la explican. |
| 5 | `docs/rf/PLAN_v2.md` | Qué es `1.x`, qué quedó del alcance original y qué sigue. |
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
| Historia del proyecto | `.cm/baselines/` | Única fuente de la historia. `docs/historial/ESTADO-HISTORICO.md` está congelado. |
| Arquitectura vigente | `docs/architecture/` | Vistas contrastadas con el código; índice en su `README.md`. |
| Cambios por versión | `CHANGELOG.md` | Para quien instala o actualiza. |
| Visión del producto | `docs/requirements/vision.md` | Problema, usuarios, alcance, criterios de éxito. |
| Workflow de desarrollo | `docs/plans/WORKFLOW-DESARROLLO.md` | Procedimiento vigente para US, incrementos, Iteración 0 — Modelado. |
| Procedimiento de UAT | `docs/plans/PROCEDIMIENTO-UAT.md` | Gate obligatorio antes de merge a main. |
| Checklist de instalación/entorno | `docs/plans/CHECKLIST-INSTALACION.md` | Pasos de setup del entorno local. |
| Guía de instalación de la versión | `docs/INSTALACION.md` | Instalar, actualizar y respaldar Cognión por servidor, local o GCP; va dentro del paquete de la Release. |
| Guía de despliegue local | `docs/plans/DESPLIEGUE-LOCAL.md` | Instalar, arrancar, respaldar y diagnosticar Cognión en una máquina propia expuesta a la red local. |
| Despliegue de prueba en GCP | `docs/plans/DESPLIEGUE-GCP.md` | Plan de instalación y prueba manual en una VM; los scripts vigentes están en `deploy/gcp/`. Nube en pausa. |
| Revisión de calidad de diseño | `docs/revision-diseno-2026-11/` | Informe de 60 hallazgos sobre la `1.0.0`, por vistas (conformidad, contextos, dominio, implementación, calidad, tests, instrumentos, frontend, despliegue, proceso, documentación) y plan priorizado. Foto del 2026-11-14. |
| Incremento 12 — Calidad de diseño | `docs/plans/inc12/` | Proceso del incremento y seguimiento por hallazgo. Cerrado en `BL-019`. |
| Plan de mejoras funcionales sobre `v1.1.0` | `docs/plans/mejoras-v1.2.0/` | Alcance, revisión de impacto, orden y criterio de cierre de las mejoras que salieron en `v1.2.0`. Cerrado en `BL-020`. |
| Revisión técnica por contexto | `docs/revision-tecnica-2026-12/` | Plan maestro y hallazgos de la revisión de diciembre de 2026 sobre `1.2.0`, por Bounded Context. Sus correcciones salieron en `v1.2.1`, `v1.2.2` y `v1.2.3`. |
| Iteraciones correctivas de la revisión técnica | `docs/plans/correctiva-rt/`, `docs/plans/correctiva-rt-2/`, `docs/plans/correctiva-rt-3/`, `docs/specs/correctiva-rt/`, `docs/reports/correctiva-rt/` | Planes, especificaciones y reportes de `US-RT-01` a `US-RT-11`. Cerradas en `BL-021`, `BL-022` y `BL-023`. |
| Plan de la iteración correctiva 2 | `docs/plans/correctiva-rt-2/` | Alcance, orden y criterio de cierre de `US-RT-05` a `US-RT-07`, que salen en `v1.2.2`. |
| Plan de la iteración correctiva 3 | `docs/plans/correctiva-rt-3/` | Alcance, orden y criterio de cierre de `US-RT-08`, `US-RT-10` y `US-RT-11`, que salen en `v1.2.3`. |
| Incremento 14 — Evaluación de trabajos prácticos (en preparación) | `docs/plans/inc14/inc14-trabajos-practicos-plan.md` | Plan; enlaza el descubrimiento (`docs/requirements/`) y la elicitación y los atributos de calidad (`docs/rf/`). |
| Plan vigente | `docs/rf/PLAN_v2.md` | Versiones `1.x` y lo que sigue. |
| Plan original | `docs/rf/PLAN_v1.md` | Los 7 incrementos y su orden por riesgo (histórico). |
| Material didáctico | `docs/didactica/` | Material de clase armado a partir del proyecto. |
| Modelo de dominio por BC | `docs/design/domain/BC-<bc>-modelo.md` (+ `-diagramas.html`/`-event-storming.html` opcionales) | Event storming aprobado — se crea en la Iteración 0 de cada incremento que introduce/extiende un BC. |
| Diseño UX aprobado | `docs/design/ux/` | Gate obligatorio antes de código en `frontend/`. |
| Trazabilidad | `docs/traceability/matrix.md` | Relación RF → BC → incremento → US → estado. |
| Specs de ajuste (US-ADJ) | `docs/specs/ajustes/` | Hallazgos de UAT, diferidos (`SP-ADJ`, `PLAN-CM.md` §12) o resueltos de inmediato en la misma iteración — ver `PLAN-CM.md` §14. |

---

## 5. Documentación viva y evidencia

Definido el 2026-12-02 (`PR-03`). Solo la documentación viva tiene que seguir siendo cierta.

| Categoría | Qué entra | Qué se hace |
|---|---|---|
| **Viva** | `README.md`, `CLAUDE.md`, `CHANGELOG.md`, `tests/README.md`, `docs/INSTALACION.md`, `docs/architecture/`, `docs/adr/`, `docs/traceability/matrix.md`, `docs/inventario/`, `docs/rf/PLAN_v2.md`, procedimientos (`WORKFLOW-DESARROLLO.md`, `PLAN-CM.md`, `PROCEDIMIENTO-UAT.md`, `CHECKLIST-INSTALACION.md`, `DESPLIEGUE-*.md`) y el seguimiento del incremento abierto | Se revisa en cada cierre de baseline; si contradice al código, se corrige. Los ADR no se reescriben: se enmiendan o se reemplazan |
| **Evidencia** | Planes (`docs/plans/inc*/`), reportes (`docs/reports/`), specs de historias cerradas (`docs/specs/`), trackers, `.cm/baselines/`, `quality/reports/`, `docs/aprendizajes/`, `docs/revision-diseno-2026-11/`, `docs/historial/` | Se escribe una vez. No se actualiza ni se audita; vale por la fecha en que se hizo |
| **Referencia** | `docs/requirements/`, `docs/design/`, `docs/iedd/`, `docs/didactica/` | Se cambia cuando cambia su tema; no se revisa en cada cierre |

Los documentos de §7 (definición original) son históricos y no se modifican.

---

## 6. Documentos de inventario y adecuación documental

| Documento | Rol |
|---|---|
| `docs/inventario/FUENTES-DE-VERDAD-DOCUMENTAL.md` | Jerarquía documental y autoridad por tema. |
| `docs/inventario/DOCUMENTATION-MAP.md` | Mapa mínimo de navegación (este documento). |

---

## 7. Documentos históricos (no se modifican retroactivamente)

| Documento | Observación |
|---|---|
| `docs/rf/RF_v1.md` | Elicitación funcional inicial. Fuente base para la matriz de trazabilidad. |
| `docs/rf/RNF_v1.md` | Atributos de calidad y escenarios validados. |
| `docs/rf/ARQ_v1.md` | Arquitectura de referencia inicial (histórica, no se modifica). La arquitectura vigente está en `docs/architecture/` (contexto, contenedores, componentes por BC, mapa de contexto, datos, runtime, transversal, desarrollo, despliegue y trazabilidad de RNF; índice en su `README.md`). Los ADR viven en `docs/adr/`. |
| `docs/rf/PLAN_v1.md` | Plan de 7 incrementos. Ajustes de *proceso* (ej. Iteración 0 — Modelado) se documentan en `WORKFLOW-DESARROLLO.md`; el plan mismo no se reescribe salvo agregar la estructura de iteraciones. |

---

## 8. Documentos de evidencia

| Documento / carpeta | Tipo de evidencia |
|---|---|
| `.cm/baselines/` | Cierre formal de baselines. |
| `docs/aprendizajes/HITO-*.md` | Aprendizajes y decisiones emergentes del ensayo IEDD. |
| `quality/reports/` | Reportes de CodeGuard, DesignReviewer y ArchitectAnalyst. La evolución del diseño y la del proceso, consolidadas, en `quality/reports/metricas/`. |
| `docs/reports/` | Reportes de cierre de `/implement-us` por US. |
| `tests/` | Evidencia ejecutable de validación técnica. |

---

## 9. Regla editorial básica

No duplicar el estado detallado del proyecto en varios documentos.

- El README resume.
- `CLAUDE.md` orienta el trabajo operativo.
- La matriz documenta trazabilidad.
- Las baselines evidencian cierres y son la única historia del proyecto.
- Los ADRs registran decisiones.
- Los HITOs preservan aprendizajes.

Ante contradicción, consultar `docs/inventario/FUENTES-DE-VERDAD-DOCUMENTAL.md`.

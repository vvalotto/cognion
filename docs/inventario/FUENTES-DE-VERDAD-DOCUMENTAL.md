# Fuentes de verdad documental — Cognión

> Estado documental: vigente
> Fuente de verdad para: jerarquía documental y autoridad por tema
> Última actualización: 2027-01-01 (Incremento 14)

## 1. Propósito

Define qué documento es autoridad para cada tipo de información del proyecto, y evita que el
mismo hecho se duplique en detalle en varios lugares. Ante contradicción entre documentos, este
archivo decide.

---

## 2. Principio rector

Cada tema tiene una fuente principal. Otros documentos pueden resumirla o enlazarla, pero no
duplicarla en detalle. Orden general de precedencia (ya declarado en `CLAUDE.md`):

1. Código y tests — estado implementado y validado.
2. Baselines (`.cm/baselines/`) — cierres formales de incremento.
3. ADRs (`docs/adr/`) — decisiones arquitectónicas y sus trade-offs.
4. Matriz de trazabilidad (`docs/traceability/matrix.md`) — cobertura RF → BC → Incremento → US → estado.
5. `CLAUDE.md` — estado operativo de trabajo.
6. `README.md` — solo síntesis de entrada.

---

## 3. Fuentes de verdad por tema

| Tema | Fuente de verdad | Documentos secundarios | Regla de uso |
|---|---|---|---|
| Presentación breve del proyecto | `README.md` | `docs/requirements/vision.md` | El README resume; no contiene detalle extenso. |
| Propósito del producto | `docs/requirements/vision.md` | `README.md`, `CLAUDE.md` | El README solo incluye una versión breve. |
| Propósito del ensayo IEDD | `docs/iedd/04-Hipotesis_Ensayo_IA_Ingenieria_Human_In_The_Loop.md` | `CLAUDE.md`, `docs/aprendizajes/HITO-*.md` | La explicación completa vive en `iedd/`, no en el README. |
| Estado operativo actual | `CLAUDE.md` | `README.md`, `docs/traceability/matrix.md`, `.cm/baselines/` | `CLAUDE.md` resume y enlaza evidencia — no la reproduce. |
| Estado validado por baseline | `.cm/baselines/` | `CLAUDE.md`, `README.md` | Las baselines mandan sobre cierres formales de incremento. |
| Historia del proyecto | `.cm/baselines/` | `docs/historial/ESTADO-HISTORICO.md` (congelado), `docs/reports/` | La historia se escribe una sola vez, en la baseline. Documentación viva y evidencia: `DOCUMENTATION-MAP.md` §5. |
| Workflow vigente de desarrollo | `docs/plans/WORKFLOW-DESARROLLO.md` | `CLAUDE.md`, `docs/plans/PLAN-CM.md` | Si hay diferencia entre `CLAUDE.md` y el workflow, manda el workflow. |
| Política de gestión de configuración | `docs/plans/PLAN-CM.md` | `docs/plans/WORKFLOW-DESARROLLO.md` | El workflow ejecuta la política; no la redefine. |
| Plan vigente | `docs/rf/PLAN_v2.md` | `docs/traceability/matrix.md`, `docs/plans/incN/` | Qué es `1.x` y qué sigue. |
| Plan original de incrementos | `docs/rf/PLAN_v1.md` | `docs/traceability/matrix.md` | Documento histórico de elicitación — no se reescribe retroactivamente; los ajustes de proceso viven en `WORKFLOW-DESARROLLO.md`. |
| Requerimientos funcionales | `docs/rf/RF_v1.md` | `docs/traceability/matrix.md` | Catálogo base — histórico, no se modifica retroactivamente. |
| Atributos de calidad / RNF | `docs/rf/RNF_v1.md` | `docs/rf/ARQ_v1.md`, quality reports | Fuente de escenarios de calidad y medidas acordadas. |
| Atributos de calidad de trabajos prácticos (Incremento 14) | `docs/rf/inc14-trabajos-practicos-atributos-calidad.md` | `docs/rf/RNF_v1.md` | Complementa a `RNF_v1.md`: para este módulo manda en lo que cambia o agrega; en el resto rige `RNF_v1.md`. |
| Borradores de elicitación RNF | `docs/rf/RNF_v1.md` | `docs/rf/escenarios-calidad-draft.md`, `docs/rf/sesion-rnf.md` | Documentos de trabajo previos al RNF ratificado — no se usan como fuente vigente, se conservan como evidencia del proceso de elicitación. |
| Arquitectura de referencia (decisión inicial) | `docs/rf/ARQ_v1.md` | `docs/architecture/`, `docs/adr/` | Histórico — la arquitectura *vigente* vive en `docs/architecture/`; ARQ_v1 no se modifica. |
| Arquitectura vigente | `docs/architecture/` (vistas C4, datos, runtime, transversal, desarrollo y despliegue; índice en su `README.md`) | `docs/adr/`, `docs/design/domain/`, `docs/rf/ARQ_v1.md` (histórico) | Vista técnica principal, contrastada con el código de la `1.0.0` (Incremento 10.1). Si contradice al código, se corrige la vista. Cada vista declara qué cambio obliga a actualizarla. |
| Trazabilidad de atributos de calidad a la arquitectura | `docs/architecture/70-trazabilidad-rnf-vistas.md` | `docs/rf/RNF_v1.md`, `docs/traceability/matrix.md` | Estado de cada escenario de `RNF_v1.md` en la `1.0.0`, con su evidencia. |
| Revisión de calidad de diseño de la `1.0.0` | `docs/revision-diseno-2026-11/` (13 capítulos; índice en su `README.md`) | `docs/architecture/`, `docs/plans/inc12/inc12-candidatas.md` | Foto del 2026-11-14, no se modifica: 60 hallazgos con severidad, confianza y esfuerzo. Contrasta a `docs/architecture/`, no la reemplaza. El avance de cada hallazgo se sigue en `inc12-candidatas.md`, no en el informe. |
| Proceso y seguimiento del Incremento 12 (calidad de diseño) | `docs/plans/inc12/inc12-proceso.md` y `docs/plans/inc12/inc12-candidatas.md` | `docs/revision-diseno-2026-11/`, `docs/plans/WORKFLOW-DESARROLLO.md`, `CLAUDE.md` | El proceso agrega reglas al workflow solo para este incremento (congelación funcional, guarda antes que código, criterio de versión estable); si difiere de `WORKFLOW-DESARROLLO.md`, manda el proceso del incremento. La tabla de seguimiento es la fuente del estado de cada hallazgo. |
| Decisiones arquitectónicas | `docs/adr/` | `docs/architecture/`, `docs/rf/ARQ_v1.md` | Los ADRs registran decisión y trade-offs; no se reescriben, se supersedan con un nuevo ADR. |
| Modelo de dominio por BC | `docs/design/domain/BC-<bc>-modelo.md` | `docs/rf/RF_v1.md`, specs US-IEDD, `docs/design/domain/BC-<bc>-modelo-*.html` (diagramas Mermaid complementarios, opcionales) | Producto de la Iteración 0 — Modelado (`PLAN_v1.md`). Se actualiza con refactorings reales del agregado. Los `.html` son visualización derivada del `.md` — ante conflicto, manda el `.md`. |
| Arquitectura de información transversal (portal de entrada, navegación) | `docs/design/domain/portal-entrada-modelo.md` | `docs/design/ux/wireframes-portal-entrada.md`, `docs/plans/inc4-adj/inc4-adj-candidatas.md` | No es un modelo de BC — vive en `docs/design/domain/` por convención de carpeta (mismo tipo de insumo de Iteración 0), pero no sigue el patrón `BC-<bc>-modelo.md` porque Portal de Entrada no es un Bounded Context. |
| Diseño UX aprobado | `docs/design/ux/wireframes-*.md` + `docs/design/ux/prototipos/` | specs de US que tocan `frontend/` | Gate obligatorio antes de codear frontend — ver `CLAUDE.md`. |
| Trazabilidad | `docs/traceability/matrix.md` | specs US-IEDD, baselines | Debe distinguir estados de madurez (backlog / en curso / cerrado). |
| Especificaciones US-IEDD | `docs/specs/incN/` | `docs/traceability/matrix.md` | Fuente de especificación detallada; input de `/implement-us`. |
| Especificaciones de ajuste (US-ADJ) | `docs/specs/ajustes/US-ADJ-NN.md` | `docs/aprendizajes/HITO-*.md`, `docs/plans/PLAN-CM.md` §14 | Hallazgos de UAT resueltos como US-IEDD aparte, diferidos (agrupados en un `SP-ADJ`, `PLAN-CM.md` §12) o resueltos de inmediato en la misma iteración — ver `PLAN-CM.md` §14. |
| Causa de cada ajuste y métricas del proceso | `docs/specs/ajustes/ajustes-por-causa.csv` | `quality/reports/metricas/` (generado por `scripts/metricas_de_proceso.py`) | El CSV se edita a mano; los reportes no. |
| Métricas de diseño por baseline | `quality/reports/metricas/diseno/BL-NNN.json` | `quality/reports/metricas/diseno.md` y `diseno.html`, con los gráficos (generados por `scripts/metricas_de_diseno.py`) | Ninguno se edita a mano. Informan; lo que bloquea son los gates. |
| US candidatas / planes de incremento | `docs/plans/incN/` | `CLAUDE.md`, specs US-IEDD | Documento de trabajo — se marca cerrado una vez aprobadas las US. |
| Aprendizajes metodológicos | `docs/aprendizajes/HITO-*.md` | baselines, `docs/iedd/` | Evidencia del ensayo IEDD; no se reescriben salvo corrección editorial. |
| Reportes de cierre de US | `docs/reports/` | `docs/traceability/matrix.md` | Evidencia de cierre de `/implement-us`. |
| Reportes de calidad (CodeGuard, DesignReviewer, ArchitectAnalyst) | `quality/reports/` | `CLAUDE.md`, `.cm/baselines/` | Evidencia técnica; no se edita a mano. |
| Gestión de configuración (baselines, tags) | `.cm/baselines/` | `docs/plans/PLAN-CM.md` | Fuente de registros de cierre de incremento. |
| Marco metodológico IEDD | `docs/iedd/` | `CLAUDE.md` | Vigente y estable — no cambia por incremento. |
| Procedimiento de UAT | `docs/plans/PROCEDIMIENTO-UAT.md` | `CLAUDE.md` | Gate obligatorio antes de merge a main — ver tabla de quality gates. |
| Checklist de instalación/entorno | `docs/plans/CHECKLIST-INSTALACION.md` | `docs/plans/WORKFLOW-DESARROLLO.md` | Pasos de setup del entorno local — se referencia, no se duplica. |
| Guía única de instalación de la versión (servidor Linux con Docker, local sin Docker, GCP; actualizar, respaldo, limitaciones) | `docs/INSTALACION.md` | `deploy/servidor/`, `scripts/local/`, `docs/plans/DESPLIEGUE-LOCAL.md`, `docs/plans/DESPLIEGUE-GCP.md` | Es la guía que viaja en el paquete de cada Release; los planes de despliegue detallan cada camino. Toda corrección de un paso va primero aquí. |
| Guía de despliegue local (instalar y operar en una máquina propia) | `docs/plans/DESPLIEGUE-LOCAL.md` | `docs/plans/CHECKLIST-INSTALACION.md`, `scripts/local/` | Cada paso lleva marca probado/sin probar; el checklist cubre solo el entorno de desarrollo. |
| Plan de instalación y prueba manual del despliegue en GCP | `docs/plans/DESPLIEGUE-GCP.md` | `docs/adr/ADR-025-despliegue-de-prueba-en-gcp.md`, `deploy/gcp/` | Plan de la prueba del 2026-10-24: lo vigente son los scripts de `deploy/gcp/`; la nube está en pausa (decisión de Víctor, 2026-10-24) — se retoma con `aprovisionar.sh` y `desplegar.sh`. |

---

## 4. Convención de estado documental

| Estado documental | Uso |
|---|---|
| Vigente | Documento activo que debe reflejar el estado actual de su tema. |
| Histórico | Conservado como memoria previa (ej. `RF_v1.md`, `PLAN_v1.md` una vez cerrado un incremento sobre ellos). No manda sobre el estado actual. |
| Evidencia | Registra cierre, hito, reporte o baseline. |
| Operativo | Guía el trabajo diario (`CLAUDE.md`, workflows). |
| Derivado | Resume información de otras fuentes (este documento, el mapa documental). |

### Encabezados recomendados

```md
> Estado documental: vigente
> Fuente de verdad para: <tema>
> Última actualización: AAAA-MM-DD
```

```md
> Estado documental: histórico
> Conservado como evidencia de elicitación o decisión previa.
> No usar como fuente de verdad para el estado actual.
> Fuente vigente relacionada: <archivo>
```

---

## 5. Reglas de actualización

1. El estado resumido puede aparecer en `README.md`, pero el detalle vive en `CLAUDE.md`,
   la matriz o la baseline correspondiente.
2. Las decisiones arquitectónicas nuevas se registran como ADR antes de reflejarse en
   `docs/architecture/`.
3. Los documentos de elicitación (`RF_v1.md`, `RNF_v1.md`, `ARQ_v1.md`, `PLAN_v1.md`) **no se
   modifican retroactivamente** — ver `CLAUDE.md`. Correcciones de proceso van al workflow.
4. La matriz de trazabilidad evita el uso ambiguo de "definido" — debe distinguir madurez.
5. Los documentos de evidencia (HITOs, reportes, baselines) no se reescriben salvo corrección
   editorial menor.
6. Todo documento derivado enlaza a su fuente principal.

---

## 6. Próximo paso

Este documento se referencia desde `docs/inventario/DOCUMENTATION-MAP.md`, que ofrece la
navegación mínima basada en esta jerarquía.

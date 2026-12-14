# UAT para `BL-023` / `v1.2.3` — Tercera tanda de la revisión técnica

**Procedimiento:** `docs/plans/PROCEDIMIENTO-UAT.md` · **Plan:** [`docs/plans/correctiva-rt-3/plan.md`](../../../../docs/plans/correctiva-rt-3/plan.md) ·
**UAT anterior:** [`../correctiva-v1.2.2/report.md`](../correctiva-v1.2.2/report.md)
**Estado:** diseñado el 2026-12-14.

## Objetivo

1. Aceptar las correcciones de `US-RT-08`, `US-RT-10` y `US-RT-11` (Issues #773, #775 y #776) de punta a punta.
2. Verificar que la `1.2.2` sigue funcionando igual, salvo lo declarado en `CHANGELOG.md` (`[1.2.3]`).

## Entorno

Todo local, con el servidor de despliegue (`src.servidor`), correo en consola y una base descartable: `cognion_uat_bl023`, instalación nueva, puerto 8011. No se tocan `cognion`, `cognion_local` ni las bases de las UAT anteriores. La versión no agrega migraciones, así que no hay entorno de actualización.

## Capa 1 — Automatizada

| ID | Qué | Criterio |
|---|---|---|
| C1 | CI del PR de `US-RT-10` y suite completa local: `pytest`, lint, `import-linter`, DesignReviewer, Vitest, Playwright | Todo en verde; cobertura no menor que la de `BL-022` (97,90 %) |

## Capa 2 — HTTP

| ID | Qué |
|---|---|
| H1 | Regresión: `inc10/capa2_http.py`, `inc12/capa2_regresion.py`, `inc12/capa2_autorizacion.py`, `transversal/capa2_bl019.py` a `capa2_bl022.py` |
| H2 | `US-RT-08`: dar de baja una cuenta corta su sesión (401 con el mismo token) |
| H3 | `US-RT-10`: los informes (desempeño por comisión, Mi desempeño, tasa por tema, ranking) cuentan lo no respondido como incorrecto |
| H4 | `US-RT-10`/`US-RT-08`: un docente ajeno a la comisión y al banco recibe 403; el administrador y el docente asignado, 200 |
| H5 | `US-RT-10`: una materia dada de baja se consulta y rechaza (422) cargar, importar, crear comisión, actividad y sesión en vivo; reactivada, vuelve a admitir |

## Navegador real

| ID | Circuito |
|---|---|
| N1 | Las siete pantallas de informes muestran «Las preguntas sin responder cuentan como incorrectas.» y el porcentaje de quien dejó preguntas en blanco baja |
| N2 | Una materia dada de baja se ve «Inactiva» en el listado y su banco se abre |

## Lo que necesita a Víctor

- Celular real; ensayo de clase; servidor con dominio (Issue #624); envío real de correo.
- La autorización para publicar: merge a `main`, tag `v1.2.3` y release.

## Criterio de aceptación

Sin hallazgos 🔴 abiertos; evidencia en `quality/reports/uat/correctiva-v1.2.3/` y `report.md`.

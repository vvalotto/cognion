# UAT para `BL-020` / `v1.2.0` — Mejoras funcionales sobre `v1.1.0`

**Procedimiento:** `docs/plans/PROCEDIMIENTO-UAT.md` · **Criterio de cierre:** `docs/plans/mejoras-v1.2.0/plan.md` §6 ·
**UAT anterior:** [`../inc12/bl019/report.md`](../inc12/bl019/report.md)
**Estado:** diseñado el 2026-12-07.

## Objetivo

1. Aceptar las cuatro mejoras (`US-MF-01` a `US-MF-04c`) de punta a punta.
2. Verificar que `develop` deja la `1.1.0` funcionando igual, salvo lo declarado en `CHANGELOG.md` (`[Unreleased]`).
3. Ensayar la actualización de una base de `v1.1.0`, que ahora lleva tres migraciones.

## Entornos

Todo local, con el servidor de despliegue (`src.servidor`), correo en consola y bases descartables. No se tocan
`cognion`, `cognion_local`, `cognion_uat` ni las bases de las UAT anteriores.

| Entorno | Base | Para qué | Puerto |
|---|---|---|---|
| A, instalación nueva | `cognion_uat_bl020` | Mejoras y circuitos desde cero | 8010 |
| B, versión anterior | `cognion_uat_bl020_antes` (copia de `cognion_uat_bl019`), servida por `v1.1.0` | Referencia de la comparación | 8020 |
| C, actualización | `cognion_uat_bl020_previa` (copia de `cognion_uat_bl019`, migrada) | Los mismos datos con `develop` | 8021 |

## Capa 1 — Automatizada

| ID | Qué | Criterio |
|---|---|---|
| C1 | CI de `develop` en el commit probado: `pytest` completo, lint, `import-linter`, DesignReviewer, Vitest, Playwright, auditorías | Todo en verde; cobertura no menor que la de `BL-019` (97,18 %) |

## Capa 2 — HTTP

| ID | Qué | Entorno |
|---|---|---|
| H1 | Regresión: `inc10/capa2_http.py`, `inc10/carga_logins.py`, `inc12/capa2_regresion.py`, `inc12/capa2_autorizacion.py`, `transversal/capa2_bl019.py` | A |
| H2 | Importar preguntas: vista previa, confirmación, errores por pregunta (no se guarda ninguna), repetidas omitidas, docente no asignado | A |
| H3 | Eliminar actividades: sin evaluaciones se elimina y desaparece de las consultas; con evaluaciones se rechaza; sesión en vivo en espera | A |
| H4 | PDF de la evaluación: el dueño de una evaluación finalizada lo descarga; otro estudiante, el docente y una no finalizada, no | A |
| H5 | Cierre y reapertura de comisión: bloqueo con evaluaciones en curso; con la comisión cerrada se rechazan alta de actividad, inicio, link y autoregistro | A |
| H6 | Parámetros, vista previa, resultado final y reporte PDF: los valores guardados quedan en la foto; reabrir y cerrar produce otra | A |
| H7 | **Mismos datos, dos versiones:** todas las consultas de actividades, resultados, ranking y reportes de B y C | B, C |

## Navegador real (escritorio y 375 px emulados)

| ID | Circuito |
|---|---|
| N1 | Docente: importar un archivo JSON con una pregunta repetida y otro con errores |
| N2 | Docente: eliminar una actividad y verificar que no aparece en listas ni reportes |
| N3 | Estudiante: rendir, ver la revisión y descargar el PDF |
| N4 | Docente: configurar parámetros, ver la vista previa, cerrar la comisión, ver el resultado, descargar el reporte y reabrir |
| N5 | Estudiante de una comisión cerrada: aviso, resultados visibles, sin poder iniciar |
| N6 | Regresión: una sesión en vivo corta y los reportes de desempeño |

Los dos PDF se abren y se revisan a la vista.

## Operación

| ID | Qué |
|---|---|
| O1 | `respaldar.sh`, migrar y `restaurar.sh` sobre la base C (ensayo de actualización, `ADR-035`) |
| O2 | Job «Servidor con Docker real» e imagen del CI en verde |

## Lo que necesita a Víctor

- Celular real en la misma red.
- Ensayo de clase y servidor con dominio (Issue #624).
- La autorización para publicar: merge a `main`, tag `v1.2.0` y release.

## No cubierto

Servidor con dominio, certificado y firewall; copia externa del respaldo; `deploy/gcp/`; envío real de correo.

## Criterio de aceptación

Sin hallazgos 🔴 abiertos; evidencia en `quality/reports/uat/mejoras-v1.2.0/` y `report.md`.

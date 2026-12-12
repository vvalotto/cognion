# UAT para `BL-022` / `v1.2.2` — Segunda tanda de la revisión técnica

**Procedimiento:** `docs/plans/PROCEDIMIENTO-UAT.md` · **Plan:** [`docs/plans/correctiva-rt-2/plan.md`](../../../../docs/plans/correctiva-rt-2/plan.md) ·
**UAT anterior:** [`../correctiva-v1.2.1/report.md`](../correctiva-v1.2.1/report.md)
**Estado:** diseñado el 2026-12-12.

## Objetivo

1. Aceptar las tres correcciones (`US-RT-05` a `US-RT-07`, Issues #770 a #772) de punta a punta.
2. Verificar que la `1.2.1` sigue funcionando igual, salvo lo declarado en `CHANGELOG.md` (`[1.2.2]`).

## Entorno

Todo local, con el servidor de despliegue (`src.servidor`), correo en consola y una base descartable: `cognion_uat_bl022`, instalación nueva, puerto 8010. No se tocan `cognion`, `cognion_local` ni las bases de las UAT anteriores. Esta versión no agrega migraciones, así que no hay entorno de actualización.

## Capa 1 — Automatizada

| ID | Qué | Criterio |
|---|---|---|
| C1 | CI de `develop` en el commit probado: `pytest` completo, lint, `import-linter`, DesignReviewer, Vitest, Playwright, auditorías | Todo en verde; cobertura no menor que la de `BL-021` (97,48 %) |

## Capa 2 — HTTP

| ID | Qué |
|---|---|
| H1 | Regresión: `inc10/capa2_http.py`, `inc12/capa2_regresion.py`, `inc12/capa2_autorizacion.py`, `transversal/capa2_bl019.py`, `capa2_bl020.py`, `capa2_bl021.py` |
| H2 | `US-RT-07`: editar un verdadero/falso sin su respuesta da 422; un «Falso» explícito sigue valiendo |
| H3 | `US-RT-06`: crear actividades programadas y abiertas no falla; el correo distingue «programada» de «disponible» y trae las fechas legibles |
| H4 | `US-RT-05`: ocho registros simultáneos con un link individual crean una cuenta; una invitación no sirve con la comisión cerrada ni de baja (y se puede usar al reabrir); el autoregistro y la generación de invitaciones se rechazan en una comisión de baja; bajas lógicas o físicas según lo que use la comisión; el estudiante con participación en vivo se deshabilita y conserva su nombre en el ranking |

## Navegador real

| ID | Circuito |
|---|---|
| N1 | Estudiante con un link de una comisión cerrada: el mensaje dice por qué no puede registrarse |

## Lo que necesita a Víctor

- Celular real; ensayo de clase; servidor con dominio (Issue #624); envío real de correo.
- La autorización para publicar: merge a `main`, tag `v1.2.2` y release.

## Criterio de aceptación

Sin hallazgos 🔴 abiertos; evidencia en `quality/reports/uat/correctiva-v1.2.2/` y `report.md`.

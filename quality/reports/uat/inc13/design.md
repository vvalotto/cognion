# UAT para el Incremento 13 / `v1.3.0` — un estudiante en varias materias

**Procedimiento:** `docs/plans/PROCEDIMIENTO-UAT.md` · **Plan:** [`docs/plans/inc13/plan.md`](../../../../docs/plans/inc13/plan.md) · **UAT anterior:** [`../correctiva-v1.2.3/report.md`](../correctiva-v1.2.3/report.md)
**Estado:** diseñado y corrido el 2026-12-20.

## Objetivo

1. Aceptar de punta a punta `RF-26` (un estudiante en varias materias) y el retiro de las invitaciones (`ADR-043`).
2. Verificar que los datos de una instalación `v1.2.3` sobreviven a la migración (`d5e7a9c1b3f6` y `e6f8a0b2c4d7`).

## Entorno

Local, servidor de despliegue (`src.servidor:servidor`, puerto 8013), correo en consola y una base descartable: **copia de `cognion_uat_bl023`** (instalada y usada con `v1.2.3`: 422 cuentas, 389 estudiantes, 23 comisiones, 35 invitaciones, 514 eventos) llamada `cognion_uat_inc13_test`, migrada con `alembic upgrade head`. No se tocan `cognion` ni `cognion_local`. `frontend/dist` compilado con `VITE_API_BASE_URL=/api`.

## Capa 1 — Automatizada

| ID | Qué | Criterio |
|---|---|---|
| C1 | CI de `develop` (PR #830): `pytest`, lint, `import-linter`, DesignReviewer, Vitest, Playwright | Todo en verde; cobertura no menor que la de `BL-023` (98,13 %) |
| C2 | Migración sobre la copia con datos de `v1.2.3` | Una inscripción activa por estudiante, igual distribución por comisión, sin tabla `invitacion` ni `estudiante.comision_id`, eventos intactos |

## Capa 2 — HTTP (`tests/uat/transversal/capa2_inc13.py`)

| ID | Qué |
|---|---|
| H2 | Las seis rutas de invitación y registro con link ya no existen, ni en OpenAPI |
| H3 | Datos migrados: cada comisión lista a los mismos estudiantes; un estudiante migrado ve «cursando», sus materias y «Mis actividades» |
| H4 | Un estudiante nuevo se autoregistra sin materia, se anota en dos materias, no puede anotarse en dos comisiones de la misma, cambia de comisión, deja una materia y la recursa |
| H5 | El docente da de baja a un inscripto; el administrador inscribe desde la cuenta; un docente ajeno no puede |
| H6 | Una comisión cerrada no se reabre si dejaría a un estudiante en dos de la misma materia |
| H7 | Eliminar comisiones, sin errores 500, correo repetido rechazado |

Los scripts de las UAT anteriores (`inc10`, `inc12`, `transversal/capa2_bl019` a `bl023`) **no se corrieron**: registran a sus estudiantes con el link de invitación, que ya no existe. Lo que cubrían (autorización, regresión, informes) lo cubre la suite completa.

## Navegador real

| ID | Circuito |
|---|---|
| N1 | `/registro?token=…` muestra «Los links de invitación ya no se usan», con «Crear cuenta» e «Ingresar» |
| N2 | «Mis materias» del estudiante: cursando, comisiones abiertas, «Cambiarme a esta», cursadas anteriores |
| N3 | Detalle de comisión del docente (sin tarjeta del link, con «Dar de baja») y del administrador (sin aviso de «sin docente») |
| N4 | Detalle de cuenta del administrador: cursando, «Inscribir en una comisión», cursadas anteriores |

## Lo que necesita a Víctor

- Revisión funcional del incremento, en el iPhone: anotarse en dos materias, cambiar de comisión sin ganar otro intento, dejar una materia y recursar.
- `alembic upgrade head` en su base de desarrollo; celular real; servidor con dominio (Issue #624); envío real de correo.
- La autorización para publicar: merge a `main`, tag `v1.3.0` y release.

## Criterio de aceptación

Sin hallazgos 🔴 abiertos; evidencia en `quality/reports/uat/inc13/` y `report.md`.

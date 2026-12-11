# UAT para `BL-021` / `v1.2.1` — Correcciones de la revisión técnica

**Procedimiento:** `docs/plans/PROCEDIMIENTO-UAT.md` · **Plan:** [`docs/revision-tecnica-2026-12/plan-maestro.md`](../../../../docs/revision-tecnica-2026-12/plan-maestro.md) ·
**UAT anterior:** [`../mejoras-v1.2.0/report.md`](../mejoras-v1.2.0/report.md)
**Estado:** diseñado el 2026-12-11.

## Objetivo

1. Aceptar las cuatro correcciones (`US-RT-01` a `US-RT-04`, Issues #766 a #769) de punta a punta.
2. Verificar que la `1.2.0` sigue funcionando igual, salvo lo declarado en `CHANGELOG.md` (`[1.2.1]`).
3. Ensayar la actualización de una base de la línea anterior con las dos migraciones nuevas, incluido el caso en que dos cuentas chocan.

## Entornos

Todo local, con el servidor de despliegue (`src.servidor`), correo en consola y bases descartables. No se tocan `cognion`, `cognion_local` ni las bases de las UAT anteriores.

| Entorno | Base | Para qué | Puerto |
|---|---|---|---|
| A, instalación nueva | `cognion_uat_bl021` | Las correcciones y los circuitos desde cero | 8010 |
| C, actualización | `cognion_uat_bl021_previa` (copia de `cognion_uat_bl019`, con tres correos sembrados) | Migrar datos guardados por versiones anteriores | 8021 |

## Capa 1 — Automatizada

| ID | Qué | Criterio |
|---|---|---|
| C1 | CI de `develop` en el commit probado: `pytest` completo, lint, `import-linter`, DesignReviewer, Vitest, Playwright, auditorías | Todo en verde; cobertura no menor que la de `BL-020` (97,42 %) |

## Capa 2 — HTTP

| ID | Qué | Entorno |
|---|---|---|
| H1 | Regresión: `inc10/capa2_http.py`, `inc10/carga_logins.py`, `inc12/capa2_regresion.py`, `inc12/capa2_autorizacion.py`, `transversal/capa2_bl019.py`, `transversal/capa2_bl020.py` | A |
| H2 | `US-RT-01`: editar una pregunta usada crea una versión y la revisión conserva lo que vio el estudiante; la baja que deja a una actividad sin preguntas se rechaza | A, C |
| H3 | `US-RT-02`: crear sin comisiones se rechaza; un estudiante de otra comisión no inicia y uno de la comisión sí | A, C |
| H4 | `US-RT-03`: repetir el cierre de una actividad responde bien; la comisión no se cierra con una actividad abierta y sí cuando terminó | A, C |
| H5 | `US-RT-04`: 30 ingresos erróneos simultáneos bloquean la cuenta; contraseña de más de 72 bytes; correo sin distinguir mayúsculas, repetido y sin arroba | A, C |

## Navegador real

| ID | Circuito |
|---|---|
| N1 | Docente: cerrar una comisión con una actividad abierta; el aviso dice cuántas y qué hacer |
| N2 | Docente: ver la vista previa del resultado final; el aviso aclara que solo cuentan las actividades terminadas |

## Operación

| ID | Qué |
|---|---|
| O1 | Actualizar la base C con `alembic upgrade head`: primero con dos correos que chocan (debe abortar sin cambiar nada y listar las cuentas), después resueltos (debe aplicar las cinco migraciones) |

## Lo que necesita a Víctor

- Celular real en la misma red; ensayo de clase; servidor con dominio (Issue #624).
- La autorización para publicar: merge a `main`, tag `v1.2.1` y release.

## No cubierto

Servidor con dominio, certificado y firewall; copia externa del respaldo; envío real de correo; migración sobre los datos reales de un servidor.

## Criterio de aceptación

Sin hallazgos 🔴 abiertos; evidencia en `quality/reports/uat/correctiva-v1.2.1/` y `report.md`.

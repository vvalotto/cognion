# UAT de regresión para `BL-019` / `v1.1.0` — Incremento 12, Iteraciones 3 y 4

**Procedimiento:** `docs/plans/PROCEDIMIENTO-UAT.md` · **Criterio:** `docs/plans/inc12/inc12-proceso.md` («Criterio de versión estable») · **UAT anterior:** [`../report.md`](../report.md) (`BL-018`)
**Estado:** diseñado el 2026-12-04, **sin ejecutar**.

## Objetivo
Verificar que `develop` deja la `1.0.1` funcionando igual, salvo los cambios declarados en `CHANGELOG.md` (`[Unreleased]`), que se prueban como tales. Se buscan diferencias, no aceptación.

## Entornos
Todo local, con el servidor de despliegue (`src.servidor`, que es el que manda `Content-Security-Policy`), pool real, correo en consola y bases descartables. No se tocan `cognion`, `cognion_local`, `cognion_uat` ni `cognion_uat_bl018`.

| Entorno | Base | Para qué | Puerto |
|---|---|---|---|
| A, instalación nueva | `cognion_uat_bl019` | Circuitos completos desde cero | 8010 |
| B, actualización | `cognion_uat_bl019_previa` (copia de `cognion_uat`, migrada) | Datos guardados por versiones anteriores | 8011 |

```bash
COGNION_LOCAL_BASE=cognion_uat_bl019 COGNION_LOCAL_PUERTO=8010 COGNION_LOCAL_ENV=logs/uat19/a.env COGNION_LOCAL_LOGS=logs/uat19/a scripts/local/levantar.sh --fondo
COGNION_LOCAL_BASE=cognion_uat_bl019_previa COGNION_LOCAL_PUERTO=8011 COGNION_LOCAL_ENV=logs/uat19/b.env COGNION_LOCAL_LOGS=logs/uat19/b scripts/local/levantar.sh --fondo
```

Se detienen con `COGNION_LOCAL_LOGS=logs/uat19/a scripts/local/detener.sh` (y `b`). El administrador de A está en `logs/uat19/admin.env` (no versionado). En B, la clave de una cuenta existente se obtiene con «recuperar contraseña»: el enlace queda en el log.

## Capa 1 — Automatizada
| ID | Qué | Criterio |
|---|---|---|
| C1 | `scripts/calidad.sh --completo --seguridad` sobre `develop` | Todo en verde; cobertura no menor que la de `BL-018` (96,72 %) |
| C2 | Playwright (`frontend/e2e/`), con el CI de `develop` o `npm run test:e2e` | Los 10 circuitos en verde |
| C3 | `scripts/medir_reportes_analytics.py` sobre una base de medición | Cada reporte responde en menos de 1 s (`ADR-032`) |

## Capa 2 — HTTP y WebSocket
| ID | Qué | Entorno |
|---|---|---|
| H1 | `tests/uat/inc10/capa2_http.py`, `inc10/carga_logins.py`, `inc12/capa2_regresion.py`, `inc12/capa2_autorizacion.py`. Evidencia con `UAT_SALIDA` en `bl019/` | A |
| H2 | Respuesta mal formada (opción múltiple e índice 1000, claves de más, tipo equivocado) en período abierto y en vivo: 422, **sin consumir el intento** | A |
| H3 | `/api/docs`, `/api/redoc`, `/api/docs/oauth2-redirect` dan 404; `/api/health` y `/api/openapi.json` dan 200; la cabecera `Content-Security-Policy` está en las respuestas | A |
| H4 | Conexiones entre contextos (`US-12.4.3`): nombres de materia en comisiones; eliminar o deshabilitar un estudiante con y sin evaluaciones; publicar una actividad genera los avisos a la comisión (se ven en el log) | A |
| H5 | **Mismos datos, dos versiones:** una segunda copia de `cognion_uat` servida por `v1.0.1` (worktree) y la de B servida por `develop`; comparar las respuestas de todas las consultas de actividades, resultados, ranking y reportes | B |
| H6 | Los eventos anteriores se leen: abrir cada actividad, evaluación y sesión de la base copiada sin errores; quedan en `schema_version` 1 | B |

## Navegador real (escritorio y 375 px emulados)
La consola se revisa en cada pantalla: **cero violaciones de `Content-Security-Policy`**.

| ID | Circuito |
|---|---|
| N1 | Administrador: alta de docente, materia, comisión, enlace de invitación; detalle de comisión (`useConsulta`) |
| N2 | Docente: banco (los tipos de pregunta, alta y edición), crear y publicar una actividad |
| N3 | Estudiante: registro con enlace enviando el formulario, rendir en período abierto, suspender y reanudar, ver «Mi desempeño» |
| N4 | Sesión en vivo completa con docente, **proyección** y dos o más estudiantes; unión tardía y recarga |
| N5 | Reportes: desempeño por comisión, por alumno y evolución; una actividad sin título figura como «Actividad del…» |
| N6 | Sesión que vence (período abierto y durante una sesión en vivo): aviso en el ingreso y regreso a la misma pantalla; ingresar con **otra** cuenta no arrastra la pantalla anterior |
| N7 | Clave mal escrita con una sesión vieja guardada y luego bien: entra al primer intento |

## Operación
| ID | Qué |
|---|---|
| O1 | `scripts/local/respaldar.sh` y `restaurar.sh` sobre la base de A (ensayo en base temporal) |
| O2 | Job «Servidor con Docker real» del CI de `develop` en verde (incluye `deploy/servidor/`) |

## Lo que necesita a Víctor
- **Celular real** en la misma red, sobre N3 y N4 (`levantar.sh` muestra la dirección).
- **Ensayo de clase** (criterio 4): período abierto y sesión en vivo con la versión instalada.
- Decidir si se prueba el `rollback` y el servidor con dominio (Issue #624).

## No cubierto
Servidor con dominio, certificado y firewall; copia externa contra otra máquina; `deploy/gcp/`; falla intermitente de integración de `US-12.2.6` si no reaparece.

## Criterio de aceptación
Sin hallazgos 🔴 abiertos; evidencia en `quality/reports/uat/inc12/bl019/` y `report.md`.

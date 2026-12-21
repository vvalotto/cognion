# Reporte UAT — Incremento 13 / `v1.3.0`, un estudiante en varias materias (2026-12-20)

**Versión probada:** `develop` en `5c05c7f2` (informa `1.2.3`: `VERSION` se sube con el cierre). Diseño: [`design.md`](design.md).
**Resultado:** ✅ **Sin hallazgos 🔴.** Una observación 🟡 de frontend, corregida (ver abajo). Queda sin verificar lo que necesita a Víctor.

## Resultados

| ID | Verificación | Resultado | Evidencia |
|---|---|---|---|
| C1 | CI del PR #830 sobre el mismo código que `develop` | ✅ 3829 pasan y 4 omitidos, cobertura 98,14 % (`BL-023`: 98,13 %), 7 de 7 chequeos con Playwright | GitHub Actions, PR #830 |
| C2 | Migración de la copia de `v1.2.3` | ✅ de `c4d6f8b0a2e5` a `e6f8a0b2c4d7`: 389 estudiantes → 389 inscripciones activas, distribución idéntica en las 23 comisiones, sin tabla `invitacion`, sin `estudiante.comision_id`, 514 eventos intactos | `capa2-inc13.json` (H3) |
| H2 a H7 | `RF-26` y retiro de invitaciones | ✅ 34/34 | `capa2-inc13.json` |
| N1 a N4 | Pantallas del estudiante, el docente y el administrador | ✅ sin errores de consola | recorrido en navegador |
| — | Logs del servidor | ✅ sin respuestas 500 ni trazas (246 pedidos) | `logs/uat13/` (no versionado) |

## Observaciones

1. 🟡→✅ **El detalle de comisión del docente rotulaba «Abierta» a una comisión deshabilitada** y, como no admite bajas, tampoco mostraba «Dar de baja». Ahora dice «Deshabilitada» con «La deshabilitó el administrador: no admite actividades ni bajas de estudiantes.» (`ComisionDetalleDocente.tsx`, con un test de Vitest). Verificado en navegador.
2. Los scripts HTTP de las UAT anteriores no se corrieron (registran estudiantes con el link retirado); ver `design.md`.
3. Se trabajó con una copia de una base de prueba de `v1.2.3` (datos sintéticos de la UAT de `BL-023`), no con datos reales de una instalación.

## No verificado

Celular real; revisión funcional de Víctor; uso en una clase; servidor con dominio, certificado y firewall (Issue #624); envío real de correo; migración sobre una base con datos reales.

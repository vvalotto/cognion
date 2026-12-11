# Reporte UAT — `BL-021` / `v1.2.1`, correcciones de la revisión técnica (2026-12-11)

**Versión probada:** `develop` en `c76e8de` (informa `1.2.0`: `VERSION` se sube con el cierre). Diseño: [`design.md`](design.md).
**Resultado:** ✅ **Sin hallazgos 🔴 ni 🟡 del producto.** Queda sin verificar lo que necesita a Víctor.

## Resultados

| ID | Verificación | Resultado | Evidencia |
|---|---|---|---|
| C1 | CI de `develop` | ✅ 3605 pasan y 4 omitidos, cobertura 97,48 % (`BL-020`: 97,42 %), Vitest 1005, Playwright 13, auditorías sin vulnerabilidades | GitHub Actions, corrida 48798341897 |
| H1 | Scripts HTTP de las UAT anteriores | ✅ 27/27, 21/21, 22/22, 29/29 y 41/41 (ver observaciones 1 y 2) | `capa2-http.json`, `capa2-regresion.json`, `capa2-autorizacion.json`, `capa2-bl019.json`, `capa2-bl020.json` |
| H1 | 30 logins simultáneos | ✅ 30/30 en 1,66 s (mediana 934 ms) | `carga-logins.txt` |
| H2 a H5 | Pregunta en uso, quién rinde, cierre y nota, ingreso y correo | ✅ 20/20 en la instalación nueva y 20/20 en la actualizada | `capa2-bl021.json`, `capa2-bl021-previa.json` |
| H1 (C) | `capa2_bl020` sobre la base actualizada | ✅ 41/41 | `capa2-bl020-previa.json` |
| N1 | Cerrar una comisión con una actividad abierta | ✅ aviso «No se puede cerrar la comisión todavía… 1 actividad abierta o programada…» | recorrido en navegador |
| N2 | Vista previa del resultado final | ✅ aviso «Vista previa, no es el resultado final… solo cuentan las actividades terminadas» | recorrido |
| O1 | Actualizar una base de la línea anterior | ✅ con dos correos que chocan, aborta, lista las cuentas y no cambia nada (incluso las migraciones anteriores se deshacen); resueltos, aplica las cinco migraciones y deja los correos en minúsculas y la restricción puesta; 98 cuentas antes y después | consola |
| — | Logs de los dos servidores | ✅ sin respuestas 500 ni trazas | `logs/uat21/` (no versionado) |

## Qué se probó de cada corrección

- **`US-RT-01`:** editar una pregunta usada crea una versión nueva y la revisión del estudiante conserva lo que vio; guardar sin cambios no crea otra; la baja que deja a una actividad sin preguntas se rechaza con 409.
- **`US-RT-02`:** una actividad sin comisiones se rechaza; el estudiante de otra comisión no inicia (403) y el de la comisión sí.
- **`US-RT-03`:** repetir el cierre de una actividad responde bien; la comisión no se cierra con una actividad abierta y sí cuando terminó; se reabre.
- **`US-RT-04`:** 30 ingresos erróneos simultáneos bloquean la cuenta y la clave correcta se rechaza (403); una contraseña de más de 72 bytes da 422 al crear y 401 al ingresar; el correo no distingue mayúsculas; repetido da 409 y sin arroba, 422.

## Observaciones

1. `capa2_bl020.py` se actualizó: desde `US-RT-03` la comisión no se cierra con actividades sin terminar, así que el script las cierra antes de cerrar la comisión. Es el cambio declarado, no un defecto (los escenarios BDD de `US-MF-04a` se actualizaron igual).
2. `capa2_autorizacion.py` compara la vigencia del token con 480 minutos; el servidor local de la UAT emite 60. Con `UAT_TOKEN_MINUTOS=60` dio 22/22. Es de configuración del entorno.
3. La consola del navegador muestra un 422: es el rechazo esperado del cierre bloqueado (N1).
4. No se repitió la comparación «mismos datos, dos versiones» de `BL-020` (H7): los cambios de comportamiento están declarados y cubiertos por H2 a H5, y la actualización de datos se ensayó en O1.

## No verificado

Celular real; uso en una clase real; servidor con dominio, certificado y firewall (Issue #624); envío real de correo (el tiempo límite se probó contra un servidor que no responde, en tests); la migración de correos sobre los datos reales de un servidor.

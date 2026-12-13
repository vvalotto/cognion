# Reporte UAT — `BL-022` / `v1.2.2`, segunda tanda de la revisión técnica (2026-12-12)

**Versión probada:** `develop` en `d2ea461` (informa `1.2.1`: `VERSION` se sube con el cierre) más el arreglo de frontend de N1. Diseño: [`design.md`](design.md).
**Resultado:** ✅ **Sin hallazgos 🔴.** Un hallazgo 🟡 del producto (N1), corregido. Queda sin verificar lo que necesita a Víctor.

## Resultados

| ID | Verificación | Resultado | Evidencia |
|---|---|---|---|
| C1 | CI de `develop` | ✅ 3712 pasan y 4 omitidos, cobertura 97.90 % (`BL-021`: 97,48 %), Vitest 1005 en el CI (1012 con el arreglo de N1), Playwright, auditorías sin vulnerabilidades | GitHub Actions, corrida 49030252106 |
| H1 | Scripts HTTP de las UAT anteriores | ✅ 27/27, 21/21, 22/22, 29/29, 41/41 y 20/20 (ver observaciones 1 y 2) | `capa2-http.json`, `capa2-regresion.json`, `capa2-autorizacion.json`, `capa2-bl019.json`, `capa2-bl020.json`, `capa2-bl021.json` |
| H2 a H4 | V/F, avisos y altas y bajas | ✅ 21/21 | `capa2-bl022.json` |
| N1 | Registro con un link de una comisión cerrada | 🟡→✅ decía «No encontramos una invitación con este link»; ahora «La comisión está cerrada… Consultale a tu docente» | recorrido en navegador, `fix(frontend)` |
| — | Logs del servidor | ✅ sin respuestas 500 ni trazas | `logs/uat22/` (no versionado) |

## Qué se probó de cada corrección

- **`US-RT-07`:** editar un V/F sin la respuesta da 422 y no cambia nada; un «Falso» explícito vale.
- **`US-RT-06`:** crear una actividad programada y una abierta responde 201; los correos dicen «programada» y «disponible» y las fechas salen como `dd/mm/aaaa hh:mm`.
- **`US-RT-05`:** ocho registros simultáneos con un link individual dejan una cuenta; con la comisión cerrada o de baja se rechaza el registro, el autoregistro y la generación de invitaciones; reabierta, la misma invitación sirve y no se había gastado; la comisión sin uso se borra, con una invitación o una actividad se da de baja (200, no 500); un estudiante con participación en una sesión en vivo queda deshabilitado y su nombre sigue en el ranking.

## Observaciones

1. El `capa2_regresion.py` dio un `ReadError` en la primera corrida de la tanda y 21/21 al repetirlo, sin 500 ni trazas en el servidor: un corte de conexión puntual del cliente.
2. `capa2_autorizacion.py` necesita `UAT_TOKEN_MINUTOS=60` en el servidor local (igual que en `BL-021`).
3. El `frontend/dist` local estaba compilado sin el prefijo `/api`; para N1 se compiló aparte con `VITE_API_BASE_URL=/api` y no se tocó el original.
4. La vista previa del link de una comisión cerrada todavía muestra el formulario; el rechazo llega al enviarlo. No cambia lo que hace el servidor y queda como mejora de pantalla.

## No verificado

Celular real; uso en una clase real; servidor con dominio, certificado y firewall (Issue #624); envío real de correo; instalar la imagen publicada en un servidor.

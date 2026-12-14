# Reporte UAT — `BL-023` / `v1.2.3`, tercera tanda de la revisión técnica (2026-12-14)

**Versión probada:** `develop` en `2f4d2c89` (informa `1.2.2`: `VERSION` se sube con el cierre) más el arreglo de frontend de N2. Diseño: [`design.md`](design.md).
**Resultado:** ✅ **Sin hallazgos 🔴.** Un hallazgo 🟡 del producto (N2), corregido. Queda sin verificar lo que necesita a Víctor.

## Resultados

| ID | Verificación | Resultado | Evidencia |
|---|---|---|---|
| C1 | CI del PR #796 y suite completa local | ✅ 3772 pasan y 4 omitidos, cobertura 98,13 % (`BL-022`: 97,90 %), Vitest 1014, Playwright y auditorías en verde | GitHub Actions, PR #796 |
| H1 | Scripts HTTP de las UAT anteriores | ✅ 27/27, 21/21, 22/22, 29/29, 41/41, 20/20 y 21/21 (ver observaciones 1 y 2) | `capa2-http.json`, `capa2-regresion.json`, `capa2-autorizacion.json`, `capa2-bl019.json` a `capa2-bl022.json` |
| H2 a H5 | `US-RT-08` y `US-RT-10` | ✅ 25/25 | `capa2-bl023.json` |
| N1 | Siete pantallas de informes | ✅ el rótulo aparece en las siete; la comisión muestra 25 % para quien respondió 1 de 4 | recorrido en navegador |
| N2 | Banco de una materia dada de baja | 🟡→✅ el listado la mostraba «Inactiva» pero su banco quedaba en «Cargando…»; ahora se abre | recorrido en navegador, `fix(frontend)` y un test de Vitest |
| — | Logs del servidor | ✅ sin respuestas 500 ni trazas | `logs/uat23/` (no versionado) |

## Qué se probó de cada corrección

- **`US-RT-08`:** con la cuenta dada de baja, el mismo token responde 401 en el siguiente pedido.
- **`US-RT-10`:** quien dejó 3 de 4 preguntas en blanco figura con 25 % o menos en la comisión y en «Mi desempeño» (1 correcta, 3 incorrectas), y la tasa de error por tema y el ranking cuentan las 4 presentaciones; un docente ajeno recibe 403 a la comisión, sus estudiantes y el banco; con la materia dada de baja se consulta el banco y la comisión, y cargar, importar, crear comisión, actividad y sesión responden 422; reactivada, vuelve a admitir.
- **`US-RT-11`:** limpieza sin cambio de comportamiento; la cubre la regresión (H1).

## Observaciones

1. `capa2_regresion.py` dio un `ReadError` en la ráfaga de 60 estudiantes simultáneos con el servidor en su configuración por defecto (keep-alive de 5 s, igual que en `BL-022`): lo más probable es que el cliente reutilizara una conexión que el servidor ya había cerrado. Con `timeout_keep_alive=75` pasa 21/21 y 60/60 respuestas en 200, sin 500 ni trazas.
2. `capa2_autorizacion.py` necesita `UAT_TOKEN_MINUTOS=60`, el valor configurado en el `.env` local (igual que en `BL-021` y `BL-022`).
3. El `frontend/dist` se compiló con `VITE_API_BASE_URL=/api`.
4. Las pantallas que cargan o editan (nueva pregunta, editar, importar, actividades, sesión en vivo, informes) buscan la materia solo entre las activas: con una materia dada de baja quedan en «Cargando…» en lugar de decir por qué no se puede. El servidor rechaza con 422 y mensaje claro; queda como mejora de pantalla.

## No verificado

Celular real; uso en una clase real; servidor con dominio, certificado y firewall (Issue #624); envío real de correo; instalar la imagen publicada en un servidor.

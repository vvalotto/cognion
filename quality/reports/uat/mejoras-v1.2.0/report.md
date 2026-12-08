# Reporte UAT — `BL-020` / `v1.2.0`, mejoras funcionales (2026-12-07)

**Versión probada:** `develop` en `3bf4d79` (informa `1.1.0`: `VERSION` se sube con el cierre). Diseño: [`design.md`](design.md).
**Resultado:** ✅ **Sin hallazgos 🔴 ni 🟡 del producto.** Tres 🟢 de presentación. Queda sin verificar lo que necesita a Víctor.

## Resultados

| ID | Verificación | Resultado | Evidencia |
|---|---|---|---|
| C1 | CI de `develop` | ✅ 3450 pasan y 4 omitidos, cobertura 97,42 % (`BL-019`: 97,18 %), Vitest 998, Playwright 13, auditorías sin vulnerabilidades | GitHub Actions, corrida 47929549916 |
| H1 | Scripts HTTP de las UAT anteriores | ✅ 27/27, 22/22, 21/21 y 29/29 (ver observación 1) | `capa2-http.json`, `capa2-autorizacion.json`, `capa2-regresion.json`, `capa2-bl019.json` |
| H1 | 30 logins simultáneos | ✅ 30/30. Con la Mac muy cargada: 4,6 a 7,4 s en `v1.2.0` y 5,0 a 9,1 s en `v1.1.0`, medidas alternadas | `carga-logins.txt` |
| H2 a H6 | Importar, eliminar, PDF de la evaluación, cierre y reapertura, parámetros, resultado y reporte | ✅ 41/41 | `capa2-bl020.json` |
| H7 | Los mismos datos servidos por `v1.1.0` y por `develop` | ✅ 1396 consultas, 40 diferencias, todas esperadas (ver abajo); 85 agregados reconstruidos sin errores | `comparacion-versiones.json`, `comparacion-diferencias.txt` |
| N1 | Importar desde JSON: errores por pregunta, vista previa, repetida omitida | ✅ | recorrido en navegador |
| N2 | Eliminar una actividad: desaparece de la lista y no cuenta como pendiente en los reportes | ✅ | recorrido |
| N3 | Estudiante a 375 px: rendir, revisión y descarga del PDF | ✅ sin desborde horizontal | recorrido |
| N4 | Parámetros, vista previa, cierre, resultado, reporte y reapertura | ✅ | recorrido |
| N5 | Estudiante de una comisión cerrada | ✅ aviso y actividad marcada «Comisión cerrada» | recorrido |
| N6 | Sesión en vivo (sala, pregunta, ranking, podio) y desempeño por comisión | ✅ los dos estudiantes de la sesión se conectaron por API | recorrido |
| — | Los dos PDF, a la vista | ✅ (ver observación 2) | `logs/uat20/pdf/` (no versionado) |
| O1 | Respaldo, ensayo de restauración y actualización de una base de `v1.1.0` | ✅ conteos iguales; las tres migraciones aplicadas | `respaldo.txt` |
| O2 | Servidor con Docker real e imagen | ✅ en el CI del PR #753 | GitHub Actions |
| — | Logs de los tres servidores y consola del navegador | ✅ sin respuestas 500 ni errores de consola | `logs/uat20/` (no versionado) |

## Diferencias entre `v1.1.0` y `develop` (H7)

- 28 consultas de comisiones suman los campos del cierre (`cerrada`, `cerrada_en`, `cerrada_por` y los de reapertura), con valor
  «abierta». Es lo declarado en `US-MF-04a`.
- 12 consultas de desempeño difieren solo en `finalizada_en` de 4 evaluaciones: su actividad ya había vencido y el verificador de
  cada servidor las finalizó al arrancar, cada uno a su hora. Las dos versiones hicieron lo mismo (4 suspensiones y 4 finalizaciones).

## Observaciones

1. `capa2_regresion.py` se cortó tres veces con `ReadError` después de los 60 registros simultáneos, sin errores en el servidor. Con
   `keepalive_expiry` de 1 s en el cliente dio 21/21: el script reutiliza conexiones que el servidor ya cerró. El script no se cambió.
2. 🟢 El reporte de cierre dice «Una decimal» donde corresponde «Un decimal».
3. 🟢 Con la comisión cerrada, la tarjeta del link sigue diciendo «Si generás un link nuevo, el anterior se desactiva» y el link
   anterior figura vigente. Que siga sirviendo está declarado en el `CHANGELOG`; el texto sobra.
4. 🟢 «1 preguntas» en la sala de espera. Ya estaba en `1.0.1`.
5. La primera comparación de H7 no valía: sin `/api` en las URL, los dos servidores devolvían la página del frontend. Se repitió y se
   corrigió la instrucción de uso del script.
6. El primer intento de migrar la copia falló por no tener la base como dueño el rol de la aplicación (error de preparación). La
   migración fallida no dejó cambios a medias.
7. En el navegador, los archivos a importar se cargaron con un script sobre el selector, y las descargas de PDF se capturaron sin
   guardar archivos. El contenido de los PDF se revisó con los descargados por HTTP.

## No verificado

Celular real; uso en una clase real; servidor con dominio, certificado y firewall (Issue #624); envío real de correo; `rollback`
con las migraciones nuevas; copia externa del respaldo; `deploy/gcp/`.

## Conclusión

Las cuatro mejoras hacen lo especificado y no se encontraron regresiones. El criterio de aceptación del diseño (ningún 🔴 abierto)
se cumple.

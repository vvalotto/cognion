# Reporte UAT — regresión para `BL-019` / `v1.1.0`, Incremento 12 Iteraciones 3 y 4 (2026-12-04)

**Versión probada:** `develop` en `f7d6324` (informa `1.0.1`: `VERSION` todavía no se subió). Diseño: [`design.md`](design.md).
**Resultado:** ✅ **Sin hallazgos 🔴 ni 🟡 del producto.** La suite completa tuvo 2 fallas causadas por la propia UAT, ya corregidas (ver C1). Queda sin verificar lo que necesita a Víctor (celular real y ensayo de clase).

## Resultados

| ID | Verificación | Resultado | Evidencia |
|---|---|---|---|
| C1 | Suite completa y calidad (`scripts/calidad.sh --completo --seguridad`) | ⚠️ 3074 pasan, 1 omitido y **2 fallan** por la ubicación de los dos scripts nuevos de esta UAT (guarda `VT-04`). Movidos a `tests/uat/transversal/`, la guarda pasa (3/3); **la suite completa no se volvió a correr**. Cobertura 97,18 % (`BL-018`: 96,72 %), Vitest 921, internas y `frameworks/` sobre el umbral, `ruff`, `mypy`, `import-linter`, `DesignReviewer`, tipos, `oxlint` y `tsc` sin errores, `pip-audit` y `npm audit` sin vulnerabilidades | `logs/uat19/calidad.log` (no versionado) |
| C2 | Playwright | ✅ en el CI del PR #737, sobre un árbol idéntico al de `f7d6324` | GitHub Actions |
| C3 | Reportes con 10.800 evaluaciones | ✅ los 7 de comisión, estudiante y actividad entre 0,04 y 0,28 s; los dos de toda la materia, 2,1 s (informativos, `US-12.4.4` D2) | `rendimiento-reportes.txt` |
| H1 | Scripts HTTP de las UAT anteriores | ✅ 27/27, 21/21 y 22/22 (la autorización, con el token en 480 min; ver observación 1) | `capa2-http.json`, `capa2-regresion.json`, `capa2-autorizacion.json` |
| H1 | 30 logins simultáneos con el pool real | ✅ 30/30 en 1,31 s (`BL-018`: 1,51 s); login mediana 830 ms; `/health` durante la ráfaga: mediana 12 ms, máx 151 ms (antes 107 ms) | `carga-logins.txt` |
| H2 a H4 | Respuestas mal formadas (422 sin consumir el intento, período abierto y en vivo), rutas no publicadas, cabecera de política de contenido, conexiones entre contextos | ✅ 29/29 | `capa2-bl019.json` |
| H5 | Los mismos datos servidos por `v1.0.1` y por `develop` | ✅ 1868 consultas sobre dos juegos de datos, **0 diferencias** | `comparacion-versiones.json`, `comparacion-versiones-bl018.json` |
| H6 | Los eventos anteriores se leen con el código nuevo | ✅ 153 agregados reconstruidos, 0 errores | los mismos |
| N1 | Administrador: alta de docente, materia, comisión y asignación; cuentas | ✅ | recorrido en navegador |
| N2 | Docente: banco (alta de verdadero/falso, edición de opción múltiple), actividad sin título | ✅ | recorrido |
| N3 | Estudiante a 375 px: registro enviando el formulario, rendir, pausar y reanudar, revisión, «Mi desempeño» | ✅ | recorrido |
| N4 | Sesión en vivo: sala, proyección, estudiante a 375 px más dos por API, unión tardía, ranking y podio | ✅ | recorrido |
| N5 | Reportes: comisión, detalle, evolución, tema, preguntas falladas, por alumno; la actividad sin título figura como «Actividad del 4/12, 08:00» | ✅ | recorrido |
| N6 | Sesión vencida en una sesión en vivo y en «Mi desempeño»: aviso y regreso; con otra cuenta va al inicio | ✅ (vencimiento simulado alterando el token) | recorrido |
| N7 | Clave mal escrita con una sesión vieja guardada y luego bien | ✅ entra al primer intento | recorrido |
| — | Política de contenido en el navegador | ✅ ninguna violación propia; un script inyectado a propósito se bloqueó y quedó en la consola, así que la verificación detecta | recorrido |
| O1 | Respaldo y ensayo de restauración | ✅ conteos iguales | `respaldo.txt` |
| O2 | Servidor con Docker real | ✅ en el CI del PR #737 | GitHub Actions |
| — | Log del servidor de A | ✅ sin respuestas 5xx ni trazas | `logs/uat19/` (no versionado) |

## Observaciones

1. El `.env` de desarrollo de esta máquina sigue fijando `ACCESS_TOKEN_EXPIRE_MINUTES=60` (ya anotado como H-1 en `BL-018`). El primer servidor de UAT emitió tokens de 60 minutos; se agregó `480` al archivo de entorno de la UAT.
2. 🟢 Redacción en plural con una sola respuesta o pregunta: «Guardamos tus 1 respuestas», «1 respondidas», «Respondé las 1 preguntas que faltan». Ya estaba en `1.0.1`.
3. 🟢 A 375 px, el recuadro «Te vas a unir a …» del registro parte el texto en dos columnas. El texto ya era así en `1.0.1`.
4. Al cambiar de pestaña el estudiante ve «Reconectando…» unos segundos y se recupera solo.
5. Dos fallas de los primeros intentos de `capa2_bl019.py` eran del script (forma de las respuestas esperadas), no del sistema.
6. Los dos scripts nuevos (`tests/uat/transversal/capa2_bl019.py` y `comparar_versiones.py`) se escribieron primero en `tests/uat/inc12/`. Tras moverlos se corrigió su lint (nombres e importaciones; el `ruff` de `calidad.sh` solo mira `src/`) y `capa2_bl019.py` volvió a dar 29/29. `comparar_versiones.py` no se volvió a correr: sus resultados son de antes del renombrado de variables.

## No verificado

Celular real; ensayo de clase (criterio 4 de versión estable); vencimiento real del token a las 8 horas; `rollback`; servidor con dominio, certificado y firewall (Issue #624); copia externa contra otra máquina; `deploy/gcp/`.

## Conclusión

No se encontraron defectos del producto: los datos que sirve `v1.0.1` se sirven igual, los eventos anteriores se leen, y los cambios de las Iteraciones 3 y 4 hacen lo declarado. El criterio de aceptación del diseño (ningún 🔴 abierto) se cumple. Para el criterio de versión estable falta el ensayo de clase (criterio 4).

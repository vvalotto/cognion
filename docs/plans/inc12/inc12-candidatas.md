# Incremento 12 — Calidad de diseño

**Estado: aprobado por Víctor el 2026-11-15. Iteración 1 cerrada el 2026-11-18; Iteración 2 cerrada el 2026-11-28 (9 Issues, #665 a #673). Ambas cerraron en `BL-018` / `v1.0.1`** (Milestone [21](https://github.com/vvalotto/cognion/milestone/21)): cerrados los 7 Issues (#645 a #649, #654 y #658); `IQ-05` e `IQ-06` se hicieron en el PR #662 sin Issue propio. Los Issues de las demás iteraciones se crean al abrirlas, después de su paso de confirmar.
**Origen:** [`docs/revision-diseno-2026-11/`](../../revision-diseno-2026-11/README.md), 60 hallazgos sobre la `1.0.0` (11 de severidad Alta, 35 Media, 14 Baja).
**Proceso:** [`inc12-proceso.md`](inc12-proceso.md).
**Cierre:** `BL-018` con `v1.0.1` (Iteraciones 1 y 2) y [`BL-019`](../../../.cm/baselines/BL-019-incremento-12-calidad-de-diseno-v1-1-0.md) con `v1.1.0` (Iteraciones 3 y 4 y transversales, 2026-12-04), con el criterio 4 de versión estable (uso en clase) pendiente por decisión de Víctor.
**Política:** sin funcionalidad nueva ni cambios visibles para el usuario. Congelación funcional hasta `v1.1.0` estable (sigue vigente: falta el criterio 4); el Incremento 11 (#616 a #619) espera y pasa a apuntar a `v1.2.0`.

## Alcance

| # | Iteración | Qué resuelve | Hallazgos | Track principal |
|---|---|---|---|---|
| 1 | Cierres rápidos y operación | Riesgos que se cierran en horas, sin decisiones de diseño | 11 | Herramientas y documental; 1 o 2 historias formales |
| 2 | Los bordes de cada contexto | Transacción, errores, controllers, ubicación de repositorios | 12 | Formal (`/implement-us`) |
| — | **`BL-018` · `v1.0.1`** | | | |
| 3 | Los eventos | Versión, tipos y responsabilidad de los eventos; tipo de pregunta | 7 | Formal |
| 4 | Las fronteras entre contextos | Interfaz pública, dirección de dependencias, Analytics, contrato con el frontend | 10 | Formal; frontend informal |
| — | **`BL-019` · `v1.1.0`** | | | |
| T | Transversal | Requerimientos renegociados, proceso, instrumentos y documentación | 11 | Documental y herramientas |

Los 9 hallazgos restantes son de severidad Baja y no tienen iteración asignada (ver [Hallazgos de severidad Baja sin iteración](#hallazgos-de-severidad-baja-sin-iteración)).

El orden sale del [capítulo 13](../../revision-diseno-2026-11/13-plan-priorizado.md) del informe, con dos cambios:

- La red de seguridad (`VT-01`, `VT-02`) abre la Iteración 2 en lugar de cerrarla, porque protege a las historias que siguen.
- Los hallazgos de severidad Media que el capítulo 13 no ubicaba en ninguna etapa quedaron asignados, porque el criterio de versión estable los exige resueltos o decididos.

Los identificadores `US-12.M.K` de abajo son tentativos. La agrupación busca pocas historias por iteración, juntando lo que se prueba junto.

## Iteración 1 — Cierres rápidos y operación

Issues: [#645](https://github.com/vvalotto/cognion/issues/645) `IM-04`, [#646](https://github.com/vvalotto/cognion/issues/646) `DO-02`/`DO-01`/`DO-04`, [#647](https://github.com/vvalotto/cognion/issues/647) `CA-02`/`IQ-04`/`DO-05`/`VT-03`, [#648](https://github.com/vvalotto/cognion/issues/648) `DC-01`/`DC-02`, [#649](https://github.com/vvalotto/cognion/issues/649) `AQ-04`, [#654](https://github.com/vvalotto/cognion/issues/654) hueco de `IM-04` (`US-12.1.2`), [#658](https://github.com/vvalotto/cognion/issues/658) `AQ-04` (`US-12.1.3`).

Sin ADR. Cada punto es de horas.

| Hallazgo | Acción | Track |
|---|---|---|
| `DO-02` (Alta) | `cognion.sh` programa el respaldo al desplegar y `cognion.sh salud` avisa si el último está vencido. La copia fuera del servidor pasa a ser un paso verificado de la guía | Herramientas |
| `IM-04` | El canal en vivo verifica que el usuario sea docente de la comisión o participante de la sesión antes de conectar | Formal, **con BDD** (cambia comportamiento): `US-12.1.1` |
| `VT-03` | `conftest.py` aborta si `DATABASE_URL` no apunta a una base de prueba | Herramientas (`tests/`) |
| `AQ-04` | Probar en navegador el vencimiento del token durante una sesión en vivo. Si se confirma, ajustar la duración | Verificación; si hay cambio en `settings.py`, historia formal chica: `US-12.1.3` |
| `DO-01`, `DO-04` | Usuario sin privilegios y versión fija de `uv` en la imagen; `--forwarded-allow-ips` acotado; `healthcheck` contra `/api/health/ready`; medir cuánto duran 30 MB de registros | Herramientas |
| `CA-02`, `IQ-04`, `DO-05` | Una sola versión de Python en `pyproject.toml`, CI, imagen y `CLAUDE.md`; el CI corre `tsc -b`; borrar `fly.toml` y sus tests; renombrar el job del CD | Herramientas |
| `DC-01`, `DC-02` | Reescribir `README.md`; corregir en `CLAUDE.md` lo que el código desmiente | Documental |

**Resultado del paso 1 (2026-11-15).** Los 11 hallazgos se verificaron leyendo el código. Ninguno se descartó; no se ejecutó nada.

| Hallazgo | Resultado | Qué cambia en el alcance |
|---|---|---|
| `VT-03` | Ajustado | El CI usa una base llamada `cognion`. La guarda por sufijo `_test` la rechazaría: hay que renombrar la base del CI o elegir otro criterio |
| `IM-04` | Ajustado | El código dice en el docstring que no hay verificación de rol por decisión de diseño. Hay que decidir con Víctor quién puede conectarse antes de escribir la spec |
| `AQ-04` | Confirmado en código | Probado en navegador el 2026-11-17: se confirma; hay `US-12.1.3` |
| `DO-02` | Confirmado | La guía documenta `cron` a mano; `salud.sh` no mira los respaldos |
| `DO-05` | Confirmado | El borrado alcanza a 3 tests, el comentario del `Dockerfile` y el `needs:` del CD |
| `CA-02`, `IQ-04`, `DO-01`, `DO-04`, `DC-01`, `DC-02` | Confirmado | Sin cambios; `CA-02` suma `.pre-commit-config.yaml` y `DC-02` tiene las líneas corridas |
| `IQ-05`, `IQ-06` | Confirmados y hechos en la Iteración 1 | Decisión de Víctor (2026-11-18): se hacen ahora |

**Criterio de salida:**

1. En una instalación de prueba, el respaldo corre sin intervención y `cognion.sh salud` informa su antigüedad.
2. `pytest tests/integration` con la base de desarrollo en `DATABASE_URL` termina sin tocarla.
3. Un usuario autenticado que no pertenece a la sesión recibe un rechazo al abrir el canal en vivo.
4. `pyproject.toml`, el CI y el `Dockerfile` declaran la misma versión de Python.

**Cierre (2026-11-18).** Criterio de salida medido:

1. **Respaldo programado y vigilado.** Dado por hecho por decisión de Víctor. Se comprobó con `docker` y `crontab` simulados, y el build real de la imagen en el CI; **no se ensayó en un servidor con Docker** (Issue #624).
2. **`pytest` no toca la base de desarrollo.** Cumplido: `tests/conftest.py` aborta (exit 4) si la base no termina en `_test`; 5 tests lo fijan (`#650`).
3. **Rechazo al abrir el canal sin pertenecer a la sesión.** Cumplido (`US-12.1.1`, escenario 4), y la misma regla en `unirse`, estado y ranking (`US-12.1.2`). Los 13 circuitos de Playwright en Chrome real pasan.
4. **Una sola versión de Python.** Cumplido (3.12 en `pyproject.toml`, CI, imagen y `CLAUDE.md`, `#650`).

Regresión: pytest y Vitest en el CI de cada PR (verde); Playwright en local, 13 de 13. Sin baseline: la `BL-018` cierra con la Iteración 2.

**Decisiones de la iteración:** canal en vivo con la regla A (`IM-04`); token de 8 horas (`AQ-04`); `IQ-05` e `IQ-06` hechos en lugar de diferidos.

## Iteración 2 — Los bordes de cada contexto

Issues (2026-11-18): [#665](https://github.com/vvalotto/cognion/issues/665) red de seguridad en el CI (`VT-01`, `VT-02`, `DO-03`), [#666](https://github.com/vvalotto/cognion/issues/666) guardas con lista de excepciones (`IM-03`, `IM-02`, `CA-01`), [#667](https://github.com/vvalotto/cognion/issues/667) cuatro ADR, [#668](https://github.com/vvalotto/cognion/issues/668) `US-12.2.1`, [#669](https://github.com/vvalotto/cognion/issues/669) `US-12.2.2`, [#670](https://github.com/vvalotto/cognion/issues/670) `US-12.2.3`, [#671](https://github.com/vvalotto/cognion/issues/671) `US-12.2.4`, [#672](https://github.com/vvalotto/cognion/issues/672) `US-12.2.5`, [#673](https://github.com/vvalotto/cognion/issues/673) `US-12.2.6`.

**Paso 1, confirmar:** `IM-03` (buscar si alguna de las 8 operaciones de dos escrituras puede fallar a mitad de camino y qué deja) e `IM-06` (medir el costo real de `NullPool`).

**Resultado del paso 1 (2026-11-18).** Se verificó leyendo el código y ejecutando contra la base real (`cognion_test`), con un fallo inyectado en la segunda escritura.

| Hallazgo | Resultado | Qué cambia en el alcance |
|---|---|---|
| `IM-03` | Confirmado, con el conteo corregido | El mecanismo se reprodujo. Los `commit()` son 21 (20 en repositorios, 1 en el event store), como dice el informe. **Los casos de uso con dos escrituras seguidas son 5, no 8**: `eliminar_materia`, `eliminar_comision`, `cambiar_password` e `iniciar_sesion` tienen dos escrituras en ramas excluyentes (una u otra, nunca las dos). Los 5 reales y lo que deja un fallo en la segunda: `crear_materia` deja una **materia sin banco** (reproducido; viola `INV-BP-01`); `confirmar_nueva_password` cambia la contraseña y **deja el token sin marcar como usado: el mismo token se aceptó una segunda vez** (reproducido); `registrar_estudiante` crea al estudiante y deja la invitación sin consumir (leído, no ejecutado); `eliminar_cuenta` borra los tokens y falla al borrar al usuario, sin daño y reintentable (leído); `solicitar_recuperacion_password` invalida los tokens previos y no guarda el nuevo, sin daño (leído). Para que ocurra hace falta que la base falle justo entre las dos escrituras: improbable, pero con consecuencias en dos casos |
| `IM-06` | Confirmado, el costo medido es chico | Con `NullPool` cada operación tarda ~11 ms (mediana; p95 16 ms) frente a ~0,9 ms con un pool: unas 13 veces, pero ~10 ms absolutos. 60 operaciones a la vez: 261 ms en total con `NullPool` y 64 ms con un pool de 5+10. Medido en una Mac contra PostgreSQL local, sin red ni la CPU de un servidor chico: **el costo en el servidor sigue sin medirse** y no se puede medir aquí. `US-12.2.5` mantiene su alcance; que la clase de pool salga de la configuración es el cambio, y volver a medir en un servidor queda como verificación pendiente (junto con el Issue #624) |

**Paso 2, ADR:**

| ADR | Decide | Hallazgos |
|---|---|---|
| Unidad de trabajo | Quién abre, confirma y revierte la transacción | `IM-03`, `DM-04` |
| Errores de dominio | Categorías, base común y correspondencia con códigos HTTP | `IM-02` |
| Destino de los controllers | Darles la traducción de salida o eliminarlos | `IM-01`, `CA-03` |
| Ubicación de los repositorios SQL | Una sola convención; corrige también el perfil de `/implement-us` | `CA-01` |

**Paso 3, guardas y red de seguridad** (track de herramientas, antes de cualquier historia):

| Hallazgo | Guarda |
|---|---|
| `VT-01` | La cobertura deja de omitir `src/*/frameworks/*` y `fail_under` se fija en el valor real medido |
| `VT-02` | El CI corre el umbral de cobertura del frontend y los circuitos de Playwright |
| `DO-03` | `imagen-smoke.yml` levanta `deploy/servidor/`, que es la variante que se entrega (relacionado con el Issue #624) |
| `IM-03` | Test que falla si hay un `commit()` fuera de la unidad de trabajo; los 21 actuales entran como excepciones |
| `IM-02` | Test que cuenta los `raise HTTPException` de los routers y no deja que el número suba (hecho en #666: 136 en 19 routers; el informe decía 138 en 21) |
| `CA-01` | La excepción del contrato de capas ya existe; es la lista a vaciar |

**Paso 4, historias:**

| Historia | Título | Hallazgos |
|---|---|---|
| `US-12.2.1` | Cada caso de uso se confirma o se revierte entero | `IM-03`, `DM-04` |
| `US-12.2.2` | Los errores de dominio tienen categoría y se traducen a HTTP en un solo lugar | `IM-02` |
| `US-12.2.3` | Los repositorios SQL de Identidad y Banco viven en `frameworks/` | `CA-01` |
| `US-12.2.4` | Los controllers quedan según el ADR; los routers no leen entidades | `IM-01`, `CA-03` |
| `US-12.2.5` | El pool de conexiones sale de la configuración y el verificador de vencimientos corre una sola vez | `IM-06`, `IM-05` |
| `US-12.2.6` | Umbral de CBO recalibrado y tipos `object` revertidos | `IQ-01` |

`US-12.2.2` puede partirse por contexto si el volumen lo pide (138 traducciones en 21 routers). `US-12.2.6` va al final: después de `US-12.2.2` el umbral deja de apretar.

**Criterio de salida:**

1. Ningún `commit()` fuera de la unidad de trabajo, salvo el del event store (decidido en `ADR-028`, 2026-11-25), con la lista de excepciones reducida a ese único archivo.
2. El contrato de capas no tiene `ignore_imports`.
3. Los routers no importan `entities/errors.py` para traducir errores, salvo los 2 `except` locales declarados. Objetivo de `HTTPException` (`ADR-029`): 4, a reducir a 2.
4. La cobertura informada incluye `frameworks/`.

**Cierre:** `BL-018`, `v1.0.1`, con UAT de regresión.

## Iteración 3 — Los eventos

**Paso 1, confirmar:** `AQ-01`, con un spike. En una rama descartable se agrega un tercer tipo de pregunta y se cuentan archivos tocados por contexto y horas. El resultado fija el alcance de `DM-05`.

**Resultado del paso 1 (2026-11-28), aprobado por Víctor ese día, junto con el alcance de `DM-05`.** Los hallazgos se verificaron en el código de la `v1.0.1`; `AQ-01` se ejecutó con un spike ([`inc12-spike-aq01.md`](inc12-spike-aq01.md)). Ninguno se descartó.

| Hallazgo | Resultado | Qué cambia en el alcance |
|---|---|---|
| `DM-01` | Ajustado | 18 casos de uso arman lo que se persiste y los 4 agregados lo leen por clave. Los 18 eventos **ya son clases tipadas**: falta que se serialicen y que el agregado los emita. `eventos.py` importa los agregados, así que `US-12.3.2` tiene que resolver ese ciclo |
| `DM-01` (guarda) | Ajustado | Fuera de `entities/` también leen payloads los repositorios de consulta (16 líneas) y Analytics (17, `AC-03`). La guarda los declara como excepciones pendientes de la Iteración 4 |
| `DM-02` | Confirmado | La tabla `events` no tiene versión. Ya hay eventos guardados (95 en la base de desarrollo; la instalación local tiene 0) |
| `DM-03` | Confirmado | Son 4 agregados, no 3 |
| `DM-05`, `AQ-01` | Confirmado | Un tipo nuevo toca 21 archivos de backend, **5 de Actividad Evaluativa**: el escenario no se cumple. Objetivo de `US-12.3.3`: repetir el spike con 0 archivos de Actividad Evaluativa |
| `DM-06` | Confirmado | Actividad Evaluativa toma la hora en línea (5 en `entities/`, 10 en `use_cases/`) y cada evento lleva dos marcas de tiempo |
| `DM-07` | Confirmado | `ADR-002` no dice quién arma los eventos ni cómo se versionan, y nombra rutas que no existen (`src/sesiones/`) |

**Paso 2, ADR:** actualizar `ADR-002` con lo que se decide sobre event sourcing (`DM-07`): hasta dónde llega, quién arma los eventos y cómo se versionan. Va primero porque ordena las tres historias.

**Paso 3, guardas:**

| Hallazgo | Guarda |
|---|---|
| `DM-02` | Test que falla si un evento se persiste sin versión de esquema |
| `DM-01`, `DM-03` | Test que falla si un payload se arma o se lee fuera del módulo de eventos del agregado |

**Guardas escritas (2026-11-28):** `tests/unit/inc12/test_guardas_de_eventos.py`. Pendiente de `US-12.3.2`: 18 casos de uso que arman lo que se persiste, 41 lecturas por clave en los 4 agregados y sus 4 imports de `EventoAlmacenado`. Pendiente de la Iteración 4 (`AC-03`): 28 lecturas en consultas y Analytics (contadas por análisis sintáctico; el paso 1 había contado líneas). La versión de esquema se cumple desde `US-12.3.1` (era un `xfail` estricto). Se comprobó que fallan sembrando violaciones en el código.

`US-12.3.2` vació las tres listas del dominio y de los casos de uso (18, 41 y 4) y agregó dos reglas: los eventos no importan a los agregados y quien emite no lee el reloj del sistema. Las 28 lecturas de consultas y Analytics siguen para la Iteración 4.

**Paso 4, historias:**

| Historia | Título | Hallazgos |
|---|---|---|
| [`US-12.3.1`](../../specs/inc12/US-12.3.1.md) ([#697](https://github.com/vvalotto/cognion/issues/697)) | Cada evento lleva la versión de su esquema | `DM-02` |
| [`US-12.3.2`](../../specs/inc12/US-12.3.2.md) ([#698](https://github.com/vvalotto/cognion/issues/698)) | Los eventos son tipos; el agregado los emite y los aplica, con reloj inyectado | `DM-01`, `DM-03`, `DM-06` |
| [`US-12.3.3`](../../specs/inc12/US-12.3.3.md) ([#699](https://github.com/vvalotto/cognion/issues/699)) | El tipo de pregunta se resuelve en Banco de Preguntas | `DM-05` (alcance según el spike) |

`US-12.3.1` va primero: es barata hoy y cara cuando haya datos reales acumulados. Los eventos ya guardados reciben la versión 1 (`ADR-002`, enmienda del 2026-11-28).

**Criterio de salida:**

1. Todos los eventos de la base, viejos y nuevos, tienen versión.
2. El formato de un evento se conoce en un solo módulo por agregado.
3. El resultado del spike de `AQ-01` está documentado, con archivos tocados antes y después de `US-12.3.3`.

## Iteración 4 — Las fronteras entre contextos

**Paso 1, confirmar:** el impacto de `AC-03` (medir un reporte con historial sembrado) y el reparto real de código dentro de Identidad (`AC-04`).

**Resultado del paso 1 (2026-11-30), aprobado por Víctor ese día.** Verificado en `develop` (`27603d5`). Ningún hallazgo se descartó.

**Decidido con la aprobación:**

- **Analytics va primero:** su ADR y `US-12.4.4` antes que las tres historias de interfaces, porque es lo único que un docente nota.
- **Alcance de `US-12.4.4`:** leer los eventos una sola vez por reporte y filtrar en la base. Lo cierra el ADR de lectura de Analytics.
- **Los transversales pendientes** (`AQ-02`, `DO-06`, `VT-04`, `IQ-02`, `IQ-03` y el resto de `PR-04`) se hacen en esta iteración, antes de `BL-019`.

| Hallazgo | Resultado | Qué se vio |
|---|---|---|
| `AC-01` | Confirmado | 15 adaptadores importan internos de otro contexto (repositorios, casos de uso, entidades, modelos ORM). Ningún contexto publica una interfaz |
| `AC-02` | Confirmado | Con el orden propuesto (Analytics → Actividad Evaluativa → Banco → Identidad → Notificaciones) hay tres dependencias al revés: Identidad → Actividad Evaluativa, Identidad → Banco y Notificaciones → Identidad |
| `IM-07` | Confirmado | Los adaptadores crean adentro los repositorios del otro contexto |
| `AC-04` | Confirmado | Identidad: 111 archivos y 6591 líneas (28 % del backend; Actividad Evaluativa, 41 %). Unas 2100 líneas son de materias, comisiones e invitaciones (estimado por nombre de archivo) |
| `AC-03` | Ajustado: peor que lo descrito | El reporte por comisión lee **todos** los eventos de evaluación de la base **una vez por estudiante**. Medición abajo |
| `AQ-03` | Confirmado | `RNF_v1.md` no fija nada sobre historial ni sobre el tiempo de los reportes |
| `FE-01` | Confirmado | 67 tipos escritos a mano en 8 módulos `*-api.ts`; sin generación desde OpenAPI |
| `FE-02` | Confirmado | 58 páginas con `useEffect`, 4 supresiones de dependencias y ningún hook de consulta |
| `FE-03` | Confirmado | `api-client.ts` importa el router |
| `FE-04` | Confirmado | Token en `localStorage`, sin `Content-Security-Policy` en `deploy/` y el riesgo no está asentado en `ADR-013` |

**Medición de `AC-03`** (2026-11-30; Mac de desarrollo, PostgreSQL local, base temporal; historial sintético de 12 eventos por evaluación y comisión de 60 alumnos; se mide el caso de uso con la lectura real de eventos, sin HTTP ni la consulta de la nómina; los payloads reales son más grandes):

| Historial en toda la base | Eventos | Un alumno | Reporte de la comisión |
|---|---|---|---|
| 600 evaluaciones (60 alumnos × 10 actividades) | 7.210 | 0,21 s | 10,6 s |
| 1.800 evaluaciones | 21.630 | 0,62 s | 38,2 s |
| 3.600 evaluaciones | 43.260 | 1,45 s | 85,3 s |

**Transversales que figuran pendientes de iteraciones anteriores** (verificado en el repositorio, 2026-11-30):

| Hallazgo | Estado real |
|---|---|
| `AQ-02`, `DO-06` | Sin hacer: no hay `RNF_v2.md` ni ADR que enmiende los escenarios de administrabilidad |
| `VT-04` | Sin hacer: `tests/README.md` describe las carpetas `incN/`, sin índice de qué prueba cada una ni la ubicación por contexto |
| `IQ-02` | Sin hacer: no hay trinquete. Advertencias de DesignReviewer: 377 en `BL-016`, 346 en `BL-018` |
| `IQ-03` | Sin hacer: `BL-018` corrió ArchitectAnalyst igual y `WORKFLOW-DESARROLLO.md` §7 lo sigue pidiendo |
| `PR-04` | Parcial: `scripts/calidad.sh` y la guarda de la base de tests están; `prettier` y la activación del hook siguen siendo reglas escritas |

**Paso 2, ADR:**

| ADR | Decide | Hallazgos |
|---|---|---|
| Interfaz pública por contexto | **[`ADR-033`](../../adr/ADR-033-interfaz-publica-y-orden-entre-contextos.md), aceptado (2026-12-01):** `src/<bc>/publico.py` con tipos propios; orden Analytics → Actividad Evaluativa → Banco → Identidad → Notificaciones; las tres dependencias al revés se conectan desde `src/composicion/` | `AC-01`, `AC-02` |
| Lectura de Analytics | **[`ADR-032`](../../adr/ADR-032-lectura-de-eventos-en-analytics.md), aceptado (2026-11-30):** filtrar en la base, una lectura por reporte, sin proyección ni índice; reportes en menos de 2 s con 10.800 evaluaciones. `ADR-026` no cambia | `AC-03`, `AQ-03` |
| Estructura académica | **[`ADR-034`](../../adr/ADR-034-estructura-academica-en-identidad.md), aceptado (2026-12-01):** no se extrae; se reevalúa con tres criterios | `AC-04` |

**Paso 3, guardas:**

| Hallazgo | Guarda |
|---|---|
| `AC-01` | El contrato de aislamiento solo acepta imports a `src.<bc>.publico`; cada contexto proveedor sin migrar entra como excepción |
| `AC-01` | Test que revisa que las funciones de `publico` no exponen tipos de `entities/` |
| `AC-02` | Contrato `layers` entre contextos, con las tres dependencias invertidas como excepciones |
| `AC-03` | Test de contrato con las claves del payload que Analytics lee |
| `AQ-03` | Escenario de historial escrito y prueba con datos sembrados |

**Guarda de `AC-03` escrita (2026-11-30, `ADR-032`):**

- `tests/unit/inc12/test_claves_de_eventos_que_lee_analytics.py`: fija las claves del `payload` que Analytics lee. Se cumple hoy.
- `tests/integration/inc12/test_guarda_lectura_de_analytics.py`: ningún reporte lee más veces con más estudiantes ni trae todos los eventos de un tipo. Pendientes de `US-12.4.4`, como `xfail` estricto: 2 reportes leen por estudiante y 7 no filtran en la base.
- `scripts/medir_reportes_analytics.py`: el escenario de 2 s con 10.800 evaluaciones. No corre en el CI. Hoy fallan los 7 reportes: desempeño y evolución de la comisión, más de 60 s; los otros cinco, entre 4,85 y 5,62 s.

**Guardas de `AC-01` y `AC-02` escritas (2026-12-01, `ADR-033`):**

- Contrato de aislamiento (`pyproject.toml`): ya no acepta cualquier import desde `adapters/`. Declara las 14 dependencias de hoy: 11 definitivas de Analytics (`ADR-026`) y las 3 interfaces publicadas que usan los adaptadores (Banco, Identidad y Notificaciones; la de Actividad Evaluativa la usa solo la composición). El contrato de orden quedó sin excepciones y hay dos contratos nuevos sobre `src/composicion/`.
- Contrato nuevo de orden entre contextos, con 4 imports pendientes (las tres dependencias al revés).
- `tests/unit/inc12/test_interfaces_publicas.py`: una interfaz pública no expone tipos internos. Todavía no hay ninguna publicada.
- Violaciones sembradas en `tests/unit/inc9/test_guarda_arquitectura.py`; las listas no pueden crecer (`test_guardas_con_excepciones.py`).

**Paso 4, historias:**

| Historia | Título | Hallazgos |
|---|---|---|
| [`US-12.4.4`](../../specs/inc12/US-12.4.4.md) ([#709](https://github.com/vvalotto/cognion/issues/709)) | Analytics deja de recorrer todos los eventos | `AC-03`, `AQ-03` (alcance según el ADR) |
| [`US-12.4.1`](../../specs/inc12/US-12.4.1.md) ([#716](https://github.com/vvalotto/cognion/issues/716)) | Banco de Preguntas publica su interfaz y Actividad Evaluativa la usa | `AC-01`, `IM-07` |
| [`US-12.4.2`](../../specs/inc12/US-12.4.2.md) ([#717](https://github.com/vvalotto/cognion/issues/717)) | Identidad publica su interfaz y los demás la usan | `AC-01`, `IM-07` |
| [`US-12.4.3`](../../specs/inc12/US-12.4.3.md) ([#718](https://github.com/vvalotto/cognion/issues/718)) | Las dependencias entre contextos van en un solo sentido | `AC-01`, `AC-02` |

Se hacen en el orden de la tabla: `US-12.4.4` primero (conserva su número).

Frontend, por track informal y con verificación en navegador real:

| Hallazgo | Acción |
|---|---|
| `FE-01` | Tipos generados desde OpenAPI y verificación en el CI de que están al día |
| `FE-03` | El cliente HTTP recibe un manejador de sesión perdida y deja de importar el router. **Suma** (2026-11-18): el aviso de sesión vencida en `/login` y volver a la página de origen (candidato de `AQ-04`) |
| `FE-02` | Un hook propio de consulta; migrar primero las páginas con supresiones de dependencias |
| `FE-04` | Riesgo aceptado asentado en `ADR-013` (ya enmendado el 2026-11-18 por `US-12.1.3`; se suma a esa enmienda) y cabecera `Content-Security-Policy` en Caddy |

**Criterio de salida:**

1. El contrato de aislamiento no tiene excepciones pendientes; solo las que el ADR acepta.
2. El contrato de dirección entre contextos se cumple sin excepciones.
3. El reporte de una comisión, con el historial sembrado que fije el escenario, responde dentro del tiempo acordado.
4. Un campo renombrado en un esquema de la API rompe la compilación del frontend.

**Cierre:** `BL-019`, `v1.1.0`, con UAT de regresión y uso en una clase real o un ensayo completo.

## Transversal

No tocan `src/`. Avanzan en paralelo y se asignan a la iteración donde molestan menos. Condicionan la versión estable igual que los demás.

| Hallazgo | Acción | Cuándo |
|---|---|---|
| `AQ-02`, `DO-06` | `RNF_v2.md` (o un ADR que enmiende) con los dos escenarios de administrabilidad renegociados | Con la Iteración 1, junto con `DO-02` |
| `IQ-03` | Retirar del cierre de baseline los instrumentos que no informan | Antes de `BL-018` |
| `IQ-02` | Trinquete de advertencias de DesignReviewer | Después de `US-12.2.6` |
| `PR-04` | Convertir en mecanismo las reglas escritas que lo admitan | Con las Iteraciones 1 y 2 (varias salen de `VT-03` e `IQ-04`) |
| `PR-01`, `PR-05` | Clasificar los ajustes por causa y retomar las métricas del proceso | Iteración 3 |
| `PR-02` | ~~Revisión independiente automatizada en cada PR~~ **No se hace** (2026-11-30). Queda una revisión independiente de lo cambiado desde `v1.0.1` | Antes de `BL-019` |
| `PR-03`, `DC-04` | Separar evidencia de documentación viva; una sola fuente por tema | Iteración 4, antes de `BL-019` |
| `VT-04` | **No se reorganizan los tests.** Índice de qué prueba cada carpeta y ubicación correcta de los nuevos | Iteración 2 |

### Ajustes por causa (`PR-01`)

Clasificación del 2026-11-30 de las 62 especificaciones de ajuste, sobre 188 especificaciones. La tabla por incremento se genera en `quality/reports/metricas/implement-us-tiempos.md`.

| Causa | Ajustes |
|---|---|
| Mejora (no corrige un defecto) | 24 |
| Especificación incompleta | 18 |
| Integración o entorno | 12 |
| Diseño de UX | 7 |
| Regresión | 1 |

- Los ajustes son el 33 % de las especificaciones; los que corrigen un defecto, el 20 % (38).
- La causa principal de los defectos es la especificación incompleta (18 de 38), no la integración ni la regresión. 8 de esos 18 son pantallas que ninguna historia pedía (`US-ADJ-23` a `30`, `HITO-9`).
- La clasificación se hizo a partir del origen que declara cada especificación, no repitiendo cada hallazgo. Es una lectura, y se puede corregir en el CSV.

## Candidatos nuevos

| Candidato | Origen | Qué falta |
|---|---|---|
| `UnirseASesionEnVivoUseCase` no comprueba que la comisión del estudiante sea la de la sesión, y `GET /sesiones-en-vivo/{id}` tampoco autoriza por comisión | `US-12.1.1`, 2026-11-16 | **Decidido 2026-11-16 (Víctor): se corrige en la Iteración 1** como `US-12.1.2`, Issue [#654](https://github.com/vvalotto/cognion/issues/654). Incluye también `GET /{id}/ranking`, que tampoco autoriza por comisión |
| Avisar en `/login` que la sesión venció, y volver a la página de origen después de re-ingresar (hoy no dice nada y cae en Inicio) | `AQ-04`, 2026-11-17 | **Asignado a la Iteración 4 (2026-11-18)**, junto con `FE-03` (manejador de sesión perdida en el cliente HTTP): es el mismo lugar del código. Toca `frontend/`: pasa antes por el gate de diseño UX |
| Renovación automática del token | `AQ-04`, 2026-11-17 | **Asignado al Incremento 11, `v1.2.0` (2026-11-18)**: ADR nuevo y es funcionalidad, así que espera la congelación. Reemplazaría al valor fijo de 8 horas |
| El `teardown` del e2e (`tests/uat/inc6/limpiar_uat.sh`) tiene fija la base `cognion`: contra otra base no limpia lo sembrado. Playwright tampoco corre en el CI | Corrida de Playwright, 2026-11-18 | Sin decidir; encaja en el Transversal de instrumentos (junto a `VT-05`) |

## Revisión independiente de lo cambiado desde `v1.0.1` (`PR-02`)

Hecha el 2026-12-03 con dos agentes sin contexto de la implementación (backend; frontend y despliegue). **Decidido el mismo día (Víctor): se corrigen todos antes de `BL-019`.**

| Id | Severidad | Hallazgo | Estado |
|---|---|---|---|
| `RI-01` | Alta | Después de un `rollback` a `1.0.1`, `iniciar`, `migrar` y `desplegar` fallan en la migración | Corregido en `deploy/`, PR [#735](https://github.com/vvalotto/cognion/pull/735); el `rollback` no se ensayó en un servidor real |
| `RI-02` | Media | El ingreso correcto no hace nada si antes falló la clave con una sesión guardada (`FE-03`) | Corregido en el frontend, PR [#735](https://github.com/vvalotto/cognion/pull/735) |
| `RI-03` | Media | La guía de actualización no reemplaza los scripts: los cambios de respaldo no llegan | Corregido en `docs/INSTALACION.md` §6, PR [#735](https://github.com/vvalotto/cognion/pull/735) |
| `RI-04` | Baja | Un disco externo desmontado pasa por copia correcta | Corregido en `respaldar.sh`, PR [#735](https://github.com/vvalotto/cognion/pull/735) |
| `RI-05` | Baja | La copia externa no recupera los días fallidos ni abandona una transferencia colgada | Corregido en `respaldar.sh`, PR [#735](https://github.com/vvalotto/cognion/pull/735) |
| `RI-06` | Baja | La `Content-Security-Policy` deja en blanco `/api/docs` y `/api/redoc` (`FE-04`) | Corregido en `US-ADJ-70` ([#736](https://github.com/vvalotto/cognion/issues/736)): el servidor no publica esas rutas |
| `RI-07` | Baja | Un `opcion_indice` de más de 50 cifras no entra en la columna del histograma (de antes de `1.0.1`; reproducido) | Corregido en `US-ADJ-70` ([#736](https://github.com/vvalotto/cognion/issues/736)): cota de `999` |

## Hallazgos de severidad Baja sin iteración

No condicionan la versión estable. Se cierran si una historia pasa por ahí.

| Hallazgo | Dónde podría entrar |
|---|---|
| `VT-05` Prueba repetible de carga e historial | Iteración 4, sirve a `AQ-03` e `IM-06` |
| `IQ-05` Análisis automático de seguridad | Iteración 1 |
| `IQ-06` Activación del hook de push | Iteración 1 |
| `FE-05` Rutas en un solo archivo | Iteración 4 |
| `FE-06` Formularios parecidos entre alta y edición | Revisar antes del Incremento 11 (`US-11.1.1` agrega otra vía de alta de preguntas) |
| `PR-06` Nomenclatura del plan original | Con `DC-04` |
| `DC-03` Mapa documental | Al cierre de cada baseline |
| `DC-05`, `DC-06` Nombres de carpeta y citas a documentos ausentes | Con `DC-04` |

## Qué no se hace

Decisiones del informe que este incremento respeta:

- No se extrae "Estructura académica" de Identidad (`AC-04`): solo el ADR.
- No se automatiza el despliegue (`DO-06`): se renegocia el requerimiento.
- No se reorganizan los tests existentes (`VT-04`).
- No se agregan gates al commit ni al push.

## A tener en cuenta

- **El informe habla de `RF-07` como importación desde PDF.** El Incremento 11 lo reemplazó por importación desde JSON (`US-11.1.1`, #616). Donde el informe dice "antes de `RF-07`", vale para esa historia.
- **`RF-18` (KPIs históricos) sigue diferido y sin incremento.** La proyección de desempeño de `AC-03` es su requisito previo; el ADR de la Iteración 4 decide si se hace ahora o se deja la solución corta.
- **Lo que el informe no revisó sigue sin revisar**: seguridad en profundidad, modelos ORM y migraciones, Notificaciones y la mayor parte de los casos de uso de Identidad y Banco. El paso de confirmar de cada iteración puede descubrir trabajo que hoy no está en esta lista.

## Seguimiento por hallazgo

Estados: *Pendiente*, *Confirmado*, *En curso*, *Cerrado*, *Descartado*, *No se hace*. La columna Confianza marca con **I** los hallazgos que el informe dejó total o parcialmente inferidos.

| Hallazgo | Severidad | Confianza | Iteración | Estado | Historia / PR / decisión |
|---|---|---|---|---|---|
| `CA-01` | Media | | 2 | Cerrado | Issues [#666](https://github.com/vvalotto/cognion/issues/666), [#667](https://github.com/vvalotto/cognion/issues/667), [#670](https://github.com/vvalotto/cognion/issues/670). Guarda en lugar (Issue #666): 10 gateways que importan los modelos ORM y los `ignore_imports` fijados; los vacía `US-12.2.3`. Decidido en [`ADR-030`](../../adr/ADR-030-ubicacion-de-los-repositorios-sql.md) (2026-11-25): todos los repositorios SQL a `frameworks/repositories/` (18 archivos: 11 de Identidad y Banco y 7 de Actividad Evaluativa) | **Cerrado por `US-12.2.3` (Issue #670).**
| `CA-02` | Baja | | 1 | Cerrado | #647, PR [#650](https://github.com/vvalotto/cognion/pull/650) |
| `CA-03` | Media | | 2 | Cerrado | Issues [#667](https://github.com/vvalotto/cognion/issues/667), [#671](https://github.com/vvalotto/cognion/issues/671). `ADR-031`: los routers dejan de importar los 13 tipos del dominio; contrato de import-linter y guarda con lista | Implementado en `US-12.2.4` (2026-11-27): 29 controllers presentan, routers sin entidades ni puertos (contrato ADR-031)
| `AC-01` | Alta | | 4 | Cerrado | `US-12.4.1` ([#716](https://github.com/vvalotto/cognion/issues/716)): Banco publica su interfaz, PR [#720](https://github.com/vvalotto/cognion/pull/720). `US-12.4.2` ([#717](https://github.com/vvalotto/cognion/issues/717)): Identidad publica la suya. `US-12.4.3` ([#718](https://github.com/vvalotto/cognion/issues/718)): las dependencias al revés se conectan desde `src/composicion/` |
| `AC-02` | Media | | 4 | Cerrado | `US-12.4.3` ([#718](https://github.com/vvalotto/cognion/issues/718)): Identidad → Banco, Identidad → Actividad Evaluativa y Notificaciones → Identidad se conectan desde `src/composicion/` (`ADR-033`), PR [#723](https://github.com/vvalotto/cognion/pull/723); contrato de orden sin excepciones |
| `AC-03` | Alta | I | 4 | Cerrado | `US-12.4.4` ([#709](https://github.com/vvalotto/cognion/issues/709)): lectura filtrada en la base, una por reporte (`ADR-032`), PR [#713](https://github.com/vvalotto/cognion/pull/713). Analytics sigue leyendo claves del `payload`, ahora con test de contrato |
| `AC-04` | Media | I | 4 | Cerrado | [`ADR-034`](../../adr/ADR-034-estructura-academica-en-identidad.md): no se extrae, con criterios para reabrirlo |
| `DM-01` | Alta | | 3 | Cerrado | `US-12.3.2` ([#698](https://github.com/vvalotto/cognion/issues/698)), PR [#702](https://github.com/vvalotto/cognion/pull/702): el agregado emite y aplica; Consultas y Analytics siguen leyendo por clave (`AC-03`) |
| `DM-02` | Alta | | 3 | Cerrado | `US-12.3.1` ([#697](https://github.com/vvalotto/cognion/issues/697)), PR [#701](https://github.com/vvalotto/cognion/pull/701): columna `events.schema_version` |
| `DM-03` | Media | | 3 | Cerrado | `US-12.3.2` ([#698](https://github.com/vvalotto/cognion/issues/698)), PR [#702](https://github.com/vvalotto/cognion/pull/702): `reconstruir` recibe eventos tipados |
| `DM-04` | Media | | 2 | No se hace | Decisión de Víctor (2026-12-03): hoy ningún caso de uso escribe en dos streams, así que no se construye la escritura atómica entre streams; si aparece uno, se revisa `ADR-028`, que lo deja como limitación conocida. Issues [#667](https://github.com/vvalotto/cognion/issues/667), [#668](https://github.com/vvalotto/cognion/issues/668) |
| `DM-05` | Alta | | 3 | Cerrado | `US-12.3.3` ([#699](https://github.com/vvalotto/cognion/issues/699)), PR [#704](https://github.com/vvalotto/cognion/pull/704): reglas de respuesta por tipo en Banco |
| `DM-06` | Media | | 3 | Cerrado | `US-12.3.2` ([#698](https://github.com/vvalotto/cognion/issues/698)), PR [#702](https://github.com/vvalotto/cognion/pull/702): puerto `Reloj`, un instante por hecho |
| `DM-07` | Media | | 3 | Cerrado | `ADR-002`, enmienda del 2026-11-28 (PR [#695](https://github.com/vvalotto/cognion/pull/695)) |
| `IM-01` | Media | | 2 | Cerrado | Issues [#667](https://github.com/vvalotto/cognion/issues/667), [#671](https://github.com/vvalotto/cognion/issues/671). Decidido en [`ADR-031`](../../adr/ADR-031-controllers-que-presentan.md) (2026-11-25): los controllers presentan (devuelven tipos de salida propios) y los 8 métodos con lógica pasan a casos de uso | Implementado en `US-12.2.4` (2026-11-27): 29 controllers presentan, routers sin entidades ni puertos (contrato ADR-031)
| `IM-02` | Alta | | 2 | Cerrado | Issues [#666](https://github.com/vvalotto/cognion/issues/666), [#667](https://github.com/vvalotto/cognion/issues/667), [#669](https://github.com/vvalotto/cognion/issues/669). Guarda en lugar (Issue #666): 136 `raise HTTPException` en 19 routers, el número solo puede bajar; los baja `US-12.2.2`. Decidido en [`ADR-029`](../../adr/ADR-029-errores-de-dominio-con-categoria.md) (2026-11-25): base `ErrorDeDominio` con 5 categorías y un manejador en `app.py`; `except` local para los 2 casos 404/422 según el endpoint | Implementado en `US-12.2.2` (2026-11-26): 136 → 6 `raise HTTPException`, 78 clases con categoría
| `IM-03` | Alta | I | 2 | Cerrado | Reproducido con la base real: materia sin banco y token de recuperación reutilizable tras un fallo. Son 5 casos de uso con dos escrituras seguidas, no 8 (ver el resultado del paso 1). Issues [#666](https://github.com/vvalotto/cognion/issues/666), [#667](https://github.com/vvalotto/cognion/issues/667), [#668](https://github.com/vvalotto/cognion/issues/668). Guarda en lugar (Issue #666): los 21 `commit()` están declarados y no pueden crecer; los vacía `US-12.2.1`. Decidido en [`ADR-028`](../../adr/ADR-028-unidad-de-trabajo-por-request.md) (2026-11-25): unidad de trabajo por request para Identidad y Banco, con `scope="function"`; el event store conserva su commit |. **Cerrado por `US-12.2.1` (Issue #668):** repositorios con `flush()`, `unidad_de_trabajo()` confirma ante éxito o error controlado y revierte ante error no controlado (enmienda 2026-11-26)
| `IM-04` | Media | | 1 | Cerrado | `US-12.1.1`, Issue [#645](https://github.com/vvalotto/cognion/issues/645), PR [#652](https://github.com/vvalotto/cognion/pull/652). Regla A (decisión de Víctor, 2026-11-15). Sin el ticket de un solo uso para el token |
| `IM-05` | Media | | 2 | Cerrado | Issues [#672](https://github.com/vvalotto/cognion/issues/672) | Implementado en `US-12.2.5` (2026-11-27): bloqueo consultivo de PostgreSQL por corrida, advertencia y guarda de un solo proceso
| `IM-06` | Media | I | 2 | Cerrado | Costo medido en local: ~11 ms por operación con `NullPool` contra ~0,9 ms con pool; el costo en el servidor sin medir. Issues [#672](https://github.com/vvalotto/cognion/issues/672) | Implementado en `US-12.2.5` (2026-11-27): pool en ejecución y `NullPool` en tests; medición local en `docs/reports/inc12/US-12.2.5-report.md`
| `IM-07` | Baja | | 4 | Cerrado | `US-12.4.1`, `US-12.4.2` y `US-12.4.3`: todos los adaptadores entre contextos reciben la interfaz armada |
| `AQ-01` | Alta | I | 3 | Cerrado | `US-12.3.3` ([#699](https://github.com/vvalotto/cognion/issues/699)), PR [#704](https://github.com/vvalotto/cognion/pull/704): en la [segunda medición](inc12-spike-aq01.md) un tipo nuevo toca 0 archivos de Actividad Evaluativa. Queda el frontend |
| `AQ-02` | Media | | T | Cerrado | [`ADR-035`](../../adr/ADR-035-actualizacion-y-respaldo-del-servidor.md) enmienda los dos escenarios; rotación mensual y copia externa en `deploy/servidor/`; PR [#727](https://github.com/vvalotto/cognion/pull/727) |
| `AQ-03` | Media | | 4 | Cerrado | Escenario en `ADR-032` y `scripts/medir_reportes_analytics.py`; `US-12.4.4` lo cumple (0,05 a 0,32 s con 10.800 evaluaciones, en local) |
| `AQ-04` | Media | I | 1 | Cerrado | Issue [#649](https://github.com/vvalotto/cognion/issues/649). **Confirmado en navegador el 2026-11-17**: sin tocar nada, la sala de espera recibe 401 al vencer el token y la app manda a `/login` sin aviso. Decisión de Víctor (2026-11-18): 8 horas por defecto. `US-12.1.3` (PR de código y `ADR-013` enmendado), Issue [#658](https://github.com/vvalotto/cognion/issues/658) |
| `VT-01` | Media | | 2 | Cerrado | Issues [#665](https://github.com/vvalotto/cognion/issues/665). Medido: total 92,8 %, capas internas 97,1 %, `frameworks/` 84,9 % (2544 tests). Umbrales 90 / 95 / 82. PR [#675](https://github.com/vvalotto/cognion/pull/675) |
| `VT-02` | Media | | 2 | Cerrado | Issues [#665](https://github.com/vvalotto/cognion/issues/665). Vitest con umbrales en el CI (mide ~94 % de sentencias); job de Playwright; el `teardown` del e2e usa `DATABASE_URL`. PR [#675](https://github.com/vvalotto/cognion/pull/675); el job de Playwright no es obligatorio hasta que se agregue a la protección de la rama |
| `VT-03` | Media | | 1 | Cerrado | #647, PR [#650](https://github.com/vvalotto/cognion/pull/650) |
| `VT-04` | Media | | T | Cerrado | Sin reorganizar: `scripts/indice_de_tests.py` (qué tests cubren qué, leyendo el código), marcador `historia("US-N.M.K")`, regla de ubicación en `tests/README.md` y guarda que congela los 572 archivos de `incN/` (`tests/ubicacion_legada.txt`). `fly.toml` ya no existe, así que no quedan tests sobre él; PR [#725](https://github.com/vvalotto/cognion/pull/725) |
| `VT-05` | Baja | | — | Pendiente | |
| `IQ-01` | Alta | | 2 | Cerrado | Issues [#673](https://github.com/vvalotto/cognion/issues/673) | Implementado en `US-12.2.6` (2026-11-28): `max_cbo` 10 → 12 con la medición; 5 casos de uso recuperan lo que se había sacado para esquivar la métrica; los validadores de las entidades se conservan por decisión
| `IQ-02` | Media | | T | Cerrado | Trinquete (`scripts/trinquete_designreviewer.py`, tope en `quality/designreviewer-limite.json`, en el pre-push y el CI) y umbrales `max_method_lines = 40` y `max_demeter_depth = 2`: de 361 a 166 advertencias, sin poder subir el total ni ningún tipo; PR [#724](https://github.com/vvalotto/cognion/pull/724) |
| `IQ-03` | Media | | T | Cerrado | ArchitectAnalyst sale del cierre de baseline (medido el 2026-12-02: 9 críticas falsas, 8 avisos del mismo bug y 5 de tamaño de contexto); la configuración queda por si se corrige `software_limpio#77`; PR [#724](https://github.com/vvalotto/cognion/pull/724) |
| `IQ-04` | Baja | | 1 | Cerrado | #647, PR [#650](https://github.com/vvalotto/cognion/pull/650) |
| `IQ-05` | Baja | | 1 | Cerrado | `pip-audit` (Python: sin hallazgos) y `npm audit --omit=dev` en el CI como job que no bloquea. El audit encontró 9 altas, todas de herramientas de compilación declaradas como dependencias de producción (`shadcn`, `@tailwindcss/vite`, `tailwindcss`, `tw-animate-css`): se movieron a `devDependencies`, el `dist` quedó idéntico y el audit da 0 |
| `IQ-06` | Baja | | 1 | Cerrado | `scripts/calidad.sh`: corre en local lo mismo que el CI (con `--completo` suma pytest) y avisa si el hook de push no está activo; un test comprueba que no se desfase del CI. Lo usa la fase 7 de `implement-us` |
| `FE-01` | Media | | 4 | Cerrado | Tipos generados con `openapi-typescript` desde la instantánea de OpenAPI y verificados en el CI; los pedidos y respuestas de los 8 módulos y las 3 páginas se tipan contra ellos; PR [#728](https://github.com/vvalotto/cognion/pull/728) |
| `FE-02` | Media | I | 4 | Cerrado | Hook `lib/use-consulta.ts` (carga, error, cancelación y recarga; recibe una función estable, para que `exhaustive-deps` controle las dependencias) y `lib/use-senal-de-envio.ts`; migradas las 3 pantallas con supresiones; `react/exhaustive-deps` activada como error; una guarda (`guarda-consultas.test.ts`) lista las 46 pantallas que todavía cargan a mano e impide que la lista crezca: se migran al tocarlas. Queda la supresión del hook de la sesión en vivo, que no es una consulta. Las pantallas siguen sin mostrar el error de carga; PR [#731](https://github.com/vvalotto/cognion/pull/731) |
| `FE-03` | Media | | 4 | Cerrado | El cliente HTTP y el canal en vivo avisan a `lib/sesion-perdida.ts` en lugar de importar el router; aviso de sesión vencida en `/login` y vuelta a la pantalla de origen con la misma cuenta; PR [#730](https://github.com/vvalotto/cognion/pull/730) |
| `FE-04` | Media | | 4 | Cerrado | Riesgo del token en `localStorage` asentado como aceptado en `ADR-013`; `Content-Security-Policy` desde `src/servidor.py` (no desde Caddy: `desplegar` no actualiza el `Caddyfile`). Sin verificar en celulares viejos ni en un servidor real; PR [#732](https://github.com/vvalotto/cognion/pull/732) |
| `FE-05` | Baja | | — | Pendiente | |
| `FE-06` | Baja | I | — | Pendiente | |
| `DO-01` | Media | | 1 | Cerrado | Issue [#646](https://github.com/vvalotto/cognion/issues/646). Imagen con usuario `cognion` (UID 10001), `uv==0.9.18`, bases con versión de parche, `FORWARDED_ALLOW_IPS` acotado a la red interna (también en `deploy/gcp`). **Sin ensayar con Docker real** (Issue #624) |
| `DO-02` | Alta | | 1 | Cerrado | Issue [#646](https://github.com/vvalotto/cognion/issues/646). `iniciar` y `desplegar` programan el cron; `estado` informa la antigüedad del último respaldo y avisa; la copia externa es un paso verificado de la guía (sección 7) |
| `DO-03` | Media | I | 2 | Cerrado | Issues [#665](https://github.com/vvalotto/cognion/issues/665). Job `Servidor con Docker real` en `imagen-smoke.yml` con `tests/uat/inc12/verificar_servidor.sh`; `deploy/gcp/` se sigue probando. PR [#675](https://github.com/vvalotto/cognion/pull/675): 21 de 21 chequeos contra Docker real a la primera. No cubre un servidor con dominio, certificado y firewall; el Issue #624 sigue abierto por eso |
| `DO-04` | Media | | 1 | Cerrado | Issue [#646](https://github.com/vvalotto/cognion/issues/646). `healthcheck` a `/api/health/ready`. Registros: 30 MB por servicio, ~151 B por línea; con los chequeos de salud cada 15 s alcanzan para ~4 a 5 semanas (estimado) |
| `DO-05` | Baja | | 1 | Cerrado | #647, PR [#650](https://github.com/vvalotto/cognion/pull/650) |
| `DO-06` | Media | | T | Cerrado | [`ADR-035`](../../adr/ADR-035-actualizacion-y-respaldo-del-servidor.md): no se automatiza el despliegue; el escenario pasa a «un comando»; PR [#727](https://github.com/vvalotto/cognion/pull/727) |
| `PR-01` | Alta | I | T | Cerrado | [Ajustes por causa](#ajustes-por-causa-pr-01): tabla `docs/specs/ajustes/ajustes-por-causa.csv`, obligatoria para cada ajuste nuevo (el CI falla sin la fila); PR [#705](https://github.com/vvalotto/cognion/pull/705) |
| `PR-02` | Media | | T | No se hace | Decisión de Víctor (2026-11-30): no se agrega revisión automatizada en cada PR. Equipo unipersonal y escala chica; se asume el riesgo de que nadie sin los mismos supuestos mire cada cambio. En su lugar, una revisión independiente de lo cambiado desde `v1.0.1` antes de `BL-019`. La UAT por otra persona queda sin decidir |
| `PR-03` | Media | | T | Cerrado | Documentación viva, evidencia y referencia declaradas en `DOCUMENTATION-MAP.md` §5; `/docs-audit` no audita la evidencia; PR [#726](https://github.com/vvalotto/cognion/pull/726) |
| `PR-04` | Media | | T | Cerrado | `.prettierignore` excluye el frontend y `scripts/calidad.sh` activa el hook de push si el clon no tiene ninguno (`scripts/activar_hooks.sh`); las reglas salen de `CLAUDE.md`; PR [#726](https://github.com/vvalotto/cognion/pull/726) |
| `PR-05` | Baja | | T | Cerrado | `scripts/metricas_de_proceso.py` regenera `quality/reports/metricas/` (176 trackers); es un paso del cierre de baseline (`WORKFLOW-DESARROLLO.md` §7); PR [#705](https://github.com/vvalotto/cognion/pull/705) |
| `PR-06` | Baja | | — | Cerrado | [`PLAN_v2.md`](../../rf/PLAN_v2.md); PR [#726](https://github.com/vvalotto/cognion/pull/726) |
| `DC-01` | Media | | 1 | Cerrado | Issue [#648](https://github.com/vvalotto/cognion/issues/648). `README.md` reescrito: qué es, qué hace, estado `1.0.0`, instalación, stack y arquitectura |
| `DC-02` | Media | | 1 | Cerrado | Issue [#648](https://github.com/vvalotto/cognion/issues/648). `CLAUDE.md`: despliegue manual, gate de `main`, rango de incrementos, regla entre contextos (la real, con `AC-01` sin resolver) y el ítem resuelto fuera de la lista. La separación en dos archivos que recomendaba el informe queda sin hacer |
| `DC-03` | Baja | | — | Cerrado | Mapa actualizado y sumado al cierre de baseline (`WORKFLOW-DESARROLLO.md` §7); PR [#726](https://github.com/vvalotto/cognion/pull/726) |
| `DC-04` | Media | | T | Cerrado | Las baselines son la única historia: la matriz muestra solo el estado actual y `ESTADO-HISTORICO.md` queda congelado; PR [#726](https://github.com/vvalotto/cognion/pull/726) |
| `DC-05` | Baja | | — | No se hace | Decisión de Víctor (2026-12-02): mover carpetas obliga a corregir referencias en el workflow, el skill, los README y los tests, y gana poco; el mapa cumple esa función |
| `DC-06` | Baja | | — | Cerrado | Verificado el 2026-12-02: `src/` ya no cita documentos de fuera del repositorio; PR [#726](https://github.com/vvalotto/cognion/pull/726) |

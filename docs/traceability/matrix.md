# Traceability Matrix — Cognion

> Estado documental: vigente
> Fuente de verdad para: trazabilidad RF → BC → Incremento → US-IEDD → estado, y escenarios de
> calidad (RNF) → BC/alcance → Incremento → estado
> Última actualización: 2026-11-28 — Cierre de `BL-018` (Incremento 12 — Calidad de diseño, Iteraciones 1 y 2, `v1.0.1`). **Sin cambio de estado de ningún RF ni RNF**: endurecimiento de la autorización de la sesión en vivo, token de 8 horas, operación y reorganización interna; no agrega ni modifica requerimientos. El UAT de regresión (Capa 2 HTTP/WebSocket 27/27, 21/21 y 22/22, y recorrido en navegador) confirma el comportamiento ya `Validado`. Evidencia: `.cm/baselines/BL-018-incremento-12-calidad-de-diseno-v1-0-1.md`.
> Anterior — 2026-11-13 — Cierre de `BL-017` (Incremento 10.1 — Documentación de arquitectura y diseño detallado, documental, **sin tag**). **Sin cambio de estado de ningún RF ni RNF**: solo documentación. El estado de cada escenario de calidad de `RNF_v1.md` en la `1.0.0` se documenta en `docs/architecture/70-trazabilidad-rnf-vistas.md`. Evidencia: `.cm/baselines/BL-017-incremento-10-1-documentacion-de-arquitectura.md`.
> Anterior — 2026-11-11 — Cierre de `BL-016` (Incremento 10 — Release 1.0.0, `v1.0.0`). **Sin cambio de estado de ningún RF ni RNF**: versión única, paquete de
> instalación, servidor Linux con Docker, respaldo mínimo y guía; no agrega ni modifica requerimientos. La UAT de estabilidad (Capa 2 HTTP 27/27) y el ensayo de instalación local
> confirman el comportamiento ya `Validado`. Evidencia: `.cm/baselines/BL-016-incremento-10-release-1-0-0.md`.
> Anterior — 2026-11-09 — Cierre de `BL-015` (Incremento 9 — Correcciones y robustez, `v0.10.0`). **Sin cambio de estado de ningún RF ni RNF**: ajustes
> y robustez sobre RF ya "Validado" (link de invitación grupal, aviso del último intento, bcrypt asíncrono, `import-linter`, readiness). Cerrada **sin UAT formal**,
> por eso nada pasa a "Validado" con esta baseline. Evidencia: `.cm/baselines/BL-015-incremento-9-correcciones-y-robustez.md`.
> Anterior — 2026-10-15 — Cierre de `BL-012` (Incremento 7-ADJ — Ciclo de vida de la
> cuenta y ajustes de la UAT v1): `US-ADJ-59` (cuenta deshabilitada no inicia sesión), `US-ADJ-60`
> (siempre ≥ 1 Administrador operativo, bloqueo temporal del último), `US-ADJ-61` (actividad
> cerrada visible para el Estudiante) y `US-ADJ-62` (recuperar la contraseña desbloquea) cerradas,
> más los arreglos informales #3/#7/#8/#9 y H-1/H-2 de la UAT. **Sin cambio de estado de ningún
> RF**: son ajustes sobre RF ya "Validado" (Identidad: RF-02, RF-03, RF-19, RF-24; Actividad Evaluativa: listado y revisión del Estudiante), mismo
> criterio que `US-ADJ-57`/`US-ADJ-58` — no se agregan filas. Evidencia: `.cm/baselines/BL-012-incremento-7-adj-ciclo-de-vida-de-la-cuenta.md`
> y `quality/reports/uat/inc7-adj/`.
>
> 2026-09-30 — Planificación del Incremento 7: **RF-18** (KPIs
> históricos) sale de la Iteración 1 del Incremento 7 (reemplazada por una iteración de UAT
> manual completa, decisión de Víctor) — pasa de Incremento `7` a **sin incremento
> asignado** (columna Incremento: `—`), estado sin cambios ("Planificado"). Ver
> `docs/rf/PLAN_v1.md` (revisión 2026-09-30) y `docs/plans/inc7/inc7-candidatas.md`.
>
> 2026-09-30 — Cierre de `BL-011` (Incremento 6 + Incremento 6-ADJ
> juntos): **RF-08, RF-09 y RF-10 pasan de "Implementado" a "Validado"**, referenciando
> `.cm/baselines/BL-011-sesion-en-vivo-y-ajuste-tecnico.md`. Checkpoint de staging del RNF en
> Fly.io con WSS real (`PROCEDIMIENTO-UAT.md` §4) sigue pendiente, sin relación con este
> cierre.
>
> 2026-09-30 — Barrido documental §12 (`Incremento 6-ADJ`, `US-ADJ-52`
> aplicado también aquí): `US-6.3.0` a `US-6.3.10` pasan de "especificadas" a "cerradas" en las
> filas de RF-08/09/10 (Iteración 3 del Incremento 6, frontend del modo en vivo, cerrada
> 2026-09-25). Sin cambio de estado de RF en ese momento: RF-08, RF-09 y RF-10 seguían en
> "Implementado" — pasaron a "Validado" recién al cierre de `BL-011` (arriba), pendiente del
> checkpoint de staging del RNF (`PROCEDIMIENTO-UAT.md` §4).
>
> 2026-09-27 en adelante — `Incremento 6-ADJ`: `US-ADJ-58` (cancelar/finalizar en cualquier
> etapa, no iniciar sin participantes) cerrada, ya reflejada en las filas de RF-08/RF-09;
> `US-ADJ-56` (sesiones en vivo suman a "Mi desempeño"/"Desempeño por alumno") cerrada, ya
> reflejada en las filas de RF-15/RF-16; `US-ADJ-57` (Docente solo ve/opera sus propios
> recursos — Identidad, Banco de Preguntas, Actividad Evaluativa, Analytics, las 4 partes)
> cerrada — sin RF asociado, no mueve ninguna fila (mismo criterio que `US-2.1.2`/`US-2.1.6`);
> `US-ADJ-08` (vista previa de la invitación antes de registrarse) y `US-ADJ-07` (nombre
> legible de la comisión en el detalle de cuenta) cerradas — ambas amplían RF-01 (ya
> `Validado` desde `BL-002`) sin mover fila, mismo criterio.
>
> 2026-09-21 — Especificación de la Iteración 3 del Incremento 6
> (frontend del modo en vivo): `US-6.3.0` a `US-6.3.10` (Issues #412 a #422). Sin cambio de
> estado de RF: RF-08, RF-09 y RF-10 siguen en "Implementado" (backend) y pasarán a "Validado"
> recién al cierre de baseline del Incremento 6, con el frontend implementado y su UAT en
> navegador real.
>
> 2026-09-21 — Cierre de la Iteración 2 del Incremento 6 (Sesión en Vivo,
> backend): `US-6.2.9` verificó de punta a punta la sesión en vivo (Capa 1: 1590/1590; Capa 2: RNF
> de rendimiento p95 43,81 ms contra el umbral de 100 ms; revisión manual de Víctor sin hallazgos,
> `quality/reports/uat/inc6/`). **RF-08, RF-09 y RF-10 pasan de "Especificado" a "Implementado"**
> — no "Validado" todavía: ese estado se reserva para el cierre de baseline del Incremento 6
> completo, y el frontend del modo en vivo sigue sin iteración asignada. El checkpoint de staging
> del RNF (`PROCEDIMIENTO-UAT.md` §4) sigue pendiente.
>
> 2026-09-17 — Cierre de la Iteración 0 (Modelado) del Incremento 6
> (Sesión en Vivo): `US-6.0.1` (event storming, Issue #379) y `US-6.0.2` (wireframes/prototipo,
> Issue #380, seis rondas de ajuste con Víctor) aprobadas. **RF-08, RF-09 y RF-10 pasan de
> "Planificado" a "Especificado"** — el modelo de dominio y la UX ya están aprobados, aunque las
> US-IEDD de feature de las Iteraciones 1 y 2 todavía no se escribieron.
>
> 2026-09-17 — Cierre del Incremento 5-ADJ completo (Identidad
> Autoservicio y Analytics del Docente, 5 iteraciones: Modelado, contraseña segura y accesible,
> recuperación de contraseña, autoregistro, Analytics). Cada iteración con código de producción
> (1 a 4) ya había corrido su propia verificación (986→1196/1196 tests backend en verde a lo
> largo del incremento, sin regresiones) más un pase de navegador real al cierre de la
> Iteración 4 sin hallazgos 🔴 Bloqueantes; sin UAT formal consolidada de baseline adicional
> (`.cm/baselines/BL-010`, retrospectiva). **RF-20 a RF-25 pasan de "Implementado" a
> "Validado"**, referenciando `.cm/baselines/BL-010`.
>
> 2026-09-10 — Cierre del Incremento 5 completo (Notificaciones, RF-14),
> única iteración (`inc5-candidatas.md` no planifica una Iteración 2), UAT aprobada sin
> hallazgos 🔴 Bloqueantes (`quality/reports/uat/inc5/design.md`/`evidencia.md`): Capa 1
> (757/757 unit+integration, 212/212 BDD) y Capa 2 (`smoke.sh` extendido con dos verificaciones
> de contenido real de email, sin pasos HTTP nuevos — reutiliza el flujo ya existente de crear
> y cerrar una actividad) en verde; verificación manual del contenido de los emails de apertura
> y cierre capturados (sin recorrido de navegador — RF-14 no tiene pantalla propia). **RF-14
> pasa de "Especificado" a "Validado"**, referenciando `.cm/baselines/BL-009` (a abrir al
> cierre de esta baseline).
>
> 2026-09-06 — Cierre del Incremento 4 completo (Portal del Estudiante y
> Analytics, Iteraciones 1 y 2): backend y frontend integrados, UAT formal aprobada por
> iteración sin hallazgos 🔴 Bloqueantes (`quality/reports/uat/inc4/design.md`/`evidencia.md` —
> Iteración 1; `design-iteracion2.md`/`evidencia-iteracion2.md` — Iteración 2). **RF-15, RF-16
> y RF-17 pasan de "Implementado" a "Validado"**, referenciando
> `.cm/baselines/BL-006-portal-estudiante-analytics.md`.
>
> 2026-09-06 — Cierre de la Iteración 2 del Incremento 4 (Analytics,
> RF-16: Docente ve el desempeño de un alumno elegido; RF-17: Docente ve la tasa de error por
> tema), backend (`US-4.2.1` a `US-4.2.4`) y frontend (`US-4.2.5`, `US-4.2.6`) juntos, mismo
> criterio que la Iteración 1. UAT propia de la iteración aprobada sin hallazgos
> (`quality/reports/uat/inc4/design-iteracion2.md`, `evidencia-iteracion2.md` — Capa 1 (851/852
> pytest, único fallo preexistente ajeno a esta iteración; 261/261 Vitest) y Capa 2 (`smoke.sh`
> extendido) en verde, recorrido en navegador real con datos sembrados a propósito
> (`guion_manual_iteracion2.sh`) confirmado por Víctor sin hallazgos nuevos). **RF-16/RF-17
> pasan de "Especificado" a "Implementado"** — no "Validado" todavía: ese estado se reserva
> para el cierre de baseline del Incremento 4 completo (Iteraciones 1 y 2, RF-15/16/17 juntos),
> mismo criterio que RF-11/RF-11b/RF-12/RF-13 en el Incremento 3.
>
> 2026-09-05 — Arranque de la Iteración 2 del Incremento 4 (RF-16, RF-17:
> desempeño por alumno y por tema, rol Docente). 6 US-IEDD creadas — Issues #240 a #245 (Milestone
> "Incremento 4 — Portal del Estudiante y Analytics", #6) y specs `docs/specs/inc4/US-4.2.1.md`
> a `US-4.2.6.md` — sin código todavía. RF-16/RF-17 pasan de "Especificado" (solo modelado) a
> "Especificado" con sus US-IEDD de feature ya escritas, completando la columna US-IEDD.
>
> 2026-09-05 — Cierre de la Iteración 1 del Incremento 4 (Analytics,
> RF-15: Estudiante ve su desempeño), backend (`US-4.1.1`, `US-4.1.2`) y frontend (`US-4.1.3`)
> juntos, mismo criterio que Banco de Preguntas (no se difiere el frontend a otra iteración).
> UAT propia de la iteración aprobada con observaciones (`quality/reports/uat/inc4/`,
> `guion-manual-iteracion1.md` — recorrido con Víctor mirando el navegador en vivo, sin
> hallazgos sobre `US-4.1.x`). **RF-15 pasa de "Especificado" a "Implementado"** — no
> "Validado" todavía: ese estado se reserva para el cierre de baseline del Incremento
> completo (Iteraciones 1 y 2, RF-15/16/17 juntos), mismo criterio que RF-11/RF-11b/RF-12/RF-13
> en el Incremento 3.
>
> 2026-09-02 — Cierre del Incremento 3 (Actividad Evaluativa, período
> abierto): backend (Iteraciones 1 a 3) y frontend (Iteración 4) completos, UAT formal
> aprobada (`quality/reports/uat/inc3/`, incluida la revisión manual de Víctor con el
> checklist `guion-manual-iteracion4.md`, sin hallazgos abiertos — `US-ADJ-12` ya corregido).
> **RF-11, RF-11b, RF-12 y RF-13 pasan a "Validado"**, referenciando
> `.cm/baselines/BL-004-actividad-evaluativa.md`.
>
> 2026-08-26 — Cierre de la Iteración 0 (Modelado) del Incremento 3
> (`US-3.0.1` event storming + `US-3.0.2` wireframes/prototipo del flujo de período abierto,
> ambos aprobados por Víctor). RF-11, RF-11b, RF-12 y RF-13 pasan de Planificado a
> **Especificado** — el modelo de dominio y la UX ya están aprobados aunque las US-IEDD de
> feature de las Iteraciones 1 a 3 todavía no se escribieron. RNF-DISP-2 y RNF-CONF-1 (§4)
> pasan también a Especificado, con su mecanismo concreto ya definido en
> `docs/design/domain/BC-actividad-evaluativa-modelo.md`.
>
> 2026-08-23 — Cierre de `BL-003` (Incremento 2): backend y frontend de
> ambas iteraciones (Banco de Preguntas + Cuentas), `SP-ADJ-01` y el ajuste UX en vivo del
> 2026-08-23 completos, UAT formal aprobada (`quality/reports/uat/inc2/`, Iteración 1 e
> Iteración 2), ArchitectAnalyst leído (`should_block: false`). **RF-03, RF-04, RF-05, RF-06 y
> RF-19 pasan a "Validado"**, referenciando `.cm/baselines/BL-003-banco-preguntas-cuentas.md`.
> El merge `develop → main` y el tag `v0.4.0` quedan diferidos (mismo ítem abierto de
> infraestructura/Docker que `BL-001`/`BL-002`) — "Validado" certifica tests + UAT + baseline
> registrada, no requiere el deploy a `main` (ver estados normalizados en §2).
>
> 2026-08-19 — Iteración 2 del Incremento 2 (BC Identidad, gestión de
> cuentas por administrador y cambio de contraseña propio, `US-2.2.1` a `US-2.2.9`) modelada
> (wireframes) y especificada. RF-03 y RF-19 pasan de "Planificado" a "Especificado" — specs
> recién creadas, sin código todavía. El event storming ya estaba completo desde
> `BC-identidad-modelo.md` (§3, §9, §11); solo faltaba el wireframe
> (`docs/design/ux/wireframes-cuentas-administracion.md`), aprobado por Víctor en esta misma
> sesión.
>
> 2026-08-13 — `US-2.1.7` (Docente filtra el banco por materia, unidad,
> tema, dificultad e importancia, backend) cerrada. Es la única US-IEDD de backend de RF-06 —
> **RF-06 pasa a "Implementado (backend) — frontend Especificado"**, mismo criterio usado para
> RF-01/RF-02/RF-04/RF-05.
>
> 2026-08-12 — `US-2.1.6` (Docente elimina —baja lógica— una pregunta,
> backend) cerrada. Ninguno de los RF de `RF_v1.md` (RF-04 carga, RF-05 tipos+edición, RF-06
> metadatos+filtrado) menciona explícitamente la eliminación de preguntas — `US-2.1.6` no
> mueve ninguna fila de esta tabla, mismo criterio usado para `US-2.1.2` (US técnica sin RF
> propio). Queda documentada aquí por completitud del BC (INV-BP-04, baja lógica).
>
> 2026-08-12 — `US-2.1.5` (Docente edita una pregunta existente,
> backend) cerrada. Las tres US-IEDD de backend de RF-05 (`US-2.1.3`, `US-2.1.4`, `US-2.1.5`)
> están implementadas — **RF-05 pasa a "Implementado (backend) — frontend Especificado"**,
> mismo criterio usado para RF-01/RF-02/RF-04.
>
> 2026-08-08 — `US-2.1.4` (Docente carga una pregunta de
> Verdadero/Falso, backend) cerrada. Las tres US-IEDD de backend de RF-04 (`US-2.1.1`,
> `US-2.1.3`, `US-2.1.4`) están implementadas — **RF-04 pasa a "Implementado (backend) —
> frontend Especificado"**, mismo criterio usado para RF-01/RF-02 en BC Identidad. RF-05
> sigue "Especificado": su backend depende también de `US-2.1.5` (editar pregunta), todavía
> sin implementar.
>
> 2026-07-31 — Iteración 1 del Incremento 2 (BC Banco de Preguntas,
> `US-2.1.1` a `US-2.1.13`, backend y frontend) especificada y aprobada por Víctor. RF-04,
> RF-05 y RF-06 pasan de "Planificado" a "Especificado" — specs recién creadas, sin código
> todavía. `US-2.1.2` (refactor técnico de `Comisión.materia`, BC Identidad) no tiene RF propio
> — no mueve ninguna fila de esta tabla, igual que `US-1.1.0` en su momento.
>
> 2026-07-24 — Iteración 2 (frontend de Identidad, `US-1.1.6` a
> `US-1.1.9`) especificada y aprobada por Víctor. RF-01/RF-02 quedan "Implementado" — ese
> estado certifica el backend (código integrado en `develop`, ver §2), que ya está completo y
> probado. El frontend correspondiente todavía está en "Especificado" (specs recién creadas,
> sin código todavío) y se rastrea en la misma columna US-IEDD de cada fila. Ninguna de las
> dos filas puede pasar a "Validado" hasta que también el frontend esté implementado —
> criterio de cierre de baseline en `docs/plans/PLAN-CM.md` §7 (decisión 2026-07-24). `US-1.1.0`
> no tiene RF propio (ver nota en §3), por eso su implementación no mueve ninguna fila de esta
> tabla.
> Jerarquía de autoridad: `docs/plans/PLAN-CM.md` §6

---

## 1. Propósito

Esta matriz conecta cada Requerimiento Funcional (RF, ver `docs/rf/RF_v1.md`) con el
Bounded Context responsable, el Incremento de `docs/rf/PLAN_v1.md` donde se implementa, y la
US-IEDD que lo especifica.

También rastrea los escenarios de calidad de `docs/rf/RNF_v1.md` (§4) — un RF puede estar
"Validado" y aun así el escenario de calidad asociado (ej. rendimiento del ranking en vivo)
seguir "Planificado" hasta el incremento donde ese atributo se verifica bajo carga real. Sin
esta sección, un RNF podía quedar sin dueño explícito de incremento — el mismo problema que la
matriz ya resuelve para los RF.

## 2. Estados normalizados (obligatorios — ver `docs/plans/PLAN-CM.md` §6)

| Estado | Significado | Autoridad que lo certifica |
|---|---|---|
| **Planificado** | Existe intención en `PLAN_v1.md`, sin especificación formal | `docs/plans/` |
| **Especificado** | Tiene US-IEDD con precondición/postcondición/invariantes | `docs/specs/` |
| **Implementado** | Código integrado en `develop` | Tests unitarios pasando + revisión de código |
| **Validado** | Tests + UAT + baseline de cierre | `.cm/baselines/` |

No usar "definido" sin calificar a cuál de estos cuatro corresponde.

## 3. Matriz

| RF | BC | Incremento | US-IEDD | Estado |
|---|---|---|---|---|
| RF-01 | Identidad | 1 | US-1.1.1, US-1.1.2, US-1.1.3 (backend); US-1.1.6, US-1.1.8 (frontend) | Validado |
| RF-02 | Identidad | 1 | US-1.1.4, US-1.1.5 (backend); US-1.1.6, US-1.1.7 (frontend) | Validado |
| RF-03 | Identidad | 2 | US-2.2.1, US-2.2.2, US-2.2.3, US-2.2.4 (backend); US-2.2.6, US-2.2.7, US-2.2.9 (frontend) | Validado |
| RF-04 | Banco de preguntas | 2 | US-2.1.1, US-2.1.3, US-2.1.4 (backend); US-2.1.8, US-2.1.9, US-2.1.11 (frontend) | Validado |
| RF-05 | Banco de preguntas | 2 | US-2.1.3, US-2.1.4, US-2.1.5 (backend); US-2.1.11, US-2.1.12 (frontend) | Validado |
| RF-06 | Banco de preguntas | 2 | US-2.1.7 (backend); US-2.1.10 (frontend) | Validado |
| RF-07 | Banco de preguntas | 7 | — | Planificado |
| RF-08 | Actividad Evaluativa | 6 | US-6.0.1, US-6.0.2 (modelado); US-6.1.1, US-6.1.2, US-6.1.3, US-6.1.4, US-6.2.8, US-6.2.9 (backend); US-6.3.2, US-6.3.4, US-6.3.5, US-6.3.8, US-6.3.10 (Iteración 3, cerradas); US-ADJ-58 (`Incremento 6-ADJ`: cancelar e iniciar solo con participantes) | Validado |
| RF-09 | Actividad Evaluativa | 6 | US-6.0.1, US-6.0.2 (modelado); US-6.2.2, US-6.2.4, US-6.2.5, US-6.2.6, US-6.2.7, US-6.2.8, US-6.2.9 (backend); US-6.3.0, US-6.3.1, US-6.3.3, US-6.3.4, US-6.3.6, US-6.3.7, US-6.3.9, US-6.3.10 (Iteración 3, cerradas); US-ADJ-58 (`Incremento 6-ADJ`: finalizar en cualquier etapa) | Validado |
| RF-10 | Actividad Evaluativa | 6 | US-6.0.1, US-6.0.2 (modelado); US-6.2.1, US-6.2.3, US-6.2.4, US-6.2.5, US-6.2.7, US-6.2.9 (backend); US-6.3.1, US-6.3.7, US-6.3.9 (Iteración 3, cerradas) | Validado |
| RF-11 | Actividad Evaluativa | 3 | US-3.0.1, US-3.0.2 (modelado); US-3.1.2 (backend); US-3.4.3 (frontend) | Validado |
| RF-11b | Actividad Evaluativa | 3 | US-3.0.1, US-3.0.2 (modelado); US-3.3.1, US-3.3.2 (backend); US-3.4.4 (frontend) | Validado |
| RF-12 | Actividad Evaluativa | 3 | US-3.0.1, US-3.0.2 (modelado); US-3.1.3 (backend); US-3.4.5, US-3.4.6 (frontend) | Validado |
| RF-13 | Actividad Evaluativa | 3 | US-3.0.1, US-3.0.2 (modelado); US-3.2.1, US-3.2.2, US-3.2.3 (backend); US-3.4.7 (frontend) | Validado |
| RF-14 | Notificaciones | 5 | US-5.0.1 (modelado); US-5.1.1 (infraestructura); US-5.1.2, US-5.1.3 (backend) | Validado |
| RF-15 | Analytics | 4 | US-4.0.1, US-4.0.2 (modelado); US-4.1.1, US-4.1.2 (backend); US-4.1.3 (frontend); US-ADJ-56 (`Incremento 6-ADJ`: sesiones en vivo, backend + frontend) | Validado |
| RF-16 | Analytics | 4 | US-4.0.1, US-4.0.2 (modelado); US-4.2.1, US-4.2.2 (backend, cerradas); US-4.2.5 (frontend, cerrada); US-ADJ-56 (`Incremento 6-ADJ`: sesiones en vivo, backend + frontend) | Validado |
| RF-17 | Analytics | 4 | US-4.0.1, US-4.0.2 (modelado); US-4.2.2, US-4.2.3, US-4.2.4 (backend, cerradas); US-4.2.6 (frontend, cerrada) | Validado |
| RF-18 | Analytics | — | — | Planificado |
| RF-19 | Identidad | 2 | US-2.2.1, US-2.2.5 (backend); US-2.2.8, US-2.2.9 (frontend) | Validado |
| RF-20 | Analytics | 5-ADJ | US-ADJ-32, US-ADJ-33, US-ADJ-34 (modelado); US-ADJ-44 (backend); US-ADJ-48 (frontend) | Validado |
| RF-21 | Analytics | 5-ADJ | US-ADJ-32, US-ADJ-33, US-ADJ-34 (modelado); US-ADJ-45 (backend); US-ADJ-49 (frontend) | Validado |
| RF-22 | Analytics | 5-ADJ | US-ADJ-32, US-ADJ-33, US-ADJ-34 (modelado); US-ADJ-46 (backend); US-ADJ-50 (frontend) | Validado |
| RF-23 | Analytics | 5-ADJ | US-ADJ-32, US-ADJ-33, US-ADJ-34 (modelado); US-ADJ-47 (backend); US-ADJ-51 (frontend) | Validado |
| RF-24 | Identidad | 5-ADJ | US-ADJ-32, US-ADJ-34 (modelado); US-ADJ-38, US-ADJ-39 (backend); US-ADJ-40 (frontend) | Validado |
| RF-25 | Identidad | 5-ADJ | US-ADJ-32, US-ADJ-34 (modelado); US-ADJ-41, US-ADJ-42 (backend); US-ADJ-43 (frontend) | Validado |

> RF-19 agregado 2026-07-17 (elicitación dedicada, ver `docs/rf/RF_v1.md` revisión 2026-07-17
> y `docs/design/domain/BC-identidad-modelo.md` §11) — agrupado con RF-03 en el Incremento 2.

> RF-18 diferido sin incremento asignado 2026-09-30 — su Iteración 1 original del Incremento 7
> (`docs/rf/PLAN_v1.md`) se reemplaza por una iteración de UAT manual completa de cierre de
> alcance v1 (decisión de Víctor, `docs/plans/inc7/inc7-candidatas.md`). Sin cambio de estado
> ("Planificado" antes y después) — solo pierde el incremento asignado.

> RF-20 a RF-23 agregados 2026-09-09 (elicitación dedicada durante la prueba manual E2E de
> estabilización post-`BL-007`, ver `docs/rf/RF_v1.md` revisión 2026-09-09) — informes nuevos
> de Analytics para el Docente/Administrador. Pasaron de "Planificado" a "Implementado" el
> 2026-09-16 (`US-ADJ-52`) y a **"Validado"** el 2026-09-17, al cierre de `BL-010` con las 5
> iteraciones del Incremento 5-ADJ juntas.

> RF-24 (recuperación de contraseña) y RF-25 (autoregistro) agregados y numerados 2026-09-16
> (`US-ADJ-52`, revisión documental de cierre) — elicitados junto con RF-20 a RF-23 el
> 2026-09-12 (`docs/plans/inc5-adj/inc5-adj-candidatas.md`), sin número formal hasta ese
> cierre. Pasaron a **"Validado"** el 2026-09-17, junto con RF-20 a RF-23, al cierre de
> `BL-010`.

> La columna US-IEDD se completa a medida que se elaboran las US candidatas de cada
> Incremento (`docs/plans/incN/incN-candidatas.md`) — ver `docs/plans/WORKFLOW-DESARROLLO.md` §3.

> `US-1.1.0` (alta de usuarios, comisión y asignación de docentes) no tiene RF propio — surgió
> como necesidad derivada del event storming (`BC-identidad-modelo.md` §6, §9) y es
> precondición técnica de RF-01/RF-02, por eso no aparece en la columna US-IEDD de ninguna
> fila. Detalle en `docs/plans/inc1/inc1-candidatas.md`. **Estado: Implementado** — mergeada a
> `develop` el 2026-07-21 (PR #11, `docs/reports/inc1/US-1.1.0-report.md`), 37/37 tests,
> quality gates APROBADO. Con la precondición resuelta, `US-1.1.1` (Docente genera invitación)
> queda desbloqueada como siguiente paso de la Iteración 1.

> `US-1.1.1` (Docente genera invitación) — implementada (`docs/plans/inc1/US-1.1.1-plan.md`),
> 53/53 tests, quality gates APROBADO.

> `US-1.1.2` (Estudiante se registra con invitación válida) — implementada en backend
> (`docs/plans/inc1/US-1.1.2-plan.md`), 77/77 tests, quality gates APROBADO. Frontend
> diferido a una US-IEDD separada (ver nota de alcance en el plan).

> `US-1.1.3` (Estudiante intenta registrarse con link vencido o inválido) — implementada en
> backend (`docs/plans/inc1/US-1.1.3-plan.md`), 85/85 tests (excluyendo el escenario de UI
> diferido), quality gates APROBADO. Refina `InvitacionNoValida` (guard genérico de
> `US-1.1.2`) en `InvitacionInvalida`, `InvitacionVencida`, `InvitacionYaUsada`. Frontend
> (`RegistroError.tsx`) diferido a la misma US-IEDD de frontend que ya difería
> `Registro.tsx`/`RegistroExito.tsx`. **RF-01 pasa a Implementado** — las tres US-IEDD que
> requería están cerradas en backend.

> `US-1.1.4` (Docente, administrador y estudiante se autentican y reciben un JWT con su rol)
> — implementada en backend (`docs/plans/inc1/US-1.1.4-plan.md`), 107/107 tests, quality
> gates APROBADO. Frontend diferido (mismo criterio que US-1.1.2/US-1.1.3).

> `US-1.1.5` (El sistema restringe el acceso según el rol del usuario autenticado) —
> implementada en backend (`docs/plans/inc1/US-1.1.5-plan.md`), 132/132 tests (suite
> completa del proyecto), quality gates APROBADO. `get_current_user`/`require_rol` aplicados
> a los endpoints de `US-1.1.0` (`administrador`) y `US-1.1.1` (`docente`); `/identidad/login`
> y `/identidad/registro` permanecen públicos. **RF-02 pasa a Implementado** — las dos US-IEDD
> que requería (`US-1.1.4`, `US-1.1.5`) están cerradas en backend. Con esto, la Iteración 1
> del Incremento 1 queda completa (todas las US de `docs/plans/inc1/inc1-candidatas.md`
> §Iteración 1 implementadas).

> **Iteración 2 — Frontend de Identidad** (`US-1.1.6` a `US-1.1.9`) especificada y aprobada
> por Víctor el 2026-07-24 (`docs/plans/inc1/inc1-candidatas.md` §Iteración 2, Issues #23–#26).
> Decisión de cierre de baseline: BL-002 no abre hasta que estas cuatro US también estén
> implementadas (`docs/plans/PLAN-CM.md` §7) — RF-01 y RF-02 permanecen "Implementado (backend)"
> hasta entonces, no pasan a "Validado". Fuera de alcance de esta iteración: UI de
> `CrearComision`/`AsignarDocenteAComision`, deferida sin fecha (el wireframe la deja
> explícitamente sin resolver).

> `US-1.1.6` (Infraestructura de frontend) — implementada
> (`docs/plans/inc1/US-1.1.6-plan.md`), 16/16 tests frontend, quality gates APROBADO
> (`quality/reports/inc1/US-1.1.6-quality.json`). Agrega Vitest + React Testing Library al
> proyecto (decisión tomada en Fase 0 — no existía estrategia de testing de frontend). Sin
> RF propio, igual que `US-1.1.0` — es precondición técnica de `US-1.1.7`/`US-1.1.8`/`US-1.1.9`,
> por eso no mueve ninguna fila de la matriz.

> `US-1.1.7` (Docente/Administrador/Estudiante inicia sesión desde la UI) — implementada
> (`docs/plans/inc1/US-1.1.7-plan.md`), 21/21 tests frontend (suite completa), quality gates
> APROBADO (`quality/reports/inc1/US-1.1.7-quality.json`). `Login.tsx` consume
> `POST /identidad/login` (`US-1.1.4`), guarda la sesión y redirige por rol; `LoginError.tsx`
> es un componente inline (mismo `/login`, no ruta separada) con el mensaje genérico que no
> distingue email inexistente de contraseña incorrecta. **RF-02 pasa a Implementado** (backend
> + frontend) — las dos US-IEDD de frontend que requería (`US-1.1.6`, `US-1.1.7`) están
> cerradas. RF-01 sigue "Implementado (backend) — frontend Especificado" hasta que se
> implemente `US-1.1.8`. BL-002 sigue sin abrir — falta también `US-1.1.9`
> (`docs/plans/PLAN-CM.md` §7). Próxima: `US-1.1.8` (registro con invitación).

> `US-1.1.8` (Estudiante se registra desde la UI con un link de invitación) — implementada
> (`docs/plans/inc1/US-1.1.8-plan.md`), 30/30 tests frontend (suite completa) + 71/71
> unitarios y 38/38 integración de backend, quality gates APROBADO
> (`quality/reports/inc1/US-1.1.8-quality.json`). `Registro.tsx` consume
> `POST /identidad/registro` (`US-1.1.2`/`US-1.1.3`); `RegistroError.tsx`/`RegistroExito.tsx`
> son pantallas completas (no inline, a diferencia de `LoginError.tsx`), coherente con el
> wireframe (§2.4/§2.5). Ampliación de backend acordada con Víctor durante la Fase 2 (fuera
> del alcance original "sin cambios de backend" de la spec, documentada como adenda en
> `docs/specs/inc1/US-1.1.8.md`): `RegistroResponse.materia`, para poder mostrar el nombre de
> la comisión en la pantalla de éxito — el wireframe lo requiere y antes solo se exponía
> `comision_id` (UUID). **RF-01 pasa a Implementado** (backend + frontend) — las dos US-IEDD
> de frontend que requería (`US-1.1.6`, `US-1.1.8`) están cerradas. BL-002 sigue sin abrir —
> falta `US-1.1.9` (`docs/plans/PLAN-CM.md` §7). Próxima: `US-1.1.9` (alta de Docente desde la
> UI, Administrador).
>
> **2026-07-29 — `US-1.1.9` (Administrador da de alta un Docente desde la UI) cerrada**
> (`docs/reports/inc1/US-1.1.9-report.md`, 42/42 tests frontend, quality gates APROBADO). Sin
> RF propio, igual que `US-1.1.0` (precondición operativa — sin esta pantalla, Víctor no puede
> dar de alta un Docente desde la aplicación). Gap detectado en Fase 2: el `.feature` asumía
> ruta protegida por rol, pero `router.tsx`/`AppLayout.tsx` (`US-1.1.6`) no tenían guard
> client-side — se agregó `RequireRole` (componente reutilizable), fuera del alcance original
> de la spec, documentado como adenda en `docs/specs/inc1/US-1.1.9.md`. **Cierra la
> Iteración 2 (Frontend de Identidad) — última US-IEDD pendiente. Se abre BL-002**
> (`docs/plans/PLAN-CM.md` §7).
>
> **2026-07-29 — BL-002 cerrada, RF-01 y RF-02 pasan a Validado.** UAT del Incremento 1
> aprobado sin hallazgos 🔴 Bloqueantes sin resolver — Capa 1 (132 tests backend + 46
> frontend) y Capa 2 (`smoke.sh` + UAT manual en navegador real) según
> `quality/reports/uat/inc1/design.md` y `evidencia.md`. Los dos hallazgos del UAT manual
> (CORS sin configurar, estilo no institucional) se resolvieron dentro de `US-1.1.9` antes
> de cerrar la baseline. Evidencia completa: `.cm/baselines/BL-002-bc-identidad.md`. Merge
> `develop → main` y tag `v0.3.0` diferidos — pendiente de la decisión de infraestructura
> (mismo ítem abierto que `BL-001`).

## 4. Escenarios de calidad (RNF)

IDs propios (`RNF-<atributo>-N`) porque `docs/rf/RNF_v1.md` no numera los escenarios de forma
única entre atributos. Mismos cuatro estados de la sección 2 — para un escenario de calidad,
"Validado" exige evidencia específica del atributo (medición de performance, UAT bajo carga,
revisión de API, etc.), no solo tests unitarios.

**Regla:** todo escenario debe vincularse a un ADR — ver `docs/plans/PLAN-CM.md`. La única
excepción válida es que el escenario dependa de una decisión puramente de **comportamiento de
dominio** (se vincula al RF, no a un ADR inventado) o de un **ítem abierto** sin decisión
tomada todavía (se marca "Sin ADR — pendiente", nunca se deja vacío sin explicación).

| RNF | Atributo | ADR | RNF_v1.md § | BC / Alcance | Incremento | Estado | Verificación esperada |
|---|---|---|---|---|---|---|---|
| RNF-REND-1 | Rendimiento | ADR-005 | Rendimiento, Escenario 1 | Actividad Evaluativa | 6 | Planificado | Medición server-side ≤100ms con hasta 60 clientes conectados |
| RNF-DISP-1 | Disponibilidad | ADR-010 | Disponibilidad, Escenario 1 | Actividad Evaluativa / Infraestructura | 0 (healthcheck) → 6 (cancelación a los 5 min) | Planificado | Healthcheck expuesto (Inc 0) + comportamiento de cancelación verificado en UAT de Inc 6 |
| RNF-DISP-2 | Disponibilidad | N/A — decisión de dominio (RF-11b), no arquitectónica | Disponibilidad, Escenario 2 | Actividad Evaluativa | 3 | Validado | RF-11b (modificación de cierre en caliente) verificado en UAT — extender plazo con efecto inmediato y cierre manual, `BC-actividad-evaluativa-modelo.md` INV-AE-04 |
| RNF-CONF-1 | Confiabilidad | ADR-009, ADR-004 | Confiabilidad | Actividad Evaluativa | 3 | Validado | Reconexión sin pérdida de respuestas confirmadas verificada en UAT (recarga de página en medio de la evaluación, `guion-manual-iteracion4.md` paso 9) — mecanismo `BC-actividad-evaluativa-modelo.md` INV-AE-09 (persistencia atómica) y wireframe `#est-rendir` |
| RNF-SEG-1 | Seguridad | ADR-007 | Seguridad | Identidad (transversal a todos los BC) | 1 | Implementado | Revisión de API — RBAC + JWT validado en cada endpoint. Mecanismo concreto (roles derivados de `perfil`, JWT sin refresh/blacklist) definido en `docs/design/domain/BC-identidad-modelo.md` (US-1.0.1, aprobado 2026-07-17). `get_current_user`/`require_rol` (`US-1.1.5`) aplicados a los endpoints de `US-1.1.0`/`US-1.1.1`; revisión formal de API queda para el cierre de Incremento |
| RNF-USA-1 | Usabilidad | ADR-011 | Usabilidad, Escenario 1 | Frontend (transversal) | Todos los incrementos con frontend | Planificado — gate cumplido para Incremento 1 | Gate UX de cada incremento — verificación de prototipo aprobado. Incremento 1: `docs/design/ux/wireframes-identidad.md` + prototipo aprobados (US-1.0.2, 2026-07-18). Estado global se mantiene "Planificado" hasta que cada incremento con frontend repita el gate |
| RNF-USA-2 | Usabilidad | ADR-011 | Usabilidad, Escenario 2 | Frontend / Actividad Evaluativa en vivo | 6 | Planificado — ⚠️ ítem abierto, criterio a definir en diseño UX antes del Incremento 6 (ver `CLAUDE.md`) | Validación humana en dispositivo real (proyección en aula) |
| RNF-MANT-1 | Mantenibilidad | ADR-001 | Mantenibilidad | Banco de preguntas | 2 | Planificado — ⚠️ depende del modelo polimórfico de tipos de pregunta, a resolver en la Iteración 0 — Modelado | Spike de incorporación de un tipo nuevo en ≤ 1 jornada |
| RNF-OBS-1 | Observabilidad | ADR-002, ADR-010 | Observabilidad | Actividad Evaluativa | 3 | Validado | Reconstrucción de una actividad evaluativa desde el event store verificada en UAT — `Evaluacion.reconstruir()`/`ActividadEvaluativaPeriodoAbierto.reconstruir()` (replay completo del stream) se ejercitan en cada reconexión, pausa/reanudación, extensión de plazo y cierre del recorrido manual |
| RNF-ADM-1 | Administrabilidad | ADR-008 | Administrabilidad, Escenario 1 | Infraestructura | 0 | Implementado | Pipeline de GitHub Actions ya integrado en `develop` (CI/CD + Docker) |
| RNF-ADM-2 | Administrabilidad | Sin ADR — pendiente, no hay decisión de infraestructura de producción todavía | Administrabilidad, Escenario 2 | Infraestructura | Sin asignar | Planificado — ⚠️ ítem abierto, depende de la decisión de infraestructura de producción (ver `CLAUDE.md`) | Backup mensual verificado una vez resuelta la infraestructura definitiva |
| RNF-REND-2 | Rendimiento con historial | ADR-032 | No está en `RNF_v1.md` (lo define el ADR, hallazgo `AQ-03`) | Analytics | 12 | Implementado | `scripts/medir_reportes_analytics.py` con 10.800 evaluaciones: cada reporte de una comisión de 60 en menos de 2 s (medido el 2026-11-30 en la Mac de desarrollo; sin medir en servidor) |

> Los escenarios marcados con ⚠️ dependen de un ítem abierto listado en `CLAUDE.md` — no
> deberían pasar de "Planificado" hasta que ese ítem se resuelva. Cuando esa decisión de
> infraestructura se tome, RNF-ADM-2 debe ganar su propio ADR antes de avanzar de estado.

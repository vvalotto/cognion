# Traceability Matrix — Cognion

> Estado documental: vigente
> Fuente de verdad para: trazabilidad RF → BC → Incremento → US-IEDD → estado, y escenarios de
> calidad (RNF) → BC/alcance → Incremento → estado
> Última actualización: 2026-12-31
> Última baseline: [`BL-023`](../../.cm/baselines/BL-023-correctiva-3-revision-tecnica-v1-2-3.md) (`v1.2.3`)
> Este documento muestra solo el estado actual. La historia de los cambios de estado está en las
> [baselines](../../.cm/baselines/).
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
| **Retirado** | Se quitó del alcance por una decisión posterior; la fila conserva su historia | `ADR` que lo retira |

No usar "definido" sin calificar a cuál de estos estados corresponde.

## 3. Matriz

| RF | BC | Incremento | US-IEDD | Estado |
|---|---|---|---|---|
| RF-01 | Identidad | 1 | US-1.1.1, US-1.1.2, US-1.1.3 (backend); US-1.1.6, US-1.1.8 (frontend); US-RT-05 (`Correctiva v1.2.2`); **US-13.3.4** (Inc. 13: el link de invitación se retira; `ADR-043`). Validado en `BL-022` y retirado en el Incremento 13 | Retirado |
| RF-02 | Identidad | 1 | US-1.1.4, US-1.1.5 (backend); US-1.1.6, US-1.1.7 (frontend); US-RT-08 (`Correctiva v1.2.3`: dar de baja una cuenta le corta la sesión en el siguiente pedido y en el canal en vivo; validada en `BL-023`) | Validado |
| RF-03 | Identidad | 2 | US-2.2.1, US-2.2.2, US-2.2.3, US-2.2.4 (backend); US-2.2.6, US-2.2.7, US-2.2.9 (frontend); US-RT-05 (`Correctiva v1.2.2`: tests de editar, activar y eliminar cuentas y comisiones; la baja de comisión y de estudiante mira lo que las usa; validada en `BL-022`); US-RT-10 (`Correctiva v1.2.3`: una materia dada de baja no admite crear comisiones y un solo control de docente asignado; validada en `BL-023`) | Validado |
| RF-04 | Banco de preguntas | 2 | US-2.1.1, US-2.1.3, US-2.1.4 (backend); US-2.1.8, US-2.1.9, US-2.1.11 (frontend); US-RT-10 (`Correctiva v1.2.3`: una materia dada de baja se consulta pero no admite cargar preguntas; validada en `BL-023`) | Validado |
| RF-05 | Banco de preguntas | 2 | US-2.1.3, US-2.1.4, US-2.1.5 (backend); US-2.1.11, US-2.1.12 (frontend); US-RT-01 (`Correctiva v1.2.1`: editar crea una versión y una pregunta en uso no se da de baja, [`ADR-039`](../adr/ADR-039-versionado-de-preguntas-y-pregunta-en-uso.md); validada en `BL-021`); US-RT-07 (`Correctiva v1.2.2`: editar un verdadero/falso exige su respuesta correcta; tests de materias; validada en `BL-022`) | Validado |
| RF-06 | Banco de preguntas | 2 | US-2.1.7 (backend); US-2.1.10 (frontend) | Validado |
| RF-07 | Banco de preguntas | Mejoras v1.2.0 | US-MF-01 (backend, frontend y skill). Importa desde JSON y no desde PDF: [`ADR-036`](../adr/ADR-036-importacion-de-preguntas-desde-json.md) | Validado |
| RF-08 | Actividad Evaluativa | 6 | US-6.0.1, US-6.0.2 (modelado); US-6.1.1, US-6.1.2, US-6.1.3, US-6.1.4, US-6.2.8, US-6.2.9 (backend); US-6.3.2, US-6.3.4, US-6.3.5, US-6.3.8, US-6.3.10 (Iteración 3, cerradas); US-ADJ-58 (`Incremento 6-ADJ`: cancelar e iniciar solo con participantes); US-MF-02 (`Mejoras v1.2.0`: eliminar una sesión que no se inició; validada en `BL-020`) | Validado |
| RF-09 | Actividad Evaluativa | 6 | US-6.0.1, US-6.0.2 (modelado); US-6.2.2, US-6.2.4, US-6.2.5, US-6.2.6, US-6.2.7, US-6.2.8, US-6.2.9 (backend); US-6.3.0, US-6.3.1, US-6.3.3, US-6.3.4, US-6.3.6, US-6.3.7, US-6.3.9, US-6.3.10 (Iteración 3, cerradas); US-ADJ-58 (`Incremento 6-ADJ`: finalizar en cualquier etapa) | Validado |
| RF-10 | Actividad Evaluativa | 6 | US-6.0.1, US-6.0.2 (modelado); US-6.2.1, US-6.2.3, US-6.2.4, US-6.2.5, US-6.2.7, US-6.2.9 (backend); US-6.3.1, US-6.3.7, US-6.3.9 (Iteración 3, cerradas) | Validado |
| RF-11 | Actividad Evaluativa | 3 | US-3.0.1, US-3.0.2 (modelado); US-3.1.2 (backend); US-3.4.3 (frontend); US-RT-02 (`Correctiva v1.2.1`: la comisión es obligatoria y solo rinden los de sus comisiones, [`ADR-040`](../adr/ADR-040-comision-obligatoria-en-la-actividad.md); validada en `BL-021`) | Validado |
| RF-11b | Actividad Evaluativa | 3 | US-3.0.1, US-3.0.2 (modelado); US-3.3.1, US-3.3.2 (backend); US-3.4.4 (frontend); US-MF-02 (`Mejoras v1.2.0`: eliminar una actividad sin evaluaciones; validada en `BL-020`) | Validado |
| RF-12 | Actividad Evaluativa | 3 | US-3.0.1, US-3.0.2 (modelado); US-3.1.3 (backend); US-3.4.5, US-3.4.6 (frontend); US-RT-02 (`Correctiva v1.2.1`, [`ADR-040`](../adr/ADR-040-comision-obligatoria-en-la-actividad.md)) | Validado |
| RF-13 | Actividad Evaluativa | 3 | US-3.0.1, US-3.0.2 (modelado); US-3.2.1, US-3.2.2, US-3.2.3 (backend); US-3.4.7 (frontend); US-RT-03 (`Correctiva v1.2.1`: el cierre no queda a medias y se puede repetir, [`ADR-041`](../adr/ADR-041-cierre-repetible-y-nota-con-actividades-terminadas.md); validada en `BL-021`); US-MF-03 (`Mejoras v1.2.0`: exportar a PDF la evaluación finalizada, [`ADR-037`](../adr/ADR-037-generacion-de-pdf-en-el-servidor.md); validada en `BL-020`); US-RT-08 (`Correctiva v1.2.3`: la revisión de un estudiante solo la ve un docente de su comisión; validada en `BL-023`) | Validado |
| RF-14 | Notificaciones | 5 | US-5.0.1 (modelado); US-5.1.1 (infraestructura); US-5.1.2, US-5.1.3 (backend); US-RT-04 (`Correctiva v1.2.1`: tiempo límite del envío SMTP; validada en `BL-021`); US-RT-06 (`Correctiva v1.2.2`: sin avisos a cuentas deshabilitadas, un solo caso de uso protegido, fechas en hora de Argentina; validada en `BL-022`) | Validado |
| RF-15 | Analytics | 4 | US-4.0.1, US-4.0.2 (modelado); US-4.1.1, US-4.1.2 (backend); US-4.1.3 (frontend); US-ADJ-56 (`Incremento 6-ADJ`: sesiones en vivo, backend + frontend); US-RT-03 (`Correctiva v1.2.1`: la nota final cuenta solo actividades terminadas, [`ADR-041`](../adr/ADR-041-cierre-repetible-y-nota-con-actividades-terminadas.md)); US-RT-10 (`Correctiva v1.2.3`: los informes cuentan lo no respondido como incorrecto, igual que la nota final; validada en `BL-023`) | Validado |
| RF-16 | Analytics | 4 | US-4.0.1, US-4.0.2 (modelado); US-4.2.1, US-4.2.2 (backend, cerradas); US-4.2.5 (frontend, cerrada); US-ADJ-56 (`Incremento 6-ADJ`: sesiones en vivo, backend + frontend); US-RT-10 (`Correctiva v1.2.3`: los informes cuentan lo no respondido como incorrecto, igual que la nota final; validada en `BL-023`) | Validado |
| RF-17 | Analytics | 4 | US-4.0.1, US-4.0.2 (modelado); US-4.2.2, US-4.2.3, US-4.2.4 (backend, cerradas); US-4.2.6 (frontend, cerrada); US-RT-10 (`Correctiva v1.2.3`: los informes cuentan lo no respondido como incorrecto, igual que la nota final; validada en `BL-023`) | Validado |
| RF-18 | Analytics | — | — | Planificado |
| RF-19 | Identidad | 2 | US-2.2.1, US-2.2.5 (backend); US-2.2.8, US-2.2.9 (frontend); US-RT-04 (`Correctiva v1.2.1`: intentos fallidos atómicos, contraseña de hasta 72 bytes, correo en minúsculas; validada en `BL-021`) | Validado |
| RF-20 | Analytics | 5-ADJ | US-ADJ-32, US-ADJ-33, US-ADJ-34 (modelado); US-ADJ-44 (backend); US-ADJ-48 (frontend); US-RT-10 (`Correctiva v1.2.3`: los informes cuentan lo no respondido como incorrecto, igual que la nota final; validada en `BL-023`) | Validado |
| RF-21 | Analytics | 5-ADJ | US-ADJ-32, US-ADJ-33, US-ADJ-34 (modelado); US-ADJ-45 (backend); US-ADJ-49 (frontend); US-RT-10 (`Correctiva v1.2.3`: los informes cuentan lo no respondido como incorrecto, igual que la nota final; validada en `BL-023`) | Validado |
| RF-22 | Analytics | 5-ADJ | US-ADJ-32, US-ADJ-33, US-ADJ-34 (modelado); US-ADJ-46 (backend); US-ADJ-50 (frontend); US-RT-10 (`Correctiva v1.2.3`: los informes cuentan lo no respondido como incorrecto, igual que la nota final; validada en `BL-023`) | Validado |
| RF-23 | Analytics | 5-ADJ | US-ADJ-32, US-ADJ-33, US-ADJ-34 (modelado); US-ADJ-47 (backend); US-ADJ-51 (frontend) | Validado |
| RF-24 | Identidad | 5-ADJ | US-ADJ-32, US-ADJ-34 (modelado); US-ADJ-38, US-ADJ-39 (backend); US-ADJ-40 (frontend); US-RT-09 (`Correctiva`: límite de pedidos y envío fuera del request) | Validado |
| RF-25 | Identidad | 5-ADJ | US-ADJ-32, US-ADJ-34 (modelado); US-ADJ-41, US-ADJ-42 (backend); US-ADJ-43 (frontend); US-13.2.1 (registro sin materia, Inc. 13, validado en `BL-024`); US-13.3.4 (Inc. 13: ya no convive con el registro por invitación, que se retiró) | Validado |
| RF-26 | Identidad | 13 | US-13.1.1 (la inscripción como registro propio, `ADR-042`), US-13.2.2 (anotarse desde «Mis materias»), US-13.2.3 (dejar la materia, cambiar de comisión, cursadas anteriores), US-13.2.4 (Mis actividades y Mi desempeño con varias comisiones), US-13.3.1 (baja de un inscripto por el docente o el administrador), US-13.3.2 (el administrador inscribe, cambia de comisión y da de baja desde la cuenta), US-13.3.3 (no se reabre ni reactiva una comisión que dejaría a alguien en dos abiertas); validada en `BL-024` (`quality/reports/uat/inc13/`) | Validado |
| RF-27 | Trabajos prácticos (`ADR-044`) | 14 | US-14.1.1 (definir el trabajo, sus entregas, rúbricas y pesos; integrada en la rama del incremento) | Implementado |
| RF-28 | Trabajos prácticos (`ADR-044`) | 14 | US-14.1.2 (armar los grupos, sumar, cambiar de grupo; integrada en la rama del incremento) | Implementado |
| RF-29 | Trabajos prácticos (`ADR-044`) | 14 | US-14.1.2 (docentes de cada grupo y de una sola entrega; integrada en la rama del incremento) | Implementado |
| RF-30 | Trabajos prácticos (`ADR-044`) | 14 | US-14.2.1 (evaluar por criterios, observación, confirmar, tablero; integrada en la rama del incremento) | Implementado |
| RF-31 | Trabajos prácticos (`ADR-044`) | 14 | US-14.2.2 (cálculo, revisión, cierre, reapertura e historial; integrada en la rama del incremento) | Implementado |
| RF-32 | Trabajos prácticos (`ADR-044`) | 14 | US-14.3.1 (oral, material y ausencias; integrada en la rama del incremento) | Implementado |
| RF-33 | Trabajos prácticos (`ADR-044`) | 14 | US-14.3.1 (nota final, cierre y reapertura), US-14.3.2 (resumen, PDF y aviso al cerrar; integradas en la rama del incremento) | Implementado |
| RF-34 | Trabajos prácticos (`ADR-044`) | 14 | US-14.3.3 (el estudiante ve las notas de su grupo; integrada en la rama del incremento) | Implementado |

> **Sin RF asignado.** `US-MF-04a` (`Mejoras v1.2.0`: el docente cierra y reabre una comisión; Identidad, Actividad Evaluativa y Notificaciones; spec `docs/specs/mejoras-v1.2.0/US-MF-04a.md`; validada en `BL-020`) nace de un pedido del 2026-11-11 y no corresponde a ningún `RF` de `RF_v1`. Lo mismo `US-MF-04b` (resultado final por estudiante de una comisión cerrada y reporte en PDF; Analytics; [`ADR-038`](../adr/ADR-038-resultado-final-de-comision-y-politica-de-calculo.md); spec `docs/specs/mejoras-v1.2.0/US-MF-04b.md`; validada en `BL-020`) y `US-MF-04c` (el docente configura por comisión los parámetros de ese cálculo, con vista previa; Analytics; spec `docs/specs/mejoras-v1.2.0/US-MF-04c.md`; validada en `BL-020`).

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

> RF-27 a RF-34 agregados 2026-12-31 (evaluación de trabajos prácticos por grupos, aprobados por Víctor). Las historias se
> confirmaron en el plan definitivo (`docs/plans/inc14/inc14-trabajos-practicos-plan.md`, 2027-01-01).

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
| RNF-ADM-1 | Administrabilidad | ADR-035 (enmienda el escenario), ADR-008 | Administrabilidad, Escenario 1 | Infraestructura | 12 | Implementado | `cognion.sh desplegar`, probado por el smoke del CI en `localhost`. Menos de 10 min y 2 sin servicio: sin medir en un servidor real (#624) |
| RNF-ADM-2 | Administrabilidad | ADR-035 (enmienda el escenario) | Administrabilidad, Escenario 2 | Infraestructura | 12 | Implementado | Respaldo diario, retención y copia externa (`tests/unit/transversal/test_respaldo_del_servidor.py`); sin probar contra un destino remoto real |
| RNF-REND-2 | Rendimiento con historial | ADR-032 | No está en `RNF_v1.md` (lo define el ADR, hallazgo `AQ-03`) | Analytics | 12 | Implementado | `scripts/medir_reportes_analytics.py` con 10.800 evaluaciones: cada reporte de una comisión de 60 en menos de 2 s (medido el 2026-11-30 en la Mac de desarrollo; sin medir en servidor) |
| RNF-SEG-2 | Seguridad | Sin ADR — pendiente | `inc14-trabajos-practicos-atributos-calidad.md`, Seguridad, Escenario 1 | Trabajos prácticos | 14 | Implementado | Ninguna consulta de la API devuelve a un estudiante datos de otro grupo ni el oral de un compañero (`test_mis_trabajos_api.py` compara el cuerpo completo de cada respuesta) |
| RNF-SEG-3 | Seguridad | N/A — decisión de dominio (RF-30) | `inc14-trabajos-practicos-atributos-calidad.md`, Seguridad, Escenario 2 | Trabajos prácticos | 14 | Planificado | Los valores de otros docentes no salen del servidor hasta que quien consulta confirma |
| RNF-USA-3 | Usabilidad | ADR-011 | `inc14-trabajos-practicos-atributos-calidad.md`, Usabilidad | Trabajos prácticos | 14 | Planificado | Un toque por criterio, sin zoom ni teclado salvo la observación, en un iPhone real. Tiempo máximo por grupo: sin definir, se mide con el prototipo |
| RNF-TRAZ-1 | Trazabilidad | Sin ADR — pendiente | `inc14-trabajos-practicos-atributos-calidad.md`, Trazabilidad | Trabajos prácticos | 14 | Planificado | Toda nota cerrada se reconstruye con autor y fecha, incluidas correcciones y reaperturas |
| RNF-CONF-2 | Confiabilidad | Sin ADR — pendiente | `inc14-trabajos-practicos-atributos-calidad.md`, Confiabilidad | Trabajos prácticos | 14 | Planificado | Cero pérdida de lo que figura como guardado ante un corte de red |
| RNF-EXAC-1 | Exactitud del cálculo | N/A — decisión de dominio (RF-31, RF-33) | `inc14-trabajos-practicos-atributos-calidad.md`, Exactitud del cálculo | Trabajos prácticos | 14 | Implementado | Coinciden los 12 grupos (60 notas) y los 31 estudiantes de una planilla real, en una base local |

> Los escenarios marcados con ⚠️ dependen de un ítem abierto listado en `CLAUDE.md` — no
> deberían pasar de "Planificado" hasta que ese ítem se resuelva.

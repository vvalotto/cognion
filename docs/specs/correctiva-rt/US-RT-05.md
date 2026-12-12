# US-RT-05: Bajas de comisión y de estudiante, invitaciones y comisiones cerradas

**Estado**: `Aprobada` (Víctor, 2026-12-12)
**Iteración / Sprint**: Iteración correctiva 2 — Revisión técnica, historia 3 de 3
**Tipo**: `fix` y `test` (backend; sin pantallas nuevas)
**Bounded Context**: `Identidad`, con consultas a `Actividad Evaluativa`
**Agregados afectados**: `Comision`, `Invitacion`, `Usuario` (solo la baja)
**Hallazgos**: `IDE-DI-02`, `IDE-DI-03`, `IDE-DI-05`, `IDE-DI-06`, `IDE-DI-09`, `IDE-AA-04` ([identidad](../../revision-tecnica-2026-12/identidad/04-diseno.md)), `APP-DI-01` y `APP-DI-02` ([aplicación](../../revision-tecnica-2026-12/aplicacion/dependencias-e-integracion.md))
**Pasos del plan**: `IDE-PR-09`, `IDE-PR-03`, `IDE-PR-05`, `IDE-PR-04`, `APP-PR-01` ([plan](../../plans/correctiva-rt-2/plan.md))
**Issue**: [#770](https://github.com/vvalotto/cognion/issues/770)

---

## Fuente de verdad UX

No cambia ninguna pantalla. Las pantallas de bajas ya distinguen «204, se borró» de «200, quedó deshabilitada»; los rechazos nuevos (comisión cerrada o dada de baja) llegan por el canal de error que ya muestran el registro y la generación de invitaciones.

---

## Descripción (lenguaje de negocio)

Como **administrador y docente**,
quiero **que nadie se sume a una comisión cerrada o dada de baja, que un link individual sirva una sola vez y que borrar una comisión o un estudiante no deje atrás actividades, sesiones o invitaciones que los usan**,
para **no tener cuentas en comisiones que ya no corresponden ni datos que apuntan a algo que no existe**.

---

## Especificación del comportamiento

### A. Una sola regla de alta en una comisión (`IDE-PR-03`)

- La comisión decide si admite un estudiante nuevo (`Comision.exigir_admite_estudiantes`): debe estar **activa** y **abierta**. Si está dada de baja lanza `ComisionDeshabilitada` (422); si está cerrada, `ComisionCerrada` (422).
- La usan los **cuatro caminos**: autoregistro de estudiante, registro con invitación (individual o grupal), generación de invitación individual y generación de link grupal. Hoy el autoregistro y la generación miran solo «cerrada», y el registro con invitación no mira nada (`IDE-DI-03`, `IDE-DI-06`).
- Una invitación emitida antes del cierre o de la baja **deja de servir**: el registro se rechaza sin crear la cuenta y sin consumir la invitación. Si la comisión se reabre o reactiva, vuelve a servir mientras no venza.

### B. Invitación individual de un solo uso (`IDE-PR-05`)

- La invitación individual se relee **bloqueando su fila** (`SELECT ... FOR UPDATE`) antes de decidir: el segundo registro espera al primero y la encuentra ya usada. Con registros simultáneos con el mismo link, **uno** crea la cuenta y los demás reciben `InvitacionYaUsada`, sin cuenta creada (`IDE-DI-02`: hoy 8 registros simultáneos crean 8 cuentas).
- La validación de correo y de contraseña sigue antes de consumir: un registro rechazado por esos motivos no gasta la invitación. La invitación grupal no cambia.

### C. Baja de comisión que mira todo lo que la usa (`IDE-PR-04`, `APP-PR-01`)

- Se borra físicamente **solo** si no tiene estudiantes, ni invitaciones (de cualquier clase y estado), ni actividades ni sesiones en vivo (de cualquier estado, que no estén eliminadas). Si tiene alguno, la baja es **lógica** (`activa = false`; 200 con la comisión): las invitaciones se **conservan**, no se borran (decisión de Víctor, 2026-12-12). Hoy una comisión con una invitación pendiente responde `500` (`IDE-DI-05`) y una con actividades o sesiones se borra dejándolas colgadas (`APP-DI-01`).
- Identidad pregunta a Actividad Evaluativa por un puerto propio (`EvaluacionConsultaPort.comision_tiene_actividad`), contestado por `publico.py`; no importa nada de ese contexto.

### D. Baja de estudiante que participó en vivo (`APP-PR-01`)

- Un estudiante con **participación en una sesión en vivo** (aparece en el ranking de alguna sesión) pasa a baja lógica, igual que uno con evaluaciones. Hoy se borra y el ranking muestra «Estudiante sin nombre» (`APP-DI-02`). Puerto: `EvaluacionConsultaPort.tiene_participaciones_en_vivo`.

### E. Tests de editar, activar y eliminar (`IDE-PR-09`)

- Tests de integración (API y base reales) de `editar_cuenta`, `activar_cuenta`, `editar_comision`, `activar_comision` y `eliminar_comision`, que `IDE-AA-04` marca sin ejecutar: caso feliz, `404` y los rechazos propios (correo repetido, comisión inexistente). Los de `eliminar_comision` cubren la baja física y las bajas lógicas de la sección C.

---

## Criterios de aceptación

```gherkin
Escenario: Autoregistro en una comisión dada de baja
  Dado una comisión dada de baja
  Cuando un estudiante se autoregistra en ella
  Entonces se rechaza porque la comisión está deshabilitada y no se crea la cuenta

Escenario: Invitación anterior al cierre de la comisión
  Dado una invitación emitida y la comisión después cerrada
  Cuando un estudiante se registra con esa invitación
  Entonces se rechaza porque la comisión está cerrada, no se crea la cuenta y la invitación no se consume

Escenario: Invitación de una comisión dada de baja
  Dado una invitación emitida y la comisión después dada de baja
  Cuando un estudiante se registra con esa invitación
  Entonces se rechaza porque la comisión está deshabilitada y no se crea la cuenta

Escenario: No se generan invitaciones en una comisión dada de baja
  Dado una comisión dada de baja con un docente asignado
  Cuando el docente genera una invitación individual o un link grupal
  Entonces se rechaza porque la comisión está deshabilitada

Escenario: Una invitación individual sirve una sola vez aunque lleguen juntos
  Dado una invitación individual vigente
  Cuando ocho estudiantes distintos la usan al mismo tiempo
  Entonces se crea una sola cuenta y los otros siete reciben «invitación ya usada»

Escenario: Un registro rechazado no gasta la invitación
  Dado una invitación individual vigente y un correo ya registrado
  Cuando un estudiante se registra con ese correo
  Entonces se rechaza por correo repetido y la invitación sigue vigente

Escenario: Comisión con una invitación pendiente
  Dado una comisión sin estudiantes con una invitación pendiente
  Cuando el administrador la elimina
  Entonces queda dada de baja (no se borra), responde 200 y la invitación se conserva

Escenario: Comisión con actividades o sesiones en vivo
  Dado una comisión sin estudiantes ni invitaciones con una actividad o una sesión en vivo
  Cuando el administrador la elimina
  Entonces queda dada de baja y la actividad o la sesión siguen apuntando a una comisión existente

Escenario: Comisión sin nada que la use
  Dado una comisión sin estudiantes, invitaciones, actividades ni sesiones
  Cuando el administrador la elimina
  Entonces se borra y responde 204

Escenario: Estudiante que participó en una sesión en vivo
  Dado un estudiante que figura en el ranking de una sesión en vivo
  Cuando el administrador elimina su cuenta
  Entonces queda deshabilitada (no se borra) y el ranking conserva su nombre
```

---

## Fuera de alcance

- Revocar las invitaciones al dar de baja la comisión: quedan como están; sirven de nuevo solo si la comisión se reactiva y no vencieron.
- Que la baja física de una cuenta de docente mire otros datos; el límite de intentos de ingreso (`IDE-PR-01`); el correo y la contraseña (`IDE-PR-02`, `06`); `IDE-DI-12`.
- Unificar `crear_usuario` y los autoregistros en un solo camino de alta de cuenta (la parte de correo y clave de `IDE-DI-09`): aquí se unifica solo la regla de la comisión.

## Riesgos y cuidados

- El registro con invitación recibe un repositorio de comisiones nuevo: se actualiza la composición y los fakes de `tests/unit/`.
- Un test de concurrencia contra PostgreSQL real es la única forma de ver `IDE-DI-02`; va en integración con base descartable.
- Sin migración y sin cambio de contrato de la API (`openapi.json` igual): `comision_cerrada` ya existía y `ComisionDeshabilitada` suma su código `comision_deshabilitada` (antes el `detail` era solo texto; cambia también en cerrar y reabrir, y el mensaje queda «La comisión está deshabilitada.»).
- Tocar `eliminar_comision` y `eliminar_cuenta` puede acercar sus casos de uso al umbral de CBO (`max_cbo = 12`): si pasa, se separa por responsabilidad.

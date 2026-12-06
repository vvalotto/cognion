# US-MF-04a: El docente cierra y reabre una comisión

**Estado**: `Implementada` (aprobada por Víctor, 2026-12-06)
**Iteracion / Sprint**: Plan de mejoras funcionales sobre `v1.1.0`, etapa 3
**Tipo**: `feature` (backend y frontend, con migración)
**Bounded Context**: `Identidad` (estado de la comisión), con consultas desde `Actividad Evaluativa` y `Notificaciones`
**Agregados afectados**: `Comision`
**Requerimiento**: nuevo (pedido del 2026-11-11, punto 2); no tiene `RF` asignado
**Plan**: [plan de mejoras](../../plans/mejoras-v1.2.0/plan.md) §4.4 (decisiones)
**ADR**: revisa [`ADR-034`](../../adr/ADR-034-estructura-academica-en-identidad.md) (ver «Impacto»)
**Issue**: [#619](https://github.com/vvalotto/cognion/issues/619) (la historia se parte en `04a`, `04b` y `04c`)

---

## Fuente de verdad UX

- [`wireframes-identidad.md`](../../design/ux/wireframes-identidad.md) §6.
- Prototipo [`identidad-cierre-comision.html`](../../design/ux/prototipos/identidad-cierre-comision.html)
  (aprobado el 2026-12-06). Si contradice a este texto, manda el prototipo y se corrige el texto.

---

## Descripcion (lenguaje de negocio)

Como **docente asignado a una comisión**,
quiero **cerrarla cuando sus estudiantes terminaron de cursar, y poder reabrirla si hace falta**,
para **que no se creen ni inicien más actividades en ella y quede lista para el reporte final** (`US-MF-04b`).

---

## Especificacion del comportamiento

### Quién y cuándo

- Cerrar y reabrir: **cualquier docente asignado a esa comisión**. El administrador no. Otro docente recibe 403.
- Solo se puede cerrar una comisión **activa** que no esté cerrada, y reabrir una cerrada que siga activa.
- **No se puede cerrar mientras haya trabajo en curso** en la comisión: una evaluación en curso o suspendida de
  un estudiante de la comisión, o una sesión en vivo en espera o en curso de esa comisión. La respuesta dice cuántas
  hay de cada tipo, para que el docente las resuelva.
- «Cerrada» es un estado distinto de `activa` (la baja lógica) y son independientes: el administrador puede
  deshabilitar una comisión cerrada, y una comisión deshabilitada no se puede reabrir hasta activarla.
- Cierre y reapertura registran **quién y cuándo**. No hay motivo. Se muestra el último cierre y la última
  reapertura.

### Qué bloquea un cierre

Con la comisión cerrada se rechaza (422, «la comisión está cerrada»):

| Acción | Regla |
|---|---|
| Crear una actividad de período abierto | Si alguna de las comisiones que indica está cerrada. Una actividad sin comisiones indicadas, que vale para toda la materia, se puede crear: el bloqueo cae sobre el estudiante de la comisión cerrada |
| Iniciar una evaluación | Si la comisión del estudiante está cerrada. Retomar una evaluación ya iniciada no aplica: no puede haber ninguna en curso al cerrar |
| Crear una sesión en vivo | Si su comisión está cerrada |
| Iniciar una sesión en vivo | Si su comisión está cerrada |
| Unirse a una sesión en vivo | Si la comisión del estudiante está cerrada |
| Generar el link de invitación grupal | Si la comisión está cerrada (un estudiante nuevo no podría iniciar nada) |
| Generar una invitación individual, o autorregistrarse en la comisión | Si la comisión está cerrada (no se suman estudiantes a una comisión cerrada; ampliación del 2026-12-06) |

### Qué no cambia

- El estudiante **sigue viendo** sus resultados, la revisión y la constancia en PDF (`US-MF-03`).
- Los docentes siguen viendo el desempeño de la comisión (Analytics).
- Una actividad que la comisión cerrada ya completó no se toca. No hay migración de datos ni eventos nuevos.

### Avisos

- Notificaciones no avisa de actividades nuevas a los estudiantes de una comisión cerrada. Identidad deja de
  devolver esos estudiantes como destinatarios de una actividad de toda la materia.

### Operación

- `POST /comisiones/{id}/cerrar` y `POST /comisiones/{id}/reabrir`, solo docente asignado.
- Rechazos: 403 si el docente no está asignado; 404 si la comisión no existe; 409 si ya está cerrada o abierta;
  422 si hay trabajo en curso (con el detalle) o si está deshabilitada.
- La lectura de una comisión suma `cerrada`, `cerrada_en`, `cerrada_por`, `reabierta_en`, `reabierta_por`.
  Identidad confirma la unidad de trabajo del request (`ADR-028`).

### Pantalla

Acción «Cerrar comisión» y «Reabrir comisión» en el detalle de la comisión del docente, con confirmación y el
detalle del trabajo en curso si bloquea; etiqueta «Cerrada» con quién y cuándo; el link de invitación y «Nueva sesión en vivo»
quedan deshabilitados con el motivo. El administrador ve la etiqueta,
sin acciones. El estudiante de una comisión cerrada ve un aviso y los botones de iniciar o unirse deshabilitados,
con el motivo. **El diseño final sale del prototipo aprobado.**

### Invariantes

- Una comisión cerrada no admite crear actividades, iniciar evaluaciones, crear, iniciar o unirse a sesiones, ni generar link de invitación.
- No se cierra una comisión con trabajo en curso.
- Cerrar y reabrir nunca borra ni modifica resultados ya guardados.

---

## Criterios de aceptacion

```gherkin
Escenario: Cerrar una comisión
  Dado un docente asignado a una comisión sin trabajo en curso
  Cuando la cierra
  Entonces la comisión queda cerrada con su nombre y la fecha
  Y el estudiante no puede iniciar una evaluación ni unirse a una sesión en vivo

Escenario: No se cierra con trabajo en curso
  Dado una comisión con una evaluación suspendida de un estudiante
  Cuando el docente intenta cerrarla
  Entonces se rechaza con 422 y se informa cuántas evaluaciones y sesiones están en curso

Escenario: Docente no asignado
  Dado un docente que no está asignado a la comisión
  Cuando intenta cerrarla o reabrirla
  Entonces se rechaza con 403

Escenario: El administrador no cierra
  Dado un administrador
  Cuando intenta cerrar una comisión
  Entonces se rechaza con 403

Escenario: Reabrir
  Dado una comisión cerrada
  Cuando un docente asignado la reabre
  Entonces el estudiante puede volver a iniciar evaluaciones
  Y queda registrado quién y cuándo la reabrió

Escenario: Cerrar dos veces
  Dado una comisión ya cerrada
  Cuando se vuelve a cerrar
  Entonces se rechaza con 409

Escenario: Crear una actividad para una comisión cerrada
  Dado una comisión cerrada
  Cuando el docente crea una actividad que la indica entre sus comisiones
  Entonces se rechaza con 422

Escenario: Actividad de toda la materia
  Dado una comisión cerrada y otra abierta de la misma materia
  Cuando el docente crea una actividad sin comisiones indicadas
  Entonces se crea
  Y el estudiante de la comisión cerrada no puede iniciarla; el de la abierta sí

Escenario: Sesión en vivo en una comisión cerrada
  Dado una comisión cerrada
  Cuando el docente crea o inicia una sesión en vivo para ella, o un estudiante intenta unirse
  Entonces se rechaza con 422

Escenario: El estudiante conserva sus resultados
  Dado un estudiante de una comisión cerrada con una evaluación finalizada
  Cuando abre la revisión o descarga la constancia
  Entonces lo ve y lo descarga

Escenario: Avisos
  Dado una comisión cerrada
  Cuando se crea una actividad de toda la materia
  Entonces sus estudiantes no reciben el aviso

Escenario: Link de invitación
  Dado una comisión cerrada
  Cuando el docente intenta generar un link de invitación grupal
  Entonces se rechaza con 422

Escenario: Invitación individual y autorregistro
  Dado una comisión cerrada
  Cuando el docente genera una invitación individual, o un estudiante se autorregistra en ella
  Entonces se rechaza con 422

Escenario: Comisión deshabilitada
  Dado una comisión cerrada y deshabilitada
  Cuando un docente intenta reabrirla
  Entonces se rechaza con 422 hasta que se active
```

---

## Impacto arquitectonico

| Capa | Cambio |
|---|---|
| `entities` (Identidad) | `Comision` suma el estado cerrada y su registro; errores `ComisionYaCerrada`, `ComisionNoCerrada`, `ComisionConTrabajoEnCurso`; puerto de Identidad para consultar el trabajo en curso |
| `use_cases` (Identidad) | `CerrarComision` y `ReabrirComision`; la lista de destinatarios excluye comisiones cerradas |
| `entities` (Actividad Evaluativa) | `ComisionConsultaPort` suma «¿está cerrada?»; error `ComisionCerrada` (categoría de regla de negocio, 422); consulta de trabajo en curso por comisión |
| `use_cases` (Actividad Evaluativa) | Las acciones de la tabla (las tres últimas, en Identidad) verifican el estado de la comisión antes de actuar |
| `interface_adapters` | Controller y presentador de cierre y reapertura; la lectura de la comisión suma los campos nuevos |
| `frameworks` | Dos rutas en `comisiones_router`; migración de `comisiones` (cinco columnas nulas); adaptadores por `publico.py` |
| Identidad ↔ Actividad Evaluativa | Identidad necesita saber si hay trabajo en curso y va contra el orden entre contextos: se declara como puerto del consumidor en `frameworks/conexiones.py` y lo registra `src/composicion/` (`ADR-033`). No se agrega un `ignore_imports` |
| `frontend` | Acciones, etiqueta y aviso al estudiante; tipos regenerados (`FE-01`); instantánea de OpenAPI |

- **`ADR-034`:** el cierre es un estado de la comisión y vive en Identidad. Se agrega una nota de revisión al
  `ADR-034`: el concepto de «cursada» todavía no justifica separar la estructura académica.
- La migración es aditiva y nula por defecto: las comisiones existentes quedan abiertas. Hay que ensayarla con
  respaldo (`ADR-035`).
- **Pendiente de diseño al planificar:** cómo consulta Actividad Evaluativa el trabajo en curso *por comisión*, ya
  que su read model está por actividad; y que el cierre y la apertura de una evaluación concurrente no dejen una
  evaluación iniciada justo mientras se cierra. Se resuelven en la Fase 2 de `/implement-us`.
- Sin dependencias nuevas.

---

## Fuera de alcance

- El cálculo del resultado final y el reporte en PDF: `US-MF-04b`.
- Configurar la política de cálculo desde la pantalla: `US-MF-04c`.
- Cerrar varias comisiones a la vez, o la materia completa.

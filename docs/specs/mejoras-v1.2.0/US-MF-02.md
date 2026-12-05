# US-MF-02: El docente elimina una actividad que nadie inició

**Estado**: `Aprobada` (Víctor, 2026-12-05)
**Iteracion / Sprint**: Plan de mejoras funcionales sobre `v1.1.0`, etapa 2
**Tipo**: `feature` (backend y frontend)
**Bounded Context**: `Actividad Evaluativa` (usa Notificaciones; ajusta una lectura de Analytics)
**Agregados afectados**: `ActividadEvaluativaPeriodoAbierto`, `ActividadEvaluativaEnVivo`
**Requerimiento**: `RF-11b` y `RF-08` (gestión de actividades)
**Plan**: [plan de mejoras](../../plans/mejoras-v1.2.0/plan.md) §4.2 (decisiones)
**Issue**: [#617](https://github.com/vvalotto/cognion/issues/617)

---

## Fuente de verdad UX

- [`wireframes-actividad-evaluativa.md`](../../design/ux/wireframes-actividad-evaluativa.md) §6.
- [`wireframes-actividad-evaluativa-en-vivo.md`](../../design/ux/wireframes-actividad-evaluativa-en-vivo.md) §9.
- Prototipo [`actividad-evaluativa-eliminar.html`](../../design/ux/prototipos/actividad-evaluativa-eliminar.html)
  (aprobado el 2026-12-05). Si contradice a este texto, manda el prototipo y se corrige el texto.

---

## Descripcion (lenguaje de negocio)

Como **docente**,
quiero **eliminar una actividad que nadie inició**,
para **que no queden a la vista actividades que no aportan información**.

---

## Especificacion del comportamiento

### Qué se puede eliminar

| Tipo | Se puede | No se puede |
|---|---|---|
| Período abierto | Sin ninguna evaluación: programada, en curso, cerrada o vencida | Con al menos una evaluación, en cualquier estado |
| Sesión en vivo | En espera (aunque haya estudiantes en la sala) o cancelada | Iniciada o finalizada, aunque nadie haya respondido |

Cancelar una sesión sigue igual (`US-ADJ-58`).

### Quién

| Tipo | Autorización (la de hoy) |
|---|---|
| Período abierto | Como al cerrar: docente con alguna comisión en la materia |
| Sesión en vivo | Como al cancelar: docente asignado a la comisión de la sesión |

### Operaciones y eventos

- Eliminar agrega `ActividadEvaluativaEliminada` o `SesionEnVivoEliminada` al stream correspondiente. No se
  borra ninguna fila (`ADR-014`). Son terminales y no hay operación para restaurar.
- Eliminar una sesión en espera publica el mismo aviso `sesion_cancelada` por el canal en vivo.
- Eliminar una actividad de período abierto recibe si hay que avisar (por defecto, no). El correo sale solo si
  se pidió **y** la actividad no está cerrada ni vencida; el fallo de un envío no revierte la eliminación.

### Postcondiciones: una actividad eliminada no existe

Toda lectura u operación posterior la trata como inexistente (el mismo error que un identificador que no
existe) o la omite de los resultados.

| Lector | Efecto |
|---|---|
| Listas y detalle del docente | No figura |
| Actividades y sesiones del estudiante | No figura |
| Iniciar, reanudar, responder, extender, editar título, cerrar, volver a eliminar | Se rechaza como inexistente |
| Unirse, conectar al canal, estado, participantes, ranking y comandos de una sesión | Se rechaza como inexistente |
| Analytics: actividades abiertas (completitud), títulos, resumen y estadísticas | No cuenta |
| Verificador de vencimientos | No falla ante una evaluación de una actividad eliminada |

### Invariantes

- Nunca se elimina una actividad con evaluaciones ni una sesión que se haya iniciado.
- Eliminar no modifica ningún evento guardado.

### Coincidencias

- **Sesión en vivo:** iniciar y eliminar escriben en el mismo stream. Gana uno; el otro recibe el rechazo que
  corresponde al estado real (mismo reintento que cancelar).
- **Período abierto, aceptado por Víctor:** si un estudiante inicia en el mismo instante en que se elimina,
  puede quedar una evaluación sobre una actividad eliminada. Queda sin efecto: no se puede responder, no figura
  en listas ni estadísticas. Efecto residual conocido: cuenta para «el estudiante tiene evaluaciones».

---

## Criterios de aceptacion

```gherkin
Escenario: Eliminar una actividad programada
  Dado una actividad de período abierto sin evaluaciones
  Cuando el docente la elimina
  Entonces no figura en sus listas ni en las del estudiante
  Y abrirla por su dirección responde que no existe

Escenario: Eliminar una actividad cerrada o vencida sin uso
  Dado una actividad cerrada sin evaluaciones
  Cuando el docente la elimina
  Entonces se elimina

Escenario: Actividad ya iniciada
  Dado una actividad con una evaluación
  Cuando el docente intenta eliminarla
  Entonces se rechaza y la actividad sigue igual

Escenario: Eliminar avisando
  Dado una actividad vigente sin evaluaciones
  Cuando el docente la elimina con la casilla marcada
  Entonces los destinatarios del correo de apertura reciben «Actividad eliminada»

Escenario: Eliminar sin avisar
  Dado una actividad vigente sin evaluaciones
  Cuando el docente la elimina sin marcar la casilla
  Entonces no se envía ningún correo

Escenario: Pedir aviso de una actividad cerrada
  Dado una actividad cerrada sin evaluaciones
  Cuando llega un pedido de eliminar con aviso
  Entonces se elimina y no se envía ningún correo

Escenario: Eliminar una sesión con estudiantes esperando
  Dado una sesión en espera con estudiantes en la sala
  Cuando el docente la elimina
  Entonces los estudiantes ven que se canceló
  Y la sesión no figura en la comisión

Escenario: Eliminar una sesión cancelada
  Dado una sesión cancelada
  Cuando el docente la elimina
  Entonces no figura en la comisión

Escenario: Sesión ya iniciada
  Dado una sesión en curso o finalizada
  Cuando el docente intenta eliminarla
  Entonces se rechaza

Escenario: Sin autorización
  Dado un docente sin la materia, o sin la comisión de la sesión
  Cuando intenta eliminar
  Entonces se rechaza con 403

Escenario: La completitud no cuenta la eliminada
  Dado una comisión con una actividad abierta que se eliminó
  Cuando el docente mira la completitud
  Entonces esa actividad no aparece ni cuenta
```

Además: un test por cada lector de la tabla de postcondiciones, y los estados de pantalla de los wireframes.

---

## Impacto arquitectonico

| Capa | Cambio |
|---|---|
| `entities` | Dos eventos tipados y registrados, la regla de eliminación en cada agregado y la operación nueva en el puerto de notificación |
| `use_cases` | Uno por tipo de actividad; los lectores existentes rechazan u omiten las eliminadas |
| `interface_adapters` | Controllers separados de los actuales si el CBO lo exige (`max_cbo = 12`) |
| `frameworks` | `POST /actividades/{id}/eliminar` y `POST /sesiones-en-vivo/{id}/eliminar`; consultas de listas; adaptador de notificación |
| Notificaciones | Caso de uso y mensaje de eliminación |
| Analytics | Su lectura de eventos omite las actividades eliminadas (`ADR-026`, `ADR-032`) |
| `frontend` | Botones, dos pantallas de confirmación, aviso en la lista y ajustes en la comisión y la sala |

- Sin migración ni dependencias nuevas.
- La condición «está eliminada» se resuelve en un solo lugar por agregado, no repetida en cada lector.
- Cambia la API: regenerar la instantánea de OpenAPI y `npm run tipos`.
- «Sin evaluaciones» se verifica en el servidor; el frontend solo decide si muestra el botón.

---

## Artefactos a modificar

| Artefacto | Cambio |
|---|---|
| `src/actividad_evaluativa/`, `src/notificaciones/`, `src/analytics/frameworks/adapters/` | Según la tabla anterior |
| `frontend/src/pages/actividad-evaluativa/`, `router.tsx`, `lib/` | Pantallas, rutas y cliente |
| `tests/<nivel>/actividad_evaluativa/…` | Tests nuevos con `pytest.mark.historia("US-MF-02")` |
| `docs/traceability/matrix.md`, `CHANGELOG.md`, `docs/design/` de eventos si los lista | Entradas |

---

## Fuera de alcance

Restaurar una actividad eliminada o ver las eliminadas; eliminar en lote; eliminar actividades con
evaluaciones; correo para sesiones en vivo; impedir la coincidencia de período abierto.

---

## Notas para `/implement-us`

- Spec en `docs/specs/mejoras-v1.2.0/`; planes y reportes en `docs/plans/mejoras-v1.2.0/` y
  `docs/reports/mejoras-v1.2.0/`.
- Rama: `feature/US-MF-02-eliminar-actividades`.
- Correr el trinquete de DesignReviewer apenas estén los controllers (lección de `US-MF-01`).
- Probar en navegador real, con un estudiante esperando en una sala.

## Referencias

`ADR-002`, `ADR-014`, `ADR-026`, `ADR-029`, `ADR-031`, `ADR-032`, `ADR-033`; `US-ADJ-58`; Issue #617.

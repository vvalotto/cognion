# US-MF-04b: El docente obtiene el resultado final de cada estudiante al cerrar la comisión y lo exporta a PDF

**Estado**: `Implementada` (aprobada por Víctor, 2026-12-07)
**Iteracion / Sprint**: Plan de mejoras funcionales sobre `v1.1.0`, etapa 3
**Tipo**: `feature` (backend y frontend, con migración)
**Bounded Context**: `Analytics` (cálculo, foto y reporte), con lectura de `Identidad` y `Actividad Evaluativa`
**Agregados afectados**: ninguno (Analytics no tiene aggregate); tabla propia `resultado_de_cierre`
**Requerimiento**: nuevo (pedido del 2026-11-11, punto 2); no tiene `RF` asignado
**Plan**: [plan de mejoras](../../plans/mejoras-v1.2.0/plan.md) §4.4
**ADR**: [`ADR-038`](../../adr/ADR-038-resultado-final-de-comision-y-politica-de-calculo.md) (aceptado), `ADR-037`
**Issue**: [#749](https://github.com/vvalotto/cognion/issues/749)
**Depende de**: `US-MF-04a` (comisión cerrada)

---

## Fuente de verdad UX

- [`wireframes-identidad.md`](../../design/ux/wireframes-identidad.md) §7.
- Prototipo [`identidad-resultado-final-comision.html`](../../design/ux/prototipos/identidad-resultado-final-comision.html)
  (aprobado el 2026-12-07). Si contradice a este texto, manda el prototipo y se corrige el texto.

---

## Descripcion (lenguaje de negocio)

Como **docente asignado a una comisión cerrada**,
quiero **ver el resultado final de cada estudiante y descargar un reporte en PDF**,
para **volcar la nota sin armarla a mano y conservar con qué criterio se calculó**.

---

## Especificacion del comportamiento

### Reglas de cálculo (política `ponderada-v1`)

- **Evaluaciones:** promedio, sobre las actividades de período abierto visibles a la comisión, de
  `10 × correctas / total`. Una evaluación no realizada cuenta 0. Una pregunta sin respuesta cuenta como incorrecta.
- **En vivo:** puntos acumulados en todas las sesiones finalizadas de la comisión. El estudiante con más puntos
  recibe 10 y los demás `10 × puntos / máximo`. Quien no participó en una sesión suma 0 en ella. Si el máximo es 0,
  todos reciben 0.
- **Final:** `p × evaluaciones + (1 − p) × en vivo`, con `p = 0,5`. Si no hay actividades de período abierto o no hubo
  sesiones, el otro componente pesa el 100 %. Si no hay ninguno, el final queda sin dato. Sin umbral de aprobación ni
  mínimos. Una decimal, redondeada una sola vez al final (mitad hacia arriba).
- Los parámetros (`p` y el tratamiento de la evaluación no realizada) son datos de la comisión con esos valores por
  defecto; esta historia no los hace editables (`US-MF-04c`).

### Foto al cierre

- Al primer pedido tras el cierre se calcula y se guarda una foto inmutable en `resultado_de_cierre`: comisión,
  `cerrada_en`, política y versión, parámetros, `calculado_en` y el resultado por estudiante (evaluaciones, en vivo,
  final; cada uno puede ser nulo).
- Pedidos siguientes de la misma comisión y el mismo `cerrada_en` devuelven la misma foto, sin recalcular. Dos pedidos
  simultáneos producen una sola foto.
- Reabrir y volver a cerrar cambia `cerrada_en`: el próximo pedido toma una foto nueva. Las anteriores se conservan.
- La foto incluye la lista de actividades y sesiones consideradas, para el reporte.

### Operación

- `GET /analytics/comisiones/{comision_id}/resultado-final`: devuelve la foto (la toma si no existe).
- `GET /analytics/comisiones/{comision_id}/resultado-final/reporte.pdf`: devuelve el PDF de esa foto.
- Solo un docente asignado a la comisión. 403 si no; 404 si la comisión no existe; 409 si está abierta; 422 si no
  tiene estudiantes.
- Orden de los estudiantes: alfabético por el nombre tal como está cargado (el usuario tiene un solo campo de
  nombre, sin apellido separado).

### Pantalla

En el detalle de la comisión cerrada del docente, la tarjeta «Resultado final» con tabla y «Descargar reporte PDF».
Estados: calculando, error con reintento, sin estudiantes. Sin vista previa con la comisión abierta. **El diseño
final sale del prototipo aprobado.**

### Invariantes

- Una foto nunca se modifica ni se borra.
- El mismo cierre da siempre el mismo resultado, aunque cambie después el criterio o el código (versión nueva de política).
- Calcular el resultado no escribe nada en Actividad Evaluativa ni en Identidad.

---

## Criterios de aceptacion

```gherkin
Escenario: Resultado final con ambos componentes
  Dado una comisión cerrada con evaluaciones finalizadas y una sesión en vivo
  Cuando el docente pide el resultado final
  Entonces cada estudiante tiene evaluaciones, en vivo y final con una decimal
  Y el final es el promedio simple de los dos componentes

Escenario: Una evaluación no realizada cuenta 0
  Dado un estudiante que no hizo una de las actividades de período abierto
  Cuando se calcula el resultado
  Entonces esa actividad cuenta 0 en su promedio de evaluaciones

Escenario: En vivo relativo al máximo
  Dado tres estudiantes con 300, 150 y 0 puntos acumulados en vivo
  Cuando se calcula el resultado
  Entonces reciben 10,0, 5,0 y 0,0 en el componente en vivo

Escenario: Sin sesiones en vivo
  Dado una comisión cerrada que no tuvo sesiones en vivo
  Cuando se calcula el resultado
  Entonces el final es el de las evaluaciones y el componente en vivo no tiene dato

Escenario: Sin actividades de período abierto
  Dado una comisión cerrada con solo sesiones en vivo
  Cuando se calcula el resultado
  Entonces el final es el del componente en vivo

Escenario: Redondeo una sola vez
  Dado componentes 7,25 y 8,0 sin redondear
  Cuando se calcula el final
  Entonces el final es 7,6 y no se redondea antes cada componente

Escenario: La foto no cambia
  Dado un resultado ya calculado de una comisión cerrada
  Cuando se pide de nuevo
  Entonces se devuelve la misma foto, con la misma fecha de cálculo

Escenario: Reabrir y cerrar de nuevo
  Dado un resultado calculado y una comisión reabierta con datos nuevos y cerrada otra vez
  Cuando se pide el resultado
  Entonces se calcula una foto nueva y la anterior se conserva

Escenario: Comisión abierta
  Dado una comisión que no está cerrada
  Cuando se pide el resultado final
  Entonces se rechaza con 409

Escenario: Docente no asignado
  Dado un docente que no está asignado a la comisión
  Cuando pide el resultado o el PDF
  Entonces se rechaza con 403

Escenario: Descargar el PDF
  Dado un resultado calculado
  Cuando el docente descarga el reporte
  Entonces recibe un PDF con cabecera, método de cálculo, la tabla de estudiantes y las actividades y sesiones consideradas

Escenario: Comisión sin estudiantes
  Dado una comisión cerrada sin estudiantes
  Cuando se pide el resultado
  Entonces se rechaza con 422

Escenario: Dos pedidos simultáneos
  Dado una comisión cerrada sin foto
  Cuando llegan dos pedidos a la vez
  Entonces queda una sola foto
```

---

## Impacto arquitectonico

| Capa | Cambio |
|---|---|
| `entities` (Analytics) | Motor puro: calculadores `evaluaciones` y `en_vivo`, política `ponderada-v1`, registro de políticas, parámetros, `ResultadoDeCierre`; errores `ComisionNoCerrada` (409) y `ComisionSinEstudiantes` (422) |
| `entities/ports` (Analytics) | Puerto del repositorio de fotos; puerto del PDF; `ComisionResumen` suma `cerrada_en`; consulta por comisión de las sesiones en vivo con puntaje por estudiante (hoy solo hay por estudiante); consulta de las actividades de período abierto visibles a la comisión, finalizadas o no |
| `use_cases` (Analytics) | `ObtenerResultadoDeCierre` (toma la foto si falta) y `GenerarReporteDeCierre`; separados por command/query por el umbral de CBO |
| `interface_adapters` | Controller y presentador; salida tipada (`ADR-031`) |
| `frameworks` | Dos rutas en `analytics_router`; repositorio SQL en `frameworks/repositories/`; adaptador `fpdf2`; migración de `resultado_de_cierre`; adaptadores por `publico.py` |
| Identidad | `publico.py` publica `cerrada_en` de la comisión |
| `frontend` | Tarjeta de resultado y descarga; tipos regenerados (`FE-01`); instantánea de OpenAPI |

- **Lectura:** consultas por varios estudiantes a la vez (`ADR-032`). Escenario: con 10.800 evaluaciones guardadas, el
  primer pedido de una comisión de 60 responde en menos de 2 s y los siguientes en menos de 1 s.
- **Pieza común del PDF:** al implementar se compara con `constancia_pdf_port_fpdf.py` y, si corresponde, se extrae a
  `shared/` lo que se repita (fuente, pie, hora UTC-3), como dejó dicho `ADR-037`.
- `BC-analytics-modelo.md` se enmienda: Analytics deja de ser solo lectura.
- Sin `ignore_imports` nuevos ni dependencias nuevas. La migración se ensaya con respaldo (`ADR-035`).

---

## Fuera de alcance

- Parámetros de cálculo editables: `US-MF-04c`.
- Exportar a otros formatos (planilla) o enviar el reporte por correo.
- Que el estudiante vea su nota final.
- Reportes de comisiones abiertas o de varias comisiones.

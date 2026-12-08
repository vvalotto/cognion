# US-MF-04c: El docente configura los parámetros del cálculo del resultado final

**Estado**: `Implementada` (aprobada por Víctor, 2026-12-07)
**Iteracion / Sprint**: Plan de mejoras funcionales sobre `v1.1.0`, etapa 3
**Tipo**: `feature` (backend y frontend, con migración)
**Bounded Context**: `Analytics`
**Agregados afectados**: ninguno; tabla propia nueva `parametros_de_calculo`
**Requerimiento**: nuevo (pedido del 2026-11-11, punto 2); no tiene `RF` asignado
**Plan**: [plan de mejoras](../../plans/mejoras-v1.2.0/plan.md) §4.4
**ADR**: [`ADR-038`](../../adr/ADR-038-resultado-final-de-comision-y-politica-de-calculo.md) (se enmienda: dónde se guardan los parámetros)
**Issue**: [#750](https://github.com/vvalotto/cognion/issues/750)
**Depende de**: `US-MF-04b`

---

## Fuente de verdad UX

- [`wireframes-identidad.md`](../../design/ux/wireframes-identidad.md) §8 (y §7 para la tabla y la tarjeta de resultado).
- Prototipo [`identidad-parametros-del-calculo.html`](../../design/ux/prototipos/identidad-parametros-del-calculo.html)
  (aprobado el 2026-12-07). Si contradice a este texto, manda el prototipo y se corrige el texto.

---

## Descripcion (lenguaje de negocio)

Como **docente asignado a una comisión abierta**,
quiero **ajustar cuánto pesan las evaluaciones y qué pasa con las no realizadas, viendo cómo queda**,
para **que el resultado final respete el criterio de mi materia**.

---

## Especificacion del comportamiento

### Parámetros

- **Peso de las evaluaciones** `p`, entre 0 y 1 con hasta dos decimales (en pantalla, porcentaje entero de 0 a 100).
  Las sesiones en vivo pesan `1 − p`.
- **Evaluación no realizada:** cuenta 0 en el promedio (por defecto) o no se promedia. Si no se promedia y el
  estudiante no hizo ninguna, no tiene dato de evaluaciones («—») y su final sale solo del componente en vivo
  (decisión de Víctor, 2026-12-07). Es lo que el cálculo de `US-MF-04b` ya hace.
- Son **por comisión**. Sin valores guardados rigen los de la política: `p = 0,5` y «cuenta 0».
- La política sigue siendo `ponderada-v1`: no cambian las reglas, solo los datos que recibe.

### Cuándo se pueden cambiar

- Solo con la comisión abierta. Cerrada, se rechaza (409).
- La foto del cierre toma los parámetros guardados de la comisión. Una foto ya tomada no cambia.
- Reabrir conserva los valores guardados; se pueden cambiar y el cierre siguiente produce otra foto.

### Vista previa

- Calcula con los valores del formulario, guardados o no, sin guardar nada: ni parámetros ni foto.
- Da lo que daría el cierre si se cerrara en ese momento: las evaluaciones en curso cuentan como no realizadas.
- Solo con la comisión abierta.

### Operaciones

- `GET /analytics/comisiones/{comision_id}/parametros-de-calculo`: los vigentes (guardados o por defecto).
- `PUT /analytics/comisiones/{comision_id}/parametros-de-calculo`: los guarda.
- `POST /analytics/comisiones/{comision_id}/resultado-final/vista-previa`: resultado por estudiante con los
  parámetros del cuerpo.
- Solo un docente asignado a la comisión: 403 si no; 404 si la comisión no existe; 409 si está cerrada (guardar y
  vista previa; la lectura de parámetros se permite); 422 si `p` está fuera de rango o, en la vista previa, si la
  comisión no tiene estudiantes.

### Pantalla

- Comisión abierta: tarjeta «Cálculo del resultado final» con el formulario, «Guardar» y «Ver vista previa».
- Comisión cerrada: sin formulario. La tarjeta «Resultado final» dice además qué se hizo con la no realizada.
- La leyenda de la tabla pasa a: «—» no hay dato de ese componente y su peso pasó al otro; «0,0» faltó o no sumó.
  El PDF usa el mismo criterio. **El diseño final sale del prototipo aprobado.**

### Invariantes

- Guardar parámetros o pedir la vista previa nunca crea ni modifica una foto.
- Una foto conserva los parámetros con los que se calculó.

---

## Criterios de aceptacion

```gherkin
Escenario: Comisión sin parámetros guardados
  Dado una comisión nueva
  Cuando el docente consulta los parámetros
  Entonces recibe peso 0,5 y la evaluación no realizada cuenta 0

Escenario: Guardar parámetros
  Dado una comisión abierta
  Cuando el docente guarda peso 0,7 y no promediar las no realizadas
  Entonces al consultarlos recibe esos valores

Escenario: El cierre usa los parámetros guardados
  Dado una comisión con peso 0,7 guardado
  Cuando se cierra y se pide el resultado final
  Entonces cada final es 0,7 por evaluaciones más 0,3 por en vivo
  Y el resultado y el PDF indican esos parámetros

Escenario: No promediar las no realizadas
  Dado un estudiante que hizo una de dos actividades, con 8
  Y una comisión que no promedia las no realizadas
  Cuando se calcula el resultado
  Entonces su componente de evaluaciones es 8,0

Escenario: No hizo ninguna y no se promedian
  Dado un estudiante sin evaluaciones y con 10 en vivo
  Y una comisión que no promedia las no realizadas
  Cuando se calcula el resultado
  Entonces no tiene dato de evaluaciones y su final es 10,0

Escenario: Peso fuera de rango
  Dado una comisión abierta
  Cuando el docente guarda peso 1,2
  Entonces se rechaza con 422 y no cambian los valores guardados

Escenario: Comisión cerrada
  Dado una comisión cerrada
  Cuando el docente guarda parámetros o pide la vista previa
  Entonces se rechaza con 409

Escenario: Un cierre ya hecho no cambia
  Dado un resultado calculado, la comisión reabierta y los parámetros cambiados
  Cuando se cierra de nuevo y se pide el resultado
  Entonces hay una foto nueva con los parámetros nuevos y la anterior conserva los suyos

Escenario: Vista previa sin guardar
  Dado una comisión abierta con evaluaciones finalizadas
  Cuando el docente pide la vista previa con peso 0,7
  Entonces recibe el resultado con ese peso
  Y no se guardan parámetros ni foto

Escenario: Docente no asignado
  Dado un docente que no está asignado a la comisión
  Cuando consulta, guarda o pide la vista previa
  Entonces se rechaza con 403
```

---

## Impacto arquitectonico

| Capa | Cambio |
|---|---|
| `entities` (Analytics) | Validación de dos decimales en `ParametrosDeCalculo`; error `ComisionYaCerrada` (409); puerto del repositorio de parámetros |
| `use_cases` (Analytics) | Consultar y guardar parámetros; vista previa; `TomadorDeFoto` lee los parámetros de la comisión |
| `interface_adapters` | Controller y presentador propios (umbral de CBO), salida tipada (`ADR-031`) |
| `frameworks` | Tres rutas; tabla `parametros_de_calculo` (una fila por comisión, con quién y cuándo), repositorio y migración |
| `frontend` | Tarjeta de parámetros y vista previa; línea y leyenda del resultado; tipos regenerados (`FE-01`) e instantánea de OpenAPI |

- Los parámetros viven en Analytics, dueño del cálculo (`ADR-038`); Identidad no los conoce.
- La vista previa lee lo mismo que la foto, con las mismas consultas (`ADR-032`).
- Sin `ignore_imports` ni dependencias nuevas. La migración se ensaya con respaldo (`ADR-035`).
- Riesgo aceptado: guardar en el mismo instante en que otro docente cierra la comisión puede quedar de un lado u
  otro del cierre; la foto guarda los parámetros que usó.

---

## Fuera de alcance

- Cambiar las reglas de la política (umbrales, mínimos, otra fórmula).
- Parámetros por materia o copiarlos de otra comisión.
- Descargar la vista previa en PDF.

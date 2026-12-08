# Plan de mejoras funcionales sobre `v1.1.0`

> Estado documental: **cerrado** el 2026-12-07 — aprobado por Víctor el 2026-12-05. Las propuestas de las tablas de la
> sección 4 no son decisiones: cada una se confirma antes de especificar su historia
> Fuente de verdad para: alcance, revisión de impacto, orden y criterio de cierre de estas mejoras
> Línea base de partida: [`BL-019`](../../../.cm/baselines/BL-019-incremento-12-calidad-de-diseno-v1-1-0.md) (`v1.1.0`)
> Línea base de salida: [`BL-020`](../../../.cm/baselines/BL-020-mejoras-funcionales-v1-2-0.md) (`v1.2.0`, publicada)

## 1. Encuadre

Decisiones de Víctor del 2026-12-05:

1. **`v1.1.0` se declara estable** y queda fija como línea base de partida. Con esto termina la congelación
   funcional. El criterio 4 de versión estable del [proceso del Incremento 12](../inc12/inc12-proceso.md)
   (uso en una clase real o ensayo completo) no tiene registro de haberse cumplido: la declaración es una
   decisión, no una verificación.
2. **Esto no es un incremento del plan original.** Es un plan de mejoras acotado sobre una línea base. Los
   Issues se escribieron antes de la adecuación arquitectónica: valen como necesidad, y su impacto se revisa
   acá contra el código actual.
3. **Alcance:** las cuatro mejoras funcionales. El [#624](https://github.com/vvalotto/cognion/issues/624)
   (servidor real) queda afuera.

## 2. Alcance

| Historia propuesta | Issue | Mejora | Contextos | ADR | Migración |
|---|---|---|---|---|---|
| `US-MF-01` | [#616](https://github.com/vvalotto/cognion/issues/616) | Importar preguntas desde un archivo JSON | Banco de Preguntas | Sí (reemplaza `RF-07`) | No |
| `US-MF-02` | [#617](https://github.com/vvalotto/cognion/issues/617) | Eliminar actividades no iniciadas | Actividad Evaluativa, Notificaciones | No | No |
| `US-MF-03` | [#618](https://github.com/vvalotto/cognion/issues/618) | Exportar a PDF la evaluación propia | Actividad Evaluativa | Sí (generación de PDF) | No |
| `US-MF-04` (parte `04a` implementada) | [#619](https://github.com/vvalotto/cognion/issues/619) | Cerrar y reabrir una comisión, con reporte PDF | Identidad, Actividad Evaluativa, Analytics, Notificaciones | Sí (cierre; revisa `ADR-034`) | Sí |

**Fuera de alcance:** #624, `RF-18`, la infraestructura definitiva (Incremento 8, Iteraciones 2 y 3) y
cualquier mejora que no esté en la tabla. Un pedido nuevo se anota como Issue y no entra en este plan.

## 3. Reglas de arquitectura que condicionan las cuatro

| Regla | Qué implica |
|---|---|
| Interfaz pública y orden entre contextos (`ADR-033`) | Un contexto pide datos a otro por un puerto propio y `publico.py`; el orden es `analytics → actividad_evaluativa → banco_preguntas → identidad → notificaciones` |
| Eventos tipados y versionados | Un evento nuevo se declara y se registra; los guardados no se reescriben |
| Unidad de trabajo por request (`ADR-028`) | Identidad y Banco no hacen `commit()`; el event store confirma solo |
| Errores por categoría y presentadores (`ADR-029`, `ADR-031`) | Los routers no traducen errores ni conocen entidades |
| Tipos generados de la API (`FE-01`) | Todo cambio de API regenera la instantánea y los tipos del frontend |
| Un solo proceso (`IM-05`) | Generar un PDF no puede bloquear el loop: hay sesiones en vivo en el mismo proceso |
| Guardas de calidad | `max_cbo = 12`, trinquete de DesignReviewer y listas de excepciones que no crecen |

Los umbrales de calidad se mantienen como están en `v1.1.0`.

## 4. Revisión de cada mejora contra el código actual

### 4.1 `US-MF-01` — Importar preguntas desde JSON

**Sigue vigente** como está pedida. Es la más aislada: todo queda dentro de Banco de Preguntas.

- La autorización por materia ya existe (`VerificarAutorizacionMateriaService`).
- La importación en un solo request queda atómica por la unidad de trabajo, sin código adicional.
- La validación de cada pregunta ya está en las entidades; la vista previa debe usar esas mismas reglas y no
  una copia.
- El proyecto no incluye `python-multipart`. El navegador puede leer el archivo y enviarlo como JSON, sin
  dependencia nueva.
- No encontré un límite de tamaño de request en `deploy/servidor/`: el límite lo fija el esquema.

**Decisiones cerradas con Víctor (2026-12-05):**

| Tema | Decisión |
|---|---|
| Materia de destino | La define la pantalla: se importa desde el banco de una materia y el archivo no la nombra |
| Duplicado | Coinciden el enunciado y el conjunto de opciones (en cualquier orden), sin distinguir mayúsculas ni espacios de más; en verdadero/falso, el enunciado. Se compara contra las preguntas activas del banco y dentro del archivo. Tildes y puntuación sí cuentan |
| Qué pasa con un duplicado | Se avisa en la vista previa y se omite; no bloquea. Si todas son duplicadas no hay nada para confirmar. Los demás errores bloquean la importación completa |
| Límite | 200 preguntas por archivo; si lo supera, se rechaza entero |
| Formato | El del ejemplo |

```json
{
  "version": 1,
  "preguntas": [
    {
      "tipo": "opcion_multiple",
      "texto": "¿Cuál de las siguientes es una actividad de verificación?",
      "unidad_tematica": "Calidad de software",
      "tema": "Verificación y validación",
      "dificultad": "medio",
      "importancia": "alto",
      "opciones": [
        { "texto": "Revisión de código", "es_correcta": true },
        { "texto": "Prueba de aceptación con el cliente", "es_correcta": false }
      ]
    },
    {
      "tipo": "verdadero_falso",
      "texto": "Una prueba unitaria necesita la base de datos en ejecución.",
      "unidad_tematica": "Calidad de software",
      "tema": "Pruebas",
      "dificultad": "bajo",
      "importancia": "medio",
      "respuesta_correcta": false
    }
  ]
}
```

| Campo | Regla |
|---|---|
| `version` | Obligatorio, `1` |
| `preguntas` | De 1 a 200 |
| `tipo` | `opcion_multiple` o `verdadero_falso` |
| `texto` | Obligatorio, hasta 2000 caracteres |
| `unidad_tematica`, `tema` | Obligatorios en cada pregunta, hasta 200 caracteres |
| `dificultad`, `importancia` | Obligatorios, sin valor por defecto: `alto`, `medio` o `bajo` |
| `opciones` | Solo en opción múltiple: al menos 2 y exactamente una correcta; cada una con `texto` de hasta 500 caracteres y `es_correcta` |
| `respuesta_correcta` | Solo en verdadero/falso: `true` o `false` |

Un campo desconocido es un error.

### 4.2 `US-MF-02` — Eliminar actividades no iniciadas

**Sigue vigente**, y toca más de lo que dice el Issue: entran las sesiones en vivo y un aviso por correo.

- El borrado lógico es un evento nuevo en el stream de la actividad (`ActividadEvaluativaEliminada`) y otro en
  el de la sesión en vivo.
- El stream se lee en varios casos de uso (iniciar, reanudar, responder, modificar, cerrar, verificar
  vencimientos), en el repositorio de consultas y en el adaptador de Analytics. Todos deben tratar una
  actividad eliminada como inexistente o no visible.
- **Carrera:** iniciar una evaluación escribe en el stream de la evaluación y eliminar escribe en el de la
  actividad, así que la concurrencia optimista no detecta que ocurran a la vez.
- Las actividades con fecha futura ya se muestran como `todavia_no_abrio`: no hace falta un estado nuevo.
- Las sesiones en vivo no iniciadas ya se pueden cancelar (`US-ADJ-58`).
- Al crear una actividad se avisa por correo a los estudiantes: al eliminarla ya fueron notificados.

**Decisiones cerradas con Víctor (2026-12-05):**

| Tema | Decisión |
|---|---|
| Qué se puede eliminar | Toda actividad creada y no iniciada, porque no aporta información y genera ruido. Período abierto sin ninguna evaluación (futura, vigente, cerrada o vencida) y sesión en vivo cancelada o sin iniciar |
| Qué no | Período abierto con alguna evaluación; sesión en vivo iniciada o finalizada, aunque nadie haya respondido |
| Sesión sin iniciar con estudiantes en la sala | Se elimina directo; ven el aviso de sesión cancelada |
| Cancelar y eliminar | Son acciones distintas y conviven: cancelar es no seguir con la sesión actual; eliminar es hacerla desaparecer |
| Quién | Los permisos de hoy: período abierto como al cerrar; sesión en vivo como al cancelar |
| Aviso por correo | Casilla al eliminar, desmarcada, solo en período abierto futuro o vigente. En cerradas, vencidas y sesiones en vivo no aparece |
| Iniciar y eliminar a la vez (período abierto) | Se acepta: la evaluación queda sin efecto y no se ve en ninguna lista ni estadística; al intentar responder se informa que la actividad no existe |

El borrado es lógico: la aplicación no ofrece restaurar. En las sesiones en vivo iniciar y eliminar escriben en
el mismo stream, así que la concurrencia optimista ya resuelve la coincidencia.

### 4.3 `US-MF-03` — Exportar a PDF la evaluación propia

**Sigue vigente**; buena parte ya está hecha.

- La revisión de una evaluación (`ObtenerRevisionEvaluacionUseCase`) ya exige que esté finalizada y que sea
  del estudiante, y muestra la respuesta correcta solo si falló o no respondió, que es la regla pedida.
- Faltan para el documento la fecha de finalización y los datos del estudiante; estos últimos se piden a
  Identidad por el puerto.
- La duda del Issue sobre «varios intentos de una actividad» no aplica: hay una evaluación por estudiante y
  actividad, y los intentos son por pregunta (vale la última respuesta).
- No hay librería de PDF en `pyproject.toml`. La comparte con `US-MF-04`.

**Decisiones cerradas con Víctor (2026-12-06):**

| Tema | Decisión |
|---|---|
| Cómo se genera el PDF | En el servidor, con `fpdf2` (Python puro, rueda de 0,4 MB, sin dependencias del sistema), fuera del loop de eventos (`IM-05`). Queda un ADR que lo compara con `reportlab` y con la impresión del navegador. La misma pieza la usa `US-MF-04` |
| Datos que lleva | Nombre y email del estudiante, materia, comisión, título de la actividad, fecha y hora de finalización e identificador de la evaluación. No hay legajo en el sistema |
| Puntaje | Correctas sobre total, como en la revisión |
| Verificación | Solo el identificador de la evaluación impreso; sin mecanismo de comprobación |
| Cuándo se puede pedir | Solo con la evaluación finalizada (por el estudiante o por vencimiento), como la revisión |
| Quién | Solo el estudiante dueño; el docente no lo exporta |

### 4.4 `US-MF-04` — Cierre y reapertura de comisión, con reporte

**Sigue vigente**; es la mayor y la de más riesgo.

- **Dónde vive el cierre:** en `Comision`, en Identidad. Actividad Evaluativa lo consulta por su puerto, en
  la dirección permitida.
- **`ADR-034`** prevé volver a evaluar si se separa la estructura académica cuando un requerimiento agregue un
  concepto como la cursada. El cierre puede serlo: la evaluación se hace y queda registrada.
- **No es `activa`:** ese atributo es la baja lógica. «Cerrada» es un estado distinto y necesita migración.
- **Actividades de toda la materia:** una actividad sin comisiones indicadas vale para todas. El bloqueo se
  aplica al estudiante de la comisión cerrada, no a la actividad.
- **Puntos a bloquear:** crear actividad o sesión en vivo para la comisión, iniciar evaluación y unirse a
  una sesión.
- **Avisos:** Notificaciones obtiene los destinatarios desde Identidad; hay que decidir si una comisión
  cerrada los recibe.
- **Reporte:** reúne estudiantes, actividades y puntajes de toda una comisión. Por el orden entre contextos y
  la lectura ya aceptada (`ADR-026`, `ADR-032`), corresponde a Analytics. Hay que ver cuánto sirve de lo que
  ya calcula por comisión y respetar su escenario de rendimiento.
- Un estudiante tiene una sola comisión: si cambia, el reporte lo toma por la actual.

**Decisiones cerradas con Víctor (2026-12-06):**

| Tema | Decisión |
|---|---|
| Partir la historia | Sí. `US-MF-04a` cierra y reabre la comisión; `US-MF-04b` calcula el resultado final y genera el reporte; `US-MF-04c` deja que el docente configure los parámetros del cálculo |
| Evaluaciones en curso al cerrar | No se puede cerrar mientras haya alguna |
| ¿El estudiante sigue viendo sus resultados? | Sí |
| ¿La reapertura registra un motivo? | No; sí quién y cuándo |
| Avisos | Una comisión cerrada no recibe avisos de actividades nuevas |
| Valor de una evaluación de período abierto | Correctas sobre total, como en la revisión; escala de 0 a 10 (`10 × correctas / total`) |
| Valor de las sesiones en vivo | Puntos acumulados de todas las sesiones de la comisión; el estudiante con más puntos recibe 10 y los demás `10 × sus puntos / máximo`. El cálculo es relativo al grupo y usa el acumulado total, no sesión por sesión. Quien falta a una sesión suma 0 en ella |
| Resultado final | Opción A: `p × evaluaciones + (1 − p) × en vivo`, con `p = 0,5` por defecto. Si falta un componente, su peso pasa al otro. Sin umbral de aprobación ni mínimos por componente. Una decimal, redondeada una sola vez al final |
| Evaluación no realizada | Cuenta 0 en el promedio de evaluaciones (parámetro); vencida a medias cuenta lo respondido |
| Mantenimiento de las reglas | Dos capas (calculadores de componente y política de combinación), cálculo puro, política con identificador y versión inmutable, parámetros como datos y registro único. Queda en un ADR nuevo (`ADR-038`) |

**Issues:** `US-MF-04a` #619 (cerrado), `US-MF-04b` [#749](https://github.com/vvalotto/cognion/issues/749) y `US-MF-04c` [#750](https://github.com/vvalotto/cognion/issues/750). Víctor decidió el 2026-12-07 que los parámetros del cálculo (`US-MF-04c`) se configuran **por comisión**; una comisión nueva toma los valores por defecto de la política.

**Pendientes de la `US-MF-04b`:** dónde se guarda la foto de la política (Analytics es dueño; Identidad guarda solo el
estado, quién cerró y cuándo) y cuándo se toma. Los datos de una comisión cerrada no cambian, así que el reporte se
puede regenerar.

## 5. Orden de ejecución

| Etapa | Historias | Por qué | Se prueba |
|---|---|---|---|
| 1 | `US-MF-01` | Aislada, y permite cargar el banco antes de cursar | Importar un archivo real |
| 2 | `US-MF-02` | Chica, sin migración | Eliminar y verificar que desaparece en todas las vistas |
| 3 | `US-MF-03`, `US-MF-04` | Comparten la generación de PDF; la primera la introduce | Los dos PDF juntos |

**Avance:** `US-MF-01` implementada (2026-12-05): [reporte](../../reports/mejoras-v1.2.0/US-MF-01-report.md). Para
`BL-020` queda actualizar `README.md` y `docs/INSTALACION.md`, que todavía dan la importación por no incluida.
`US-MF-02` implementada (2026-12-05): [reporte](../../reports/mejoras-v1.2.0/US-MF-02-report.md).
`US-MF-03` implementada (2026-12-06): [reporte](../../reports/mejoras-v1.2.0/US-MF-03-report.md).
`US-MF-04a`, `04b` y `04c` implementadas (2026-12-06 y 2026-12-07): reportes en `docs/reports/mejoras-v1.2.0/`.

Cada historia sigue el mismo ciclo: decisiones cerradas → prototipo y wireframes aprobados (gate UX) → ADR si
corresponde → spec → `/implement-us` → PR a `develop`.

## 6. Criterio de cierre

1. Las historias que sigan en el alcance están mergeadas; la que se descarte queda registrada con su motivo.
2. Suite completa, contratos de `import-linter` y guardas en verde, sin excepciones nuevas.
3. UAT de las mejoras (Capa 1 y Capa 2) y de regresión, en navegador real.
4. Matriz de trazabilidad, `CHANGELOG` y documentación viva actualizados.
5. `BL-020` registrada y `v1.2.0` publicada.

## 7. Riesgos

| Riesgo | Mitigación |
|---|---|
| `US-MF-04` crece al especificarla | Cerrar sus decisiones antes del prototipo; admitir partirla en dos |
| La librería de PDF pesa en memoria o en la imagen | Medirlo en el ADR, antes de implementar |
| Una actividad eliminada sigue apareciendo en algún lector | Test por cada lector del stream |
| La actualización de una instalación existente falla por la migración | Respaldo y ensayo según `ADR-035` |

## 8. Ajustes a hacer cuando se apruebe

| Dónde | Cambio |
|---|---|
| [`PLAN_v2.md`](../../rf/PLAN_v2.md) | `v1.2.0` pasa a ser este plan; se quita la congelación |
| `CLAUDE.md` | Estado actual: `v1.1.0` estable, plan en curso, sin congelación |
| `docs/inventario/DOCUMENTATION-MAP.md` | Sumar `docs/plans/mejoras-v1.2.0/` |
| Issues #616 a #619 | Renombrar a `US-MF-NN` y enlazar este plan |
| Milestone «Incremento 11 — Mejoras funcionales» y etiqueta `incremento-11` | Renombrar el Milestone a «Mejoras funcionales v1.2.0»; reemplazar la etiqueta |
| Rutas de las historias | `docs/specs/mejoras-v1.2.0/`, `docs/reports/mejoras-v1.2.0/`; ramas `feature/US-MF-NN-…` |

Las baselines y documentos anteriores que mencionan el «Incremento 11» son evidencia y no se modifican.
La numeración `US-MF-NN` y las rutas son una propuesta: hay que confirmar que `/implement-us` las acepta.

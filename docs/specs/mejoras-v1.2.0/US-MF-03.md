# US-MF-03: El estudiante exporta a PDF su evaluación

**Estado**: `Aprobada` (Víctor, 2026-12-06)
**Iteracion / Sprint**: Plan de mejoras funcionales sobre `v1.1.0`, etapa 3
**Tipo**: `feature` (backend y frontend)
**Bounded Context**: `Actividad Evaluativa` (consulta a Identidad por su interfaz pública)
**Agregados afectados**: `Evaluacion` (solo lectura; registra cuándo finalizó)
**Requerimiento**: `RF-13` (revisión al finalizar)
**Plan**: [plan de mejoras](../../plans/mejoras-v1.2.0/plan.md) §4.3 (decisiones)
**ADR**: [`ADR-037`](../../adr/ADR-037-generacion-de-pdf-en-el-servidor.md)
**Issue**: [#618](https://github.com/vvalotto/cognion/issues/618)

---

## Fuente de verdad UX

- [`wireframes-actividad-evaluativa.md`](../../design/ux/wireframes-actividad-evaluativa.md) §7.
- Prototipo [`actividad-evaluativa-exportar-pdf.html`](../../design/ux/prototipos/actividad-evaluativa-exportar-pdf.html)
  (aprobado el 2026-12-06). Si contradice a este texto, manda el prototipo y se corrige el texto.

---

## Descripcion (lenguaje de negocio)

Como **estudiante**,
quiero **descargar en PDF mi evaluación de una actividad de período abierto**,
para **tener una constancia de lo que respondí y de mi resultado**.

---

## Especificacion del comportamiento

### Cuándo y quién

- Solo sobre una evaluación **finalizada** (por el estudiante o por vencimiento), igual que la revisión.
- Solo el estudiante dueño. Otro estudiante, o una evaluación inexistente, recibe «no existe» (404). El docente no
  exporta.
- Solo actividades de período abierto; las sesiones en vivo quedan afuera.

### Contenido del documento

| Parte | Detalle |
|---|---|
| Encabezado | «Cognión» y «Constancia de evaluación» |
| Datos | Nombre y email del estudiante, materia, comisión (su horario), título de la actividad, fecha y hora de finalización |
| Resultado | «N de M correctas»; una pregunta sin responder cuenta como incorrecta, como en la revisión |
| Preguntas | En el orden de la evaluación: enunciado, respuesta del estudiante («Sin responder» si no respondió) y «Correcta» o «Incorrecta». La respuesta correcta se imprime **solo si falló o no respondió** |
| Pie | Identificador de la evaluación, fecha y hora de generación, «Página n de N» |

- Las horas van en hora de Argentina (UTC-3, desplazamiento fijo, `ADR-037`).
- Texto seleccionable, A4, con una fuente incluida que cubre los caracteres del español y los símbolos habituales.
- El valor vigente de una pregunta es su última respuesta (los intentos son por pregunta).
- Sin firma ni mecanismo de verificación: el identificador impreso es el de la evaluación.

### Operación

- `GET /evaluaciones/{id}/constancia` responde `application/pdf` con
  `Content-Disposition: attachment` y el nombre `evaluacion-{título}.pdf` (minúsculas, sin tildes ni símbolos,
  separado por guiones; si queda vacío, `evaluacion.pdf`), con la forma `filename*` para caracteres no ASCII.
- Rechazos: 404 si no existe o no es suya; 422 si no está finalizada.
- No escribe ni emite eventos.
- La generación corre en un hilo aparte (`ADR-037`), sin sesión de base de datos dentro.

### Pantalla

Botón «Descargar PDF» en la revisión del estudiante, con los estados preparando, descargado y error de los
wireframes. El navegador descarga el archivo con el nombre que indica el servidor. El docente no tiene el botón.

### Invariantes

- La respuesta correcta no se imprime si el estudiante acertó.
- Nunca se genera una constancia de una evaluación sin finalizar ni de otro estudiante.
- Pedir el PDF no modifica ningún evento guardado.

---

## Criterios de aceptacion

```gherkin
Escenario: Descargar la constancia de una evaluación finalizada
  Dado un estudiante con una evaluación finalizada
  Cuando pide la constancia
  Entonces recibe un PDF con sus datos, el título, la fecha de finalización y «N de M correctas»

Escenario: La respuesta correcta solo si falló
  Dado una evaluación con una pregunta acertada, una errada y una sin responder
  Cuando pide la constancia
  Entonces la acertada no muestra la respuesta correcta
  Y la errada y la sin responder sí la muestran

Escenario: Evaluación finalizada por vencimiento
  Dado una evaluación que finalizó porque venció la actividad
  Cuando el estudiante pide la constancia
  Entonces la recibe

Escenario: Evaluación en curso
  Dado una evaluación en curso o suspendida
  Cuando el estudiante pide la constancia
  Entonces se rechaza con 422

Escenario: Evaluación de otro estudiante
  Dado una evaluación de otro estudiante
  Cuando el estudiante pide la constancia
  Entonces responde que no existe

Escenario: Docente
  Dado un docente
  Cuando pide la constancia de una evaluación
  Entonces se rechaza con 403

Escenario: Caracteres especiales
  Dado una pregunta con tildes, ñ, comillas tipográficas y símbolos como ≥
  Cuando el estudiante pide la constancia
  Entonces el PDF los muestra y no falla

Escenario: Descarga desde la pantalla
  Dado la revisión de una evaluación finalizada
  Cuando el estudiante toca «Descargar PDF»
  Entonces se descarga el archivo y se avisa; si falla, se muestra el error y se puede reintentar
```

Además: la constancia de una evaluación de 50 preguntas se genera sin errores (referencia de la medición del
`ADR-037`), y el texto del PDF se puede extraer y contiene los datos del encabezado.

---

## Impacto arquitectonico

| Capa | Cambio |
|---|---|
| `entities` | `Evaluacion` registra cuándo finalizó; la revisión incluye actividad, estudiante y fecha de finalización; puerto `ConstanciaPdfPort`; el puerto de estudiantes devuelve nombre, email y comisión; el de comisiones devuelve el horario |
| `use_cases` | `ObtenerConstanciaEvaluacion`: arma los datos con la revisión existente, la actividad, la materia y el estudiante, y pide el PDF al puerto |
| `interface_adapters` | Controller propio, para no acercar `RevisionController` a `max_cbo = 12`; el presentador devuelve los bytes y el nombre |
| `frameworks` | Router `GET /evaluaciones/{id}/constancia`; adaptador del puerto con `fpdf2` en un hilo; adaptadores de Identidad |
| Identidad | `publico.py` suma «datos de una cuenta» (nombre, email, comisión) y «horario de una comisión» |
| `frontend` | Botón y estados en la revisión del estudiante; descarga con el JWT (el cliente actual solo lee JSON) |

- Dependencias nuevas de ejecución: `fpdf2` (con `Pillow` y `fonttools`) y una fuente en el repositorio (`ADR-037`).
  **Instalarlas y obtener la fuente requiere tu permiso al implementar.**
- Sin migración. Los eventos ya guardados no cambian: la fecha de finalización sale del evento existente.
- Cambia la API: regenerar la instantánea de OpenAPI y `npm run tipos`.
- «Hora de Argentina» queda fija en UTC-3: si el país volviera al horario de verano, se cambia en un solo lugar.

---

## Artefactos a modificar

| Artefacto | Cambio |
|---|---|
| `src/actividad_evaluativa/`, `src/identidad/publico.py` | Según la tabla anterior |
| `pyproject.toml`, `uv.lock`, la fuente | Dependencias y archivo nuevo |
| `frontend/src/pages/actividad-evaluativa/RevisionEvaluacion.tsx`, `lib/` | Botón, estados y descarga |
| `tests/<nivel>/actividad_evaluativa/…` | Tests nuevos con `pytest.mark.historia("US-MF-03")` |
| `docs/traceability/matrix.md`, `CHANGELOG.md`, `docs/design/domain/BC-actividad-evaluativa-modelo.md` | Entradas |

---

## Fuera de alcance

Que el docente exporte la evaluación de un estudiante; verificación o firma del documento; PDF de sesiones en vivo;
otros idiomas o huso horario a elección; enviar la constancia por correo; guardar el PDF en el servidor.

---

## Notas para `/implement-us`

- Spec en `docs/specs/mejoras-v1.2.0/`; planes y reportes en `docs/plans/mejoras-v1.2.0/` y
  `docs/reports/mejoras-v1.2.0/`.
- Rama: `feature/US-MF-03-exportar-evaluacion-pdf`.
- Correr el trinquete de DesignReviewer apenas estén el controller y el adaptador.
- Medir tamaño de imagen y memoria (`ADR-037`, punto 5) y asentarlo en el reporte.
- Probar en navegador real: descarga desde la revisión, abrir el PDF y verificar acentos y la regla de la
  respuesta correcta.

## Referencias

`ADR-028`, `ADR-029`, `ADR-031`, `ADR-033`, `ADR-037`; `US-3.2.3`, `US-3.4.7`, `IM-05`; Issue #618.

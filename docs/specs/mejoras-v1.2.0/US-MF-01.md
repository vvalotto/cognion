# US-MF-01: El docente importa preguntas al banco desde un archivo JSON

**Estado**: `Aprobada` (Víctor, 2026-12-05)
**Iteracion / Sprint**: Plan de mejoras funcionales sobre `v1.1.0`, etapa 1
**Tipo**: `feature` (backend, frontend y un skill)
**Bounded Context**: `Banco de Preguntas`
**Agregado principal afectado**: `PreguntaPlantilla` (sin cambios en sus reglas)
**Requerimiento**: `RF-07`, resuelto según [`ADR-036`](../../adr/ADR-036-importacion-de-preguntas-desde-json.md)
**Plan**: [plan de mejoras](../../plans/mejoras-v1.2.0/plan.md) §4.1 (decisiones y formato del archivo)
**Issue**: [#616](https://github.com/vvalotto/cognion/issues/616)

---

## Fuente de verdad UX

- [`wireframes-banco-preguntas.md`](../../design/ux/wireframes-banco-preguntas.md) §2.3 y §2.9 (aprobados el 2026-12-05).
- Prototipo [`banco-preguntas-importar-json.html`](../../design/ux/prototipos/banco-preguntas-importar-json.html)
  (aprobado el 2026-12-05). Si contradice a este texto, manda el prototipo y se corrige el texto.

---

## Descripcion (lenguaje de negocio)

Como **docente de una materia**,
quiero **cargar muchas preguntas de una vez desde un archivo, viendo antes qué se va a agregar**,
para **armar el banco sin cargarlas una por una ni llevarme errores o repetidas**.

---

## Especificacion del comportamiento

### Precondiciones

- El banco existe y el usuario tiene sobre su materia la misma autorización que para la carga manual.

### Archivo

El formato, los límites y los campos son los del plan §4.1. Que el contenido no sea JSON lo detecta el
navegador al leerlo; todo lo demás lo decide el servidor.

| Nivel | Condición | Resultado |
|---|---|---|
| Archivo | `version` ausente o distinta de `1`; `preguntas` ausente, vacía o con más de 200; campo desconocido en la raíz | **Rechazado**, con un motivo |
| Pregunta | Campo faltante, desconocido, de tipo o valor inválido, o regla de la pregunta incumplida | **Con errores**: se informan todos, de todas las preguntas, con posición (desde 1), enunciado si se puede leer, campo y problema en español |

Las reglas de una pregunta son las mismas que en la carga manual (longitudes, valores de dificultad e
importancia, al menos 2 opciones y exactamente una correcta).

### Duplicados

Solo se evalúan si no hay errores.

- **Normalización:** sin distinguir mayúsculas, sin espacios al inicio y al final, y los espacios repetidos
  cuentan como uno. Tildes y puntuación cuentan.
- **Son la misma:** mismo tipo, mismo enunciado y, en opción múltiple, mismas opciones en cualquier orden.
- Cuál es la correcta, la unidad, el tema, la dificultad y la importancia **no** se comparan.
- Contra las preguntas **activas** del banco y entre las del archivo (se importa la primera).

### Unidades y temas nuevos

De las preguntas que se importarían, los pares unidad › tema que ninguna pregunta activa del banco usa
(comparación exacta). Se informan; no bloquean.

### Operaciones

| Operación | Escribe | Resultado |
|---|---|---|
| Vista previa | No | Rechazado, o con errores, o la lista a importar, las duplicadas con su motivo y los pares nuevos |
| Importar | Sí | Vuelve a hacer el mismo análisis y guarda las preguntas nuevas; devuelve cuántas agregó y cuántas omitió |

### Postcondiciones

- Cada pregunta importada es igual a una cargada a mano: activa, en ese banco y con todos sus metadatos.
- Todo o nada: si hay rechazo, errores o una falla, no se guarda ninguna (`ADR-028`).
- Importar con todas duplicadas no guarda nada y no es un error.

### Invariantes

- La importación no modifica ni da de baja preguntas existentes.
- Nunca se guarda una pregunta que la carga manual rechazaría.

### Skill y archivo de ejemplo

- Skill `generar-preguntas` en `.claude/skills/`: a partir del material que entregue el docente, produce un
  archivo válido contra `preguntas-v1.schema.json`, que vive junto al skill. No inventa respuestas que el
  material no respalde, propone dificultad e importancia y avisa que el docente debe revisarlas.
- "Ver el formato" descarga un archivo de ejemplo con una pregunta de cada tipo.

---

## Criterios de aceptacion

```gherkin
Escenario: Vista previa de un archivo correcto
  Dado un banco con preguntas y un archivo con 3 preguntas nuevas
  Cuando el docente pide la vista previa
  Entonces ve las 3 a importar y 0 duplicadas
  Y el banco no cambia

Escenario: Importar
  Dado una vista previa con 3 preguntas nuevas
  Cuando el docente confirma
  Entonces el banco tiene esas 3 preguntas activas con sus metadatos

Escenario: Errores en varias preguntas
  Dado un archivo con 2 preguntas inválidas y 1 válida
  Cuando el docente pide la vista previa
  Entonces ve todos los errores con posición y campo
  Y confirmar se rechaza sin guardar ninguna

Escenario: Archivo rechazado
  Dado un archivo con 201 preguntas
  Cuando el docente pide la vista previa
  Entonces se rechaza con ese motivo

Escenario: Duplicadas contra el banco y dentro del archivo
  Dado un banco con una pregunta y un archivo que la repite con otras mayúsculas y otro orden de opciones
  Y que además repite una pregunta propia
  Cuando el docente confirma
  Entonces se agregan solo las nuevas y se informan las omitidas

Escenario: Mismo enunciado, otras opciones
  Dado un banco con una pregunta de enunciado genérico
  Cuando se importa otra con el mismo enunciado y distintas opciones
  Entonces se agrega

Escenario: Tema nuevo
  Dado un archivo con un tema que el banco no usa
  Cuando el docente pide la vista previa
  Entonces se avisa ese par de unidad y tema y puede confirmar igual

Escenario: Docente sin la materia
  Dado un docente sin comisiones en la materia del banco
  Cuando pide la vista previa o importa
  Entonces se rechaza con 403
```

Además: los estados de pantalla de los wireframes §2.9, y un test que compruebe que el JSON Schema y el
servidor aceptan y rechazan lo mismo sobre un conjunto de archivos de ejemplo (`ADR-036`).

---

## Impacto arquitectonico

| Capa | Cambio |
|---|---|
| `entities` | Análisis de la importación (errores, duplicados, pares nuevos), puro |
| `use_cases` | Uno de vista previa y uno de importación, con el mismo análisis y la autorización existente |
| `interface_adapters` | Controller y presenter propios de la importación, separados de los de carga manual (`max_cbo = 12`, `ADR-031`) |
| `frameworks` | Router de importación y su armado de dependencias |
| `frontend` | Pantalla `/materias/:materiaId/banco/importar` y botón en el banco |

- Sin migración, sin dependencias nuevas y sin cambios en `PreguntaRepositoryPort` si `filtrar` sin paginar
  y `guardar` alcanzan.
- El cuerpo no puede validarse entero con el modelo de la request: FastAPI cortaría en un `422` genérico y no
  se podrían informar los errores por pregunta.
- Cambia la API: regenerar la instantánea de OpenAPI y `npm run tipos`.

---

## Artefactos a modificar

| Artefacto | Cambio |
|---|---|
| `src/banco_preguntas/` | Según la tabla anterior |
| `frontend/src/pages/banco-preguntas/`, `router.tsx`, `lib/banco-preguntas-api.ts`, `public/` | Pantalla, ruta, cliente y archivo de ejemplo |
| `.claude/skills/generar-preguntas/` | Skill y JSON Schema |
| `tests/<nivel>/banco_preguntas/…` | Tests nuevos con `pytest.mark.historia("US-MF-01")` |
| `docs/traceability/matrix.md`, `CHANGELOG.md` | Fila de `RF-07` y entrada |

---

## Fuera de alcance

Interpretar PDF u otros formatos; editar preguntas en la vista previa; elegir cuáles omitir; actualizar
preguntas existentes desde el archivo; exportar el banco; impedir duplicados en la carga manual o entre dos
importaciones simultáneas.

---

## Notas para `/implement-us`

- La spec está en `docs/specs/mejoras-v1.2.0/`, no en `docs/specs/incN/`; planes y reportes van en
  `docs/plans/mejoras-v1.2.0/` y `docs/reports/mejoras-v1.2.0/`.
- Rama: `feature/US-MF-01-importar-preguntas-json`.
- Probar en navegador real antes de cerrar (carga de archivo y descarga del ejemplo).

## Referencias

`ADR-028`, `ADR-029`, `ADR-031`, `ADR-036`; Issue #616.

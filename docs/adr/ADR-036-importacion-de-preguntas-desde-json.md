# ADR-036 — La importación de preguntas es desde un archivo JSON, no desde PDF

**Estado:** Aceptado (Víctor, 2026-12-05)
**Fecha:** 2026-12-05
**Origen:** `RF-07`; Issue [#616](https://github.com/vvalotto/cognion/issues/616) (`US-MF-01`); decisión de Víctor del
2026-11-11 y [plan de mejoras](../plans/mejoras-v1.2.0/plan.md) §4.1.

---

## Contexto

`RF-07` pide importar las preguntas que el docente tiene en PDF y dejaba abierto el mecanismo: parseo automático
o asistido. Un PDF no trae marcados la respuesta correcta ni los metadatos que exige el banco (unidad, tema,
dificultad e importancia), así que cualquiera de los dos caminos requiere revisar pregunta por pregunta.

## Opciones consideradas

- **A. Parseo automático del PDF.** El docente sube su documento tal como está; depende del formato de cada
  archivo y puede equivocarse sin que se note.
- **B. Parseo asistido en la aplicación.** Menos errores, a cambio de una pantalla de edición propia.
- **C. Archivo JSON con formato fijo, generado fuera de la aplicación** por un skill de Claude y revisado en una
  vista previa.

## Decisión

**C.** La aplicación importa un JSON versionado y no interpreta PDF. Se descarta el spike de parseo
([#532](https://github.com/vvalotto/cognion/issues/532)).

1. **Formato:** versión `1`, definido en el plan §4.1, con su JSON Schema versionado en el repositorio junto al
   skill que genera el archivo.
2. **Transporte:** el navegador lee el archivo y envía su contenido como JSON; no hay subida `multipart`.
3. **Validación:** la hace el servidor con las mismas reglas del dominio que la carga manual. El JSON Schema
   documenta el formato y guía al skill; un test verifica que el esquema y el servidor acepten y rechacen lo
   mismo en los casos de ejemplo.
4. **Dos operaciones sin estado:** la vista previa no escribe; la confirmación recibe de nuevo el contenido,
   lo vuelve a validar y guarda todo en una sola transacción (`ADR-028`).

## Justificación

La interpretación del material original, que es la parte frágil, queda fuera del producto y se puede mejorar sin
publicar una versión. La aplicación solo recibe datos estructurados, que puede validar por completo. Sin estado
entre la vista previa y la confirmación no hay tablas temporales ni migración.

## Impacto en Configuración

- Sin dependencias nuevas de ejecución, ni en `pyproject.toml` ni en `frontend/package.json`. Se suma `jsonschema` solo en
  el grupo de desarrollo, para el test que compara el esquema con el servidor.
- Archivos nuevos: el skill y su esquema en `.claude/skills/`, y un archivo de ejemplo que sirve el frontend.
- Cambia la API: se regeneran la instantánea de OpenAPI y los tipos del frontend.
- `docs/traceability/matrix.md`: la fila de `RF-07` referencia este ADR. `RF_v1.md` no se modifica.

## Consecuencias

- ✅ Validación completa y errores precisos antes de guardar.
- ✅ Sirve para cualquier fuente que se pueda convertir al formato, no solo PDF.
- ⚠️ El docente no puede subir un PDF: necesita generar el JSON con el skill o a mano.
- ⚠️ El criterio de aceptación de `RF-07` se cumple sobre las preguntas del archivo generado: la fidelidad con
  el material original la revisa el docente.
- ⚠️ El formato queda duplicado en el esquema y en el servidor; lo controla el test del punto 3.

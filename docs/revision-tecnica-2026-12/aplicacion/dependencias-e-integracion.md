# Aplicación — Dependencias e integración entre contextos

> Commit `78b9179`, 2026-12-08.

## Conclusión

**La dirección de las dependencias está bien resuelta y la hace cumplir el CI** (12 contratos de
`import-linter`, todos cumplidos; sin ciclos). Lo que falla es lo que ningún contrato puede ver:
**borrar algo que otro contexto está usando**. No hay claves foráneas entre contextos y el proveedor
no siempre pregunta antes (`APP-DI-01`, `02`).

## Matriz de dependencias

Importaciones leídas del código. Fila: quién depende. Columna: de quién.

| ↓ depende de → | Actividad Evaluativa | Banco | Identidad | Notificaciones |
|---|---|---|---|---|
| **Analytics** | datos y entidades (`ADR-026`, `ADR-032`) | `publico` (materias) y ORM de preguntas | `publico` | — |
| **Actividad Evaluativa** | | `publico` | `publico` | `publico` |
| **Banco** | | | `publico` | — |
| **Identidad** | invertida | invertida | | `publico` |
| **Notificaciones** | — | — | invertida | |

«Invertida»: el consumidor declara el puerto en `frameworks/conexiones.py` y `src/composicion/` lo
registra (`ADR-033`). Orden: `analytics → actividad_evaluativa → banco_preguntas → identidad →
notificaciones`.

## Patrones de integración

| Patrón | Relaciones | Evaluación |
|---|---|---|
| Customer-Supplier por `publico.py` | 10 (una de ellas con ACL) | Bien: tipos propios y primitivos, un adaptador por puerto |
| ACL | Actividad Evaluativa → Banco, preguntas | Bien: corrección y errores no se filtran |
| Conformist por datos y modelo | Analytics → Actividad Evaluativa y Banco | Decisión aceptada (`ADR-026`), con el costo de `ANA-SO-01`: reglas copiadas |
| Inversión con composición | 3 | Bien: sin ciclos y un solo lugar donde mirar |

Todas las llamadas son en proceso y usan la sesión del request. Las únicas que salen de la aplicación
son los correos, que se envían dentro del request (`NOT-DI-02`, `03`; `IDE-DI-11`).

## Referencias que cruzan contextos

| Quién guarda la referencia | A qué | ¿El proveedor pregunta antes de borrar o cambiar? |
|---|---|---|
| Actividad Evaluativa | preguntas | La baja no (`ACT-DI-03`); la edición tampoco (`BAN-DI-01`) |
| Actividad Evaluativa | comisiones | No (`APP-DI-01`) |
| Actividad Evaluativa | estudiantes | Solo por evaluaciones de período abierto (`APP-DI-02`) |
| Banco e Identidad | materias | Sí: con preguntas o comisiones, la baja es lógica |
| Identidad (comisión) | trabajo en curso antes de cerrar | Sí (`US-MF-04a`) |

## Hallazgos

| Id | Clase | Hallazgo | Cómo se verificó |
|---|---|---|---|
| `APP-DI-01` | **Mayor** | Borrar una comisión sin estudiantes deja sus actividades y sesiones apuntando a algo que no existe | Reproducido |
| `APP-DI-02` | **Mayor** | Se borra definitivamente a un estudiante que solo participó en vivo | Reproducido |

### APP-DI-01 — Comisión borrada con actividades y sesiones

`eliminar_comision.py` borra si no hay estudiantes; no consulta actividades ni sesiones.

```
borrar la comisión (con una actividad y una sesión en espera): 204
la actividad sigue en la lista y apunta a la comisión borrada
la sesión en vivo: 403 para su docente
```

Una actividad restringida solo a esa comisión no la ve ningún estudiante, y las comisiones de una
actividad no se pueden cambiar. Con la comisión obligatoria (`ACT-PR-01`) quedaría sin nadie que la
rinda.

### APP-DI-02 — Estudiante de sesiones en vivo borrado definitivamente

La regla es: con datos asociados, baja lógica; sin datos, borrado. Para un estudiante solo se miran las
evaluaciones de período abierto (`estudiante_tiene_evaluaciones`).

```
baja de un estudiante que participó en una sesión en vivo: 204, la fila se borra
ranking de esa sesión, después: «Estudiante sin nombre»
```

No se puede deshacer salvo restaurando un respaldo.

Reproducción: [`aplicacion.py.txt`](../corridas/2026-12-08-78b9179/reproducciones/aplicacion.py.txt).

## Contraste con el mapa de contexto

Corregido [`20-context-map-integrations.md`](../../architecture/20-context-map-integrations.md)
(`APP-DOC-02`): faltaba la relación de Analytics con las materias de Banco y no decía que Analytics usa
entidades de Actividad Evaluativa.

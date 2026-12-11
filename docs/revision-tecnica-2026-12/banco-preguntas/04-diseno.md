# Banco de Preguntas — Revisión de arquitectura y diseño detallado

> Commit `78b9179`, 2026-12-08. Leídos entidades, casos de uso, repositorios, rutas, importadores y
> `publico.py`; presenters, controllers y el guion de carga inicial solo en parte. «Reproducido»
> significa: ejecutado contra la API en proceso y una base descartable
> ([guion](../corridas/2026-12-08-78b9179/reproducciones/banco.py.txt)).

## Conclusión

**La estructura es buena; el problema está en lo que pasa con una pregunta después de usarla.**
Editar una pregunta ya respondida cambia lo que el estudiante ve como su respuesta (**1 crítica**,
reproducida). Hay además 3 mayores y 5 menores.

## Decisiones, una por una

| Tema | Evaluación |
|---|---|
| Límites del contexto | Claros: materias, bancos y preguntas. La comisión queda en Identidad (`ADR-034`) |
| Dominio | `MetadatosPregunta` y las reglas de respuesta (`US-12.3.3`) están bien resueltos. `Materia` casi no tiene reglas |
| Vida de una pregunta | La baja es lógica y preserva el historial (INV-BP-04). La edición modifica la misma fila y lo rompe (`BAN-DI-01`) |
| Casos de uso | Cortos y de una sola acción. La autorización está copiada (`BAN-DI-04`) |
| Importación | Bien separada: lectura en el borde, análisis en el dominio, todo o nada por la unidad de trabajo |
| Puertos y adaptadores | Correctos. Hacia afuera publica `publico.py` (`ADR-033`) |

## Crítica

### BAN-DI-01 — Editar una pregunta reescribe las evaluaciones que ya la usaron

Actividad Evaluativa guarda de cada respuesta el índice elegido y si fue correcta
(`registrar_respuesta.py`). El enunciado y las opciones los vuelve a leer del banco cada vez
(`publico.py`, `contenido` y `detalle_de_correccion`). `editar_pregunta` modifica la pregunta en el
lugar.

- **Reproducido:** el estudiante eligió «París» (índice 0) y quedó correcta. El docente reordenó las
  opciones. La revisión muestra que eligió **«Roma»** y que está **correcta**.
- **Visto en el código:** si la edición ocurre con la evaluación abierta, el índice que envía el
  estudiante corresponde al orden anterior y se corrige contra el nuevo. En vivo pasa lo mismo, y
  el histograma mezcla las dos versiones.
- **Visto en el código:** la pantalla de edición permite quitar y reescribir opciones sin avisar que
  la pregunta ya se usó.
- Si el docente corrige una respuesta mal marcada, las respuestas ya dadas conservan la nota vieja y
  la revisión muestra la correcta nueva.

## Mayores

### BAN-DI-02 — Editar un verdadero/falso sin la respuesta la cambia a «Falso»

`editar_pregunta.py:56` hace `bool(respuesta_correcta)`: si no viene, `None` pasa a `False`.
**Reproducido:** la pregunta tenía «Verdadero», se editó solo el texto y respondió `200` con
`respuesta_correcta: false`. La pantalla actual manda el dato; el defecto está en la API.

### BAN-DI-03 — Dar de baja una materia no impide seguir usándola

**Reproducido:** sobre una materia deshabilitada se pudo cargar una pregunta, crear una actividad y
crear una comisión (las tres, `201`). La baja solo la saca de los listados. Ningún documento dice
qué se puede hacer con una materia dada de baja.

### BAN-DI-04 — La autorización por materia está copiada

Existe `VerificarAutorizacionMateriaService`, pero solo lo usa `editar_pregunta`. Cargar (los dos
tipos), eliminar, filtrar y previsualizar repiten la comprobación a mano. Además, todos omiten la
verificación si `docente_id` llega vacío: hoy las rutas siempre lo mandan.

## Menores

- **BAN-DI-05:** hay dos formatos JSON de preguntas (API y carga inicial) con validaciones propias.
  La carga inicial admite opciones de 2000 caracteres y la API, 500. Visto en el código.
- **BAN-DI-06:** se admiten dos materias que solo difieren en mayúsculas, un nombre o un enunciado
  en blanco y opciones repetidas. Reproducido.
- **BAN-DI-07:** pedir una página con un número enorme produce un error 500. Reproducido.
- **BAN-DI-08:** para contar preguntas se leen todas, y `listar_materias` lo hace materia por
  materia. Con el tamaño previsto no se nota.
- **BAN-DI-09:** `assert` para datos inexistentes (`listar_materias`, `eliminar_pregunta`,
  `pregunta_repository.actualizar`), `datetime.now` en la entidad y eventos de dominio que se
  devuelven y se descartan.

## Verificado sin problemas

Ocho altas simultáneas de la misma materia dieron una `201` y siete `409` (reproducido).

## Decisiones que conviene revisar

**Cómo conservar lo que el estudiante vio** (`BAN-DI-01`). Opciones:

| Opción | Dónde cambia | A favor | En contra |
|---|---|---|---|
| Editar crea una versión nueva y deja la anterior inactiva | Solo Banco | Las evaluaciones siguen apuntando a la fila que usaron | Cambia el id; la tasa de error se separa por versión |
| Guardar enunciado y opciones al iniciar la evaluación | Actividad Evaluativa | El historial no depende del banco | Eventos más grandes y los ya guardados no tienen la copia |
| Impedir cambiar las opciones de una pregunta usada | Banco, consultando a Actividad Evaluativa | Mínimo | El docente no puede corregir un error |

Recomiendo la primera. Requiere un ADR.

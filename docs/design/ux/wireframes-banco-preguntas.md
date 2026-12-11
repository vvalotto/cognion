# BC Banco de Preguntas — Wireframes: Carga y Filtrado

> Estado documental: **vigente — aprobado por Víctor en el comentario de cierre del Issue
> [#39](https://github.com/vvalotto/cognion/issues/39) (US-2.0.2, Iteración 0, Incremento 2,
> cerrado 2026-07-31). Incremento 2 completo y validado (`BL-003`) — actualizado 2026-09-16
> durante la revisión documental transversal del Incremento 5-ADJ (ver §5, nota que quedaba
> "pendiente de formalizar" y ya estaba resuelta).**
> **Actualizado 2026-10-26 (Iteración 8 del Incremento 8, hallazgo #6 de la UAT de `v0.9.0`):
> Unidad temática y Tema pasan a ser dependientes — regla común en §2.3.1, que reutilizan
> "Nueva actividad", "Nueva sesión en vivo" y los formularios de carga y edición.**
> Usado como input de las specs US-IEDD de la Iteración 1 (`docs/specs/inc2/US-2.1.x`).
>
> Fuente: `docs/rf/RF_v1.md` (RF-04, RF-05, RF-06), `docs/design/domain/BC-banco-preguntas-modelo.md`
> (comandos `CrearMateria`, `CrearBanco`, `CargarPreguntaOpcionMultiple`,
> `CargarPreguntaVerdaderoFalso`, `EditarPregunta`, `EliminarPregunta`, query `FiltrarBanco`).
>
> Prototipo: `docs/design/ux/prototipos/banco-preguntas-carga-filtrado.html` — navegable,
> 8 pantallas.

---

## 1. Identidad visual

Misma paleta y tipografía que `docs/design/ux/wireframes-identidad.md` §1 (azul institucional
`#1D75B5`, verde de acento `#53AA74`, tipografía Roboto) — continuidad visual entre BCs, sin
redefinir marca. Se agrega un tono de advertencia (`#B5791D` sobre fondo `#FDF5E8`) para
mensajes informativos de riesgo medio (ej. confirmación de eliminación), distinto del rojo
destructivo ya usado en Identidad.

---

## 2. Pantallas

### 2.1 Materias (`#materias`)

**Actor:** Docente autenticado.
**Query implícita:** listado de `Materia` con su `Banco` asociado.

| Elemento | Detalle |
|---|---|
| Contenido | Grilla de tarjetas, una por materia (nombre + cantidad de preguntas activas) |
| Acción | Cada tarjeta navega al banco de esa materia (`#banco`) |
| Acción secundaria | Tarjeta "Nueva materia" (borde punteado) navega a `#nueva-materia` |

### 2.2 Nueva materia (`#nueva-materia`)

**Comando:** `CrearMateria(nombre)`, seguido internamente de `CrearBanco(materia_id)` (1:1,
automático — sin pantalla propia para crear el banco, no hay decisión que tomar en ese paso).

| Elemento | Detalle |
|---|---|
| Campos | Nombre de la materia |
| Validación | Nombre único (INV-BP-00) — mensaje de error si ya existe, no modelado como pantalla propia (mismo criterio de simplicidad que errores de registro en Identidad) |
| Acción primaria | "Crear materia" — vuelve al listado de materias |
| Acción secundaria | "Cancelar" |

### 2.3 Banco — listado y filtro (`#banco`)

**Query:** `FiltrarBanco(materia_id, unidad?, tema?, dificultad?, importancia?, pagina?, tamanio_pagina?)`.

| Elemento | Detalle |
|---|---|
| Contexto | Breadcrumb con la materia seleccionada; contador de preguntas activas |
| Filtros | Unidad temática, tema, dificultad, importancia — todos combinables, todos opcionales (`Todas`/`Todos` por defecto). **Unidad temática y Tema son selects dependientes** (§2.3.1) |
| Tabla | Columnas: texto de la pregunta (truncado), tipo (tag), unidad/tema, dificultad (tag por color), importancia (tag por color), acciones |
| Acciones por fila | "Editar" (`#editar-pregunta`), "Eliminar" (`#eliminar-pregunta`) |
| Acción primaria | "+ Nueva pregunta" → `#nueva-pregunta-tipo` |
| Acción secundaria (`US-MF-01`) | "Importar desde JSON" → §2.9 |
| Solo preguntas activas | Preguntas dadas de baja (INV-BP-04) no aparecen en esta tabla |
| Paginación (`US-ADJ-03`) | Debajo de la tabla: números de página + "Anterior"/"Siguiente", mismo lenguaje visual que el resto de los controles (bordes/radios de `US-ADJ-01`). Tamaño de página fijo (20), ordenado por fecha de creación. Cambiar cualquier filtro vuelve a la página 1. Si el banco tiene 20 preguntas o menos, los controles no se muestran (o se muestran deshabilitados). |

#### 2.3.1 Regla común Unidad temática → Tema

Hallazgo #6 de la UAT de `v0.9.0`: con un banco real (340 preguntas, 10 unidades, 17 temas) el Tema
ofrecía **todos** los temas del banco aunque se hubiera elegido una unidad. El prototipo aprobado
mostraba el Tema como select con "Todos"; la `US-ADJ-02` lo había cambiado a un cuadro de texto con
sugerencias independientes. Esta regla lo vuelve a un select y lo hace depender de la unidad.

Las opciones salen de las **preguntas activas del banco** (no de un catálogo).

| Situación | Unidad temática | Tema |
|---|---|---|
| Unidad en "Todas" | Lista de todas las unidades del banco | "Todos" + **todos** los temas del banco, sin repetir y ordenados |
| Unidad elegida | La elegida | "Todos" + **solo los temas de esa unidad** |
| Se cambia la unidad y el tema elegido no pertenece a la nueva | — | El Tema **vuelve a "Todos"** (no queda un valor que ya no se ofrece) |
| Se elige un tema con la unidad en "Todas" | Sigue en "Todas" | El tema elegido filtra; no fuerza ninguna unidad |
| "Limpiar filtros" | Vuelve a "Todas" | Vuelve a "Todos" |

**Dónde aplica**

| Pantalla | Control | Particularidad |
|---|---|---|
| Banco — filtros (§2.3) | Dos selects con "Todas"/"Todos" | Cambiar cualquiera vuelve a la página 1 |
| Nueva actividad (`wireframes-actividad-evaluativa.md` §2.2) | Dos selects opcionales con "Todas"/"Todos" = sin restricción | Debajo se muestra cuántas preguntas activas cumplen la combinación |
| Nueva sesión en vivo (`wireframes-actividad-evaluativa-en-vivo.md` §2.1) | Dos selects opcionales | Igual que Nueva actividad |
| Nueva pregunta y Editar pregunta (§2.5, §2.6, §2.7) | **Combobox** (se escribe o se elige) | No hay "Todos": son campos obligatorios y debe poder crearse una unidad o un tema nuevo. Las sugerencias del Tema son **solo las de la unidad escrita o elegida**; si la unidad es nueva, el Tema no tiene sugerencias |

### 2.4 Nueva pregunta — elegir tipo (`#nueva-pregunta-tipo`)

**Decisión previa a `CargarPreguntaOpcionMultiple`/`CargarPreguntaVerdaderoFalso`** — tipos
diferenciados (§4 de `BC-banco-preguntas-modelo.md`), sin formulario único.

| Elemento | Detalle |
|---|---|
| Contenido | Dos tarjetas seleccionables: "Opción múltiple" y "Verdadero/Falso" |
| Aclaración | El tipo no se puede cambiar después de creada la pregunta — dicho explícitamente en el subtítulo |

### 2.5 Nueva pregunta — Opción múltiple (`#nueva-pregunta-om`)

**Comando:** `CargarPreguntaOpcionMultiple(banco_id, texto, opciones, unidad, tema, dificultad, importancia)`.

| Elemento | Detalle |
|---|---|
| Campos | Texto (textarea), lista de opciones (texto + radio "es correcta"), botón "+ Agregar opción", unidad temática y tema (combobox dependientes, §2.3.1), dificultad (select Alto/Medio/Bajo), importancia (select Alto/Medio/Bajo) |
| Validación de opciones | Mínimo 2 opciones, exactamente una marcada como correcta (INV-BP-02, INV-BP-03) — validación de cliente antes de enviar, la regla de negocio la aplica el backend |
| Cada opción | Puede quitarse individualmente (✕), salvo que baje de 2 |
| Acción primaria | "Guardar pregunta" — vuelve al banco filtrado |
| Acción secundaria | "Cancelar" |

### 2.6 Nueva pregunta — Verdadero/Falso (`#nueva-pregunta-vf`)

**Comando:** `CargarPreguntaVerdaderoFalso(banco_id, texto, respuesta_correcta, unidad, tema, dificultad, importancia)`.

| Elemento | Detalle |
|---|---|
| Campos | Texto (textarea), selector Verdadero/Falso (dos botones tipo radio, mutuamente excluyentes), mismos metadatos que 2.5 |
| Sin | Lista de opciones — reemplazada por el selector fijo de dos valores (`respuesta_correcta: bool`) |
| Acción primaria | "Guardar pregunta" — vuelve al banco filtrado |

### 2.7 Editar pregunta (`#editar-pregunta`)

**Comando:** `EditarPregunta(pregunta_id, ...)`.

| Elemento | Detalle |
|---|---|
| Formulario | Mismo formulario que la carga (2.5 u 2.6), según el tipo concreto de la pregunta editada, prellenado con sus valores actuales; Unidad temática y Tema como combobox dependientes (§2.3.1) |
| Sin | Selector de tipo — el tipo no se puede cambiar una vez creada la pregunta (mismo criterio que 2.4) |
| Acción primaria | "Guardar cambios" |

### 2.8 Eliminar pregunta — confirmación (`#eliminar-pregunta`)

**Comando:** `EliminarPregunta(pregunta_id)` — baja lógica (INV-BP-04).

| Elemento | Detalle |
|---|---|
| Mensaje | Aclara explícitamente que es baja lógica: la pregunta deja de estar disponible para el banco y nuevas sesiones, pero las sesiones pasadas que ya la usaron no se ven afectadas |
| Contexto | Muestra el texto de la pregunta a eliminar, para confirmar que es la correcta antes de actuar |
| Acción primaria | "Sí, eliminar" (destructivo) |
| Acción secundaria | "Cancelar" |

### 2.9 Importar preguntas desde JSON (`US-MF-01`)

> Estado de esta sección: **vigente** — aprobada por Víctor el 2026-12-05.
> Prototipo aprobado por Víctor el 2026-12-05:
> `docs/design/ux/prototipos/banco-preguntas-importar-json.html`.
> Decisiones y formato del archivo: `docs/plans/mejoras-v1.2.0/plan.md` §4.1.

Se entra desde el banco de una materia, que es la materia de destino. La usan los mismos perfiles, con la
misma autorización, que la carga manual. Nada se guarda hasta confirmar; salir de la pantalla descarta la
vista previa.

| Estado | Cuándo | Contenido | Acciones |
|---|---|---|---|
| Elegir archivo | Al entrar | Materia de destino, selector de archivo `.json`, límite de 200 preguntas, mención del skill que lo genera y enlace "Ver el formato", que descarga un archivo de ejemplo | "Elegir archivo…", "Cancelar" |
| Validando | Archivo elegido | Indicador de espera | — |
| Archivo rechazado | No es un JSON válido, `version` falta o no es `1`, no trae preguntas o trae más de 200 | Nombre del archivo y un solo motivo | "Subir otro archivo", "Cancelar" |
| Con errores | Una o más preguntas no cumplen las reglas | Totales y tabla con número de pregunta (posición en el archivo, desde 1), enunciado, campo y problema; todos los errores a la vez. No hay forma de confirmar | "Subir otro archivo", "Cancelar" |
| Vista previa | Sin errores y con al menos una pregunta nueva | Ver abajo | "Importar N preguntas", "Descartar" |
| Todas duplicadas | Sin errores y ninguna nueva | Aviso y lista desplegable de las duplicadas | "Volver al banco", "Subir otro archivo" |
| Importado | Confirmación correcta | Cuántas se agregaron, cuántas se omitieron y total activo del banco | "Volver al banco", "Importar otro archivo" |
| Falla al validar o importar | Error de red o del servidor | Mensaje; no se importa nada | Reintentar o cancelar |

**Vista previa, de arriba hacia abajo**

1. Materia de destino, destacada.
2. Contadores: se importan, duplicadas que se omiten, errores (0).
3. Aviso de unidades y temas nuevos, solo si los hay: lista los pares unidad › tema que ninguna pregunta
   activa del banco usa. No bloquea.
4. Preguntas que se importan, en el orden del archivo, cada una desplegable: enunciado, tipo, unidad, tema,
   dificultad, importancia y, al desplegar, las opciones con la correcta marcada. La primera aparece
   abierta. La marca "nuevo" señala la unidad o el tema nuevo.
5. Duplicadas, solo si las hay: número, enunciado y motivo ("Ya está en el banco" o "Repite la pregunta N
   del archivo").

Al confirmar, el servidor vuelve a validar. Si entretanto cambió el banco, el estado "Importado" informa lo
que realmente se agregó y se omitió.

En pantallas angostas las tablas scrollean horizontalmente (§3).

### 2.10 Pregunta en uso: baja y edición rechazadas (`US-RT-01`)

> Estado de esta sección: **vigente** — aprobada por Víctor el 2026-12-09.
> Prototipo aprobado por Víctor el 2026-12-09:
> `docs/design/ux/prototipos/banco-pregunta-en-uso.html`. Spec: `docs/specs/correctiva-rt/US-RT-01.md`.

Completa §2.7 y §2.8. Las pantallas de edición y de baja no cambian mientras la operación se acepta: solo se
agregan estos estados de rechazo. El texto de cada aviso lo arma el servidor; la pantalla lo muestra tal cual.

| Estado | Cuándo | Contenido | Acciones |
|---|---|---|---|
| Baja rechazada: actividad | La actividad que todavía puede iniciarse quedaría con menos preguntas de las que sortea | Aviso de error «No se puede eliminar esta pregunta» con el nombre de la actividad y la cuenta («sortea 5, quedarían 4»); ayuda: agregar otra pregunta al tema o cerrar la actividad. Se mantiene el texto de la pregunta. Si la necesitan varias, nombra todas | "Volver al banco" (sin «Sí, eliminar») |
| Baja rechazada: sesión en vivo | La pregunta está en una sesión en vivo en espera o en curso | Mismo aviso, que identifica la sesión por su fecha de creación (no tienen nombre); ayuda: esperar a que termine o cancelarla | "Volver al banco" |
| Edición rechazada: unidad o tema | Cambiar la unidad o el tema deja a una actividad sin preguntas suficientes | Aviso de error arriba del formulario, que conserva lo escrito, con el campo del tema marcado; ayuda: dejar unidad y tema como estaban o agregar otra pregunta primero | "Guardar cambios", "Cancelar" |
| Edición sobre una pregunta ya modificada | Dos ediciones de la misma pregunta a la vez, o la pregunta ya estaba dada de baja (`409`) | Aviso de advertencia «Esta pregunta ya fue modificada» que reemplaza al formulario | "Volver al banco" |

Guardar una edición sigue volviendo al listado; la pregunta ocupa el mismo lugar.

---

## 3. Responsive

RNF Usabilidad, escenario 1 (PC, tablet, smartphone; browsers vigentes). La grilla de materias
y la tabla de preguntas usan layout fluido (`grid-template-columns: repeat(auto-fill/auto-fit,
minmax(...))`); por debajo de 560px la tabla del banco scrollea horizontalmente en vez de
comprimir columnas (prioriza legibilidad del texto de la pregunta sobre compactar la tabla). Los
formularios de carga/edición usan una columna en mobile (los pares unidad/tema y
dificultad/importancia pasan de 2 columnas a 1).

No aplica el escenario 2 de RNF Usabilidad (legibilidad en proyección de aula) — es específico
de las pantallas de sesión en vivo (Incremento 6), no de estas pantallas de gestión del banco.

---

## 4. Fuera de alcance de este wireframe

- Uso de las preguntas en sesiones (selección aleatoria, presentación al estudiante) —
  Incremento 3, BC Sesiones.
- Gestión de cuentas por Administrador (RF-03) — Iteración 2 de este mismo incremento, BC
  Identidad.
- Importación desde PDF (RF-07) — reemplazada por la importación desde JSON (§2.9).
- Pantalla dedicada para el error de nombre de materia duplicado — se resuelve como validación
  inline en `#nueva-materia`, sin pantalla propia (mismo criterio de simplicidad que otros
  errores de formulario en Identidad).
- Un tercer tipo de pregunta — el modelo lo permite (RF-05), pero no hay wireframe hasta que
  exista un RF concreto que lo pida.

---

## 5. Próximo paso

Prototipo y spec completos, validados por Víctor en sesión de trabajo (2026-07-31). **Resuelto
2026-09-16:** el Issue de GitHub sí se formalizó (`US-2.0.2`, Issue
[#39](https://github.com/vvalotto/cognion/issues/39), cerrado 2026-07-31) — esta nota había
quedado desactualizada, apuntando a un pendiente que ya no existía. Sin próximo paso pendiente
sobre este documento.

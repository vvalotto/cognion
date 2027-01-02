# BC Trabajos prácticos — Modelo de Dominio (Event Storming)

> Estado documental: **vigente — aprobado por Víctor** (2026-12-31, Incremento 14, Iteración 0).
> El nombre del contexto es provisorio: lo confirma el ADR del paso 4 de la Iteración 0.
>
> Alcance: `RF-27` a `RF-34` de [`RF_v1.md`](../../rf/RF_v1.md). Atributos de calidad:
> [`inc14-trabajos-practicos-atributos-calidad.md`](../../rf/inc14-trabajos-practicos-atributos-calidad.md).

**Diagramas del event storming**, en PDF (hay un PNG con el mismo nombre):
[panorama](BC-trabajos-practicos-modelo-event-storming-0-panorama.pdf) ·
[1. definir el trabajo](BC-trabajos-practicos-modelo-event-storming-1-definir-el-trabajo.pdf) ·
[2. grupos y reparto](BC-trabajos-practicos-modelo-event-storming-2-grupos-y-reparto.pdf) ·
[3. evaluar una entrega](BC-trabajos-practicos-modelo-event-storming-3-evaluar-una-entrega.pdf) ·
[4. entrega final](BC-trabajos-practicos-modelo-event-storming-4-entrega-final.pdf)

---

## 1. Actores y lenguaje

| Actor | Rol en el BC |
|---|---|
| Docente | Define el trabajo, arma y reparte los grupos, evalúa, cierra y reabre. Siempre un docente de la comisión |
| Estudiante | Solo consulta: las notas de su grupo y su nota final |
| Sistema | Calcula las notas |

| Término | Significado |
|---|---|
| Trabajo práctico (TP) | Lo que un grupo hace durante la cursada: varias entregas y una entrega final |
| Entrega | Una presentación del TP, con su rúbrica |
| Rúbrica | Lista de criterios de una entrega; todos pesan igual |
| Valor | Insuficiente (4), Alcanzado (7) o Superado (10) |
| Confirmar | Un docente da por terminada **su** evaluación |
| Cerrar | Un docente del grupo da por buena la nota del **grupo**; recién ahí la ven los estudiantes |
| Anular una entrega | Deja de contar en una comisión, sin borrar lo evaluado |
| Entrega final | Oral individual (1 a 10) y material del grupo (un valor) |

---

## 2. Línea de tiempo

🟦 comando · 🟧 evento · 🟪 política

```
1. DEFINIR     🟦 DefinirTrabajoPractico ─ 🟧 TrabajoPracticoDefinido
               🟦 DefinirEntrega (×N)    ─ 🟧 EntregaDefinida
               🟦 AplicarAComision       ─ 🟧 TrabajoPracticoAplicado
2. AGRUPAR     🟦 ArmarGrupo             ─ 🟧 GrupoArmado
               🟦 AsignarDocentes        ─ 🟧 DocentesAsignados
3. EVALUAR     🟦 MarcarCriterio (×N)    ─ 🟧 CriterioMarcado
 (por grupo    🟦 ConfirmarEvaluacion    ─ 🟧 EvaluacionConfirmada ─ 🟪 con cada confirmación
  y entrega)   🟦 CalcularNota           ─ 🟧 NotaCalculada (provisoria)
               🟦 CerrarEntrega          ─ 🟧 EntregaCerrada ─ el grupo ve su nota
4. FINAL       🟦 CargarNotaOral / 🟦 EvaluarMaterial ─ 🟪 cuando está todo
               🟦 CalcularNotaFinal      ─ 🟧 NotaFinalCalculada
               🟦 CerrarNotaFinal        ─ 🟧 NotaFinalCerrada ─ cada estudiante ve su nota final
```

---

## 3. Comandos → Eventos

| Comando | Actor | Aggregate | Evento | Se rechaza si |
|---|---|---|---|---|
| `DefinirTrabajoPractico` | Docente | `TrabajoPractico` | `TrabajoPracticoDefinido` | Los pesos no suman 100 % |
| `DefinirEntrega` | Docente | `TrabajoPractico` | `EntregaDefinida` | La rúbrica no tiene criterios, o ya quedó fija |
| `AplicarAComision` | Docente | `TrabajoPractico` | `TrabajoPracticoAplicado` | La comisión es de otra materia o está cerrada |
| `CopiarTrabajoPractico` | Docente | `TrabajoPractico` (nuevo) | `TrabajoPracticoCopiado` | — |
| `AnularEntrega` | Docente | `TrabajoPractico` | `EntregaAnulada` | El TP no está aplicado a esa comisión |
| `ArmarGrupo` | Docente | `Grupo` | `GrupoArmado` | Alguno no está inscripto, ya tiene grupo en ese TP, o ya hay evaluaciones |
| `AsignarDocentes` | Docente | `Grupo` | `DocentesAsignados` | Alguno no es docente de la comisión |
| `CambiarDocentes` | Docente | `Grupo` | `DocentesCambiados` | Ídem; vale para una entrega puntual |
| `CambiarDeGrupo` | Docente | `Grupo` (los dos) | `EstudianteCambiado` | El estudiante no está en ningún grupo del TP |
| `MarcarCriterio` | Docente | `EvaluacionDeEntrega` | `CriterioMarcado` | No le toca ese grupo, o la entrega está cerrada o anulada |
| `ConfirmarEvaluacion` | Docente | `EvaluacionDeEntrega` | `EvaluacionConfirmada` | Quedan criterios sin marcar |
| `CalcularNota` | Sistema | `EvaluacionDeEntrega` | `NotaCalculada` | — |
| `CerrarEntrega` | Docente del grupo | `EvaluacionDeEntrega` | `EntregaCerrada` | No confirmó ningún docente |
| `ReabrirEntrega` | Docente del grupo | `EvaluacionDeEntrega` | `EntregaReabierta` | No está cerrada |
| `CorregirEvaluacion` | Docente | `EvaluacionDeEntrega` | `EvaluacionCorregida` | La entrega está cerrada, o la evaluación es de otro docente |
| `CargarNotaOral` | Docente | `EvaluacionFinal` | `NotaOralCargada` | La nota no está entre 1 y 10 |
| `MarcarAusenteAlOral` | Docente | `EvaluacionFinal` | `AusenciaAlOralMarcada` | La nota final está cerrada |
| `EvaluarMaterial` | Docente | `EvaluacionFinal` | `MaterialEvaluado` | La nota final está cerrada |
| `CalcularNotaFinal` | Sistema | `EvaluacionFinal` | `NotaFinalCalculada` | Falta un componente (queda pendiente) |
| `CerrarNotaFinal` | Docente del grupo | `EvaluacionFinal` | `NotaFinalCerrada` | Hay integrantes con la nota pendiente |
| `ReabrirNotaFinal` | Docente del grupo | `EvaluacionFinal` | `NotaFinalReabierta` | No está cerrada |

Con la comisión cerrada en Identidad se rechazan todos: el TP queda solo para consultar.

`ReabrirNotaFinal` está en el diagrama como la regla «se reabre y se corrige igual que una entrega».

**Políticas**

| Cuando ocurre | Entonces |
|---|---|
| `EvaluacionConfirmada` o `EvaluacionCorregida` | `CalcularNota`, con los docentes que ya confirmaron |
| La primera `EvaluacionConfirmada` de una entrega, en cualquier comisión | La rúbrica de esa entrega queda fija para todas |
| `EntregaCerrada`, `NotaOralCargada` o `MaterialEvaluado`, y ya está todo | `CalcularNotaFinal` |
| `AusenciaAlOralMarcada` | La nota final de ese estudiante queda en Insuficiente |
| Identidad da de baja una inscripción | El estudiante deja de figurar en su grupo, sin comando ni evento: integra el grupo quien figura en él **y** tiene la inscripción activa. Si vuelve a la comisión, vuelve a su grupo (`ADR-044`; en los diagramas figura como `RetirarDelGrupo`) |

---

## 4. Aggregates

Son cuatro. Cada uno se guarda entero en una transacción y se refiere a los demás por su identificador.
Dibujo completo: [PDF](BC-trabajos-practicos-modelo-diagramas.pdf) · [PNG](BC-trabajos-practicos-modelo-diagramas.png).

### `TrabajoPractico`

```
TrabajoPractico
├── materia_id, nombre
├── pesos: entregas 70 / oral 20 / material 10
├── entregas (en orden)
│   ├── nombre, consigna
│   ├── rúbrica: criterios (texto)
│   └── rúbrica fija: sí / no
└── aplicaciones (una por comisión)
    ├── comision_id
    └── entregas anuladas
```

- **INV-TP-01:** los pesos suman 100 %.
- **INV-TP-02:** toda entrega tiene una rúbrica con al menos un criterio.
- **INV-TP-03:** la rúbrica es la misma para todas las comisiones, y no cambia una vez fija.
- **INV-TP-04:** se pueden agregar entregas durante la cursada. Quitar una es anularla, y afecta a una sola comisión.

### `Grupo`

```
Grupo
├── trabajo_practico_id, comision_id, nombre
├── integrantes (estudiante_id)
├── docentes asignados (docente_id)
└── cambios por entrega: entrega_id → docentes
```

- **INV-TP-05:** un estudiante está en un solo grupo por TP. Un grupo no puede comprobarlo solo: lo asegura una restricción
  única en la base.
- **INV-TP-06:** con evaluaciones confirmadas en la comisión no se suman estudiantes nuevos; solo se cambian de grupo.
- **INV-TP-07:** los docentes de una entrega son los del grupo, salvo que esa entrega tenga un cambio.

### `EvaluacionDeEntrega`

Una por grupo y entrega.

```
EvaluacionDeEntrega
├── grupo_id, entrega_id
├── estado: en curso / cerrada / reabierta
├── evaluaciones (una por docente)
│   ├── docente_id, confirmada: sí / no
│   ├── valores: criterio_id → Insuficiente / Alcanzado / Superado
│   └── observación (opcional, solo para docentes)
├── nota (provisoria hasta el cierre)
├── integrantes al cerrar
└── historial: qué, quién, cuándo
```

- **INV-TP-08:** nadie confirma con criterios sin marcar.
- **INV-TP-09:** cada docente modifica solo su evaluación, y ve las ajenas recién después de confirmar la suya.
- **INV-TP-10:** se cierra solo con al menos una evaluación confirmada; las no confirmadas no cuentan.
- **INV-TP-11:** cerrada, no se modifica. Reabierta, el grupo la ve «En revisión», sin nota.
- **INV-TP-12:** al cerrar queda registrado quiénes integraban el grupo. La nota es de ellos, aunque después cambien de grupo
  o dejen la materia, e incluye a quien faltó a la presentación. Por entrega, a un estudiante le cuenta una sola nota: la
  primera que se cerró.

**Por qué un solo agregado y no uno por docente:** la nota, el cierre y «no se corrige una entrega cerrada» dependen de todas
las evaluaciones juntas. El costo es que dos docentes que marcan a la vez escriben sobre lo mismo. Son dos o tres personas y
cada toque es una escritura muy corta, así que alcanza con que la base las ordene; hay que probarlo con toques simultáneos.

### `EvaluacionFinal`

Una por grupo.

```
EvaluacionFinal
├── grupo_id
├── estado: en curso / cerrada / reabierta
├── material: valor (uno para el grupo)
├── por estudiante
│   ├── notas orales: docente_id → 1 a 10
│   ├── ausente al oral: sí / no
│   └── nota final
└── historial: qué, quién, cuándo
```

- **INV-TP-13:** la nota final está pendiente mientras falte el oral, el material o una entrega sin cerrar. Las anuladas no
  se esperan ni cuentan.
- **INV-TP-14:** un ausente al oral tiene nota final 4 (Insuficiente), sin importar las entregas ni el material.
- **INV-TP-15:** cada estudiante ve su nota final recién al cierre, y nunca el oral de un compañero.

### Cálculo (servicio de dominio, sin estado)

| Nota | Cómo se calcula |
|---|---|
| De un docente | Promedio de sus criterios |
| De una entrega | Promedio de las notas de los docentes que confirmaron |
| Oral | Promedio de las notas que le pusieron al estudiante |
| Final | 70 % promedio de sus entregas + 20 % oral + 10 % material |

Se redondea a entero solo al final, y ,5 sube. El nivel se decide antes de redondear: menos de 5,5, Insuficiente; desde 5,5,
Alcanzado; desde 8,5, Superado. Se calcula con decimales exactos, no con punto flotante, para que un 5,5 no caiga del lado
equivocado.

---

## 5. Relación con otros contextos

| Necesita | De | Sentido |
|---|---|---|
| Materias | Banco de Preguntas (`publico.py`) | Normal |
| Comisiones, si están cerradas, docentes e inscriptos | Identidad (`publico.py`) | Normal |
| Saber quién sigue inscripto | Identidad (`publico.py`), al leer | Normal |
| No borrar cuentas ni comisiones con trabajos prácticos | Identidad pregunta | **Al revés** |
| No borrar materias con trabajos prácticos | Banco de Preguntas pregunta | **Al revés** |

Las dos últimas van contra el orden de `ADR-033`: quien pregunta declara el puerto y `src/composicion/` lo conecta. Lo que
falta evaluar al cerrar una comisión lo consulta la pantalla de cierre. Todo esto lo decide
[`ADR-044`](../../adr/ADR-044-contexto-trabajos-practicos.md).

**Consultas que ofrece:** trabajos de la materia, estudiantes sin grupo, grupos que me faltan evaluar, detalle por docente,
resumen de la comisión (también en PDF) y las notas del estudiante. Lo que cada uno no puede ver se filtra en el servidor.

---

## 6. Puntos calientes — resueltos con Víctor (2026-12-31)

| # | Pregunta | Decisión |
|---|---|---|
| 1 | ¿Cambian las entregas con la cursada empezada? | Sí, por imprevistos. Se anulan en una sola comisión y lo evaluado se conserva. La rúbrica es común a todas |
| 2 | Cambio de grupo, baja e ingreso tarde | Conserva la nota que tuvo en cada grupo. Quien deja la materia sale del grupo con sus notas. No se ingresa tarde |
| 3 | Falta a la presentación de una entrega | Recibe la nota del grupo |
| 4 | Cerrar sin ninguna evaluación confirmada | No se puede |
| 5 | Qué ve el grupo con la entrega reabierta | «En revisión», sin nota |
| 6 | Falta al oral final | Nota final Insuficiente, sin importar el resto |
| 7 | Quién publica la nota final | Un docente del grupo la revisa y la cierra |
| 8 | Cerrar la comisión con algo sin evaluar | Se puede, con aviso. Después queda solo para consultar |

También se acordó calcular la nota **con cada confirmación** y no recién cuando confirmaron todos, porque se puede cerrar
aunque falte un docente.

---

## 7. Definiciones al aprobar el modelo (Víctor, 2026-12-31)

1. **Ausente al oral:** su nota final lleva el número 4, el valor de Insuficiente en la escala.
2. **Cambio de grupo con los grupos en distinta entrega:** cuenta una sola nota por entrega, la primera que se cerró para ese
   estudiante. Si le falta alguna, se promedian las que tiene.

El nombre del contexto, las conexiones (§5) y cómo se guarda el historial los decide
[`ADR-044`](../../adr/ADR-044-contexto-trabajos-practicos.md).

---

## 8. Reglas agregadas al especificar (Víctor, 2027-01-01)

Salieron al escribir las [especificaciones](../../specs/inc14/); los números son los del
[plan](../../plans/inc14/inc14-trabajos-practicos-plan.md). Los diagramas del event storming no las incluyen.

- **INV-TP-16** (D1): una comisión tiene un solo trabajo práctico. Lo asegura una restricción única en la base.
- **INV-TP-17** (D2): una entrega anulada no se reactiva en esta versión.
- **INV-TP-18** (D4): la evaluación de un docente que ya no está asignado se conserva, pero no cuenta mientras la entrega no esté
  cerrada. Al cerrar queda registrado qué docentes contaron, y eso ya no cambia.
- **INV-TP-19** (D5): no se reabre una entrega que le cuenta a un estudiante con la nota final cerrada. Primero se reabre la final.
- **INV-TP-20** (D6): con una nota final cerrada no se cambian los pesos ni se agregan entregas a ese trabajo, no se anulan
  entregas en esa comisión y no se cambia de grupo a nadie desde o hacia ese grupo.
- **D3:** comando nuevo `SumarEstudiantes`, del agregado `Grupo`, con el evento `EstudiantesSumados`. Se rechaza en los mismos casos que
  `ArmarGrupo`.
- **D7:** quien dejó la comisión no ve sus notas en Cognión. Se conservan y las ven los docentes.

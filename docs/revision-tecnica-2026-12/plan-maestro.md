# Plan maestro — Revisión técnica por Bounded Context

> Fecha: 2026-12-08 · Commit de partida: `78b9179` (`develop`) · Estado: **aprobado el 2026-12-08**; ajustado tras el piloto y con la verificación SOLID
> Origen: audio de Víctor del 2026-12-08 y acuerdos de la conversación del mismo día.

## 1. Objetivo

Revisar las decisiones de arquitectura y de diseño detallado de cada Bounded Context, apoyándose
en tres herramientas de calidad y en la documentación existente, y terminar con un plan de
resolución de las no conformidades.

## 2. Alcance

| Unidad | Código | Módulos | Líneas |
|---|---|---|---|
| Notificaciones | `src/notificaciones/` | 16 | 439 |
| Identidad | `src/identidad/` | 117 | 7.173 |
| Banco de Preguntas | `src/banco_preguntas/` | 70 | 4.457 |
| Actividad Evaluativa | `src/actividad_evaluativa/` | 129 | 10.864 |
| Analytics | `src/analytics/` | 66 | 5.058 |
| Transversal | `src/shared/`, `src/composicion/`, `src/app.py`, `src/servidor.py`, `src/settings.py` | — | — |
| Aplicación | dependencias entre contextos, patrones de integración, C4 de contexto y contenedores, despliegue | — | — |

Fuera de alcance: `frontend/` (las tres herramientas analizan Python) y `tests/`.

## 3. Reglas de la revisión

1. **Un solo commit medido.** DesignReviewer y ArchitectAnalyst corren sobre todo `src/` y el
   resultado se reparte por unidad, para que vean el sistema completo. CodeGuard analiza archivo
   por archivo y es lento: corre por unidad, al empezar cada iteración.
2. **No se toca `src/` durante la revisión.** Las correcciones de código van al plan de resolución.
   Si aparece un defecto que no puede esperar, se avisa y se trata aparte.
3. **La documentación se corrige donde está** (`docs/architecture/`, `docs/design/domain/`). La
   carpeta de revisión registra las diferencias y enlaza.
4. **El código y los tests mandan** sobre cualquier diagrama.
5. **Un hallazgo, un identificador:** `<unidad>-<origen>-NN`, con origen `CG`, `DR`, `AA`, `DI`
   (diseño), `SO` (SOLID) o `DOC`. Ejemplo: `IDE-DR-03`. Prefijos: `NOT`, `IDE`, `BAN`, `ACT`, `ANA`, `TRA`, `APP`.

## 4. Clasificación de hallazgos

La severidad que informa la herramienta se anota, pero **no decide la prioridad**: se asigna una
clase propia después de mirar el código.

| Clase | Criterio | Qué se hace |
|---|---|---|
| **Crítica** | Defecto real, riesgo de seguridad o de datos, o regla de arquitectura o de dominio violada | Entra primero al plan |
| **Mayor** | Debilidad de diseño con un costo concreto que se puede describir | Entra al plan |
| **Menor** | Estilo o mejora sin consecuencia visible | Se lista; se agrupa por tipo |
| **Descartada** | Falso positivo o decisión ya aceptada | Se lista con el motivo y el ADR, si lo hay |

## 5. Etapa 0 — Preparación (una sola vez)

1. Correr las herramientas desde la raíz y guardar la salida en `corridas/<fecha>-<commit>/`, con
   las versiones de cada herramienta y de las que invoca CodeGuard (`pylint`, `flake8`, `bandit`,
   `mypy`, etc.). Usar las de `.venv`, anteponiéndolas al `PATH`:

   ```bash
   PATH=".venv/bin:$PATH" codeguard -c pyproject.toml -a full -f json src > codeguard.json
   ```

   ```bash
   .venv/bin/designreviewer -c pyproject.toml --no-ai -f json src > designreviewer.json
   ```

   ```bash
   .venv/bin/architectanalyst -c pyproject.toml -f json src > architectanalyst.json
   ```

2. Antes de ArchitectAnalyst, generar `coverage.json` contra una base descartable cuyo nombre
   termine en `_test` (los tests de integración y BDD vacían la base):

   ```bash
   DATABASE_URL=<base descartable _test> .venv/bin/pytest --cov=src --cov-report=json
   ```

   ArchitectAnalyst escribe además su historial en `quality/reports/architectanalyst/history.db`.

3. Verificar por separado, porque completan o corrigen a las herramientas:
   - `uv run mypy src/` — el chequeo de tipos de CodeGuard puede quedar mudo por timeout
     (`software_limpio#70`).
   - `uv run lint-imports` — es lo que hace cumplir capas y contextos; ArchitectAnalyst no
     detecta violaciones (`software_limpio#77`).

4. Escribir el guion que reparte cada JSON por unidad y módulo, y **comprobar que la suma por
   unidad coincide con el total** de la herramienta.
5. Tomar como formato de los siete artefactos los de `notificaciones/`, una vez revisados.

**Salida:** `corridas/`.

## 6. Ciclo por unidad (se repite)

### Paso 1 — `01-codeguard.md`
Tabla por módulo Python con cada chequeo: PEP 8, pylint, complejidad ciclomática,
mantenibilidad, tipos, seguridad, imports, código muerto y ortografía. Resumen por chequeo. Los
módulos sin observaciones se cuentan, no se listan.

### Paso 2 — `02-designreviewer.md`
Todos los hallazgos, por analizador y por módulo, con valor medido, umbral y clase propia.

### Paso 3 — `03-architectanalyst.md`
Métricas de Martin (Ca, Ce, I, A, D), ciclos, cohesión, tamaño de paquetes y cobertura. Cada
alarma se contrasta con el código: se conocen falsos positivos (`Ca=Ce=0`, `software_limpio#77`).

### Paso 4 — `04-diseno.md`
Revisión que las herramientas no hacen. Preguntas fijas:

| Tema | Pregunta |
|---|---|
| Límites | ¿La responsabilidad del contexto es clara? ¿Hay algo que pertenezca a otro? |
| Capas | ¿Cada capa hace lo suyo? ¿Hay reglas de negocio fuera de `entities/`? |
| Dominio | ¿Los agregados protegen sus invariantes? ¿Value objects o primitivos? |
| Casos de uso | ¿Una responsabilidad cada uno? ¿Hay duplicación? |
| Puertos y adaptadores | ¿Los puertos expresan lo que necesita el dominio? |
| Persistencia y transacciones | ¿Se respeta la unidad de trabajo (`ADR-028`) o el event store? |
| Errores y presentación | ¿Se cumplen `ADR-029` y `ADR-031`? |
| Decisiones | ¿Qué ADR le aplican? ¿Siguen siendo válidos? ¿Hay decisiones sin registrar? |
| Pruebas | ¿Qué parte del comportamiento no está cubierta? |

Cada observación cita `archivo:línea`. Se parte de la revisión de noviembre
(`docs/revision-diseno-2026-11/`) para no repetir lo ya resuelto y decir qué quedó pendiente.

### Paso 4b — `04b-solid.md`
Un veredicto por principio, con `archivo:línea`.

| Principio | Qué se verifica | Cómo |
|---|---|---|
| **S** — Responsabilidad única | ¿Cuántos motivos de cambio tiene cada clase? | Lectura; LCOM y tamaño como pistas |
| **O** — Abierto/cerrado | Ante un cambio probable, ¿cuántos archivos existentes se modifican? | 2 o 3 cambios realistas seguidos en el código; el historial de git como evidencia |
| **L** — Sustitución | ¿Cada implementación de un puerto cumple su contrato (retornos, excepciones, filtros)? | Comparar puerto, adaptadores y dobles de test |
| **I** — Segregación de interfaces | ¿Qué métodos de cada puerto usa cada consumidor? | Búsqueda de usos |
| **D** — Inversión de dependencias | ¿Se depende de abstracciones? ¿Dónde se crean las clases concretas? | `import-linter` y búsqueda de instanciaciones |

Un incumplimiento es **Mayor** solo si tiene un costo concreto: SOLID aplicado al pie de la letra
lleva a abstracciones que nadie necesita. Si repite un hallazgo anterior, se referencia.

### Paso 5 — `05-documentacion.md`
Cada artefacto se compara con el código y se marca **vigente**, **corregido**, **faltante** o
**no aplica** (con motivo).

| Artefacto | Dónde está |
|---|---|
| C4 componentes | `docs/architecture/10` a `14-componentes-*.md` |
| Diagramas por contexto | `docs/architecture/bc/` (se regeneran con `scripts/diagramas_bc.py`) |
| Modelo de dominio | `docs/design/domain/BC-<bc>-modelo.md` y `-diagramas.html` |
| Event storming | `docs/design/domain/BC-<bc>-modelo-event-storming.html` |
| Vista Clean Architecture | componentes del contexto; si no muestra las cuatro capas, se agrega ahí |
| Modelo de datos (entidad-relación) | `docs/architecture/24a`, `24b`, `24c`; para Notificaciones y Analytics, comprobar si tienen tablas propias |

### Paso 6 — `06-plan-resolucion.md`
Los hallazgos Críticos y Mayores agrupados en cambios que se puedan probar juntos, con esfuerzo,
riesgo, dependencias y vía: US-IEDD si toca `src/`, cambio directo si es solo documentación.

### Cierre de la unidad
- [ ] Los siete artefactos existen y ningún hallazgo quedó sin clase.
- [ ] La documentación corregida está en su lugar y enlazada.
- [ ] `README.md` de la revisión actualizado.
- [ ] **Víctor revisó la unidad antes de pasar a la siguiente.**

## 7. Orden de trabajo

| Iteración | Unidad | Motivo |
|---|---|---|
| 1 | Notificaciones | La más chica: sirve de piloto para ajustar plantillas y criterios |
| 2 | Identidad | Proveedor de los demás |
| 3 | Banco de Preguntas | Depende de Identidad y Notificaciones |
| 4 | Actividad Evaluativa | El contexto core y el más grande |
| 5 | Analytics | Consumidor de todos |
| 6 | Transversal | Se juzga mejor sabiendo cómo lo usa cada contexto |
| 7 | Aplicación | Cierre |

Después de la iteración 1 se revisa este plan antes de seguir.

## 8. Cierre — Aplicación completa

1. `aplicacion/dependencias-e-integracion.md`: matriz de dependencias entre contextos, un patrón de
   integración por relación (con su adaptador), dirección permitida, `publico.py`,
   `src/composicion/` y contratos de `import-linter`. Contraste con
   `docs/architecture/20-context-map-integrations.md`.
2. `aplicacion/c4-y-despliegue.md`: estado de `01-system-context.md`, `02-container-view.md` y
   `60-deployment-view.md`.
3. `aplicacion/resumen-y-plan-consolidado.md`: hallazgos de las siete iteraciones, patrones que se
   repiten y plan único priorizado.

## 9. Criterio de terminado

- Cada unidad con sus artefactos y la aplicación con los tres suyos.
- Todo hallazgo clasificado; toda descartada con motivo.
- Plan consolidado aprobado por Víctor.

La **ejecución** de las correcciones no forma parte de este plan.

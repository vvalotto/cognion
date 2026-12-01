# ADR-033 — Cada contexto publica una interfaz y las dependencias tienen un orden

**Estado:** Aceptado (Víctor, 2026-12-01)
**Fecha:** 2026-12-01
**Origen:** hallazgos `AC-01`, `AC-02` e `IM-07` de la revisión de diseño; Iteración 4 del Incremento 12. Completa `ADR-006` y no cambia la excepción de `ADR-026`.

---

## Contexto

Los contextos se hablan por puertos del consumidor, implementados en `frameworks/adapters/`. Del lado del proveedor no hay frontera: los adaptadores crean repositorios SQL, llaman casos de uso y usan entidades del otro contexto, así que cambiar cualquiera de ellos rompe a un consumidor que el proveedor no conoce. Además no hay orden: Identidad depende de contextos que dependen de ella.

Comprobado el 2026-12-01 con un contrato de capas entre contextos (`import-linter`) en el orden de abajo: lo incumplen **tres** adaptadores.

## Opciones consideradas

**Dónde publica un contexto**

- **A. Un módulo `src/<bc>/publico.py`** (paquete si crece) con consultas y operaciones propias. Un solo lugar que mirar y que verificar.
- **B. Publicar los casos de uso existentes.** Sin código nuevo, pero expone entidades y obliga al consumidor a armar repositorios.
- **C. Puertos del proveedor en `shared/`.** Lleva vocabulario de un contexto al núcleo común, que `ADR-017`/`019` reservan para lo transversal.

**Orden entre contextos**

- **A. Analytics → Actividad Evaluativa → Banco → Identidad → Notificaciones** (cada uno solo usa los de su derecha). Tres dependencias a invertir.
- **B. Dejar Identidad al final**, sin depender de nadie. Más limpio para Identidad, pero invierte también el envío del email de recuperación y deja a Notificaciones, que es genérico, dependiendo de ella igual.
- **C. Sin orden**, solo la interfaz pública. Resuelve `AC-01` y deja `AC-02`.

**Cómo se resuelve una dependencia al revés**

- **A. El consumidor declara el puerto y lo conecta un módulo de composición fuera de los contextos** (`src/composicion/`), que registra la implementación al armar la aplicación.
- **B. `app.dependency_overrides` de FastAPI.** Sin código propio, pero es el mecanismo que usan los tests para reemplazar dependencias.
- **C. Pasar los datos como parámetro** desde quien llama. Sirve para casos sueltos; en Identidad la consulta nace adentro de sus propios endpoints.

## Decisión

Opción A en las tres.

1. **Interfaz pública:** cada contexto proveedor tiene `src/<bc>/publico.py`. Recibe la sesión de base, arma por dentro lo que necesite y expone **solo tipos propios** (`dataclass` congelados y primitivos) y errores propios; nunca entidades, repositorios ni modelos ORM. Un dato que no existe se devuelve como tal y el consumidor decide qué hacer.
2. **Consumidores:** un adaptador solo puede importar `src.<otro>.publico`, y **recibe** la interfaz ya armada en lugar de construir repositorios (`IM-07`). Los puertos del consumidor no cambian.
3. **Orden:** `analytics` → `actividad_evaluativa` → `banco_preguntas` → `identidad` → `notificaciones`.
4. **Las tres dependencias al revés** se conectan desde `src/composicion/`, el único código que puede importar la interfaz de cualquier contexto:

| Hoy | El puerto se queda en | Lo implementa la composición con |
|---|---|---|
| Identidad → Banco (nombre y lista de materias) | Identidad | `banco_preguntas.publico` |
| Identidad → Actividad Evaluativa (¿el estudiante tiene evaluaciones?) | Identidad | `actividad_evaluativa.publico` |
| Notificaciones → Identidad (comisiones y destinatarios) | Notificaciones | `identidad.publico` |

El contexto declara en su `frameworks/` qué implementación necesita; usarla sin haberla registrado da un error que lo dice, al arrancar o en el test.

5. **Analytics:** sus lecturas de datos de Actividad Evaluativa y Banco siguen como las acepta `ADR-026` (modelos, entidades y event store). Lo que pide a Identidad pasa por `identidad.publico`.

## Justificación

La interfaz pública pone la frontera donde falta, del lado del proveedor, sin tocar los puertos ni los casos de uso del consumidor. El orden propuesto es el que menos hay que invertir y respeta que Identidad y Notificaciones son genéricos. La composición fuera de los contextos deja las tres conexiones a la vista en un solo lugar.

## Impacto en Configuración

- `pyproject.toml` (`[tool.importlinter]`): contrato de capas entre contextos; el de aislamiento pasa de aceptar cualquier import desde `adapters/` a aceptar solo `publico`, con las excepciones de `ADR-026`.
- Un test que verifica que las firmas de `publico` no exponen tipos de `entities/`.
- `scripts/diagramas_bc.py`: su tabla de cruces entre contextos se actualiza con cada migración, o falla la publicación de los diagramas.
- `CLAUDE.md` (regla de imports entre contextos) y `docs/architecture/` (mapa de contexto).

## Consecuencias

- ✅ Cambiar un repositorio, un caso de uso o una entidad de un contexto ya no rompe a otro mientras su `publico` se mantenga.
- ✅ Hay un orden que el CI hace cumplir, y los adaptadores se pueden probar sin base.
- ⚠️ Más código de traducción: tipos que repiten datos que ya existen en las entidades.
- ⚠️ La composición suma una indirección: para saber quién contesta un puerto invertido hay que mirar `src/composicion/`.
- ⚠️ Analytics sigue acoplado a los datos de Actividad Evaluativa y Banco; es la excepción aceptada.

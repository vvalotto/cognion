# Banco de Preguntas — ArchitectAnalyst

> `quality-agents` 0.4.0, corrida sobre todo `src/`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`architectanalyst.json`](../corridas/2026-12-08-78b9179/architectanalyst.json).

## Conclusión

**1 crítica y 2 advertencias, las tres descartadas.** La cobertura mostró un hueco real
(`BAN-AA-04`, abajo). No informa ciclos. Las capas las hace cumplir `import-linter`.

## Hallazgos

| Id | Qué informa | Clase | Motivo |
|---|---|---|---|
| BAN-AA-01 | Distancia D = 0,97, «Zone of Pain», con Ca = 0 y Ce = 0 | Descartada | La herramienta no cuenta las dependencias (`software_limpio#77`) |
| BAN-AA-02 | Cohesión relacional H = 0,01 | Descartada | Mismo defecto: informa 0 relaciones internas |
| BAN-AA-03 | God Package: 117 clases (umbral 20) | Descartada | Cuenta el contexto entero como un solo paquete |

## Métricas contadas a mano (por módulo, sin librerías)

| Métrica | Valor |
|---|---|
| Ca (módulos de afuera que dependen) | 7 (actividad_evaluativa: 2, analytics: 2, app: 1, composicion: 2) |
| Ce (módulos de afuera de los que depende) | 9 |
| I = Ce / (Ca + Ce) | 0,56 |
| A (dato de la herramienta) | 0,03 |
| D = \|A + I − 1\| | 0,41 |

D supera el umbral de 0,3: es un proveedor con mayoría de clases concretas. Se mitiga con
`publico.py`; la excepción es Analytics, que lee su modelo ORM (`ADR-026`).

## Cobertura

Detalle de `coverage.json` (suite completa sobre una base descartable; mide líneas ejecutadas).

| Capa | Líneas | Sin ejecutar | Cobertura |
|---|---|---|---|
| `entities` | 433 | 5 | 98,8 % |
| `use_cases` | 375 | 29 | 92,3 % |
| `interface_adapters` | 383 | 7 | 98,2 % |
| `frameworks` | 625 | 25 | 96,0 % |
| **Total del contexto** | 1899 | 66 | 96,5 % |

| Id | Qué se ve | Clase | Motivo |
|---|---|---|---|
| BAN-AA-04 | Ningún test ejecuta `editar_materia`, `activar_materia` ni `eliminar_materia`, ni la actualización y el borrado del repositorio de materias | Mayor | Son operaciones que cambian datos; una de ellas borra la materia y su banco. Es el mismo hueco que `IDE-AA-04` |

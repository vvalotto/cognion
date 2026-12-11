# Analytics — ArchitectAnalyst

> `quality-agents` 0.4.0, corrida sobre todo `src/`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`architectanalyst.json`](../corridas/2026-12-08-78b9179/architectanalyst.json).

## Conclusión

**1 crítica y 2 advertencias, las tres descartadas.** La cobertura es alta en las cuatro capas. No informa ciclos. Las capas las hace cumplir `import-linter`.

## Hallazgos

| Id | Qué informa | Clase | Motivo |
|---|---|---|---|
| ANA-AA-01 | Distancia D = 0,92, «Zone of Pain», con Ca = 0 y Ce = 0 | Descartada | La herramienta no cuenta las dependencias (`software_limpio#77`) |
| ANA-AA-02 | Cohesión relacional H = 0,00 | Descartada | Mismo defecto: informa 0 relaciones internas |
| ANA-AA-03 | God Package: 131 clases (umbral 20) | Descartada | Cuenta el contexto entero como un solo paquete |

## Métricas contadas a mano (por módulo, sin librerías)

| Métrica | Valor |
|---|---|
| Ca (módulos de afuera que dependen) | 1 (app: 1) |
| Ce (módulos de afuera de los que depende) | 22 |
| I = Ce / (Ca + Ce) | 0,96 |
| A (dato de la herramienta) | 0,08 |
| D = \|A + I − 1\| | 0,04 |

Nadie depende de Analytics: está al final del orden entre contextos (`ADR-033`). Su acoplamiento es
de salida, incluida la lectura directa de datos de otros contextos que acepta `ADR-026`. D queda dentro del umbral de 0,3.

## Cobertura

Detalle de `coverage.json` (suite completa sobre una base descartable; mide líneas ejecutadas).

| Capa | Líneas | Sin ejecutar | Cobertura |
|---|---|---|---|
| `entities` | 368 | 0 | 100,0 % |
| `use_cases` | 515 | 0 | 100,0 % |
| `interface_adapters` | 255 | 0 | 100,0 % |
| `frameworks` | 734 | 27 | 96,3 % |
| **Total del contexto** | 1872 | 27 | 98,6 % |

El defecto crítico de [`04-diseno.md`](04-diseno.md) pasa igual: ningún test cierra una comisión con una
actividad todavía no abierta.

# Actividad Evaluativa — ArchitectAnalyst

> `quality-agents` 0.4.0, corrida sobre todo `src/`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`architectanalyst.json`](../corridas/2026-12-08-78b9179/architectanalyst.json).

## Conclusión

**1 crítica y 2 advertencias, las tres descartadas.** La cobertura es alta en las cuatro capas. No informa ciclos. Las capas las hace cumplir `import-linter`.

## Hallazgos

| Id | Qué informa | Clase | Motivo |
|---|---|---|---|
| ACT-AA-01 | Distancia D = 0,93, «Zone of Pain», con Ca = 0 y Ce = 0 | Descartada | La herramienta no cuenta las dependencias (`software_limpio#77`) |
| ACT-AA-02 | Cohesión relacional H = 0,00 | Descartada | Mismo defecto: informa 0 relaciones internas |
| ACT-AA-03 | God Package: 238 clases (umbral 20) | Descartada | Cuenta el contexto entero como un solo paquete |

## Métricas contadas a mano (por módulo, sin librerías)

| Métrica | Valor |
|---|---|
| Ca (módulos de afuera que dependen) | 5 (analytics: 2, app: 1, composicion: 2) |
| Ce (módulos de afuera de los que depende) | 16 |
| I = Ce / (Ca + Ce) | 0,76 |
| A (dato de la herramienta) | 0,07 |
| D = \|A + I − 1\| | 0,17 |

D queda dentro del umbral de 0,3. Los demás contextos entran por `publico.py`, salvo
Analytics, que lee su modelo ORM (`ADR-026`).

## Cobertura

Detalle de `coverage.json` (suite completa sobre una base descartable; mide líneas ejecutadas).

| Capa | Líneas | Sin ejecutar | Cobertura |
|---|---|---|---|
| `entities` | 1297 | 0 | 100,0 % |
| `use_cases` | 1235 | 14 | 98,9 % |
| `interface_adapters` | 463 | 0 | 100,0 % |
| `frameworks` | 1042 | 34 | 96,7 % |
| **Total del contexto** | 4061 | 50 | 98,8 % |

Es el contexto mejor cubierto, y aun así los tres defectos críticos de
[`04-diseno.md`](04-diseno.md) pasan: la cobertura dice qué líneas se ejecutan, no qué casos faltan.

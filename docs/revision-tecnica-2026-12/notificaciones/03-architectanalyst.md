# Notificaciones — ArchitectAnalyst

> `quality-agents` 0.4.0, corrida sobre todo `src/`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`architectanalyst.json`](../corridas/2026-12-08-78b9179/architectanalyst.json).

## Conclusión

**1 crítica y 1 advertencia, las dos descartadas.** No informa ciclos ni violaciones de capas; esto
último lo garantiza `import-linter` (12 contratos cumplidos), porque la herramienta no las detecta.

## Hallazgos

| Id | Qué informa | Clase | Motivo |
|---|---|---|---|
| NOT-AA-01 | Distancia D = 0,78, «Zone of Pain» (A = 0,22; I = 0; **Ca = 0, Ce = 0**) | Descartada | La herramienta no cuenta las dependencias (`software_limpio#77`). Contadas a mano da D ≈ 0,35 (ver abajo) |
| NOT-AA-02 | Cohesión relacional H = 0,11 (9 tipos sin relaciones internas) | Descartada | Mismo defecto: los casos de uso sí usan los puertos del paquete |

## Métricas contadas a mano

| Métrica | Valor | De dónde sale |
|---|---|---|
| Ca (módulos de afuera que dependen) | 4 | `composicion/conectar`, `composicion/adaptadores`, el adaptador de Actividad Evaluativa y el de Identidad |
| Ce (módulos de afuera de los que depende) | 3 | `shared/frameworks/`: `conexiones`, `smtp`, `db` (sin contar librerías) |
| I = Ce / (Ca + Ce) | 0,43 | |
| A (abstracción) | 0,22 | Dato de la herramienta |
| D = \|A + I − 1\| | 0,35 | Apenas sobre el umbral de 0,3: un paquete chico y concreto, sin consecuencia visible |

## Abstracción por módulo

| Módulo | A |
|---|---|
| `entities/ports/canal_envio_port` | 1,00 |
| `entities/ports/comision_consulta_port` | 0,50 |
| `publico`, `smtp_canal_envio` y los tres casos de uso | 0,00 |

## Cobertura

ArchitectAnalyst solo informa el total de la aplicación (97,5 %). El detalle sale de `coverage.json`:
suite completa sobre una base descartable, 3450 tests aprobados y 4 salteados. Mide líneas ejecutadas.

| Capa | Líneas | Sin ejecutar | Cobertura |
|---|---|---|---|
| `entities` | 20 | 0 | 100 % |
| `use_cases` | 71 | 0 | 100 % |
| `frameworks` | 21 | 10 | 52,4 % |
| **Total del contexto** (incluye `publico.py`) | 138 | 10 | **92,8 %** |

Las 10 líneas son todo `frameworks/dependencies.py`, que no usa nadie (`NOT-CG-01`).

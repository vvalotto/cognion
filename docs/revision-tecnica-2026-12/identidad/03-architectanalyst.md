# Identidad — ArchitectAnalyst

> `quality-agents` 0.4.0, corrida sobre todo `src/`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`architectanalyst.json`](../corridas/2026-12-08-78b9179/architectanalyst.json).

## Conclusión

**1 crítica y 2 advertencias, las tres descartadas.** La cobertura mostró un hueco real
(`IDE-AA-04`, abajo). No informa ciclos. Las capas las hace cumplir
`import-linter` (12 contratos cumplidos).

## Hallazgos

| Id | Qué informa | Clase | Motivo |
|---|---|---|---|
| IDE-AA-01 | Distancia D = 0.94, «Zone of Pain», con Ca = 0 y Ce = 0 | Descartada | La herramienta no cuenta las dependencias (`software_limpio#77`) |
| IDE-AA-02 | Cohesión relacional H = 0,01 | Descartada | Mismo defecto: informa 0 relaciones internas entre 197 tipos |
| IDE-AA-03 | God Package: 197 clases (umbral 20) | Descartada | Cuenta el contexto entero como un solo paquete; adentro está dividido en capas |

## Métricas contadas a mano (por módulo, sin librerías)

| Métrica | Valor |
|---|---|
| Ca (módulos de afuera que dependen) | 8 (actividad_evaluativa: 2, analytics: 2, app: 1, banco_preguntas: 1, composicion: 2) |
| Ce (módulos de afuera de los que depende) | 14 |
| I = Ce / (Ca + Ce) | 0,64 |
| A (dato de la herramienta) | 0,06 |
| D = \|A + I − 1\| | 0,30 |

D queda justo en el umbral de 0,3: Identidad es un proveedor con mayoría de clases concretas
(entidades, errores, tipos de salida). Se mitiga con `publico.py`: los demás contextos no dependen
de sus clases internas.

## Cobertura

ArchitectAnalyst solo informa el total de la aplicación (97,5 %). El detalle sale de `coverage.json`:
suite completa sobre una base descartable, 3450 tests aprobados y 4 salteados. Mide líneas ejecutadas.

| Capa | Líneas | Sin ejecutar | Cobertura |
|---|---|---|---|
| `entities` | 661 | 4 | 99,4 % |
| `use_cases` | 788 | 44 | 94,4 % |
| `interface_adapters` | 368 | 7 | 98,1 % |
| `frameworks` | 1069 | 63 | 94,1 % |
| **Total del contexto** | 2990 | 136 | **95,5 %** |

| Id | Qué se ve | Clase | Motivo |
|---|---|---|---|
| IDE-AA-04 | Ningún test ejecuta cinco casos de uso: `editar_cuenta`, `activar_cuenta`, `editar_comision`, `activar_comision` y `eliminar_comision` | Mayor | Los tests de los controllers los construyen pero no los llaman. Son operaciones de administración que cambian datos, y en `eliminar_comision` está el error 500 de `IDE-DI-05`. El total del contexto lo tapa |

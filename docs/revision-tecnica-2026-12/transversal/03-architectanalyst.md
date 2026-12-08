# Transversal — ArchitectAnalyst

> `quality-agents` 0.4.0, corrida sobre todo `src/`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`architectanalyst.json`](../corridas/2026-12-08-78b9179/architectanalyst.json).

## Conclusión

**4 críticas y 5 advertencias, las nueve descartadas.** No informa ciclos. La cobertura es alta.

## Hallazgos

| Id | Qué informa | Clase | Motivo |
|---|---|---|---|
| TRA-AA-01 a 04 | Distancia D entre 0,91 y 1,00, «Zone of Pain», en `shared`, `composicion`, `servidor` y `settings`, todos con Ca = 0 y Ce = 0 | Descartada | La herramienta no cuenta las dependencias (`software_limpio#77`) |
| TRA-AA-05 a 08 | Cohesión relacional H baja en los mismos cuatro | Descartada | Mismo defecto: informa 0 relaciones internas |
| TRA-AA-09 | God Package: `shared` tiene 23 clases (umbral 20) | Descartada | Cuenta las cuatro capas de `shared` como un solo paquete |

## Dependencias contadas a mano

| Qué | Valor |
|---|---|
| Módulos de los contextos que importan lo transversal | 91 (Actividad Evaluativa 39, Identidad 32, Banco 9, Analytics 8, Notificaciones 3) |
| Módulos de los contextos que importa `app.py` | routers y armado de la aplicación (25 importaciones) |
| Módulos de los contextos que importa `composicion/` | 8 |
| Importaciones de `shared` hacia un contexto | 0 |

La dirección es la declarada: los contextos dependen de `shared`; solo la raíz de composición y
`app.py` dependen de los contextos.

## Cobertura

Detalle de `coverage.json` (suite completa sobre una base descartable; mide líneas ejecutadas).

| Parte | Líneas | Sin ejecutar | Cobertura |
|---|---|---|---|
| `shared/entities` | 65 | 0 | 100,0 % |
| `shared/interface_adapters` | 28 | 0 | 100,0 % |
| `shared/frameworks` | 283 | 2 | 99,3 % |
| `composicion` | 48 | 1 | 97,9 % |
| `app.py`, `servidor.py`, `settings.py` | 234 | 4 | 98,3 % |
| **Total** | 658 | 7 | 98,9 % |

Sin ejecutar: la captura de errores del ciclo del verificador (`app.py`), un retorno de un adaptador de
`composicion` y dos ramas defensivas del manejador de errores.

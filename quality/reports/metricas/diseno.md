# Métricas de diseño

> Generado por `scripts/metricas_de_diseno.py`. No editar a mano.

Backend (`src/`). El detalle es de `BL-025`; las instantáneas están en `diseno/`. Es un informe: lo que bloquea son los gates (DesignReviewer, su trinquete e `import-linter`).

## Evolución

| Baseline | Archivos | SLOC | CC media | CC máx. | MI mín. | CBO máx. | WMC máx. | D' media | Ciclos entre módulos | Ciclos entre contextos | Violaciones de capas | Tests/código |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BL-018 | 351 | 14860 | 1,86 | 14 | 40,8 | 12 | 24 | 0,47 | 0 | 1 | 0 | 3,55 |
| BL-019 | 366 | 15438 | 1,77 | 14 | 40,8 | 12 | 25 | 0,46 | 0 | 0 | 0 | 3,68 |
| BL-020 | 432 | 18660 | 1,83 | 14 | 40,8 | 12 | 25 | 0,45 | 0 | 0 | 0 | 3,33 |
| BL-021 | 440 | 19176 | 1,83 | 14 | 40,8 | 12 | 25 | 0,46 | 0 | 0 | 0 | 3,42 |
| BL-022 | 440 | 19260 | 1,82 | 14 | 40,8 | 12 | 25 | 0,46 | 0 | 0 | 0 | 3,49 |
| BL-023 | 444 | 19369 | 1,79 | 10 | 40,8 | 12 | 25 | 0,45 | 0 | 0 | 0 | 3,56 |
| BL-024 | 463 | 19938 | 1,8 | 10 | 40,8 | 12 | 25 | 0,46 | 0 | 0 | 0 | 3,48 |
| BL-025 | 579 | 25906 | 1,77 | 10 | 38,1 | 12 | 25 | 0,45 | 0 | 0 | 0 | 2,94 |

## Advertencias de DesignReviewer

La baja de `BL-018` a `BL-019` incluye un cambio de umbrales (`IQ-02`: método largo de 20 a 40 líneas y Demeter de 1 a 2): no es toda mejora del código.

| Baseline | Bloqueantes | Total | Cada 100 archivos | ConcreteDependency | DataClumps | FanOut | FatInterface | FeatureEnvy | LCOM | LawOfDemeter | LongMethod | LongParameterList | PrimitiveObsession |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BL-010 | 0 | 215 | 83,3 | 0 | 14 | 0 | 0 | 15 | 6 | 52 | 94 | 17 | 17 |
| BL-012 | 0 | 334 | 110,2 | 0 | 29 | 0 | 0 | 23 | 6 | 86 | 145 | 22 | 23 |
| BL-013 | 0 | 362 | 114,9 | 0 | 30 | 2 | 0 | 24 | 7 | 97 | 155 | 23 | 24 |
| BL-014 | 0 | 362 | 114,9 | 0 | 30 | 2 | 0 | 24 | 7 | 97 | 155 | 23 | 24 |
| BL-015 | 0 | 377 | 114,9 | 0 | 31 | 2 | 0 | 25 | 9 | 103 | 160 | 23 | 24 |
| BL-016 | 0 | 377 | 114,6 | 0 | 31 | 2 | 0 | 25 | 9 | 103 | 160 | 23 | 24 |
| BL-018 | 0 | 346 | 98,6 | 0 | 29 | 3 | 0 | 25 | 10 | 101 | 124 | 26 | 28 |
| BL-019 | 0 | 166 | 45,4 | 0 | 31 | 3 | 0 | 17 | 13 | 0 | 12 | 35 | 55 |
| BL-020 | 0 | 165 | 38,2 | 0 | 31 | 3 | 0 | 17 | 13 | 0 | 12 | 35 | 54 |
| BL-021 | 0 | 164 | 37,3 | 0 | 31 | 3 | 0 | 17 | 13 | 0 | 11 | 35 | 54 |
| BL-022 | 0 | 161 | 36,6 | 0 | 31 | 3 | 0 | 17 | 13 | 0 | 9 | 34 | 54 |
| BL-023 | 0 | 160 | 36,0 | 0 | 31 | 3 | 0 | 17 | 13 | 0 | 9 | 33 | 54 |
| BL-024 | 0 | 151 | 32,6 | 0 | 30 | 3 | 0 | 14 | 11 | 0 | 9 | 33 | 51 |
| BL-025 | 0 | 161 | 27,8 | 3 | 30 | 3 | 7 | 14 | 11 | 0 | 9 | 33 | 51 |

# Detalle de BL-025

## Tamaño, complejidad y mantenibilidad

- **Tamaño:** 579 archivos, 25906 SLOC, 1057 clases y 2153 funciones o métodos.
- **Complejidad ciclomática:** media 1,77, P90 4, máxima 10 (tope 10). Rangos: A: 2087 · B: 66.
- **Índice de mantenibilidad** (0 a 100; rango A desde 20): mediana 100,0, mínimo 38,1. Rangos: A: 579.

| Función más compleja | CC | Módulo menos mantenible | MI |
|---|---|---|---|
| `analytics.frameworks.adapters.sesion_en_vivo_desempeno_consulta_port_in_process:_sesiones_finalizadas` | 10 | `trabajos_practicos.interface_adapters.presenters.revision_presenter` | 38,1 |
| `trabajos_practicos.entities.docente_de_final:DocenteDeFinal.cerrar` | 10 | `trabajos_practicos.entities.errors` | 38,8 |
| `actividad_evaluativa.use_cases.iniciar_evaluacion:IniciarEvaluacionUseCase.execute` | 9 | `identidad.publico` | 40,0 |
| `analytics.use_cases.obtener_completitud_por_actividad:_resumen_de` | 9 | `banco_preguntas.interface_adapters.importadores.json_importador` | 40,8 |
| `banco_preguntas.frameworks.api.lectura_de_importacion:_leer_pregunta` | 9 | `actividad_evaluativa.interface_adapters.presenters.sesion_en_vivo_presenter` | 41,5 |

## Clases: cohesión, acoplamiento y herencia

CBO, WMC y LCOM4 usan los analizadores de DesignReviewer. DIT sigue la herencia entre módulos; una clase sin bases vale 1.

| Métrica | Mediana | P90 | Máx. | Sobre el tope del proyecto | Sobre el valor de catálogo | La mayor |
|---|---|---|---|---|---|---|
| WMC | 1 | 6 | 25 | 0 (> 25) | 9 (> 20) | `analytics.frameworks.adapters.evaluacion_desempeno_consulta_port_in_process:EvaluacionDesempenoConsultaPortInProcess` |
| CBO | 2 | 7 | 12 | 0 (> 12) | 181 (> 5) | `actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto:ActividadEvaluativaPeriodoAbierto` |
| LCOM4 | 0 | 1 | 5 | 11 (> 1) | 11 (> 1) | `identidad.entities.usuario:Usuario` |
| DIT | 1 | 4 | 4 | 0 (> 5) | 0 (> 5) | `actividad_evaluativa.entities.errors:ActividadConEvaluaciones` |

## Paquetes

Un paquete es una capa de un contexto. `Ca` y `Ce` cuentan paquetes que dependen de él y de los que depende; `I = Ce / (Ca + Ce)`; `A` es la proporción de clases abstractas; `D' = |A + I - 1|`. En Clean Architecture se espera que `I` crezca hacia afuera. Un `entities` con `D'` alta no es un defecto por sí solo: es concreto y estable a propósito.

| Paquete | Ca | Ce | I | A | D' |
|---|---|---|---|---|---|
| `actividad_evaluativa.entities` | 5 | 1 | 0,17 | 0,14 | 0,69 |
| `actividad_evaluativa.frameworks` | 3 | 10 | 0,77 | 0,0 | 0,23 |
| `actividad_evaluativa.interface_adapters` | 1 | 3 | 0,75 | 0,0 | 0,25 |
| `actividad_evaluativa.publico` | 1 | 2 | 0,67 | 0,0 | 0,33 |
| `actividad_evaluativa.use_cases` | 2 | 2 | 0,5 | 0,0 | 0,5 |
| `analytics.entities` | 3 | 1 | 0,25 | 0,24 | 0,51 |
| `analytics.frameworks` | 1 | 11 | 0,92 | 0,0 | 0,08 |
| `analytics.interface_adapters` | 1 | 2 | 0,67 | 0,0 | 0,33 |
| `analytics.use_cases` | 2 | 2 | 0,5 | 0,0 | 0,5 |
| `app` | 1 | 8 | 0,89 | — | — |
| `banco_preguntas.entities` | 5 | 1 | 0,17 | 0,14 | 0,69 |
| `banco_preguntas.frameworks` | 4 | 7 | 0,64 | 0,0 | 0,36 |
| `banco_preguntas.interface_adapters` | 1 | 2 | 0,67 | 0,0 | 0,33 |
| `banco_preguntas.publico` | 4 | 3 | 0,43 | 0,0 | 0,57 |
| `banco_preguntas.use_cases` | 2 | 1 | 0,33 | 0,0 | 0,67 |
| `composicion` | 1 | 12 | 0,92 | 0,0 | 0,08 |
| `identidad.entities` | 4 | 1 | 0,2 | 0,21 | 0,59 |
| `identidad.frameworks` | 3 | 8 | 0,73 | 0,0 | 0,27 |
| `identidad.interface_adapters` | 1 | 3 | 0,75 | 0,0 | 0,25 |
| `identidad.publico` | 5 | 2 | 0,29 | 0,0 | 0,71 |
| `identidad.use_cases` | 2 | 2 | 0,5 | 0,0 | 0,5 |
| `notificaciones.entities` | 4 | 1 | 0,2 | 0,4 | 0,4 |
| `notificaciones.frameworks` | 2 | 2 | 0,5 | 0,0 | 0,5 |
| `notificaciones.interface_adapters` | 0 | 0 | — | — | — |
| `notificaciones.publico` | 2 | 3 | 0,6 | 0,0 | 0,4 |
| `notificaciones.use_cases` | 1 | 1 | 0,5 | 0,0 | 0,5 |
| `servidor` | 0 | 1 | 1,0 | 0,0 | 0,0 |
| `settings` | 4 | 0 | 0,0 | 0,0 | 1,0 |
| `shared.entities` | 22 | 0 | 0,0 | 0,21 | 0,79 |
| `shared.frameworks` | 8 | 2 | 0,2 | 0,0 | 0,8 |
| `shared.interface_adapters` | 5 | 1 | 0,17 | — | — |
| `trabajos_practicos.entities` | 3 | 1 | 0,25 | 0,1 | 0,65 |
| `trabajos_practicos.frameworks` | 2 | 8 | 0,8 | 0,0 | 0,2 |
| `trabajos_practicos.interface_adapters` | 1 | 2 | 0,67 | 0,0 | 0,33 |
| `trabajos_practicos.publico` | 1 | 1 | 0,5 | 0,0 | 0,5 |
| `trabajos_practicos.use_cases` | 2 | 2 | 0,5 | 0,0 | 0,5 |

### Entre contextos

| Contexto | Depende de |
|---|---|
| `actividad_evaluativa` | banco_preguntas, identidad, notificaciones, settings, shared |
| `analytics` | actividad_evaluativa, banco_preguntas, identidad, shared |
| `banco_preguntas` | identidad, shared |
| `identidad` | notificaciones, settings, shared |
| `notificaciones` | shared |
| `shared` | settings |
| `trabajos_practicos` | banco_preguntas, identidad, shared |

### Ciclos

- Entre módulos: 0
- Entre paquetes: 0
- Entre contextos: 0

## Arquitectura limpia

| Casos de uso | Entidades | Puertos | Adaptadores | Repositorios |
|---|---|---|---|---|
| 129 | 149 | 62 | 22 | 29 |

«Entidades» son las clases de `entities/` sin puertos ni errores: incluye eventos y objetos de valor.

- Violaciones de capas: 0
- Módulos de `entities/` sin dependencias de terceros: 100,0 %

## Verificación

Cobertura de sentencias (medida el 2027-01-02):

| Total | `entities` | `use_cases` | `interface_adapters` | `frameworks` |
|---|---|---|---|---|
| 98,49 | 99,98 | 98,89 | 98,86 | 97,19 |

SLOC de tests: 76180 (2,94 por línea de código).

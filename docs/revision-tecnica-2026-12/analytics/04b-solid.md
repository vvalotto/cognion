# Analytics — Principios SOLID

> Commit `78b9179`, 2026-12-08. Un incumplimiento es **Mayor** solo si tiene un costo concreto.

## Conclusión

| Principio | Resultado |
|---|---|
| **S** — Responsabilidad única | Se cumple en general |
| **O** — Abierto/cerrado | Bien en el cálculo; mal en las reglas tomadas de Actividad Evaluativa |
| **L** — Sustitución | Se cumple |
| **I** — Segregación de interfaces | Un puerto ancho |
| **D** — Inversión de dependencias | Se cumple en los casos de uso; los adaptadores dependen del interior de otros contextos por decisión (`ADR-026`) |

## S — Responsabilidad única

Cada caso de uso arma un informe. Leer los datos del cierre, calcular y guardar están separados.

## O — Abierto/cerrado

Un criterio de nota nuevo se agrega como política sin tocar lo entregado: es el mejor ejemplo del
proyecto.

- **ANA-SO-01 · Mayor.** Las reglas de Actividad Evaluativa están copiadas en los adaptadores: qué
  actividad ve una comisión (dos copias, más la del roster), cuándo está abierta y cuál es la
  respuesta vigente. Cambiar una obliga a cambiar este contexto, y nada avisa si no se hace.
  `ACT-PR-01` y `ANA-DI-01` pasan por ahí.
- **ANA-SO-02 · Menor.** La autorización y el padrón de tasa de error y de preguntas falladas son el
  mismo código copiado, y existe `AccesoAComision` que no usan los informes.

## L — Sustitución

Las implementaciones respetan sus puertos.

## I — Segregación de interfaces

- **ANA-SO-03 · Menor.** `EvaluacionDesempenoConsultaPort` tiene 6 métodos y cada caso de uso usa
  uno o dos.

## D — Inversión de dependencias

- **ANA-SO-04 · Menor.** El adaptador de actividades abiertas usa `datetime.now` en vez del puerto
  `Reloj`.

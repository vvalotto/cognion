# Métricas del proceso

> Generado por `scripts/metricas_de_proceso.py`. No editar a mano.

## Tiempo de `implement-us`

Son tiempos de reloj entre el inicio y el cierre del tracker: incluyen las esperas de tests y de aprobaciones. 2 duran más de una jornada (quedaron abiertos) e inflan la media y el total: comparar por la mediana. 20 de 176 trackers no registran todas las fases básicas; se cuentan igual.

| Historias | Mediana (min) | Media (min) | Q1–Q3 (min) | Total (h) |
|---|---|---|---|---|
| 176 | 29.6 | 73.5 | 19.2–51.1 | 215.5 |

| Incremento | Historias medidas | Mediana (min) | Total (h) | Parciales |
|---|---|---|---|---|
| 1 | 10 | 31.4 | 6.1 | 0 |
| 2 | 26 | 38.3 | 19.8 | 0 |
| 3 | 29 | 20.6 | 13.7 | 8 |
| 4 | 17 | 23.5 | 7.4 | 0 |
| 5 | 20 | 35.7 | 16.9 | 5 |
| 6 | 29 | 28.5 | 88.6 | 2 |
| 7 | 4 | 41.1 | 2.8 | 0 |
| 8 | 20 | 16.5 | 32.9 | 1 |
| 9 | 7 | 14.7 | 2.4 | 0 |
| 10 | 2 | 109.2 | 3.6 | 0 |
| 12 | 12 | 78.8 | 21.1 | 4 |

El `.html` de esta carpeta es la foto del 2026-09-17 (102 historias); no se regenera.

## Ajustes por causa

La causa de cada ajuste está en `docs/specs/ajustes/ajustes-por-causa.csv`. «Defectos» son los ajustes que corrigen algo: todos menos las mejoras.

| Incremento | Especificaciones | Ajustes | Defectos | Especificación incompleta | Diseño de UX | Integración o entorno | Regresión | Mejora (no corrige un defecto) |
|---|---|---|---|---|---|---|---|---|
| 1 | 10 | 0 (0 %) | 0 (0 %) | 0 | 0 | 0 | 0 | 0 |
| 2 | 28 | 6 (21 %) | 4 (14 %) | 0 | 4 | 0 | 0 | 2 |
| 3 | 28 | 12 (43 %) | 8 (29 %) | 2 | 0 | 5 | 1 | 4 |
| 4 | 17 | 8 (47 %) | 8 (47 %) | 8 | 0 | 0 | 0 | 0 |
| 5 | 20 | 17 (85 %) | 1 (5 %) | 0 | 1 | 0 | 0 | 16 |
| 6 | 32 | 8 (25 %) | 8 (25 %) | 3 | 2 | 3 | 0 | 0 |
| 7 | 4 | 4 (100 %) | 4 (100 %) | 4 | 0 | 0 | 0 | 0 |
| 8 | 28 | 3 (11 %) | 2 (7 %) | 0 | 0 | 2 | 0 | 1 |
| 9 | 7 | 4 (57 %) | 3 (43 %) | 1 | 0 | 2 | 0 | 1 |
| 10 | 2 | 0 (0 %) | 0 (0 %) | 0 | 0 | 0 | 0 | 0 |
| 12 | 12 | 0 (0 %) | 0 (0 %) | 0 | 0 | 0 | 0 | 0 |
| Total | 188 | 62 (33 %) | 38 (20 %) | 18 | 7 | 12 | 1 | 24 |

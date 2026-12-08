# Analytics — DesignReviewer

> `quality-agents` 0.4.0, corrida sobre todo `src/`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`designreviewer.json`](../corridas/2026-12-08-78b9179/designreviewer.json).

## Conclusión

**0 críticas y 8 advertencias:** 6 menores y 2 descartadas. La herramienta no vio ninguno
de los defectos de comportamiento de [`04-diseno.md`](04-diseno.md).

## Hallazgos

| Id | Analizador | Módulo | Medido / umbral | Clase | Observación |
|---|---|---|---|---|---|
| ANA-DR-01 | DataClumps | `interface_adapters/controllers/analytics_controller.py`  | 2 / 2 | Menor | Materia, comisión y docente viajan juntos |
| ANA-DR-02 | DataClumps | `interface_adapters/controllers/analytics_informes_controller.py`  | 4 / 2 | Menor | Materia, comisión y docente viajan juntos |
| ANA-DR-03 | DataClumps | `use_cases/obtener_ranking_preguntas_falladas.py`  | 2 / 2 | Menor | Materia, comisión y docente viajan juntos |
| ANA-DR-04 | DataClumps | `use_cases/obtener_tasa_error_por_tema.py`  | 2 / 2 | Menor | Materia, comisión y docente viajan juntos |
| ANA-DR-05 | LongMethod | `frameworks/adapters/sesion_en_vivo_desempeno_consulta_port_in_process.py`  | 41 / 40 | Menor | Secuencia lineal; legible |
| ANA-DR-06 | LongMethod | `use_cases/obtener_tasa_error_por_tema.py` ObtenerTasaErrorPorTemaUseCase | 48 / 40 | Menor | Secuencia lineal; legible |
| ANA-DR-07 | DataClumps | `frameworks/api/analytics_router.py`  | 2 / 2 | Descartada | Firmas que impone FastAPI |
| ANA-DR-08 | DataClumps | `frameworks/api/analytics_router.py`  | 4 / 2 | Descartada | Firmas que impone FastAPI |

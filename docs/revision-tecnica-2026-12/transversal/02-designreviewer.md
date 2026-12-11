# Transversal — DesignReviewer

> `quality-agents` 0.4.0, corrida sobre todo `src/`, commit `78b9179`, 2026-12-08. Salida cruda:
> [`designreviewer.json`](../corridas/2026-12-08-78b9179/designreviewer.json).
> Alcance: `src/shared/`, `src/composicion/`, `src/app.py`, `src/servidor.py`, `src/settings.py`.

## Conclusión

**0 críticas y 6 advertencias:** 1 menor y 5 descartadas. La herramienta no vio ninguno de los
defectos de comportamiento de [`04-diseno.md`](04-diseno.md).

## Hallazgos

| Id | Analizador | Módulo | Medido / umbral | Clase | Observación |
|---|---|---|---|---|---|
| TRA-DR-01 | LCOM | `settings.py` `Settings` | 3 / 1 | Menor | Una sola clase con la configuración de base, tokens, correo, registros y verificador (`TRA-SO-01`) |
| TRA-DR-02 | FanOut | `shared/frameworks/db.py` | 8 / 7 | Descartada | Es el módulo que arma el motor y la sesión; 8 importaciones es lo esperable |
| TRA-DR-03 | FanOut | `shared/frameworks/smtp.py` | 10 / 7 | Descartada | Casi todo biblioteca estándar |
| TRA-DR-04 | DataClumps | `shared/frameworks/smtp.py` | 2 / 2 | Descartada | Destinatario, asunto y cuerpo son los datos de un correo |
| TRA-DR-05 | FeatureEnvy | `logging_config.py` `FormateadorJson` | 6 / 1 | Descartada | Un formateador lee los campos del registro: es su trabajo |
| TRA-DR-06 | FeatureEnvy | `logging_config.py` `FiltroTokens` | 8 / 0 | Descartada | Ídem para un filtro |

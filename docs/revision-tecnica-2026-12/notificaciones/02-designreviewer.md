# Notificaciones — DesignReviewer

> `quality-agents` 0.4.0, umbrales de `pyproject.toml`, corrida sobre todo `src/`, commit `78b9179`,
> 2026-12-08. Salida cruda: [`designreviewer.json`](../corridas/2026-12-08-78b9179/designreviewer.json).

## Conclusión

**0 críticas y 8 advertencias** (de 165 en todo el sistema). Seis son el mismo problema visto desde
distintos analizadores: los datos de un aviso viajan sueltos y los tres casos de uso están casi
duplicados. No hay problemas de acoplamiento ni de cohesión.

## Hallazgos

| Id | Analizador | Dónde | Medido / umbral | Clase | Observación |
|---|---|---|---|---|---|
| NOT-DR-01 | DataClumps | `publico.py`, tres métodos `avisar_*` | 3 / 2 | Mayor | `actividad_id, materia_id, materia_nombre, titulo, comisiones_ids` viajan siempre juntos: falta un objeto «aviso de actividad». Ver `NOT-DI-04` |
| NOT-DR-02 | LongParameterList | `AvisosDeNotificaciones.avisar_apertura` | 7 / 5 | Mayor | Misma causa que `NOT-DR-01` |
| NOT-DR-03 | LongParameterList | `NotificarAperturaUseCase.execute` | 7 / 5 | Mayor | Misma causa |
| NOT-DR-04 | LongMethod | `NotificarAperturaUseCase.execute` | 48 / 40 líneas | Mayor | Mezcla resolver destinatarios, redactar y enviar; repetido en los tres casos de uso |
| NOT-DR-05 | LongMethod | `NotificarCierreUseCase.execute` | 44 / 40 líneas | Mayor | Misma causa |
| NOT-DR-06 | PrimitiveObsession | `CanalEnvioPort.enviar` | 3 `str` / 3 | Menor | `destinatario_email, asunto, cuerpo` podrían ser un mensaje |
| NOT-DR-07 | PrimitiveObsession | `SmtpCanalEnvio.enviar` | 3 `str` / 3 | Menor | Repite la firma del puerto |
| NOT-DR-08 | PrimitiveObsession | `EmailsDeNotificaciones.enviar` | 3 `str` / 3 | Menor | Repite la firma |

Esfuerzo que estima la herramienta para las ocho: 7,6 horas. Con un solo cambio (`NOT-PR-02` del
[plan](06-plan-resolucion.md)) se resuelven las cinco mayores.

Lo que la herramienta **no** detecta: `NotificarEliminacionUseCase.execute` tiene la misma
duplicación pero queda bajo el umbral de líneas.

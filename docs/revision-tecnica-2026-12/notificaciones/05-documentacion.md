# Notificaciones — Documentación frente al código

> Commit `78b9179`, 2026-12-08. Las correcciones están hechas en cada documento; acá queda qué
> cambió. Los diagramas Mermaid corregidos **no se verificaron renderizados** en un navegador.

## Conclusión

La documentación existía completa. El atraso principal era el **aviso de eliminación**
(`US-MF-02`, `v1.2.0`), que faltaba en casi todos los diagramas, y la estructura de integración
anterior a `ADR-033`.

| Artefacto | Estado | Qué se hizo |
|---|---|---|
| [C4 componentes](../../architecture/14-componentes-notificaciones.md) | Corregido | Sumados `eliminar_actividad` y `notificar_eliminacion`; texto sobre fallas ajustado a lo que el código hace; nota de los adaptadores SMTP |
| [Vista Clean Architecture](../../architecture/14-componentes-notificaciones.md) | Faltaba | Diagrama por capas agregado en el mismo documento |
| [Diagrama interactivo](../../architecture/bc/notificaciones.html) | Vigente | Regenerado en prueba: los datos de Notificaciones no cambian |
| [Modelo de dominio](../../design/domain/BC-notificaciones-modelo.md) | Corregido | §1, §2 y §5: `publico.py`, `src/composicion/`, tercer aviso |
| [Modelo en diagramas](../../design/domain/BC-notificaciones-modelo-diagramas.html) | Corregido | `notificar_eliminacion`, `materia_id` en el canal, quién implementa el puerto de disparo |
| [Event storming](../../design/domain/BC-notificaciones-modelo-event-storming.html) | Corregido | Tercer evento disparador y quién implementa el puerto |
| Modelo de datos (entidad-relación) | No aplica | El contexto no tiene tablas ni modelos ORM |

## Observación para la iteración de Aplicación

**APP-DOC-01:** `python scripts/diagramas_bc.py --check` falla: `docs/architecture/bc/bc-datos.js`
está atrasado respecto del código en Analytics, Actividad Evaluativa y `shared`. No se regeneró acá
porque no toca a Notificaciones.

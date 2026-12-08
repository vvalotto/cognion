# 13 Componentes — Analytics (C4 nivel 3)

> Vista contrastada con el código de la versión `1.0.0` (Incremento 10.1, Fase 2). Plantilla: `_plantilla-vista.md`. Corregida contra `78b9179` en la revisión técnica del 2026-12-08.

## Propósito
Mostrar cómo Analytics calcula el desempeño a partir de datos de otros BC, y dónde guarda lo único que es suyo: el resultado final de una comisión cerrada.

## Interesados
**Mantenedor** (dónde agregar una métrica) y **materia** (ejemplo de un BC de solo lectura y de la excepción de `ADR-026`).

## Para leer esta vista
Los informes son consultas que arman un resultado desde un puerto; cada puerto lo implementa un adaptador en `frameworks/adapters/` que lee datos de otro BC. La excepción es el **resultado final de una comisión cerrada** (`ADR-038`): se calcula con una política versionada (`entities/calculo/`) y se guarda como una foto inmutable en `resultado_de_cierre`. Sus parámetros los fija el docente por comisión (`parametros_de_calculo`, `US-MF-04c`); son las dos únicas tablas del contexto. Es el único BC al que `ADR-026` autoriza a leer modelos ORM ajenos.

## Alcance
Estructura interna, API pública y de dónde sale cada dato. El modelo de dominio de las proyecciones está en `docs/design/domain/BC-analytics-modelo.md`.

## Fuentes
`src/analytics/`, `ADR-002`, `ADR-026`, `pyproject.toml` (`[tool.importlinter]`), `docs/design/domain/BC-analytics-modelo.md`.

## Diagrama
```mermaid
flowchart TB
    subgraph fw["frameworks"]
        r["analytics_router
        /analytics/..."]
        subgraph ad["adapters/ (lectura de otros BC)"]
            a1["comision_consulta"]
            a2["estudiante_consulta"]
            a3["evaluacion_desempeno_consulta"]
            a4["sesion_en_vivo_desempeno_consulta"]
            a5["pregunta_metadato_consulta"]
            a6["actividades_de_comision_consulta"]
            a7["materia_consulta"]
        end
        pdf["adapters/ reporte PDF"]
        rep["repositories/
        foto y parámetros"]
    end
    subgraph ia["interface_adapters"]
        c["5 controllers
        desempeño · completitud · informes
        resultado de cierre · parámetros del cálculo"]
        pr["presenters"]
    end
    subgraph uc["use_cases (12)"]
        u["desempeño · evolución temporal
        tasa de error por tema
        ranking de preguntas falladas
        completitud por actividad
        resultado y reporte de cierre
        parámetros y vista previa"]
    end
    subgraph en["entities/ports (10)"]
        p["puertos de consulta,
        fotos y PDF"]
    end

    r --> c --> u --> p
    a1 -. implementa .-> p
    a2 -. implementa .-> p
    a3 -. implementa .-> p
    a4 -. implementa .-> p
    a5 -. implementa .-> p
    a6 -. implementa .-> p
    a7 -. implementa .-> p
    pdf -. implementa .-> p
    rep -. implementa .-> p
    a1 --> id["Identidad
    identidad.publico"]
    a2 --> id2["Identidad
    identidad.publico"]
    a3 --> ae["Actividad Evaluativa
    EventoModel (events)"]
    a4 --> ae2["Actividad Evaluativa
    EventoModel · RankingPorSesionModel"]
    a5 --> bp["Banco de Preguntas
    PreguntaPlantillaModel"]
    a6 --> ae
    a7 --> bp2["Banco de Preguntas
    banco_preguntas.publico"]
```

## Elementos

| Capa | Elemento | Responsabilidad |
|---|---|---|
| use_cases | `obtener_desempeno_estudiante`, `obtener_desempeno_por_comision` | Desempeño individual y por comisión |
| use_cases | `obtener_evolucion_temporal_estudiante`, `obtener_evolucion_temporal_comision` | Evolución en el tiempo |
| use_cases | `obtener_tasa_error_por_tema`, `obtener_ranking_preguntas_falladas` | Informes de la materia |
| use_cases | `obtener_completitud_por_actividad` | Quién completó una actividad |
| use_cases | `obtener_resultado_de_cierre`, `generar_reporte_de_cierre` | Resultado final de una comisión cerrada y su PDF |
| use_cases | `consultar_parametros_de_calculo`, `guardar_parametros_de_calculo`, `prever_resultado_de_cierre` | Criterio de cada comisión y resultado provisorio |
| entities | `calculo/`, `resultado_de_cierre` | Motor puro del cálculo y la foto |
| entities/ports | `ActividadesDeComisionConsultaPort`, `MateriaConsultaPort`, `ResultadoDeCierreRepositoryPort`, `ParametrosDeCalculoRepositoryPort`, `ReporteDeCierrePdfPort` | Lo que suma el resultado final |
| frameworks | `repositories/resultado_de_cierre_repository`, `repositories/parametros_de_calculo_repository`, `db/models`, `reporte_de_cierre_pdf_port_fpdf` | Persistencia de la foto y dibujo del PDF (`ADR-037`) |
| entities/ports | `ComisionConsultaPort`, `EstudianteConsultaPort`, `EvaluacionDesempenoConsultaPort`, `SesionEnVivoDesempenoConsultaPort`, `PreguntaMetadatoConsultaPort` | Contratos de lectura (resúmenes como `dataclass`) |
| interface_adapters | `analytics_controller`, `analytics_informes_controller`, `analytics_completitud_controller`, `analytics_resultado_cierre_controller`, `analytics_parametros_de_calculo_controller`, `analytics_presenter` | Delegan en casos de uso y devuelven tipos de salida (`ADR-031`); `AnalyticsController` valida que el estudiante exista |
| frameworks | Router, esquemas, `dependencies.py` | Frontera HTTP y cableado |

## De dónde sale cada dato
| Puerto | Adaptador lee | Cómo |
|---|---|---|
| `ComisionConsultaPort` | Comisiones, estudiantes y asignación de docentes | `identidad.publico` (`ADR-033`) |
| `EstudianteConsultaPort` | Existencia de un estudiante | `identidad.publico` (`ADR-033`) |
| `EvaluacionDesempenoConsultaPort` | Evaluaciones y respuestas de período abierto | `EventoModel` (event store de Actividad Evaluativa) más sus entidades; solo los streams de los estudiantes, la actividad o la materia consultada, y las evaluaciones finalizadas de varios estudiantes en una sola consulta |
| `SesionEnVivoDesempenoConsultaPort` | Sesiones en vivo finalizadas | `EventoModel` (participaciones del estudiante) y `RankingPorSesionModel` |
| `PreguntaMetadatoConsultaPort` | Unidad temática, tema y enunciado de cada pregunta | `PreguntaPlantillaModel` de Banco de Preguntas |
| `ActividadesDeComisionConsultaPort` | Actividades de período abierto de una comisión (todas las fechas) | `EventoModel` y entidades de Actividad Evaluativa |
| `MateriaConsultaPort` | Nombre de la materia | `banco_preguntas.publico` |

La lectura de modelos ORM ajenos (`EventoModel`, `RankingPorSesionModel`, `PreguntaPlantillaModel`) es la excepción que `ADR-026` concede solo a Analytics, solo en adaptadores de lectura.

**Lectura acotada (`ADR-032`, `US-12.4.4`).** Ninguna consulta trae todos los eventos de un tipo: la base filtra por el agregado o por una clave del `payload` (`estudiante_id`, `actividad_id`, `materia_id`) del primer evento del stream, y cada reporte lee una vez, no una por estudiante. Las claves que Analytics usa están fijadas por un test de contrato.

## Rutas públicas
Bajo `/api`. Son `GET` salvo las dos indicadas. `mi-desempeno` exige rol **estudiante** (cada uno ve el propio); las demás exigen rol **docente**.

| Ruta |
|---|
| `/analytics/materias/{materia_id}/mi-desempeno` |
| `/analytics/materias/{materia_id}/estudiantes/{estudiante_id}/desempeno` |
| `/analytics/materias/{materia_id}/comisiones/{comision_id}/desempeno` |
| `/analytics/materias/{materia_id}/estudiantes/{estudiante_id}/evolucion-temporal` |
| `/analytics/materias/{materia_id}/comisiones/{comision_id}/evolucion-temporal` |
| `/analytics/materias/{materia_id}/tasa-error-por-tema` |
| `/analytics/materias/{materia_id}/ranking-preguntas-falladas` |
| `/analytics/actividades/{actividad_id}/completitud` |
| `/analytics/comisiones/{comision_id}/resultado-final` |
| `/analytics/comisiones/{comision_id}/resultado-final/reporte.pdf` |
| `/analytics/comisiones/{comision_id}/parametros-de-calculo` (`GET` y `PUT`) |
| `/analytics/comisiones/{comision_id}/resultado-final/vista-previa` (`POST`) |

## Decisiones reflejadas
`ADR-002` (event sourcing y proyecciones), `ADR-026` (excepción de lectura de Analytics), `ADR-032` (lectura acotada), `ADR-038` (resultado final), `ADR-037` (PDF), `ADR-001`.

## Restricciones y calidad
- No modifica el estado de ningún otro BC: solo escribe sus fotos y sus parámetros de cálculo.
- `import-linter` impide que cualquier BC distinto de Analytics lea los modelos ORM de otro.
- Los informes se calculan al pedirlos (sin caché); el resultado final se calcula una vez por cierre.
- El reporte de cierre de una comisión de 60 tarda menos de 2 s la primera vez y menos de 1 s desde la foto (`ADR-038`).
- Con 10.800 evaluaciones guardadas, un reporte de una comisión de 60 responde en menos de 2 s (`ADR-032`). Se mide con `scripts/medir_reportes_analytics.py`, que no corre en el CI; los reportes de toda una materia no entran en ese límite (2,2 s medidos).

## Qué no se cumple hoy
Detalle y reproducciones en `docs/revision-tecnica-2026-12/analytics/04-diseno.md`.

- El resultado final cuenta como 0 las actividades programadas o que nadie empezó (`ANA-DI-01`).
- Los porcentajes de los informes ignoran las preguntas sin responder; la nota final no (`ANA-DI-03`).

## Cómo verificar esta vista contra el código
- `grep -n "@router" src/analytics/frameworks/api/analytics_router.py`.
- `grep -n "^from src" src/analytics/frameworks/adapters/*.py` (de dónde lee cada adaptador).
- `uv run lint-imports`.

## Cuándo hay que actualizarla
Una métrica nueva (caso de uso, ruta o puerto), un adaptador que lea otro modelo ORM, o un cambio de `ADR-026`.

## Sin verificar
- ⚠ Rendimiento con volúmenes grandes de eventos: no se midió.

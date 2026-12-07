# Plan de Implementación — US-MF-04b

**Patrón:** `clean-architecture-bc` · **Spec:** `docs/specs/mejoras-v1.2.0/US-MF-04b.md` · **Issue:** #749 · **ADR:** `ADR-038`, `ADR-037`

## Diseño

```
Docente ─> analytics_router ─> AnalyticsResultadoCierreController ─> ObtenerResultadoDeCierre ─┬─> ComisionConsultaPort (cerrada_en, roster, autorización)
                                                                                                ├─> EvaluacionDesempenoConsultaPort (actividades de la comisión + evaluaciones)
                                                                                                ├─> SesionEnVivoDesempenoConsultaPort (puntos por estudiante de la comisión)
                                                                                                ├─> motor puro: PoliticaDeCalculo (ponderada-v1)
                                                                                                └─> ResultadoDeCierreRepositoryPort (foto)
                                              └─> GenerarReporteDeCierre ─> ObtenerResultadoDeCierre + ReporteDeCierrePdfPort (fpdf2)
```

**Motor puro (`src/analytics/entities/calculo/`).** Sin base ni librerías.
- `ParametrosDeCalculo`: `peso_evaluaciones` (0 a 1) y `no_realizada_cuenta_cero` (verdadero por defecto).
- Calculadores de componente: `calcular_evaluaciones(estudiantes, actividades, evaluaciones, parametros)` y
  `calcular_en_vivo(estudiantes, puntos_por_sesion)`; devuelven `dict[estudiante_id, Decimal | None]`.
- Política: `PoliticaPonderadaV1.combinar(evaluaciones, en_vivo, parametros)` con redistribución del peso y un
  único redondeo (`Decimal`, mitad hacia arriba). `REGISTRO_DE_POLITICAS = {"ponderada-v1": ...}`; pedir un id
  desconocido es un error.
- `ResultadoDeCierre` (valor inmutable): política, versión, parámetros, `calculado_en`, actividades y sesiones
  consideradas, y una fila por estudiante.

**Foto.** Tabla `resultado_de_cierre` (id, `comision_id`, `cerrada_en`, `politica_id`, `parametros` JSONB,
`calculado_en`, `resultado` JSONB), con clave única `(comision_id, cerrada_en)`. Insertar con
`ON CONFLICT DO NOTHING` y releer: dos pedidos simultáneos dejan una sola foto. El repositorio hace `flush()` y la
unidad de trabajo del request confirma (`ADR-028`).

**Lecturas nuevas (ampliando los puertos que Analytics ya tiene, `ADR-032`).**
- `EvaluacionDesempenoConsultaPort.listar_actividades_de_comision(materia_id, comision_id)`: las actividades de período
  abierto visibles a la comisión, en cualquier estado y sin las eliminadas, con título. Las evaluaciones salen de
  `listar_evaluaciones_finalizadas` con todo el roster a la vez.
- `SesionEnVivoDesempenoConsultaPort.listar_puntajes_de_comision(comision_id)`: sesiones finalizadas de la comisión
  con el puntaje de cada participante, desde `ranking_por_sesion`.
- `ComisionResumen` suma `cerrada_en`; `ComisionesDeIdentidad` lo publica.

**Autorización y estado.** `esta_asignado_a_comision` (403); comisión no cerrada → `ComisionNoCerrada` (409); sin
estudiantes → `ComisionSinEstudiantes` (422). Errores de categoría de `shared/entities/errors.py` (`ADR-029`).

**PDF.** Puerto `ReporteDeCierrePdfPort` en `entities/ports/` y adaptador `fpdf2` que corre en `asyncio.to_thread`.
Se reutiliza lo común con `constancia_pdf_port_fpdf.py` (fuente DejaVu, hora UTC-3, pie con numeración): si la
extracción a `shared/` es chica y no toca el comportamiento de la constancia, se hace; si no, se deja duplicado y se
anota para el reporte. La decisión se toma en T8 con el código a la vista.

**Casos de uso separados** (`ObtenerResultadoDeCierre` arma y guarda; `GenerarReporteDeCierre` solo pide la foto y la
dibuja) para no acercarse a `max_cbo = 12`.

**Frontend.** `analytics-api.ts` suma `obtenerResultadoDeCierre` y la descarga; `ComisionDetalleDocente` muestra la
tarjeta «Resultado final» solo si la comisión está cerrada, con los estados calculando, error con reintento y
sin estudiantes (prototipo `identidad-resultado-final-comision.html`).

## Tareas

| # | Tarea | Archivos |
|---|---|---|
| T1 | Motor puro: parámetros, calculadores, política y registro | `analytics/entities/calculo/` |
| T2 | `ResultadoDeCierre` y errores `ComisionNoCerrada` y `ComisionSinEstudiantes` | `analytics/entities/` |
| T3 | Puertos: repositorio de fotos, PDF, lecturas nuevas y `cerrada_en` | `analytics/entities/ports/` |
| T4 | Identidad publica `cerrada_en`; adaptador de comisiones | `identidad/publico.py`, `analytics/frameworks/adapters/comision_consulta_port_in_process.py` |
| T5 | Adaptadores de lectura: actividades de la comisión y puntajes por comisión | `analytics/frameworks/adapters/` |
| T6 | Tabla `resultado_de_cierre`, repositorio SQL y migración | `analytics/frameworks/repositories/`, `analytics/frameworks/db/`, `migrations/versions/` |
| T7 | Casos de uso `ObtenerResultadoDeCierre` y `GenerarReporteDeCierre` | `analytics/use_cases/` |
| T8 | Adaptador PDF con `fpdf2` (y pieza común con la constancia si corresponde) | `analytics/frameworks/adapters/`, `shared/` |
| T9 | Presentador, controller, rutas, esquemas y dependencias | `analytics/interface_adapters/`, `frameworks/api/analytics_router.py`, `schemas.py`, `dependencies.py` |
| T10 | Instantánea de OpenAPI y tipos del frontend | `tests/unit/inc12/golden/openapi.json`, `api-schema.d.ts` |
| T11 | Cliente de API y tarjeta de resultado en el detalle de la comisión | `frontend/src/lib/`, `ComisionDetalleDocente.tsx` |

Los fakes de `ComisionConsultaPort`, `EvaluacionDesempenoConsultaPort` y `SesionEnVivoDesempenoConsultaPort` se
actualizan con T3. Los tests van en las fases 4 a 6.

## Riesgos

- **CBO:** `ObtenerResultadoDeCierre` combina cuatro puertos y el motor. Se mantiene el motor como funciones puras y
  se agrupa lo leído en un valor (`DatosDeCierre`) para no pasar de 12.
- **Rendimiento:** meta de menos de 2 s con 10.800 evaluaciones y una comisión de 60 (escenario de `ADR-038`);
  se verifica con datos sembrados en la integración.
- **Migración:** tabla nueva y aditiva; se ensaya con respaldo (`ADR-035`). Los `commit()` y las excepciones
  declaradas no pueden crecer.
- **Contrato de eventos:** las claves del `payload` que leen los adaptadores nuevos entran en el test de contrato
  de `ADR-032`.
- **Cálculo en vivo relativo al grupo:** un cambio de padrón antes del cierre mueve las notas de los demás; queda dicho
  en el ADR y en el reporte.

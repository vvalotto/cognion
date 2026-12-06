# Plan de Implementación — US-MF-03

**Patrón:** `clean-architecture-bc` · **Spec:** `docs/specs/mejoras-v1.2.0/US-MF-03.md` · **Issue:** #618 · **ADR:** `ADR-037`

## Diseño

```
constancia_router ─> constancia_controller ─> ObtenerConstanciaEvaluacion ─> ObtenerRevisionEvaluacion (existente)
                                                   ├─> ObtenerEncabezadoDeConstancia
                                                   │     ├─> ActividadQueryPort · MateriaConsultaPort
                                                   │     └─> EstudianteConsultaPort · ComisionConsultaPort ─> Identidad (publico.py)
                                                   └─> ConstanciaPdfPort ─> adaptador fpdf2 (hilo aparte)
```

**La constancia reutiliza la revisión.** `ObtenerRevisionEvaluacion` ya exige que la evaluación sea del estudiante
y esté finalizada (404 y 422), y ya aplica la regla de la respuesta correcta. El caso de uso nuevo la llama y le
suma los datos del encabezado; no repite ninguna regla.

**La revisión gana tres datos:** `actividad_id`, `estudiante_id` y `finalizada_en`. `Evaluacion` registra
`finalizada_en` al aplicar `EvaluacionFinalizada`, que ya está guardado: no hay evento ni migración nuevos. La
respuesta HTTP de la revisión no cambia: el presentador sigue armando los mismos campos.

**El documento es un valor, no un archivo.** El caso de uso arma un `ConstanciaEvaluacion` (datos, preguntas con su
texto ya resuelto, horas en UTC-3) y el puerto devuelve los bytes. El texto de «Respuesta» y de «Respuesta
correcta» se resuelve en la entidad, de modo que el adaptador solo dibuja.

**El adaptador no toca la base.** Recibe el valor ya armado y genera el PDF en `asyncio.to_thread`.

**API:** `GET /evaluaciones/{id}/constancia`, solo estudiante (el docente recibe 403), `200` con `application/pdf`
y `Content-Disposition: attachment; filename=…`. *Desvío:* sin `filename*`, porque el nombre siempre sale en ASCII. Router y controller propios, para no acercar
los de la revisión a `max_cbo`.

**Frontend:** el cliente de API suma una descarga con el JWT (devuelve el archivo y su nombre). El botón vive en
`RevisionEvaluacion`, no en el contenido compartido, así que el docente no lo ve.

## Tareas

| # | Tarea | Archivos |
|---|---|---|
| T1 | `finalizada_en` en `Evaluacion`; tres datos más en la revisión | `entities/evaluacion.py`, `entities/revision_evaluacion.py`, `use_cases/obtener_revision_evaluacion.py` |
| T2 | Valor `ConstanciaEvaluacion`, nombre del archivo, hora de Argentina y puerto `ConstanciaPdfPort` | `entities/constancia.py`, `entities/ports/constancia_pdf_port.py` |
| T3 | Datos del estudiante y horario de la comisión: puertos de Actividad Evaluativa | `entities/ports/estudiante_consulta_port.py`, `entities/ports/comision_consulta_port.py` |
| T4 | Interfaz pública de Identidad: datos de una cuenta y horario de una comisión; adaptadores de Actividad Evaluativa | `src/identidad/publico.py`, `frameworks/adapters/estudiante_consulta_port_in_process.py`, `comision_consulta_port_in_process.py` |
| T5 | Caso de uso | `use_cases/obtener_constancia_evaluacion.py` |
| T6 | Dependencias nuevas y fuente | `pyproject.toml`, `uv.lock`, `frameworks/adapters/fuentes/` (DejaVu y su licencia) |
| T7 | Adaptador `fpdf2` | `frameworks/adapters/constancia_pdf_port_fpdf.py` |
| T8 | Presentador, controller, router, dependencias y `app.py` | `interface_adapters/presenters/`, `controllers/constancia_controller.py`, `frameworks/api/constancia_router.py`, `frameworks/dependencies.py`, `src/app.py` |
| T9 | Instantánea de OpenAPI y tipos del frontend | `tests/unit/inc12/golden/openapi.json`, `api-schema.d.ts` |
| T10 | Descarga con JWT y botón con sus estados | `frontend/src/lib/api-client.ts`, `lib/actividad-evaluativa-api.ts`, `BotonDescargarConstancia.tsx`, `RevisionEvaluacion.tsx` |

Los fakes de `EstudianteConsultaPort` y `ComisionConsultaPort` (`tests/unit/inc2`, `inc3`, `inc5`) se actualizan
con T3. Los tests de frontend van con T10, los de backend en las fases 4 a 6.

## Riesgos

- **Dependencias:** `fpdf2` trae `Pillow` y `fonttools`; `pip-audit` y la imagen Docker lo reflejan. Se mide el
  tamaño de la imagen y la memoria con 50 preguntas (`ADR-037`, punto 5).
- **Verificar el texto del PDF en los tests** necesita un lector de PDF: `pypdf`, solo en el grupo de desarrollo.
- **`max_cbo = 12`:** el caso de uso tiene siete colaboradores; si el trinquete lo marca, se separa el armado del
  valor y el pedido del PDF, no se tipa `object` para esquivar la métrica.
- **Caracteres fuera de la fuente:** un símbolo que DejaVu no tenga no hace fallar el documento; un test lo cubre.
  *Se verificó al implementar:* `fpdf2` lo omite (y lo avisa en el log), no lo reemplaza por «?».
- **Actividad o cuenta que ya no existe:** sin actividad se responde «no existe» (404); sin datos del estudiante o
  de la comisión se imprime «—» en vez de fallar.

## Cambios respecto del plan aprobado (al implementar)

- **El Banco escribe la respuesta como texto.** Tal como se planeó, Actividad Evaluativa nombraba las claves
  `opcion_indice` y `valor`; la guarda de tipos de pregunta (`DM-05`) lo rechaza. Ahora `regla.texto_de_respuesta`
  (Banco) se entrega con el detalle de la pregunta y la revisión trae `texto_propio` y `texto_correcto`.
- **Un caso de uso más, `ObtenerEncabezadoDeConstancia`,** para no pasar de 5 parámetros ni acercar el caso de uso a
  `max_cbo`; el nombre del archivo vive en su propio módulo de `entities/`.
- **CORS expone `Content-Disposition`** (`src/app.py`): sin eso el navegador no lee el nombre del archivo entre
  orígenes. Lo encontró la verificación en navegador real.
- **Tope de DesignReviewer: 163 → 165** (+2 `PrimitiveObsessionAnalyzer` por el `dict` de las reglas de Banco).

**Estado:** aprobado (Víctor, 2026-12-06; sin subtítulo en la revisión) · T1 a T10 implementadas y cerradas

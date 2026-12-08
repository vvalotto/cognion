# Reporte — US-MF-03: El estudiante exporta a PDF su evaluación

**Requerimiento:** `RF-13` · **Issue:** #618 · **ADR:** [`ADR-037`](../../adr/ADR-037-generacion-de-pdf-en-el-servidor.md)
**Spec:** [`US-MF-03`](../../specs/mejoras-v1.2.0/US-MF-03.md) · **Fecha:** 2026-12-06
**Estado:** implementada; falta el PR a `develop`.

## Qué se hizo

- **Pantalla:** botón «Descargar PDF» en la revisión del estudiante (`BotonDescargarConstancia`), con estados
  «Preparando PDF…», éxito («Se descargó …») y error con reintento. La vista del docente no lo trae.
- **API:** `GET /evaluaciones/{id}/constancia` → `application/pdf` con `Content-Disposition: attachment`.
  Solo el estudiante dueño de una evaluación finalizada: docente 403, ajena o inexistente 404, sin finalizar 422.
- **Documento:** estudiante y correo, materia, comisión, actividad, fecha de finalización (UTC-3), «N de M
  correctas» y cada pregunta con su respuesta; la correcta solo donde falló o no respondió; pie con el
  identificador de la evaluación, la hora de generación y la numeración. Fuente DejaVu Sans incrustada.
- **Dominio:** sin comandos ni eventos nuevos. `Evaluacion` registra `finalizada_en`; `RevisionEvaluacion` trae
  `actividad_id`, `estudiante_id`, `finalizada_en` y, por pregunta, `texto_propio` y `texto_correcto`.
- **Dependencias nuevas:** `fpdf2` (con `Pillow` y `fonttools`) y, solo de desarrollo, `pypdf`. Sin migración.

## Criterios de aceptación

- [x] Descargar la constancia de una evaluación finalizada, por el estudiante o por vencimiento.
- [x] La respuesta correcta solo se imprime si falló; «Sin responder» si no contestó.
- [x] Sin finalizar (en curso, suspendida): 422. De otro estudiante o inexistente: 404. Docente: 403.
- [x] Tildes, ñ, comillas tipográficas y «≥» se ven bien.
- [x] Nombre del archivo `evaluacion-{título}.pdf`, sin tildes ni símbolos.
- [x] Una evaluación de 50 preguntas ocupa más de una hoja.
- [x] Botón con estado de preparación, aviso de éxito y de error con reintento; el docente no lo ve.

## Diferencias con el plan

| Diferencia | Motivo |
|---|---|
| El Banco escribe la respuesta como texto (`regla.texto_de_respuesta`) y la revisión trae `texto_propio`/`texto_correcto` | El plan hacía que Actividad Evaluativa nombrara `opcion_indice` y `valor`; la guarda `DM-05` lo rechaza |
| Caso de uso extra `ObtenerEncabezadoDeConstancia` y `nombre_de_archivo` en su módulo | DesignReviewer marcó 3 advertencias nuevas; se resolvieron separando responsabilidades |
| CORS expone `Content-Disposition` | Sin eso el navegador guardaba `evaluacion.pdf`: lo encontró la verificación en navegador real |
| Sin `filename*` en el header | El nombre siempre sale en ASCII |
| Un carácter sin glifo se omite, no se reemplaza por «?» | Es lo que hace `fpdf2`; se verificó y se corrigió el plan |
| Tope de DesignReviewer 163 → 165 | +2 `PrimitiveObsessionAnalyzer` por el `dict` de las reglas de Banco; motivo escrito en el archivo del tope |

## Tests

| Nivel | Casos |
|---|---|
| Unitarios backend (constancia, nombre de archivo, caso de uso, adaptador con `pypdf`, controller, reglas de Banco, CORS) | 34 |
| Integración (API y base) | 9 |
| Escenarios BDD (`@backend`) | 11 |
| Frontend (Vitest: botón, descarga, guardado, revisión del estudiante y del docente) | 10 |

Suite completa del backend: **3278 pasan, 3 omitidos** (61 min), sobre una base temporal. Frontend: 959 pasan.
Instantánea de OpenAPI y tipos del frontend regenerados.

## Calidad

Datos de [`US-MF-03-quality.json`](../../../quality/reports/mejoras-v1.2.0/US-MF-03-quality.json).

| Métrica | Valor | Umbral | Estado |
|---|---|---|---|
| Pylint (23 archivos de `src/` tocados) | 9,72 | ≥ 8,0 | ✅ |
| Complejidad ciclomática | promedio 1,73; ninguna función sobre 10 | ≤ 10 | ✅ |
| Índice de mantenibilidad | mínimo 50,3 | > 20 | ✅ |
| Cobertura del backend | 97,48 % (capas internas 98 %, `frameworks/` 96 %) | ≥ 95 % | ✅ |
| `import-linter` | 12 contratos | 0 rotos | ✅ |
| DesignReviewer | 165 advertencias, 0 bloqueantes | tope 165 (subió de 163) | ✅ |

`ruff`, `mypy`, `tsc` y `oxlint` sin errores. Los errores de CodeGuard son herramientas no instaladas (`vulture`,
`codespell`) y timeouts internos; mypy y pylint se corrieron aparte.

## Medición del ADR-037 (50 preguntas)

PDF de 32 KiB; 2 a 3 s de generación (con la suite corriendo en paralelo), fuera del loop de eventos; +19 MB de
memoria. Dependencias nuevas: unos 30 MB instalados (`Pillow` 13, `fonttools` 15, `fpdf2` 1,5) y 1,4 MB de fuentes.

## Verificación en navegador real

Base descartable: descarga con el nombre correcto, aviso de éxito, aviso de error con el servidor caído, vista de
375 px, PDF abierto y revisado a ojo (datos, hora en UTC-3, respuestas, acentos). Sin errores de consola atribuibles.

## Sin verificar

- Tamaño de la imagen Docker (no hay Docker local).
- Vista del docente sin botón: cubierta por Vitest, no probada en el navegador.
- Celular real; CI (corre al abrir el PR); `pip-audit` y `npm audit`.
- En la primera corrida de Vitest falló una vez un test de la vista del docente que esta historia no toca; aislado
  pasó 3 de 3 y la repetición sin carga pasó los 959. Lo atribuyo a carga, sin poder confirmarlo.

## Pendiente

- Para `BL-020`: `README.md`, `docs/INSTALACION.md` y `CLAUDE.md`.
- `US-MF-04` reutiliza `fpdf2` y el puerto de PDF.

## Lecciones

- La verificación en navegador real encontró lo que Vitest con `fetch` mockeado no ve: CORS oculta
  `Content-Disposition`.
- Las guardas de arquitectura de otras iteraciones atrapan diseño apurado: nombrar claves del contenido fuera del
  Banco se descubrió recién en la corrida completa. Conviene correr `tests/unit/inc12` antes de cerrar la fase 3.

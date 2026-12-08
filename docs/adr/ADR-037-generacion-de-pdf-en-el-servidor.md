# ADR-037 — Los PDF se generan en el servidor, con `fpdf2`

**Estado:** Aceptado (Víctor, 2026-12-06)
**Fecha:** 2026-12-06
**Origen:** Issue [#618](https://github.com/vvalotto/cognion/issues/618) (`US-MF-03`); lo reutiliza `US-MF-04` (#619);
decisión de Víctor del 2026-12-06 y [plan de mejoras](../plans/mejoras-v1.2.0/plan.md) §4.3.

---

## Contexto

Dos mejoras entregan documentos PDF: la constancia de la evaluación del estudiante (`US-MF-03`) y el reporte de
cierre de una comisión (`US-MF-04`). Hoy no hay ninguna librería de PDF. Condiciones del entorno:

- Una sola instancia de la aplicación y un solo proceso (`IM-05`): las sesiones en vivo comparten el loop de
  eventos con cualquier tarea que se ejecute en él.
- Servidor previsto de poca memoria (una VM de 969 MB en la prueba de GCP) e imagen Docker por versión.
- El documento sirve como evidencia: tiene que verse igual en cualquier dispositivo y llevar datos que registra
  el servidor (fecha, identificador), no el cliente.

## Opciones consideradas

- **A. Imprimir desde el navegador.** Una vista imprimible y el usuario elige «Guardar como PDF». No suma
  dependencias, pero el resultado depende del navegador y del celular, el nombre y el paginado no se controlan,
  y no hay archivo que el servidor haya producido.
- **B. `fpdf2` en el servidor.** Librería de Python con licencia LGPL; su rueda pesa 0,4 MB y exige `Pillow`
  (rueda binaria de unos 7 MB, ya compilada para Linux x86-64 y arm64) y `fonttools` (1,3 MB, Python puro). No pide
  paquetes del sistema operativo.
- **C. `reportlab` en el servidor.** Más completa para maquetar tablas y gráficos; su rueda pesa 2 MB y exige
  también `Pillow` y `charset-normalizer`. Licencia BSD.
- **D. `WeasyPrint`.** Convierte HTML a PDF, pero depende de bibliotecas del sistema (Pango): complica la imagen
  y las instalaciones locales.

## Decisión

**B.** Los PDF se generan en el servidor con `fpdf2`.

1. **Puerto propio por contexto.** Cada caso de uso define su puerto de generación en `entities/ports/` y el
   adaptador con `fpdf2` vive en `frameworks/adapters/`. Ningún caso de uso ni entidad importa la librería.
   `US-MF-04` decide si se extrae una pieza común a `shared/` cuando tenga su segundo uso real.
2. **Fuera del loop.** El adaptador arma el documento con datos ya leídos, en un hilo aparte
   (`asyncio.to_thread`), sin sesión de base de datos dentro: no frena las sesiones en vivo.
3. **Fuente incluida.** Las fuentes estándar de PDF solo cubren Latin-1 y los enunciados pueden llevar otros
   caracteres. Se incluye en el repositorio una fuente con licencia libre (DejaVu Sans) y se incrusta solo lo usado.
4. **Hora del documento.** Se imprime en hora de Argentina (UTC-3, sin horario de verano), con un desplazamiento
   fijo, para no depender de la base de zonas horarias del sistema.
5. **Medición.** Al implementar `US-MF-03` se miden el tamaño de la imagen antes y después, y la memoria al generar
   una constancia de 50 preguntas; el resultado se asienta en el reporte.

## Justificación

La opción A es la más simple pero no entrega un documento confiable como evidencia. `WeasyPrint` obliga a tocar el
sistema operativo. Entre las dos librerías de Python, `fpdf2` alcanza para una constancia y un reporte de tablas, y
agrega menos peso; `reportlab` se justificaría solo si el reporte de comisión necesitara gráficos, cosa que se
puede resolver con tablas.

## Impacto en Configuración

- Dependencias nuevas de ejecución en `pyproject.toml` y `uv.lock`: `fpdf2` y, por transitividad, `Pillow` y
  `fonttools`. Sin paquetes del sistema.
- Archivo nuevo en el repositorio: la fuente, con su licencia.
- La instantánea de OpenAPI y los tipos del frontend se regeneran (ruta nueva).
- `pip-audit` pasa a cubrir las tres dependencias nuevas.

## Consecuencias

- ✅ El documento sale igual en cualquier dispositivo y se genera sin tocar el sistema operativo.
- ✅ Las sesiones en vivo no se ven afectadas, porque la generación corre en un hilo aparte.
- ⚠️ La imagen Docker crece unos 10 MB por `Pillow` y `fonttools`.
- ⚠️ El diseño del documento es código en el adaptador: un cambio de formato es un cambio de versión.
- ⚠️ Una constancia muy larga ocupa memoria mientras se arma; la actividad no tiene un máximo de preguntas, así que la medición del punto 5 con 50 preguntas es la referencia y, si hiciera falta, se acota después.

---

## Nota (2026-12-07, `US-MF-04b`)

Con el segundo documento (el reporte de cierre de comisión) la pieza común se extrajo: `shared/frameworks/pdf/`
(documento base y fuentes) y `shared/entities/hora_argentina.py`. Cada contexto conserva su puerto y su adaptador.

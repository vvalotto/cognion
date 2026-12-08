# Reporte — US-MF-01: El docente importa preguntas al banco desde un archivo JSON

**Requerimiento:** `RF-07` según [`ADR-036`](../../adr/ADR-036-importacion-de-preguntas-desde-json.md) · **Issue:** #616 ·
**Spec:** [`US-MF-01`](../../specs/mejoras-v1.2.0/US-MF-01.md) · **Fecha:** 2026-12-05
**Estado:** implementada; falta el PR a `develop`.

## Qué se hizo

- **Pantalla** `/materias/:materiaId/banco/importar`, con el botón «Importar desde JSON» en el banco: elegir archivo,
  errores por pregunta, vista previa, aviso de unidades y temas nuevos, resultado y reintento ante fallas.
- **API:** `POST /preguntas/importacion/vista-previa` (no escribe) y `POST /preguntas/importacion` (todo o nada).
- **Dominio:** análisis puro del archivo (errores, duplicadas, pares nuevos) con las mismas reglas que la carga manual.
- **Skill** `generar-preguntas` con su JSON Schema, y archivo de ejemplo que descarga «Ver el formato».
- Sin migración. Sin dependencias nuevas de ejecución; `jsonschema` solo de desarrollo.

## Criterios de aceptación

- [x] Vista previa sin escribir.
- [x] Importar deja las preguntas activas con sus metadatos.
- [x] Errores de varias preguntas a la vez, con posición y campo; con errores no se guarda ninguna.
- [x] Archivo rechazado con su motivo (más de 200, sin preguntas, versión, campo desconocido).
- [x] Duplicadas contra el banco y dentro del archivo, omitidas e informadas.
- [x] Mismo enunciado con otras opciones se agrega.
- [x] Tema nuevo avisado, sin bloquear.
- [x] Docente sin la materia: 403.
- [x] El JSON Schema y el servidor aceptan y rechazan lo mismo en los casos de ejemplo.

## Diferencias con el plan

| Diferencia | Motivo |
|---|---|
| La vista previa tiene su propio controller | Con uno solo, la historia subía 3 advertencias de DesignReviewer por encima del tope (166). Se separó por consulta y comando; el tope no se tocó |
| El cliente de API es `lib/importacion-api.ts` | Separado del cliente del banco |

## Tests

| Nivel | Casos |
|---|---|
| Unitarios (`tests/unit/banco_preguntas/`) | 54 |
| Integración (`tests/integration/banco_preguntas/`) | 2 |
| Escenarios BDD (`tests/features/banco_preguntas/`) | 14 |
| Frontend (Vitest: pantalla nueva y botón del banco) | 10 |

Suite completa del backend sobre `cognion_test`: **3147 pasan, 7 omitidos** (56 min). Instantánea de OpenAPI
regenerada: solo altas (2 rutas y 8 esquemas).

## Calidad

Datos de [`US-MF-01-quality.json`](../../../quality/reports/mejoras-v1.2.0/US-MF-01-quality.json).

| Métrica | Valor | Umbral | Estado |
|---|---|---|---|
| Pylint (archivos tocados) | 9,80 | ≥ 8,0 | ✅ |
| Complejidad ciclomática | promedio 1,77; ninguna función sobre 10 | ≤ 10 | ✅ |
| Índice de mantenibilidad | promedio 73,9; mínimo 43,2 | > 20 | ✅ |
| Cobertura del backend | 97,27 % (capas internas 98 %, `frameworks/` 95 %) | ≥ 95 % | ✅ |
| Frontend, archivos nuevos | líneas 96 %, ramas 88 % | ≥ 80 % | ✅ |
| `import-linter` | 12 contratos | 0 rotos | ✅ |
| DesignReviewer | 166 advertencias, 0 bloqueantes | tope 166 | ✅ |

### Detalle de CodeGuard (14 archivos)

| Check | Errores | Avisos | Info |
|---|---|---|---|
| Complexity | 0 | 0 | 14 |
| DeadCode | 14 | 0 | 0 |
| Maintainability | 0 | 0 | 14 |
| PEP8 | 0 | 5 | 11 |
| Pylint | 2 | 2 | 10 |
| Security | 0 | 0 | 14 |
| Spelling | 14 | 0 | 0 |
| Types | 1 | 0 | 13 |
| UnusedImports | 0 | 0 | 14 |

Los errores de `DeadCode` y `Spelling` son herramientas no instaladas (`vulture`, `codespell`); los de `Pylint`,
`Types`, timeouts internos. Los avisos son líneas largas y puntajes parciales de pylint.
mypy y pylint se corrieron aparte y pasan.

## Verificación en navegador real

Con una base descartable y un docente de prueba: archivo con errores, vista previa, importación, archivo sin
preguntas nuevas, archivo de ejemplo y listado del banco, sin errores de consola.

## Sin verificar

- El selector de archivos del sistema: la elección se simuló desde la consola del navegador.
- El skill `generar-preguntas` con material real del docente.

## Pendiente

- Para `BL-020`: `README.md` y `docs/INSTALACION.md` todavía dan la importación por no incluida.
- Fuera de alcance, según la spec: elegir qué omitir, editar en la vista previa y exportar el banco.

## Lecciones

- Correr el trinquete de DesignReviewer apenas están los controllers, no en la fase de calidad.
- La suite completa tarda alrededor de una hora en esta máquina: conviene lanzarla una sola vez, con el diseño cerrado.

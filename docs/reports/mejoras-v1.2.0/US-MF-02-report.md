# Reporte — US-MF-02: El docente elimina una actividad que nadie inició

**Requerimiento:** `RF-11b` y `RF-08` · **Issue:** #617 ·
**Spec:** [`US-MF-02`](../../specs/mejoras-v1.2.0/US-MF-02.md) · **Fecha:** 2026-12-05
**Estado:** implementada; falta el PR a `develop`.

## Qué se hizo

- **Pantallas:** botón «Eliminar» en el detalle de una actividad sin evaluaciones, en las sesiones de la comisión y en
  la sala de espera; confirmación en `EliminarActividad` y `EliminarSesionEnVivo`; casilla de aviso por correo.
- **API:** `POST /actividades/{id}/eliminar` y `POST /sesiones-en-vivo/{id}/eliminar` (204).
- **Dominio:** eventos `ActividadEvaluativaEliminada` y `SesionEnVivoEliminada`; lo eliminado no existe para
  ninguna operación, lista ni estadística.
- **Notificaciones:** aviso «Actividad eliminada», solo si se pide y la actividad no está cerrada ni vencida.
- Sin migración. Sin dependencias nuevas. Sin restaurar.

## Criterios de aceptación

- [x] Eliminar una actividad sin evaluaciones: programada, en curso, cerrada o vencida.
- [x] Con evaluaciones se rechaza; la sesión iniciada o finalizada, también.
- [x] Aviso por correo solo a pedido y solo si la actividad no terminó.
- [x] Sesión en espera con estudiantes en la sala: ven que se canceló.
- [x] Eliminar una sesión cancelada.
- [x] Permisos como al cerrar (período abierto) y al cancelar (sesión): 403 sin ellos.
- [x] Lo eliminado no admite ninguna operación ni cuenta en la completitud.

Aceptado y escrito en la spec: si un estudiante inicia en el mismo instante en que se elimina un período abierto,
queda una evaluación sin efecto.

## Diferencias con el plan

| Diferencia | Motivo |
|---|---|
| La regla de eliminar está en `entities/eliminacion.py` y `entities/vigencia.py`, no en cada agregado | No acercar los agregados a `max_cbo` |
| Las pantallas nuevas cargan con `useConsulta` | Guarda `FE-02` |
| Base `HechoSinDatos` para seis eventos y un parámetro menos en `_persistir` (respuesta en vivo) | No subir el tope de DesignReviewer. Toca código anterior; la forma guardada de los eventos no cambia |
| `scripts/metricas_de_proceso.py` agrupa las historias `US-MF` | Su test fallaba con los trackers nuevos |

## Tests

| Nivel | Casos |
|---|---|
| Unitarios (eliminación, aviso y métricas) | 32 |
| Integración (lectores de Actividad Evaluativa y Analytics) | 14 |
| Escenarios BDD | 26 |
| Frontend (Vitest) | 15 |

Suite completa del backend: **3224 pasan, 2 omitidos** (27 min), sobre una base temporal. Frontend: 949 pasan.
Instantánea de OpenAPI y tipos del frontend regenerados.

## Calidad

Datos de [`US-MF-02-quality.json`](../../../quality/reports/mejoras-v1.2.0/US-MF-02-quality.json).

| Métrica | Valor | Umbral | Estado |
|---|---|---|---|
| Pylint (26 archivos de `src/` tocados) | 9,73 | ≥ 8,0 | ✅ |
| Complejidad ciclomática | promedio 1,81; ninguna función sobre 10 | ≤ 10 | ✅ |
| Índice de mantenibilidad | promedio 75,8; mínimo 45,2 | > 20 | ✅ |
| Cobertura del backend | 97,52 % (capas internas 98 %, `frameworks/` 96 %) | ≥ 95 % | ✅ |
| `import-linter` | 12 contratos | 0 rotos | ✅ |
| DesignReviewer | 163 advertencias, 0 bloqueantes | tope 163 (bajó de 166) | ✅ |

`ruff`, `mypy`, `tsc` y `oxlint` sin errores.

### Detalle de CodeGuard (26 archivos)

| Check | Errores | Avisos | Info |
|---|---|---|---|
| Security | 0 | 0 | 26 |
| PEP8 | 0 | 10 | 23 |
| Complexity | 0 | 0 | 26 |
| DeadCode | 26 | 0 | 0 |
| Maintainability | 0 | 0 | 26 |
| Pylint | 0 | 4 | 22 |
| Spelling | 26 | 0 | 0 |
| Types | 2 | 0 | 24 |
| UnusedImports | 3 | 0 | 23 |

Los errores de `DeadCode` y `Spelling` son herramientas no instaladas (`vulture`, `codespell`); los de `Types` y
`UnusedImports`, timeouts internos. mypy y pylint se corrieron aparte.

## Verificación en navegador real

Base descartable y correo falso: actividad sin uso eliminada con dos correos; actividad iniciada sin botón; botones
de comisión y sala de espera; estudiante en la sala que ve «El Docente canceló la sesión» y, al recargar, «Esta
sesión ya no está disponible». Sin errores de consola.

## Sin verificar

- CI: se corre al abrir el PR.
- Celular real.
- `pip-audit` y `npm audit` (no hay dependencias nuevas).
- La eliminación vista desde el estudiante se disparó por la API, no desde la pantalla del docente.

## Pendiente

- Para `BL-020`: `README.md`, `docs/INSTALACION.md` y `CLAUDE.md`.

## Lecciones

- Quien reconstruye muchos streams necesita omitir las eliminadas antes de reconstruir: un test por lector.
- Un evento nuevo sin datos ya no necesita repetir la serialización: hereda de `HechoSinDatos`.

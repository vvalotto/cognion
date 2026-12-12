# Plan de la iteración correctiva 2 — Revisión técnica

> Estado documental: **aprobado** por Víctor el 2026-12-12
> Fuente de verdad para: alcance, orden y criterio de cierre de esta iteración
> Línea base de partida: [`BL-021`](../../../.cm/baselines/BL-021-correctiva-revision-tecnica-v1-2-1.md) (`v1.2.1`, publicada)
> Línea base de salida: `BL-022` (versión propuesta `v1.2.2`)
> Origen: tanda 2 del [plan consolidado](../../revision-tecnica-2026-12/aplicacion/resumen-y-plan-consolidado.md)

## 1. Encuadre

La tanda 1 del plan consolidado («antes de usarlo con una comisión real») salió completa en `v1.2.1`. Esta iteración toma
la tanda 2, **defectos concretos y baratos**: no hay funcionalidad nueva, solo reglas que hoy se comprueban de menos.
Sigue el mismo esquema que la primera: una historia por Issue, `/implement-us` con la reproducción del defecto como test,
UAT al final y cierre con baseline.

## 2. Alcance y orden

| Orden | Historia | Issue | Pasos del plan | Contextos | Estimado del plan |
|---|---|---|---|---|---|
| 1 | `US-RT-07` — Edición de verdadero/falso y tests de materias | [#772](https://github.com/vvalotto/cognion/issues/772) | `BAN-PR-02`, `BAN-PR-05` | Banco de Preguntas | 3 h |
| 2 | `US-RT-06` — Avisos por correo | [#771](https://github.com/vvalotto/cognion/issues/771) | `NOT-PR-05`, `NOT-PR-02`, `NOT-PR-03` | Notificaciones | 8 h |
| 3 | `US-RT-05` — Bajas de comisión y estudiante, invitaciones y comisiones cerradas | [#770](https://github.com/vvalotto/cognion/issues/770) | `IDE-PR-09`, `IDE-PR-03`, `IDE-PR-05`, `IDE-PR-04`, `APP-PR-01` | Identidad, con consultas a Actividad Evaluativa | 14 h |

El orden va de menor a mayor: la primera fija el ritmo; la última es la más grande y la única con una decisión de dominio.

## 3. Decisiones

| Decisión | Resolución | Quién y cuándo | Afecta |
|---|---|---|---|
| Al eliminar una comisión con invitaciones, ¿se borran o la baja es lógica? | **Baja lógica** | Víctor, 2026-12-12 | `US-RT-05` (`IDE-PR-04`) |

## 4. Fuera de la iteración

| Qué | Por qué | Cuándo |
|---|---|---|
| `US-RT-08` ([#773](https://github.com/vvalotto/cognion/issues/773)) y `US-RT-09` ([#774](https://github.com/vvalotto/cognion/issues/774)) | Son lo que se necesita antes de publicar fuera de la red local; `US-RT-09` además espera una medición con 60 destinatarios | Con el ensayo del servidor ([#624](https://github.com/vvalotto/cognion/issues/624)) |
| `US-RT-10` ([#775](https://github.com/vvalotto/cognion/issues/775)) | Consistencia de reglas repetidas, con dos criterios por decidir | Cuando convenga |
| `US-RT-11` ([#776](https://github.com/vvalotto/cognion/issues/776)) | Limpieza de menores de CodeGuard; no corrige nada visible | Puede sumarse a esta iteración si Víctor lo pide |
| [#764](https://github.com/vvalotto/cognion/issues/764) | Funcionalidad con cambio de modelo y decisiones abiertas, no una corrección | Plan de mejoras propio |

## 5. Reglas que condicionan las tres

| Regla | Qué implica |
|---|---|
| Interfaz pública entre contextos (`ADR-033`) | `US-RT-05` consulta actividades, sesiones y participaciones por un puerto propio y `publico.py`, nunca importando del otro contexto |
| Eventos tipados y versionados (`ADR-002`) | Los eventos guardados no se reescriben; un cambio de comportamiento se resuelve al leer |
| La corrección entra con el test de su reproducción | El test falla contra el código de `v1.2.1` y pasa con el cambio |
| Los repositorios hacen `flush()`, no `commit()` (`ADR-028`) | Un script o test que escriba por un repositorio usa `unidad_de_trabajo()` |
| Si cambia la API: regenerar `tests/unit/inc12/golden/openapi.json` y correr `npm run tipos` | El CI falla si los tipos quedan atrasados |
| Trinquete de DesignReviewer en 164 y `max_cbo = 12` | Una historia que sube las advertencias separa por responsabilidad, no sube el tope |
| Si una historia migra datos | Aborta sin cambiar nada ante datos que no puede resolver, como en `US-RT-04`, y se declara en el `CHANGELOG` |

## 6. Proceso

1. Un Issue = una rama `feature/US-RT-NN-descripcion` desde `develop` = una spec en `docs/specs/correctiva-rt/` = un PR a `develop`.
2. Cada historia pasa por `/implement-us` (fases 0 a 9) y su reporte queda en `docs/reports/correctiva-rt/`.
3. Al mergear: sincronizar `develop`, borrar la rama y cerrar el Issue con los SHA de sus commits.
4. Si una historia toca `frontend/`, necesita el artefacto de diseño aprobado en `docs/design/ux/` antes de escribir código.

## 7. Criterio de cierre (`BL-022`)

- Las tres historias mergeadas, sus Issues cerrados y el Milestone sin abiertos.
- Suite, contratos de `import-linter`, guardas y DesignReviewer en verde; cobertura no menor que la de `BL-021` (97,48 %).
- UAT (Capa 1 y Capa 2) y verificación en navegador real de lo que cambie en pantalla, sin hallazgos 🔴; evidencia en `quality/reports/uat/correctiva-v1.2.2/`.
- Matriz de trazabilidad, `CHANGELOG [1.2.2]`, `CLAUDE.md`, `PLAN_v2` y mapa documental al día.
- Publicación con autorización de Víctor: PR `develop` → `main`, tag `v1.2.2` y release.

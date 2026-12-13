# Plan de la iteración correctiva 3 — Revisión técnica

> Estado documental: **aprobado** por Víctor el 2026-12-13
> Fuente de verdad para: alcance, orden y criterio de cierre de esta iteración
> Línea base de partida: [`BL-022`](../../../.cm/baselines/BL-022-correctiva-2-revision-tecnica-v1-2-2.md) (`v1.2.2`, publicada)
> Línea base de salida: `BL-023` (versión propuesta `v1.2.3`)
> Origen: tanda 3 del [plan consolidado](../../revision-tecnica-2026-12/aplicacion/resumen-y-plan-consolidado.md)

## 1. Encuadre

Es la primera de tres iteraciones de mantenimiento: **correctiva** (esta, `v1.2.3`), **adaptativa** (`v1.2.4`: límite a la
recuperación de contraseña y envío fuera del request, cuenta SMTP real, dependencias) y **perfectiva** (`v1.3.0`:
[#764](https://github.com/vvalotto/cognion/issues/764), un estudiante en varias materias). El ensayo del servidor
([#624](https://github.com/vvalotto/cognion/issues/624)) queda fuera hasta que haya servidor.

Esta iteración cierra los defectos y las reglas repetidas que quedaron de la revisión técnica y no necesitan servidor ni
medición. No hay funcionalidad nueva. Sigue el esquema de las dos anteriores: una historia por Issue, `/implement-us` con la
reproducción del defecto como test, UAT al final y cierre con baseline.

## 2. Alcance y orden

| Orden | Historia | Issue | Pasos del plan | Contextos | Estimado del plan |
|---|---|---|---|---|---|
| 1 | `US-RT-11` — Limpieza de hallazgos menores de CodeGuard | [#776](https://github.com/vvalotto/cognion/issues/776) | 13 hallazgos `*-CG-*` | Todos | 4 h (aprox.) |
| 2 | `US-RT-08` — Sesión de cuentas dadas de baja y alcance de cada docente | [#773](https://github.com/vvalotto/cognion/issues/773) | `TRA-PR-01`, `ACT-PR-05`, `ACT-PR-04` | Transversal, Actividad Evaluativa | 11 h |
| 3 | `US-RT-10` — Consistencia de reglas repetidas y criterio de los informes | [#775](https://github.com/vvalotto/cognion/issues/775) | `BAN-PR-03`, `BAN-PR-04`, `IDE-PR-07`, `ANA-PR-02` | Banco, Identidad, Analytics | 11 h (`BAN-PR-06` sale, ver §4) |

La limpieza va primero porque es mecánica, deja el código sin ruido y no depende de ninguna decisión. `US-RT-08` sigue por
tocar seguridad. `US-RT-10` va última: es la más grande y la única con dos decisiones por tomar.

## 3. Decisiones (aprobadas por Víctor el 2026-12-13)

| Decisión | Propuesta | Bloquea | Estado |
|---|---|---|---|
| ¿La baja de una cuenta corta la sesión al instante? | Sí: el token deja de valer en el siguiente pedido (enmienda de `ADR-013`) | `US-RT-08` (`TRA-PR-01`) | Resuelta: propuesta aprobada por Víctor, 2026-12-13 |
| ¿Qué admite una materia dada de baja? | Consultar sí; crear preguntas, comisiones o actividades no | `US-RT-10` (`BAN-PR-03`) | Resuelta: propuesta aprobada por Víctor, 2026-12-13 |
| ¿Los informes cuentan lo no respondido como incorrecto? | Sí, igual que la nota final | `US-RT-10` (`ANA-PR-02`) | Resuelta: propuesta aprobada por Víctor, 2026-12-13 |

## 4. Fuera de la iteración

| Qué | Por qué | Cuándo |
|---|---|---|
| `BAN-PR-06` (base común de los tipos de pregunta) | El plan lo marca «solo si se agrega un tipo»; hoy no hay un tercer tipo | Si algún día se agrega un tipo |
| `US-RT-09` ([#774](https://github.com/vvalotto/cognion/issues/774)) | Espera una medición con 60 destinatarios y la decisión sobre `ADR-006` | Iteración adaptativa |
| [#624](https://github.com/vvalotto/cognion/issues/624) | Necesita un servidor | Cuando exista |
| [#764](https://github.com/vvalotto/cognion/issues/764) | Funcionalidad con cambio de modelo y decisiones abiertas | Iteración perfectiva |

## 5. Reglas que condicionan las tres

| Regla | Qué implica |
|---|---|
| Interfaz pública entre contextos (`ADR-033`) | `US-RT-08` y `US-RT-10` cruzan contextos solo por puertos y `publico.py` |
| Un solo servicio de autorización por regla | Las reglas repetidas se unifican en un lugar y los dos usos lo llaman; no se copia otra vez |
| La corrección entra con el test de su reproducción | El test falla contra el código de `v1.2.2` y pasa con el cambio |
| Los repositorios hacen `flush()`, no `commit()` (`ADR-028`) | Un script o test que escriba por un repositorio usa `unidad_de_trabajo()` |
| Si cambia la API: regenerar `tests/unit/inc12/golden/openapi.json` y correr `npm run tipos` | El CI falla si los tipos quedan atrasados |
| Trinquete de DesignReviewer en 161 y `max_cbo = 12` | Una historia que sube las advertencias separa por responsabilidad, no sube el tope; `US-RT-11` puede bajarlo |
| `US-RT-11` no cambia comportamiento | Los tests existentes pasan sin tocarse; si uno cambia, es una corrección y no una limpieza |
| Si una historia migra datos | Aborta sin cambiar nada ante datos que no puede resolver y se declara en el `CHANGELOG` |

## 6. Proceso

1. Un Issue = una rama `feature/US-RT-NN-descripcion` desde `develop` = una spec en `docs/specs/correctiva-rt/` = un PR a `develop`.
2. Cada historia pasa por `/implement-us` (fases 0 a 9) y su reporte queda en `docs/reports/correctiva-rt/`.
3. Al mergear: sincronizar `develop`, borrar la rama y cerrar el Issue con los SHA de sus commits.
4. Si una historia toca `frontend/`, necesita el artefacto de diseño aprobado en `docs/design/ux/` antes de escribir código.
5. Un PR de solo documentación sale con el CI liviano; separar la documentación del código cuando se pueda.

## 7. Criterio de cierre (`BL-023`)

- Las tres historias mergeadas, sus Issues cerrados y el Milestone sin abiertos.
- Suite, contratos de `import-linter`, guardas y DesignReviewer en verde; cobertura no menor que la de `BL-022` (97,90 %).
- UAT (Capa 1 y Capa 2) y verificación en navegador real de lo que cambie en pantalla, sin hallazgos 🔴; evidencia en `quality/reports/uat/correctiva-v1.2.3/`.
- Matriz de trazabilidad, `CHANGELOG [1.2.3]`, `CLAUDE.md`, `PLAN_v2` y mapa documental al día.
- Publicación con autorización de Víctor: PR `develop` → `main`, tag `v1.2.3` y release.

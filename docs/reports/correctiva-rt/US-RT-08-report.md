# US-RT-08 — Sesión de cuentas dadas de baja y alcance de cada docente

Issue #773 · Iteración correctiva 3 · Rama `feature/US-RT-08-bajas-y-sesiones`

## Qué se hizo
- **La baja corta la sesión (`TRA-PR-01`).** Cada pedido autenticado y la conexión del canal en vivo comprueban que la cuenta existe y no está deshabilitada (`401`; cierre `1008` en el canal). El puerto `CuentaActivaPort` es de `shared` y se conecta por `src/composicion/` contra `identidad/publico.py`. Una consulta de una sola columna por pedido. El bloqueo temporal no corta la sesión. `ADR-013` enmendado.
- **Una sola regla de acceso (`ACT-PR-05`).** `_autorizacion_docente.py` es el único lugar de la comprobación; el servicio y los casos de uso que tienen el puerto a mano lo usan. `docente_id` es obligatorio: ya no hay un modo «sin filtro» por omisión.
- **Alcance del docente (`ACT-PR-04`).** La revisión (`ObtenerRevisionComoDocenteUseCase`, error `EvaluacionNoAutorizada`) y el listado de sesiones en vivo dan `403` a un docente sin asignación a la comisión.

## Evidencia
`quality/reports/correctiva-rt/US-RT-08-quality.json`: 3740 tests pasan (98,13 %), `mypy`, `ruff` e `import-linter` limpios, DesignReviewer 161/161 sin bloqueantes. 6 escenarios BDD y 5 tests de integración nuevos de la baja y el canal.

## Desviaciones del plan
- **Casos de uso sin pasar por el servicio.** El plan decía que los diez casos de uso delegaban en `VerificarAutorizacionComisionService`; tienen el puerto a mano y cambiar sus constructores rompía decenas de tests, así que comparten el helper del que también depende el servicio. Una sola regla, sin copias.
- **Tokens sin cuenta en los tests.** 52 archivos de test emiten tokens con identificadores inventados. En lugar de crear la cuenta en cada uno, el `conftest` registra por defecto una conexión que dice «activa» para todos (`tests/_cuentas_de_prueba.py`) y solo los tests de esta regla usan `cuentas_reales()`. Los tests que levantan un servidor real sí pasan por la comprobación verdadera y crean la cuenta del administrador.
- **Docente de prueba.** `DOCENTE_DE_PRUEBA` está asignado a toda comisión y materia en el doble de los tests unitarios; los tests que antes omitían `docente_id` lo pasan.

## Incidencias
- `SQLAlchemyUsuarioRepository` subió a WMC 26 (CRITICAL) al sumarle `esta_activa`; se movió a su propio repositorio de consulta.
- Un reescritor automático de tests usó desplazamientos en bytes y puso mal una coma con tildes; se revirtió y se repitió.
- Se mejoraron a mano algunos docstrings que el reemplazo automático dejó largos.

## Fuera de alcance (sin cambios)
Invalidar los tokens al cambiar o resetear la contraseña (`TRA-DI-01`, no reproducido).

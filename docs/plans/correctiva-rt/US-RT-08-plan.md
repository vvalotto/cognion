# Plan de implementación — US-RT-08

**Spec**: `docs/specs/correctiva-rt/US-RT-08.md` · **Perfil**: `clean-architecture-bc` · **Rama**: `feature/US-RT-08-bajas-y-sesiones`
**Escenarios**: `tests/features/transversal/US-RT-08-sesion-y-alcance-docente.feature`

## Diseño

**A. Cuenta activa en cada pedido**
- `shared/entities/ports/cuenta_activa_port.py`: `CuentaActivaPort.esta_activa(usuario_id) -> bool` (existe y no está deshabilitada; el bloqueo temporal no cuenta).
- `identidad/publico.py`: `CuentasDeIdentidad.esta_activa(usuario_id)`.
- `shared/frameworks/cuenta_activa.py`: `CUENTA_ACTIVA = Conexion[CuentaActivaPort]("cuenta activa …")` y una dependency `exigir_cuenta_activa` (usa `SessionDep`).
- `composicion/`: adaptador `CuentaActivaDesdeIdentidad` y su registro en `conectar_contextos()`.
- `build_get_current_user(jwt_issuer, exigir_cuenta_activa)`: después de verificar el token, `401` si la cuenta no está activa. Los cuatro `dependencies.py` la pasan igual que hoy pasan el emisor.
- Canal en vivo: `canal_sesion_en_vivo` comprueba lo mismo con una sesión de base que dura solo la consulta (como `puede_conectar_al_canal`) y cierra con `1008`.
- `ADR-013` enmendado.

**B. Una sola regla**
- `VerificarAutorizacionComisionService` recibe al actor `(usuario_id, rol)` en vez de `docente_id | None`: administrador sin filtro por su rol, docente verificado, cualquier otro rol rechazado.
- Los 10 casos de uso que repiten la comprobación la delegan en el servicio; los routers y controllers dejan de pasar `None` para el administrador.

**C. Alcance del docente**
- `ObtenerRevisionEvaluacionUseCase`: si quien pide es docente, comprueba que está asignado a la comisión del estudiante (`EstudianteConsultaPort`) usando el servicio; `ComisionNoAutorizada` → 403.
- `ListarSesionesEnVivoUseCase`: el docente debe estar asignado a `comision_id` (servicio); `ComisionNoAutorizada` → 403.

## Tareas (orden)

| # | Tarea | Capa | Notas |
|---|-------|------|-------|
| T1 | Tests rojos de reproducción: baja + token (HTTP y canal), bloqueo temporal, revisión ajena, listado ajeno | tests | Deben fallar contra `develop` |
| T2 | Puerto `CuentaActivaPort`, `CuentasDeIdentidad.esta_activa`, adaptador y registro en `composicion/` | shared / identidad / composicion | Sin imports cruzados (`import-linter`) |
| T3 | `get_current_user` comprueba la cuenta; los 4 `dependencies.py` lo cablean | interface_adapters / frameworks | Lo más riesgoso: toca todos los contextos |
| T4 | Canal en vivo comprueba la cuenta (`1008`) | frameworks | Sesión de base corta |
| T5 | Corregir los tests existentes que fabrican un token sin cuenta en la base | tests | Medir cuántos son antes de seguir |
| T6 | `VerificarAutorizacionComisionService` con actor `(usuario_id, rol)`; pasan los 10 casos de uso | use_cases | Sin copias nuevas |
| T7 | Revisión y listado limitados a las comisiones del docente | use_cases / controllers | 403 con el error de dominio existente |
| T8 | Feature + steps BDD (6 escenarios) | tests | Base descartable inline |
| T9 | Gates: ruff, mypy, import-linter, DesignReviewer (trinquete 161, `max_cbo 12`), openapi y `npm run tipos` si cambia la API | calidad | Un controller cerca del umbral se separa por command/query |
| T10 | `ADR-013` enmendado, CHANGELOG, reporte | docs | Fase 8 con aprobación |

## Riesgos
- T3/T5: una consulta más por pedido y tests que fabrican tokens sin cuenta; si son muchos, se resuelve con un helper común de test que crea la cuenta, no desactivando la comprobación.
- T6: `docente_id: UUID | None` aparece en controllers y routers; el cambio de firma toca varios archivos. Se hace por una pasada mecánica y con mypy.
- La suite completa tarda ~30 min: se corre una vez al final, con tests acotados antes.

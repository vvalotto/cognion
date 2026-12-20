# ADR-043 — Se retiran las invitaciones: el estudiante crea su cuenta y se anota solo

**Estado:** Aceptado (aprobado por Víctor, 2026-12-20, con la spec de `US-13.3.4`)
**Fecha:** 2026-12-20
**Origen:** Incremento 13, «un estudiante en varias materias» ([`docs/plans/inc13/plan.md`](../plans/inc13/plan.md)); spec [`US-13.3.4`](../specs/inc13/US-13.3.4.md), Issue [#816](https://github.com/vvalotto/cognion/issues/816). Reemplaza a `ADR-027` (link grupal) y a lo que `ADR-012` decía de la invitación. Retira `RF-01`.

---

## Contexto

La invitación nació para que un estudiante quedara en una comisión: el docente generaba un link (individual, `ADR-012`; grupal, `ADR-027`) y quien lo abría se registraba ya dentro de esa comisión. Con `US-13.2.1` y `US-13.2.2` la cuenta nace sin comisión y el estudiante se anota solo desde «Mis materias» (`RF-25`, `RF-26`). El link dejó de aportar algo que esa pantalla no haga y obliga a sostener su código, sus pantallas, un correo, una tabla y reglas de vencimiento.

## Opciones consideradas

- **Dejar el link como atajo.** Sigue exigiendo mantener todo lo anterior y una segunda forma de entrar a una comisión, con sus propias reglas (cerrada, de baja, un solo uso).
- **Retirarlo (elegida).** Una sola vía de alta, sin credenciales que circulen por el chat de la clase.

## Decisión

1. **Se retiran** el link grupal, la invitación individual por correo, la consulta de una invitación, el registro con invitación y la tabla `invitacion`. Quien llame a esas rutas recibe `404` o `405`.
2. **Los links ya emitidos dejan de servir**, aunque estén vigentes. Se anuncia en el `CHANGELOG`. Quien abre uno ve «Los links de invitación ya no se usan», con «Crear cuenta» e «Ingresar».
3. **La migración borra la tabla y no se deshace con sus datos:** la bajada la recrea vacía.
4. **Las inscripciones ya hechas no cambian:** la inscripción no guarda cómo nació.
5. **Se conservan** el autoregistro (`RF-25`), «Mis materias» (`RF-26`), el alta directa del administrador (`RF-03`) y el envío de correos de la plataforma.

## Consecuencias

- ✅ Una sola forma de entrar a una comisión, y menos código: seis rutas, siete casos de uso, un puerto de correo, un repositorio y tres pantallas.
- ✅ Ya no circula un token de acceso por URL que haya que enmascarar en el log (`US-ADJ-68`).
- ⚠️ **Se pierde el historial de invitaciones** (quién invitó y cuántos se registraron). Nadie lo consulta; el respaldo anterior a la migración lo conserva.
- ⚠️ Un docente que mandó un link por correo antes de actualizar tendrá estudiantes que lo abran y lo encuentren sin efecto; deben usar «Crear cuenta».
- ⚠️ Los scripts y reportes de UAT de baselines anteriores nombran invitaciones: son evidencia de su momento y no se tocan.

## Referencias

- `ADR-012` (política de invitación), `ADR-027` (link grupal), `ADR-020` (autoregistro), `ADR-042` (inscripción como entidad).

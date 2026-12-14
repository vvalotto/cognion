# US-RT-08: Sesión de cuentas dadas de baja y alcance de cada docente

**Estado**: `Aprobada` (Víctor, 2026-12-13)
**Iteración / Sprint**: Iteración correctiva 3 — Revisión técnica, historia 2 de 3
**Tipo**: `fix` (backend; sin pantallas nuevas)
**Bounded Context**: Transversal (`shared`, `composicion`), Identidad (consulta pública) y Actividad Evaluativa
**Hallazgos**: `TRA-DI-01` (`TRA-PR-01`), `ACT-DI-05` y `ACT-SO-01` (`ACT-PR-05`), `ACT-DI-04` (`ACT-PR-04`) de la [revisión técnica](../../revision-tecnica-2026-12/)
**Issue**: [#773](https://github.com/vvalotto/cognion/issues/773)
**Decisión aprobada (Víctor, 2026-12-13)**: la baja de una cuenta corta la sesión en el siguiente pedido (enmienda de `ADR-013`).

---

## Fuente de verdad UX

No cambia ninguna pantalla. Un token de una cuenta dada de baja recibe `401` en cualquier pedido; el frontend ya lleva al ingreso ante un `401`.

---

## Descripción (lenguaje de negocio)

Como **administrador**,
quiero **que dar de baja una cuenta le corte la sesión al instante** y que **un docente solo vea lo de sus comisiones**,
para **sacar a alguien del sistema sin esperar 8 horas y no exponer evaluaciones ajenas**.

---

## Especificación del comportamiento

Estado verificado contra `develop` (`64484fdb`).

### A. La baja corta la sesión (`TRA-PR-01`)

- Cada pedido autenticado, además de la firma y el vencimiento del token, comprueba que **la cuenta existe y no está deshabilitada**. Si no, responde `401` («No autenticado.»).
- La conexión del canal en vivo hace la misma comprobación y se rechaza con el código `1008`.
- Un bloqueo temporal por intentos fallidos **no** corta la sesión abierta (solo impide un ingreso nuevo, como hoy).
- Identidad ya no se importa desde `shared`: la comprobación es un puerto de `shared` que se conecta por `src/composicion/` contra `src/identidad/publico.py` (`ADR-033`).
- Cuesta una consulta por pedido. Se acepta (escala de 30 a 60 alumnos por comisión).
- Se enmienda `ADR-013`: dice que no hay lista de tokens revocados y ahora aclara que la baja de una cuenta sí es inmediata.

### B. Una sola regla de acceso (`ACT-PR-05`)

- La comprobación «el docente está asignado a la materia o a la comisión» vive en `VerificarAutorizacionComisionService`; los diez casos de uso que la repiten a mano pasan a usarla. No se agrega otra copia.
- Hoy el servicio y las copias omiten la comprobación cuando `docente_id` llega vacío. Pasa a ser explícito: **el administrador no se verifica porque lo dice su rol**, no porque falte un dato; un docente sin identificador se rechaza.

### C. El docente ve solo lo de sus comisiones (`ACT-PR-04`)

- **Revisión de una evaluación** (`GET /evaluaciones/{id}/revision`): un docente solo la ve si está asignado a la comisión del estudiante; si no, `403`. El estudiante sigue viendo solo la suya y el administrador no se filtra.
- **Listado de sesiones en vivo** (`GET /sesiones-en-vivo?comision_id=`): un docente solo lista las de una comisión a la que está asignado; si no, `403`. Sin `comision_id` sigue siendo `422`.

---

## Criterios de aceptación

```gherkin
Escenario: Una cuenta dada de baja pierde la sesión en el siguiente pedido
  Dado un docente con la sesión abierta
  Cuando el administrador da de baja su cuenta
  Entonces su siguiente pedido con el mismo token responde 401

Escenario: Una cuenta dada de baja no entra al canal en vivo
  Dado un docente con token vigente y la cuenta dada de baja
  Cuando intenta conectarse al canal de una sesión de su comisión
  Entonces se rechaza la conexión

Escenario: Un bloqueo temporal no corta la sesión abierta
  Dado un docente con la sesión abierta y la cuenta bloqueada por intentos fallidos
  Cuando pide algo con el mismo token
  Entonces el pedido se atiende

Escenario: Un docente ajeno no ve la revisión de un estudiante
  Dado un docente sin asignación a la comisión del estudiante
  Cuando pide la revisión de su evaluación
  Entonces responde 403

Escenario: Un docente ajeno no lista las sesiones de otra comisión
  Dado un docente sin asignación a una comisión
  Cuando lista las sesiones en vivo de esa comisión
  Entonces responde 403

Escenario: Un docente sin identificador no esquiva la comprobación
  Dado un caso de uso de actividades que recibe a un docente sin identificador
  Cuando se lo ejecuta
  Entonces se rechaza y solo el administrador queda sin filtro
```

---

## Fuera de alcance

- Invalidar los tokens al cambiar o resetear la contraseña (`TRA-DI-01`, por lectura; no se reprodujo).
- Una lista de tokens revocados.
- `ACT-PR-01` a `03` (ya cerrados) y los menores de Actividad Evaluativa.

## Riesgos

- Sube de 0 a 1 la consulta por pedido en los cuatro contextos. Medir el tiempo de la suite de integración antes y después.
- Toca la autenticación de todos los contextos: los tests de integración existentes que fabrican un token sin cuenta en la base fallarán y se corrigen creando la cuenta.

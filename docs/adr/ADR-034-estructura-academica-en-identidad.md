# ADR-034 — La estructura académica sigue dentro de Identidad

**Estado:** Aceptado (Víctor, 2026-12-01)
**Fecha:** 2026-12-01
**Origen:** hallazgo `AC-04` de la revisión de diseño; Iteración 4 del Incremento 12.

---

## Contexto

Identidad es el segundo contexto más grande: 111 archivos y 6.591 líneas, el 28 % del backend (medido el 2026-11-30). Cerca de 2.100 de esas líneas son de materias de comisión, comisiones, invitaciones y asignación de docentes, que no son conceptos de identidad sino de la estructura académica (estimado por nombre de archivo). Por eso los demás contextos consultan comisiones a Identidad.

## Opciones consideradas

- **A. Extraer ahora un contexto «Estructura académica».** Nombres y dependencias más claros, a cambio de mover tablas, rutas y tests sin funcionalidad nueva.
- **B. Dejarlo donde está y fijar cuándo revisarlo.**

## Decisión

**B.** No se extrae. Se vuelve a evaluar cuando ocurra alguna de estas cosas:

1. Un requerimiento agrega un concepto propio de lo académico (cursada o cuatrimestre, correlatividades, regularidad).
2. Otro contexto necesita **escribir** sobre comisiones, no solo consultarlas.
3. Lo académico pasa a ser la mitad o más del código de Identidad.

## Justificación

Es un problema de nombre y de tamaño, no un defecto que se note. Con la interfaz pública de `ADR-033`, lo que los demás consultan sobre comisiones queda detrás de `identidad.publico`, así que una extracción posterior cambia quién publica y no a cada consumidor.

## Consecuencias

- ✅ Sin mover datos ni código en un incremento que busca una versión estable.
- ✅ Hay criterios concretos para reabrirlo.
- ⚠️ Identidad mezcla dos temas y sigue siendo grande.
- ⚠️ Al publicar su interfaz (`US-12.4.2`) conviene separar lo de cuentas de lo de comisiones, para no atarlos más.

# Identidad — Plan de resolución

> Propuesta, sin aprobar. Cubre los hallazgos críticos y mayores. Los esfuerzos son estimaciones.
> Todos los pasos tocan `src/`: van por US-IEDD.

| Paso | Cambio | Resuelve | Esfuerzo | Riesgo |
|---|---|---|---|---|
| **IDE-PR-01** | Contar los intentos fallidos de forma atómica en la base y llevar la regla de bloqueo a la entidad, con test de ráfaga | `DI-01`, `DI-10`, `DR-01` | 4 h | Medio: toca el ingreso |
| **IDE-PR-02** | Validar el largo máximo de la contraseña (o preprocesarla) con un mensaje claro | `DI-04` | 1 h | Bajo; si se preprocesa, no debe invalidar las claves actuales |
| **IDE-PR-03** | Una sola regla de «esta comisión admite un estudiante nuevo» (activa y abierta), usada por todos los caminos | `DI-03`, `DI-06`, `DI-09`, `SO-03` | 3 h | Bajo; completa `INV-ID-24` |
| **IDE-PR-04** | Eliminar comisión: considerar las invitaciones (borrarlas o dar de baja la comisión) | `DI-05` | 2 h | Bajo; requiere decidir cuál de las dos |
| **IDE-PR-05** | Consumir la invitación individual con una actualización condicionada | `DI-02` | 2 h | Bajo |
| **IDE-PR-06** | Objeto de valor para el correo: formato y minúsculas; largos máximos en los esquemas | `DI-07`, `DI-08` | 5 h | **Medio: migración**. Antes hay que buscar correos repetidos en los datos reales |
| **IDE-PR-07** | Usar `exigir_docente_asignado` en los tres casos que lo repiten | `DI-12` | 1 h | Bajo |
| **IDE-PR-08** | Límite de pedidos de recuperación y envío fuera del request | `DI-11` | 3 h | Junto con `NOT-PR-01` y `NOT-PR-04` |
| **IDE-PR-09** | Tests de integración de editar, activar y eliminar cuentas y comisiones | `AA-04` | 3 h | Ninguno; conviene antes de `PR-04` |

## Orden

1. **`IDE-PR-01`**: es el riesgo de seguridad.
2. `IDE-PR-02`, `03`, `09`, `04` y `05`: defectos concretos y baratos.
3. `IDE-PR-06`: antes de cargar datos reales, que es cuando la migración es más fácil.
4. `IDE-PR-07` y `08`.

**Antes de publicar en el servidor de la Facultad** deberían estar `PR-01`, `PR-02`, `PR-06` y
`PR-08`.

## Menores, sin planificar

`IDE-CG-01`, `02`, `IDE-DI-13` a `16`, `20`, `IDE-SO-01`, `02`, `04` a `08`, `IDE-DOC-01`, `02` y las menores de
[`02-designreviewer.md`](02-designreviewer.md).

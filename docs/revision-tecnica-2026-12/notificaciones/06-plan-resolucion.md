# Notificaciones — Plan de resolución

> Propuesta, sin aprobar. Cubre los hallazgos críticos y mayores. Los esfuerzos son estimaciones.

| Paso | Cambio | Resuelve | Vía | Esfuerzo | Riesgo |
|---|---|---|---|---|---|
| **NOT-PR-01** | Tiempo límite en el envío SMTP, configurable, con test contra un servidor que no responde | `DI-02` | US-IEDD (toca `src/shared/`) | 2 h | Bajo |
| **NOT-PR-02** | Unificar los tres casos de uso: un objeto «aviso de actividad», una sola resolución de destinatarios y un solo bucle, con **todo** protegido contra fallas | `DI-01`, `DI-04`, `SO-01`, `SO-02`, `DR-01` a `05` | US-IEDD | 5 h | Medio: cambia `publico.py` y el adaptador de Actividad Evaluativa |
| **NOT-PR-03** | Redacción del correo: fechas en hora de Argentina y texto que distinga «se abrió» de «va a abrir» | `DI-06`, `DI-08` | US-IEDD | 2 h | Bajo; hay que actualizar el test que exige formato ISO |
| **NOT-PR-04** | Decidir si el envío sale del request y revisar `ADR-006`; medir antes la demora con una comisión de 60 | `DI-03` | Decisión y ADR; US-IEDD si se cambia | 2 h para decidir | La implementación puede ser grande |
| **NOT-PR-05** | Excluir las cuentas deshabilitadas de los destinatarios, con test | `DI-10` | US-IEDD (toca `src/identidad/`) | 1 h | Bajo; revisar antes qué otras listas usan esa consulta |

## Orden

1. `NOT-PR-01` y `NOT-PR-05`: baratos y con efecto directo.
2. `NOT-PR-02` y `NOT-PR-03` juntos: tocan los mismos archivos y se prueban igual.
3. `NOT-PR-04`: espera a tener definido el servidor de correo real.

## Menores, sin planificar

`NOT-DI-05` y `NOT-CG-01`/`02` (borrar `frameworks/dependencies.py` o usarlo), `NOT-DI-07` (puerto
atado al email), `NOT-DI-09` (correo del alumno en el log), `NOT-DR-06` a `08`, `NOT-SO-03` a `05`. `DI-05` entra sin
costo si se hace junto con `NOT-PR-02`.

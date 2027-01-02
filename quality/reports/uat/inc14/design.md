# UAT para el Incremento 14 / `v1.4.0` — evaluación de trabajos prácticos

**Procedimiento:** `docs/plans/PROCEDIMIENTO-UAT.md` · **Plan:** [`inc14-trabajos-practicos-plan.md`](../../../../docs/plans/inc14/inc14-trabajos-practicos-plan.md) · **UAT anterior:** [`../inc13/report.md`](../inc13/report.md)
**Estado:** diseñado y corrido el 2027-01-02.

## Objetivo

1. Aceptar de punta a punta `RF-27` a `RF-34`: definir, agrupar, evaluar, cerrar, calcular, resumir y mostrar al estudiante.
2. Comprobar los atributos de calidad del módulo que estaban en «Planificado»: `RNF-SEG-3`, `RNF-TRAZ-1` y `RNF-CONF-2`.
3. Verificar que los datos de una instalación `v1.3.0` sobreviven a las cinco migraciones nuevas.

## Entorno

Local, con el servidor de despliegue (`src.servidor:servidor`), correo en consola y `frontend/dist` compilado con
`VITE_API_BASE_URL=/api`. Bases descartables: **copias de `cognion_validacion`**, la que Víctor usó para la revisión funcional de
`v1.3.0`, migradas con `alembic upgrade head`. No se tocan `cognion`, `cognion_local` ni `cognion_validacion`. Las personas, los
trabajos y las notas que agrega la UAT son inventados.

## Capa 1 — Automatizada

| ID | Qué | Criterio |
|---|---|---|
| C1 | Suite completa local y CI de la rama | Todo en verde; cobertura no menor que la de `BL-024` (98,14 %) |
| C2 | Migración de `e6f8a0b2c4d7` a `d1e3f5a7b9c2` | Mismas cuentas, inscripciones, eventos y preguntas que antes |

## Capa 2 — HTTP (`tests/uat/transversal/capa2_inc14.py`)

| ID | Qué | Cubre |
|---|---|---|
| H1 | Las comisiones migradas listan a sus estudiantes | Migración |
| H2 | Definir, entregas, rúbricas, pesos, aplicar, copiar y anular en una sola comisión | `RF-27` |
| H3 | Grupos, cambio de grupo, docentes del grupo y de una sola entrega | `RF-28`, `RF-29` |
| H4 | Marcar, confirmar; lo ajeno no sale del servidor antes de confirmar | `RF-30`, `RNF-SEG-3` |
| H5 | Nota calculada a mano, cierre simultáneo, reapertura, corrección e historial | `RF-31`, `RNF-TRAZ-1`, `RNF-EXAC-1` |
| H6 | Material, oral, ausencia, cálculo 70/20/10, cierre y lo que bloquea | `RF-32`, `RF-33`, `RNF-EXAC-1` |
| H7 | Resumen, PDF y pendientes | `RF-33` |
| H8 | Las 37 operaciones del módulo sin sesión, como estudiante y como docente ajeno | `RNF-SEG-1`, `RNF-SEG-2` |
| H9 | El estudiante ve lo suyo, «En revisión» y nada de otros | `RF-34`, `RNF-SEG-2` |
| H10 | Dos docentes marcan al mismo grupo a la vez, 20 vueltas | Concurrencia |
| H11 | Tres cortes de golpe del servidor (`kill -9`) después de guardar | `RNF-CONF-2` |
| H12 | Comisión cerrada: se consulta y no se modifica; registro sin errores 500 | Cierre |

## Navegador real (celular de 375 px, y escritorio en N5)

| ID | Circuito |
|---|---|
| N1 | Definir un trabajo desde cero, agregar una entrega y armar un grupo |
| N2 | Evaluar un grupo; confirmar con un criterio sin marcar; corte del servidor mientras se marca y vuelta |
| N3 | Revisar, cerrar una entrega y ver «Grupos» y «Rúbricas» |
| N4 | Entrega final: material, oral, ausente, cálculo y cierre |
| N5 | «Resumen» y el aviso al cerrar la comisión |
| N6 | El estudiante: sus notas, y una pantalla de docente, que se le niega |

## Lo que necesita a Víctor

- Revisión funcional en el iPhone, con el tiempo que lleva evaluar un grupo (`RNF-USA-3`).
- Cargar el trabajo práctico real de Gestión de Proyectos: se probó con datos inventados.
- La autorización para publicar.

## Criterio de aceptación

Sin hallazgos 🔴 abiertos; evidencia en `quality/reports/uat/inc14/` y `report.md`.

# Reporte UAT — Incremento 14 / `v1.4.0`, evaluación de trabajos prácticos (2027-01-02)

**Versión probada:** `feature/inc-14-trabajos-practicos` en `8ef42d9a` (informa `1.3.0`: `VERSION` se sube con el cierre). Diseño: [`design.md`](design.md).
**Resultado:** ✅ **Sin hallazgos 🔴.** Dos observaciones 🟡 y una ⚪, las tres de `frontend/`. Las dos 🟡 se corrigieron en la revisión de Víctor (2027-01-02); queda la ⚪.

## Resultados

| ID | Verificación | Resultado | Evidencia |
|---|---|---|---|
| C1 | Suite completa local, con cobertura | ✅ 4256 pasan (2402 unitarios, 905 de integración, 949 BDD), 4 omitidos, 0 fallos; cobertura 98,49 % (`BL-024`: 98,14 %), 99,33 % en `trabajos_practicos` | Corrida local |
| C1 | CI de la rama, con Vitest y Playwright | ✅ | GitHub Actions, corrida `53212397460` |
| C2 | Migración de una base usada con `v1.3.0` | ✅ cinco migraciones; 9 cuentas, 5 inscripciones, 87 eventos y 307 preguntas sin cambios | Consulta antes y después |
| H1 a H12 | `RF-27` a `RF-34` y sus atributos de calidad | ✅ 81/81 | [`capa2-inc14.json`](capa2-inc14.json) |
| N1 a N6 | Recorrido del docente y del estudiante | ✅ sin errores, salvo los de conexión del corte provocado en N2 | Navegador real |
| — | Registros del servidor | ✅ sin errores 500 ni trazas (435 pedidos en HTTP y 190 en el navegador) | `logs/uat14/` (no versionado) |

## Atributos de calidad

| Atributo | Cómo se comprobó | Resultado |
|---|---|---|
| `RNF-SEG-2` | 37 operaciones con quien no corresponde; el cuerpo entero de lo que recibe cada estudiante | ✅ Nada de otro grupo, ni el oral de un compañero |
| `RNF-SEG-3` | Las 16 consultas de un docente que no confirmó, buscando lo que puso el otro. La misma búsqueda sí lo encuentra como su autor | ✅ No sale del servidor |
| `RNF-TRAZ-1` | Confirmar, cerrar, reabrir, corregir y volver a cerrar; el historial se compara paso a paso | ✅ Seis pasos con autor, fecha y nota |
| `RNF-CONF-2` | Tres `kill -9` después de guardar, y un corte en el navegador mientras se marcaba | ✅ No se perdió nada; la pantalla avisó, reintentó y guardó sola |
| `RNF-EXAC-1` | Notas calculadas a mano, también en los bordes (8,50 es «Superado»; 8,45 no) | ✅ La planilla real ya había coincidido en la Iteración 3 |
| `RNF-USA-3` | En 375 px: botones de 94×60, sin desplazamiento horizontal, observación con letra de 16 px | ⏳ Falta el iPhone y el tiempo por grupo |

## Observaciones

1. 🟡 **El inicio no lleva a «Trabajos prácticos»**, ni para el docente ni para el estudiante: las tarjetas llevan a las demás
   secciones. Se llega solo por el menú. El diseño aprobado no lo previó.
   **Corregido:** tarjeta en los dos inicios.
2. 🟡 **En el celular no se distingue la comisión elegida** si el nombre de la materia es largo: el selector muestra «Materia · Horario» y
   corta el horario. Al desplegarlo se ve completo.
   **Corregido:** se entra por la materia y después se elige la comisión en una lista; ya no hay selector.
3. ⚪ Con seis estudiantes sin grupo se ven cinco círculos con iniciales, sin indicar que falta uno. Los nombres y el número están al lado.

## No verificado

iPhone real y tiempo para evaluar un grupo; el trabajo práctico y los grupos reales de Gestión de Proyectos; uso en una clase;
servidor con dominio, certificado y firewall (Issue #624); migración de una base grande.

## Para la revisión funcional

`tests/uat/transversal/sembrar_prueba_inc14.py` deja una materia inventada con dos comisiones: una vacía y otra a mitad de cursada.

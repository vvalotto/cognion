# ArchitectAnalyst — cierre del Incremento 14 (`BL-025`, 2027-01-02)

`architectanalyst src --config pyproject.toml --sprint-id BL-025`, sobre `feature/inc-14-trabajos-practicos` en `8ef42d9a`. 579
archivos. Instantánea: [`BL-025-arquitectura.json`](BL-025-arquitectura.json).

Es la primera baseline medida con `quality-agents` 0.5.1, que ya ve las dependencias internas (`software_limpio#77`): los valores de
`BL-024` no sirven para comparar. Por eso **se midió también el código de `v1.3.0` con esta misma versión**.

| | `v1.3.0` | `BL-025` |
|---|---|---|
| CRITICAL | 5 | 5 |
| WARNING | 59 | 77 |
| Ciclos de dependencias | 0 | 0 |
| Violaciones de capas | 0 | 0 |
| Cobertura | – | 98,5 % |

En `v1.3.0` se descuenta un aviso por no tener el archivo de cobertura.

**El incremento no agrega ningún CRITICAL ni ningún ciclo.** Informa, no bloquea.

## Los cinco CRITICAL ya estaban en `v1.3.0`

Son de distancia a la secuencia principal: paquetes muy usados y con pocas abstracciones.

| Paquete | `v1.3.0` | `BL-025` | Lectura |
|---|---|---|---|
| `settings` | 1,00 | 1,00 | Es la configuración: la usan todos y no tiene nada que abstraer |
| `shared` | 0,76 | 0,77 | Código transversal (`ADR-017`, `ADR-019`) |
| `banco_preguntas` | 0,63 | 0,67 | Lo usa un contexto más: trabajos prácticos |
| `identidad` | 0,55 | 0,59 | Lo mismo |
| `notificaciones` | 0,55 | 0,55 | Sin cambios |

La medida cuenta clases de todo el contexto. El acoplamiento entre contextos pasa por `publico.py` (`ADR-033`), que es angosto, y eso
la distancia no lo distingue. Conviene mirar `identidad` y `banco_preguntas` si suben otra vez.

## Los 18 avisos nuevos

- **15 de inestabilidad**, todos del contexto nuevo: 13 en `frameworks/`, uno en `interface_adapters/` y uno en `use_cases/`. Los
  módulos que arman y conectan dependen de muchos y nadie depende de ellos, que es lo esperable en los bordes.
- **3 de `trabajos_practicos` como paquete:** distancia 0,37 (umbral 0,3), cohesión 1,42 (umbral 1,5) y 294 clases (umbral 20). Es el
  contexto con más clases del sistema: 250 tiene `actividad_evaluativa`. Muchas son tipos de entrada y salida de una sola responsabilidad.

`import-linter`: 13 contratos cumplidos, 0 rotos. DesignReviewer: 161 advertencias de un tope de 161, 0 bloqueantes, **ninguna en
`trabajos_practicos`** ([informe](../designreviewer/BL-025-designreviewer.json)).

# Actividad Evaluativa — Principios SOLID

> Commit `78b9179`, 2026-12-08. Un incumplimiento es **Mayor** solo si tiene un costo concreto.

## Conclusión

| Principio | Resultado |
|---|---|
| **S** — Responsabilidad única | Se cumple en general |
| **O** — Abierto/cerrado | La regla de quién accede no está en un solo lugar |
| **L** — Sustitución | Se cumple |
| **I** — Segregación de interfaces | Puertos anchos para lo que usa cada caso de uso |
| **D** — Inversión de dependencias | Se cumple, con dos dependencias ocultas |

## S — Responsabilidad única

La conducción de la pregunta se separó del agregado de sesión (`conduccion_de_pregunta.py`) y cada
caso de uso hace una acción.

## O — Abierto/cerrado

- **ACT-SO-01 · Mayor.** Cambiar la regla de acceso obliga a tocar las diez copias de `ACT-DI-05`,
  el servicio, `autorizar_acceso_sesion_en_vivo` y las rutas. Los huecos de `ACT-DI-01` y `04` son
  rutas donde la regla nunca se puso.
- **ACT-SO-02 · Menor.** Los nombres de los streams se declaran 32 veces en distintos módulos.

## L — Sustitución

Las implementaciones respetan sus puertos.

## I — Segregación de interfaces

| Puerto | Métodos | Uso |
|---|---|---|
| `PreguntaConsultaPort` | 6 | Casi todos los consumidores usan 1 |
| `ComisionConsultaPort` | 5 | Casi todos usan 1 |
| `NotificacionPort` | 3 | Cada caso de uso usa 1 |

- **ACT-SO-03 · Menor.** Los dobles de test deben implementar métodos que no se usan.

## D — Inversión de dependencias

Los casos de uso dependen de puertos y existe el puerto `Reloj`.

- **ACT-SO-04 · Menor.** El sorteo usa `random` directo (`iniciar_evaluacion`,
  `crear_sesion_en_vivo`) y hay `datetime.now` en `listar_actividades_visibles` y en
  `actividades_query_controller`.

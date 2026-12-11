# Banco de Preguntas — Principios SOLID

> Commit `78b9179`, 2026-12-08. Un incumplimiento es **Mayor** solo si tiene un costo concreto.

## Conclusión

| Principio | Resultado |
|---|---|
| **S** — Responsabilidad única | Se cumple |
| **O** — Abierto/cerrado | Se cumple para corregir respuestas; no para el resto de un tipo de pregunta |
| **L** — Sustitución | Las dos clases de pregunta no son intercambiables |
| **I** — Segregación de interfaces | Se cumple |
| **D** — Inversión de dependencias | Se cumple |

## S — Responsabilidad única

Cada caso de uso hace una sola cosa. La importación está separada en lectura, análisis y guardado.

## O — Abierto/cerrado

RF-05 pide que se puedan incorporar tipos de pregunta nuevos. Agregar uno hoy exige modificar:

| Dónde | Archivos |
|---|---|
| Dominio | `pregunta_plantilla`, `regla_de_respuesta`, `importacion_preguntas` |
| Casos de uso y bordes | `editar_pregunta`, `pregunta_repository`, `models`, `schemas`, `lectura_de_importacion`, `json_importador`, controllers, `banco_presenter`, rutas |
| Fuera del contexto | `constancia_pdf_port_fpdf` y `sesion_en_vivo_presenter` (Actividad Evaluativa), y el frontend |

- **BAN-SO-01 · Mayor.** `US-12.3.3` dejó la corrección en un solo lugar (la regla de cada tipo),
  pero crear, guardar, editar, importar y mostrar siguen preguntando de qué tipo es.

## L — Sustitución

- **BAN-SO-02 · Menor.** `PreguntaPlantillaOpcionMultiple` y `...VerdaderoFalso` no tienen una base
  común, repiten siete propiedades y su `editar` tiene firma distinta. Por eso `editar_pregunta`
  pregunta el tipo, y ahí está `BAN-DI-02`. El modelo de dominio eligió no forzar una estructura
  común de datos; eso no impide compartir los metadatos.

## I — Segregación de interfaces

`PreguntaRepositoryPort` (5 métodos), `MateriaRepositoryPort` (6) y `BancoRepositoryPort` (3) son
de tamaño razonable.

## D — Inversión de dependencias

Los casos de uso dependen de puertos y `import-linter` lo hace cumplir.

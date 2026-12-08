# Banco de Preguntas — Documentación frente al código

> Commit `78b9179`, 2026-12-08. Las correcciones están hechas en cada documento. Los diagramas
> Mermaid corregidos **no se verificaron renderizados** en un navegador.

## Conclusión

El modelo de datos y las invariantes `INV-BP-*` estaban al día. Faltaban **la importación de
preguntas** y **el ciclo de vida de la materia**, y los documentos del modelo daban como actor al
Docente donde las rutas exigen Administrador.

| Artefacto | Estado | Qué se hizo |
|---|---|---|
| [C4 componentes y capas](../../architecture/11-componentes-banco-preguntas.md) | Corregido | Importación (casos de uso, controllers, rutas), nodo de repositorios que faltaba, cantidades |
| [Diagrama interactivo](../../architecture/bc/banco_preguntas.html) | Vigente | La regeneración de prueba no cambió los componentes de este contexto |
| [Modelo en diagramas](../../design/domain/BC-banco-preguntas-modelo-diagramas.html) | Corregido | `Materia.activa` y su ciclo de vida |
| [Event storming](../../design/domain/BC-banco-preguntas-modelo-event-storming.html) | Corregido | Actor de las materias, edición y baja de materia, importación |
| [Modelo de dominio](../../design/domain/BC-banco-preguntas-modelo.md) | Corregido con nota | Nota de actualización; las tablas de las secciones 1 a 3 no se reescribieron |
| [Modelo entidad-relación](../../architecture/24b-modelo-datos-banco-preguntas.md) | Vigente | Están las 3 tablas y todas las columnas (comparación por nombre) |

## Pendiente

**BAN-DOC-01 · Menor.** Reescribir las tablas de actores, línea de tiempo y comandos del modelo de
dominio para incluir lo que hoy está solo en la nota.

**BAN-DOC-02 · Menor.** Ningún documento dice qué se puede hacer con una materia dada de baja ni
qué pasa al editar una pregunta ya usada. Se define al resolver `BAN-DI-01` y `BAN-DI-03`.

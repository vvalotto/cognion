# Identidad — Documentación frente al código

> Commit `78b9179`, 2026-12-08. Las correcciones están hechas en cada documento. Los diagramas
> Mermaid corregidos **no se verificaron renderizados** en un navegador.

## Conclusión

El modelo de datos y las invariantes estaban al día. Los **diagramas visuales del modelo** habían
quedado en el Incremento 1: sin invitación grupal, cierre de comisión ni baja de cuentas.

| Artefacto | Estado | Qué se hizo |
|---|---|---|
| [C4 componentes y capas](../../architecture/10-componentes-identidad.md) | Corregido | Nodo de repositorios que faltaba, conexiones con Banco y Actividad Evaluativa, cantidades |
| [Diagrama interactivo](../../architecture/bc/identidad.html) | Vigente | La regeneración de prueba no cambió sus datos |
| [Modelo en diagramas](../../design/domain/BC-identidad-modelo-diagramas.html) | Corregido | Atributos nuevos, token de recuperación, duración de sesión, estados de invitación y de cuenta |
| [Event storming](../../design/domain/BC-identidad-modelo-event-storming.html) | Corregido | Invitación grupal, cierre y reapertura, administración de cuentas y comisiones |
| [Modelo de dominio](../../design/domain/BC-identidad-modelo.md) | Incompleto | Invariantes al día. No se tocó el texto: ver abajo |
| [Modelo entidad-relación](../../architecture/24a-modelo-datos-identidad.md) | Vigente | Están las 7 tablas, `comision_docentes` y todas las columnas (comparación por nombre) |

## Pendiente

**IDE-DOC-01 · Menor.** El texto del modelo no describe como comandos 15 de los 32 casos de uso,
casi todos consultas y administración (listar, editar, activar y eliminar cuentas y comisiones,
primer administrador). La comparación fue por nombre; conviene decidir si el modelo debe incluir
las consultas antes de completarlo.

**IDE-DOC-02 · Menor.** INV-ID-24 enumera invitación y autoregistro, y no el registro con una
invitación ya emitida. Debe precisarse al corregir `IDE-DI-03`.

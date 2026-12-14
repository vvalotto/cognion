# Plan de implementación — US-RT-10

**Spec**: `docs/specs/correctiva-rt/US-RT-10.md` · **Perfil**: `clean-architecture-bc` · **Rama**: `feature/US-RT-10-informes-y-materias`
**Escenarios**: `tests/features/transversal/US-RT-10-reglas-repetidas-e-informes.feature`

## Diseño

**A. Materia dada de baja no admite crear**
- `MateriaPublicada` (`banco_preguntas/publico.py`) gana `activa: bool = True`; `MateriasDeBanco.obtener` la informa. `MateriaDTO` de Identidad y de Actividad Evaluativa ganan `activa: bool = True`; los adaptadores de `composicion/` la copian.
- Un error `MateriaDeshabilitada(ReglaViolada)` en cada contexto que crea (Banco, Identidad, Actividad Evaluativa): `422` «La materia está dada de baja.».
- Banco: `VerificarAutorizacionMateriaService` recibe además el repositorio de materias y expone `verificar_para_cargar(banco_id, docente_id)` (autorización + materia activa). Lo usan cargar OM, cargar V/F e importar.
- Identidad: `CrearComisionUseCase` lanza `MateriaDeshabilitada` si `materia.activa` es falso.
- Actividad Evaluativa: `CrearActividadPeriodoAbiertoUseCase` (ya consulta la materia) y `CrearSesionEnVivoUseCase` (recibe `MateriaConsultaPort` para la materia de la comisión).

**B. Un solo servicio de autorización de materia**
- `VerificarAutorizacionMateriaService.verificar(banco_id, docente_id)` con `docente_id: UUID` obligatorio (sin el `None` que no filtra). Lo usan los cinco casos que hoy copian la comprobación (OM, V/F, eliminar, filtrar, previsualizar) y `editar_pregunta`.
- `docente_id` pasa a obligatorio en esos casos, en los controllers de Banco y en los routers que hoy lo pasan siempre.

**C. Un solo control de docente asignado (Identidad)**
- `autorizacion_comision.py`: `exigir_docente_asignado` ya devuelve la comisión; se agrega `obtener_comision_accesible(repo, comision_id, docente_id | None)` para el administrador (`None` = sin filtro por su rol). Lo usan `generar_invitacion`, `obtener_comision` y `listar_estudiantes_de_comision`.

**D. Informes cuentan lo no respondido como incorrecto**
- `_respuestas_vigentes_de_stream` (adaptador de Analytics) suma, como incorrectas, las preguntas asignadas (`EvaluacionIniciada.preguntas_asignadas`) sin respuesta vigente. Un solo punto: desempeño, evolución, tasa de error, ranking y el resumen de la evaluación salen del mismo dato; la nota final ya usa `max(asignadas, correctas + incorrectas)`, que pasa a coincidir.
- Frontend: componente compartido `CriterioSinResponder` («Las preguntas sin responder cuentan como incorrectas.») bajo el `<h1>` de las 7 pantallas del wireframe §7. Texto aprobado en `wireframes-analytics.md` §7.

## Tareas (orden)

| # | Tarea | Capa | Notas |
|---|-------|------|-------|
| T1 | Tests rojos de reproducción: A (pregunta, importación, comisión, actividad, sesión), D (1 de 3 → 33,33), docente vacío | tests | Deben fallar contra `develop` |
| T2 | `activa` en `MateriaPublicada`, los dos `MateriaDTO` y los adaptadores; errores `MateriaDeshabilitada` | publico / ports / composicion | `import-linter` |
| T3 | Banco: servicio con `verificar` y `verificar_para_cargar`; cinco casos + editar lo usan; `docente_id` obligatorio | use_cases / controllers / routers | Sin copias |
| T4 | Identidad: `crear_comision` rechaza materia de baja; `obtener_comision_accesible` en los tres casos | use_cases | No cambian las respuestas |
| T5 | Actividad Evaluativa: crear actividad y sesión en vivo rechazan materia de baja | use_cases / frameworks | Constructor de la sesión suma el puerto |
| T6 | Analytics: las asignadas sin responder cuentan incorrectas, en el adaptador | frameworks | Corregir los tests con los números viejos |
| T7 | Corregir los tests existentes (`docente_id` obligatorio, docente de prueba, fakes con `activa`) | tests | Medir cuántos son antes de seguir |
| T8 | Frontend: `CriterioSinResponder` y las 7 pantallas + Vitest | frontend | Verificar en navegador real |
| T9 | Feature + steps BDD (8 escenarios) | tests | Base descartable inline |
| T10 | Gates: ruff, mypy, import-linter, DesignReviewer (trinquete 161, `max_cbo 12`), `tsc -b`, `oxlint`, openapi y `npm run tipos` si cambia la API | calidad | Un controller cerca del umbral se separa por command/query |
| T11 | CHANGELOG (los porcentajes bajan), reporte | docs | Fase 8 con aprobación |

## Riesgos
- T3/T7: `docente_id` obligatorio rompe los tests unitarios que lo omitían; se corrigen con el docente de prueba que ya existe (`DOCENTE_DE_PRUEBA`).
- T6: cambian los números de los informes. Se declara en el `CHANGELOG`; los tests que fijaban los viejos se corrigen, no se esquivan.
- T5: la sesión en vivo necesita la materia de la comisión; se resuelve con el puerto existente, sin consulta nueva.
- La suite completa tarda ~30 min: se corre una vez al final, con tests acotados antes.

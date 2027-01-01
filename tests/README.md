# tests/

Cuatro niveles. Los tests **nuevos** se ubican por lo que prueban; los que ya existían siguen en carpetas por
incremento (`incN/`), que no se mueven.

| Carpeta | Nivel | Qué valida |
|---|---|---|
| `unit/` | Unitario | Entities y use_cases en aislamiento — sin infraestructura ni base. |
| `integration/` | Integración | Interface adapters + frameworks contra dependencias reales (base, etc.). |
| `step_defs/` + `features/` | BDD / funcional | Escenarios de comportamiento por US-IEDD. |
| `uat/` | Aceptación de usuario | Ejecución manual/asistida — procedimiento en `docs/plans/PROCEDIMIENTO-UAT.md`. |

## Dónde va un test nuevo

```
tests/<nivel>/<contexto>/<capa>/test_….py     un contexto y una capa: identidad/entities, banco_preguntas/use_cases, …
tests/<nivel>/transversal/test_….py           cruza contextos: guardas de arquitectura, scripts, documentación, proceso
```

- `<contexto>` es una carpeta de `src/` (`identidad`, `banco_preguntas`, `actividad_evaluativa`, `trabajos_practicos`,
  `notificaciones`, `analytics`, `shared`, `composicion`); `<capa>`, una de sus capas (`entities`, `use_cases`,
  `interface_adapters`, `frameworks`).
- Cada carpeta lleva su `__init__.py`.
- **No se crean archivos nuevos en `incN/` ni en `sp-adj*/`**: lo verifica `unit/transversal/test_ubicacion_de_tests.py`
  contra la lista congelada `ubicacion_legada.txt` (solo se achica).
- La referencia a la historia que motivó el test va en un marcador, no en el nombre de la carpeta ni del archivo:
  `pytestmark = pytest.mark.historia("US-12.4.3")` (o `@pytest.mark.historia(...)` en un test).

## Qué tests cubren qué

No hay un índice escrito que se desactualice: `scripts/indice_de_tests.py` lo arma leyendo el código.

```bash
python scripts/indice_de_tests.py evaluacion            # tests que importan algo cuyo nombre contiene «evaluacion»
python scripts/indice_de_tests.py --contexto identidad  # tests que importan algo de src/identidad/
python scripts/indice_de_tests.py --historia US-12.4.3  # tests marcados con esa historia
python scripts/indice_de_tests.py --resumen             # archivos de test por carpeta
```

## Reglas operativas

- Los tests de `integration/`, `step_defs/` y `uat/` vacían la base a la que apunte `DATABASE_URL`: usar siempre una
  base descartable (`*_test`) inline; `conftest.py` corta la corrida si no lo es. `unit/` no toca la base.
- El mapeo de qué evidencia corresponde a qué historia vive en `docs/traceability/matrix.md`.

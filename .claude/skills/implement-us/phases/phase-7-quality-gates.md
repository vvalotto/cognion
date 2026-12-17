# Fase 7: Quality Gates

**Objetivo:** Validar que el código implementado cumple con los estándares de calidad definidos mediante métricas objetivas.


---

## 🔴 Acción Requerida — Iniciar tracking de fase

Ejecutá como primera acción, antes de cualquier otra:

```bash
python .claude/tracking/tracker_cli.py start-phase 7 "Quality Gates"
```

---

## 🔴 Acción Requerida — Verificar precondiciones

**Perfil `clean-architecture-bc`: esta fase no repite la suite completa** (decisión de Víctor, 2026-12-17). Las suites
completas ya corrieron en las Fases 5 y 6, y el CI del PR vuelve a correr todo y es obligatorio para mergear.

- Si no se tocó código ni tests después de la Fase 6: no corras pytest, seguí.
- Si se tocó algo después de la Fase 6 (por ejemplo, un refactor por DesignReviewer): corré `tests/unit/`, los escenarios
  de la historia y los tests de integración y BDD afectados por ese cambio.

Otros perfiles: confirmá que las tres suites pasan con
`pytest tests/unit/ tests/integration/ tests/step_defs/ -v --tb=short`.

Si algún test falla, **no avances** — resolvé los fallos en la fase correspondiente primero.

---

## Acción

> **Antes de las herramientas de abajo, corré `scripts/calidad.sh`** (sin `--completo`: la suite y la cobertura no se repiten en esta fase). Reproduce los gates del CI, DesignReviewer incluido, y es la forma de enterarse del acoplamiento *antes* del push. Si falla, resolvelo antes de seguir.

Ejecutar herramientas de análisis estático y validar que todas las métricas de calidad superan los umbrales mínimos establecidos.

---

## Métricas de Calidad

> **Si el perfil activo es `clean-architecture-bc`:** No usar `radon` directamente.
> Usar `codeguard` que orquesta pylint + radon (Complexity/Maintainability) + otros checks
> estáticos (Security, PEP8, DeadCode, Spelling, Types, UnusedImports) en una sola pasada.
> `designreviewer` **no** es uno de esos checks — es una herramienta separada
> (config propia `[tool.designreviewer]` en `pyproject.toml`) que corre en el pre-push hook,
> no dentro de Fase 7.
>
> `codeguard` acepta uno o más archivos o directorios como `PATHS`. Para no repetir el
> procesamiento de código preexistente no tocado por esta US, acotar la corrida a los
> `.py` de `src/` modificados/agregados respecto a `develop`:
>
> ```bash
> git diff --name-only --diff-filter=ACMR $(git merge-base develop HEAD) -- '*.py' | grep '^src/' > /tmp/archivos_modificados.txt
> codeguard $(cat /tmp/archivos_modificados.txt) --analysis-type full --format json > quality/reports/{US_ID}-codeguard.json
> ```
>
> **`--analysis-type full` es obligatorio, no opcional.** Sin ese flag, `codeguard` usa el
> default `pre-commit` — que por diseño solo ejecuta los checks con `priority <= 3`
> (`Security`, `PEP8`, `Complexity`) y omite los otros 6 (`DeadCode`, `Maintainability`,
> `Pylint`, `Spelling`, `Types`, `UnusedImports`) **sin ninguna señal de que fueron
> omitidos** — el campo `summary.checks_executed` del JSON cuenta los checks *descubiertos*,
> no los que corrieron (bug reportado en
> [`vvalotto/software_limpio#71`](https://github.com/vvalotto/software_limpio/issues/71)).
> El hook de pre-commit (`.pre-commit-config.yaml`) sí debe seguir en modo `pre-commit`
> (por eso existe ese modo — rapidez en cada commit); Fase 7 no tiene esa restricción de
> tiempo y necesita el reporte completo como evidencia de la US.
>
> El gate de **coverage** no corre en esta fase: lo mide y lo hace cumplir el CI del PR (ver «Validar Coverage»).
>
> Consecuencia esperada: deuda preexistente en archivos no tocados por la US (CC/MI/pylint)
> deja de aparecer en el reporte de Fase 7. Sigue visible en DesignReviewer (y su trinquete)
> al cierre de Incremento, que sí barren el árbol completo.
>
> `designreviewer` se ejecuta **al cierre del Incremento** (no por US), vía pre-push hook
> o manualmente. Si reporta CRITICAL, bloquea el merge.

### 1. Pylint (Análisis Estático)

**Objetivo:** Validar estilo, convenciones y errores potenciales.

**Comando:**
```bash
pylint {COMPONENT_PATH}/ --output-format=json
```

**Target:** ≥ valor de `quality_gates.pylint.min_score` del perfil activo

**Qué valida:**
- Convenciones de naming (PEP 8)
- Imports no utilizados
- Variables no usadas
- Código inalcanzable
- Errores de lógica potenciales
- Documentación faltante

**Ejemplo de output:**
```
************* Module user_profile.modelo
user_profile/modelo.py:1:0: C0114: Missing module docstring (missing-module-docstring)

-----------------------------------
Your code has been rated at 9.2/10
```

**Si no pasa (no alcanza el umbral del perfil activo):**
- Revisar warnings/errors reportados
- Corregir issues identificados
- Re-ejecutar hasta superar umbral

---

### 2. Complejidad Ciclomática (CC)

**Objetivo:** Medir complejidad del código (cantidad de caminos de ejecución).

**Herramientas:**
- `radon` (Python general)
- `mccabe` (incluido con flake8)
- `lizard` (multi-lenguaje)

**Comando con radon:**
```bash
# Ver CC por función individual (criterio de aprobación)
radon cc {COMPONENT_PATH}/ -s

# Ver promedio general (orientativo)
radon cc {COMPONENT_PATH}/ -a -s
```

**Target:** CC de cada función ≤ `max_per_function` del perfil activo

> El criterio de aprobación es el **máximo por función** (`max_per_function` en config.json), no el promedio. El promedio es orientativo. Si alguna función supera el umbral, debe refactorizarse aunque el promedio general sea bajo.

**Interpretación por función:**
- **1-5:** Código simple, fácil de testear
- **6-10:** Moderadamente complejo, aceptable
- **11-20:** Complejo, considerar refactorizar
- **21+:** Muy complejo, refactorizar urgente

**Ejemplo de output:**
```
user_profile/modelo.py
    M 12:0 UserProfileModelo.__post_init__ - A (2)
    M 25:0 UserProfileModelo.validate - A (3)

Average complexity: A (2.5)
```

**Si no pasa (supera el umbral `max_per_function` del perfil activo):**
- Identificar funciones/métodos con CC alta
- Extraer lógica a funciones auxiliares
- Simplificar condicionales anidados
- Aplicar patrones de diseño (Strategy, Command)

---

### 3. Índice de Mantenibilidad (MI)

**Objetivo:** Medir facilidad de mantenimiento del código (0-100).

**Herramienta:** `radon`

**Comando:**
```bash
radon mi {COMPONENT_PATH}/ -s
```

**Target:** MI promedio > valor de `quality_gates.maintainability_index.min_score` del perfil activo

**Interpretación:**
- **0-10:** Muy difícil de mantener
- **10-20:** Difícil de mantener
- **20-50:** Moderadamente mantenible ✅
- **50+:** Altamente mantenible ✅

**Factores que afectan MI:**
- Líneas de código por función
- Complejidad ciclomática
- Volumen de Halstead (operadores/operandos)

**Ejemplo de output:**
```
user_profile/modelo.py - A (78.5)
user_profile/vista.py - B (65.2)

Average MI: A (71.85)
```

**Si no pasa (no alcanza el umbral del perfil activo):**
- Reducir tamaño de funciones (max 20-30 líneas)
- Reducir complejidad ciclomática
- Mejorar documentación

---

### 4. Cobertura de Tests (Coverage)

**Objetivo:** Medir porcentaje de código cubierto por tests.

**Herramienta:** `pytest-cov`

**Comando:**
```bash
pytest tests/ --cov={COMPONENT_PATH} --cov-report=term --cov-report=json
```

**Target:** ≥ valor de `quality_gates.coverage.min_percent` del perfil activo

**Ejemplo de output:**
```
---------- coverage: platform darwin, python 3.11.7 -----------
Name                           Stmts   Miss  Cover
--------------------------------------------------
user_profile/modelo.py            25      1    96%
user_profile/vista.py             42      3    93%
user_profile/controlador.py       18      0   100%
--------------------------------------------------
TOTAL                             85      4    95%
```

**Qué cubrir:**
- ✅ Todos los métodos públicos
- ✅ Lógica condicional (branches)
- ✅ Casos de error/excepciones
- ❌ Código boilerplate (imports, constantes)
- ❌ Métodos abstractos no implementados

**Si no pasa (no alcanza el umbral del perfil activo):**
- Revisar líneas no cubiertas en reporte
- Agregar tests para casos faltantes
- Priorizar código crítico de negocio

---

## Pasos de Ejecución

### 1. Ejecutar Pylint

```bash
cd {PROJECT_PATH}
pylint {COMPONENT_PATH}/ --output-format=json > quality/reports/{US_ID}-pylint.json
pylint {COMPONENT_PATH}/ --output-format=text
```

**Validar:** Score ≥ umbral `pylint.min_score` del perfil activo

---

### 2. Calcular Métricas de Complejidad

**Opción A: Usar radon (recomendado para Python)**

```bash
# Complejidad Ciclomática
radon cc {COMPONENT_PATH}/ -a -s -j > quality/reports/{US_ID}-cc.json

# Índice de Mantenibilidad
radon mi {COMPONENT_PATH}/ -s -j > quality/reports/{US_ID}-mi.json
```

**Opción B: Script personalizado**

Si el proyecto tiene un script de métricas:
```bash
python quality/scripts/calculate_metrics.py {COMPONENT_PATH}
```

**Validar:**
- CC máx por función ≤ `max_per_function` del perfil activo
- MI promedio > `min_score` del perfil activo

---

### 3. Validar Coverage

> **Perfil `clean-architecture-bc`: no se mide en local.** El job `Tests` del CI corre la suite completa con cobertura y
> bloquea el PR si bajan las capas internas de 95 % o `frameworks/` de 82 %. En `{US_ID}-quality.json` va
> `"coverage": null` con la observación «La mide el CI del PR», y el reporte de Fase 9 dice lo mismo. El número se anota
> en el comentario de cierre del Issue al mergear: no se hace un commit solo para agregarlo, porque volvería a disparar
> el CI completo. Lo que sigue en esta sección es para los otros perfiles.

```bash
pytest tests/ \
  --cov={COMPONENT_PATH} \
  --cov-report=term \
  --cov-report=json:quality/reports/{US_ID}-coverage.json \
  --cov-report=html:quality/reports/{US_ID}-coverage-html
```

**Validar:** Coverage ≥ umbral del perfil activo (`quality_gates.coverage.min_percent` en config.json)

**Ver reporte detallado:**
```bash
# Terminal
pytest --cov={COMPONENT_PATH} --cov-report=term-missing

# HTML (navegador)
open quality/reports/{US_ID}-coverage-html/index.html
```

---

### 4. Generar Reporte Consolidado

Crear archivo JSON con todas las métricas:

**Ubicación:** `{PROJECT_PATH}/quality/reports/{US_ID}-quality.json`

**Formato:**

> Antes de generar el archivo, leé los umbrales del perfil activo:
> `cat .claude/skills/implement-us/config.json | jq '.quality_gates'`
> Reemplazá `{PYLINT_MIN}`, `{CC_MAX}`, `{MI_MIN}`, `{COVERAGE_MIN}` con los valores obtenidos.

```json
{
  "us_id": "{US_ID}",
  "fecha": "{FECHA_ISO}",
  "componente": "{COMPONENT_PATH}",
  "metricas": {
    "pylint": 0.0,
    "cc_promedio": 0.0,
    "mi_promedio": 0.0,
    "coverage": 0.0
  },
  "umbrales": {
    "pylint_min": "{PYLINT_MIN}",
    "cc_max": "{CC_MAX}",
    "mi_min": "{MI_MIN}",
    "coverage_min": "{COVERAGE_MIN}"
  },
  "codeguard": {
    "archivos_analizados": 0,
    "errors": 0,
    "warnings": 0,
    "infos": 0,
    "checks": {
      "Security": {"errors": 0, "warnings": 0, "infos": 0},
      "PEP8": {"errors": 0, "warnings": 0, "infos": 0},
      "Complexity": {"errors": 0, "warnings": 0, "infos": 0},
      "DeadCode": {"errors": 0, "warnings": 0, "infos": 0},
      "Maintainability": {"errors": 0, "warnings": 0, "infos": 0},
      "Pylint": {"errors": 0, "warnings": 0, "infos": 0},
      "Spelling": {"errors": 0, "warnings": 0, "infos": 0},
      "Types": {"errors": 0, "warnings": 0, "infos": 0},
      "UnusedImports": {"errors": 0, "warnings": 0, "infos": 0}
    },
    "reporte": "quality/reports/{US_ID}-codeguard.json"
  },
  "estado": "APROBADO",
  "observaciones": []
}
```

> El desglose por check (`codeguard.checks`) se calcula a partir de `results` en
> `{US_ID}-codeguard.json` — un check con los tres contadores en 0 significa que corrió y
> no encontró nada que reportar, no que fue omitido (si fuera omitido, el gate de la
> sección "Verificar reporte antes de cerrar" ya habría bloqueado el avance).

**Script de generación (opcional):**

> Los umbrales se leen desde el config del perfil activo — no están hardcodeados.

```python
import json
from datetime import datetime
from pathlib import Path

def leer_umbrales_perfil(config_path=".claude/skills/implement-us/config.json"):
    """Leer umbrales de quality gates desde el perfil activo."""
    with open(config_path) as f:
        config = json.load(f)
    qg = config["quality_gates"]
    return {
        "pylint_min": qg["pylint"]["min_score"],
        "cc_max": qg["cyclomatic_complexity"]["max_per_function"],
        "mi_min": qg["maintainability_index"]["min_score"],
        "coverage_min": qg["coverage"]["min_percent"]
    }

def desglosar_codeguard(codeguard_report_path):
    """Desglosar el reporte crudo de codeguard en conteos por check.

    Requiere que codeguard_report_path haya sido generado con --analysis-type
    full (ver comando de la sección anterior) — de lo contrario faltan checks
    y el gate de verificación de esta fase ya lo habría rechazado antes de
    llegar acá.
    """
    with open(codeguard_report_path) as f:
        cg = json.load(f)

    checks = {}
    for r in cg["results"]:
        entry = checks.setdefault(r["check"], {"errors": 0, "warnings": 0, "infos": 0})
        clave = "infos" if r["severity"] == "info" else f"{r['severity']}s"
        entry[clave] += 1

    return {
        "archivos_analizados": cg["summary"]["total_files"],
        "errors": cg["summary"]["errors"],
        "warnings": cg["summary"]["warnings"],
        "infos": cg["summary"]["infos"],
        "checks": checks,
        "reporte": codeguard_report_path,
    }

def todas_metricas_pasan(metricas, umbrales):
    """Validar que todas las métricas superan los umbrales del perfil activo."""
    return (
        metricas['pylint'] >= umbrales['pylint_min'] and
        metricas['cc_promedio'] <= umbrales['cc_max'] and
        metricas['mi_promedio'] > umbrales['mi_min'] and
        metricas['coverage'] >= umbrales['coverage_min']
    )

def generar_reporte_quality(us_id, component_path, metricas):
    """Generar reporte JSON de quality gates con umbrales del perfil activo."""
    umbrales = leer_umbrales_perfil()
    estado = "APROBADO" if todas_metricas_pasan(metricas, umbrales) else "RECHAZADO"

    reporte = {
        "us_id": us_id,
        "fecha": datetime.now().isoformat(),
        "componente": component_path,
        "metricas": metricas,
        "umbrales": umbrales,
        "codeguard": desglosar_codeguard(f"quality/reports/{us_id}-codeguard.json"),
        "estado": estado,
        "observaciones": calcular_observaciones(metricas, umbrales)
    }

    output_path = f"quality/reports/{us_id}-quality.json"
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(reporte, f, indent=2)

    return reporte
```

---

### 5. Frontend (perfil `clean-architecture-bc`)

Cuando la US toca `frontend/`, los gates se corren desde `frontend/` (`US-ADJ-53`):

```bash
cd frontend
npx oxlint src          # 0 errores (los warnings preexistentes no bloquean)
npx tsc -b              # 0 errores — `-b`, no `--noEmit` (el tsconfig raíz solo tiene references)
npm run test:coverage   # suite completa con cobertura; umbral 80% en vite.config.ts
```

- **Sin flags manuales:** `testTimeout` y `coverage.reportOnFailure` ya están en `frontend/vite.config.ts`, y la espera
  máxima de `findBy*`/`waitFor` (`asyncUtilTimeout: 5000`) en `frontend/src/test/setup.ts` (`US-ADJ-55`). No agregar
  `--testTimeout` ni limitar `--maxWorkers`: las mediciones de `US-ADJ-53` mostraron que limitar workers solo alarga la
  corrida (`docs/plans/inc6/US-ADJ-53-plan.md`).
- **Antes de correrla, mirar la carga de la máquina** (`uptime`): si está alta sin tests corriendo (por ejemplo, en los
  primeros minutos tras encender la máquina), esperar a que baje. Con carga ajena alta aparecen timeouts que no son del
  código.
- **Cobertura de los archivos de la US:** además del global, reportar la de los archivos nuevos o modificados con
  `npx vitest run --coverage --coverage.include='<ruta>' <tests>`.
- El CI corre `npm run test` (sin cobertura).

## Criterio de Éxito

**Todas las métricas deben superar los umbrales:**

| Métrica | Umbral | Descripción |
|---------|--------|-------------|
| Pylint | ≥ `pylint.min_score` del perfil activo | Calidad de código y estilo |
| CC máx/función | ≤ `cyclomatic_complexity.max_per_function` del perfil activo | Complejidad por función |
| MI promedio | > `maintainability_index.min_score` del perfil activo | Mantenibilidad |
| Coverage | ≥ `coverage.min_percent` del perfil activo | Cobertura de tests |

**Estado:** `APROBADO` si todas pasan, `RECHAZADO` si alguna falla

---

## Manejo de Métricas que No Pasan

### Si Pylint no alcanza el umbral del perfil activo

1. **Revisar output detallado:**
   ```bash
   pylint {COMPONENT_PATH}/ --reports=y
   ```

2. **Priorizar errores (E) y warnings (W)**
3. **Ignorar convenciones (C) menos críticas si es necesario**
4. **Configurar .pylintrc si hay false positives**

---

### Si CC > 10

1. **Identificar funciones complejas:**
   ```bash
   radon cc {COMPONENT_PATH}/ -s --min C
   ```

2. **Refactorizar:**
   - Extraer métodos auxiliares
   - Simplificar condicionales
   - Usar diccionarios para dispatch (evitar if/elif largo)
   - Aplicar patrones de diseño

---

### Si MI < 20

1. **Reducir tamaño de funciones** (max 20-30 líneas)
2. **Reducir CC** (ver arriba)
3. **Mejorar documentación** (docstrings claros)
4. **Eliminar código duplicado**

---

### Si Coverage < 95%

1. **Identificar líneas no cubiertas:**
   ```bash
   pytest --cov={COMPONENT_PATH} --cov-report=term-missing
   ```

2. **Agregar tests para:**
   - Branches no cubiertos (if/else)
   - Casos de error/excepciones
   - Edge cases

3. **Re-ejecutar hasta alcanzar target**

---

## Herramientas Python

- **Linting:** pylint, flake8, ruff
- **Métricas de complejidad:** radon, mccabe
- **Coverage:** pytest-cov, coverage.py

---

## Integración con CI/CD

Automatizar quality gates en pipeline:

```yaml
# .github/workflows/quality-gates.yml
name: Quality Gates

on: [push, pull_request]

jobs:
  quality:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2

      - name: Run Pylint
        run: |
          pylint {COMPONENT_PATH}/ --fail-under=8.0

      - name: Check Coverage
        run: |
          pytest --cov={COMPONENT_PATH} --cov-fail-under=95

      - name: Calculate Complexity
        run: |
          radon cc {COMPONENT_PATH}/ -a --total-average
```

**Beneficio:** Bloquear merge si quality gates no pasan

---

## Excepciones y Flexibilidad

**Cuándo relajar umbrales:**

- ✅ Código legacy en refactorización gradual
- ✅ Scripts one-off o herramientas internas
- ✅ Prototipos o PoCs

**Cómo documentar excepciones:**

Agregar a observaciones del reporte:
```json
{
  "observaciones": [
    "Coverage 92%: Código legacy de migración, refactorizar en próximo sprint",
    "Pylint 7.8: False positives en métodos generados automáticamente"
  ]
}
```

**Importante:** Excepciones deben ser temporales y justificadas

---


---

## 🔴 Acción Requerida — Generar reporte de quality gates

Antes de cerrar el tracking, generá el reporte JSON con los resultados de todas las métricas:

**Ubicación:** `quality/reports/{US_ID}-quality.json`

Creá el archivo con los valores reales obtenidos en los pasos anteriores:

```json
{
  "us_id": "{US_ID}",
  "fecha": "{FECHA_ISO}",
  "componente": "{COMPONENT_PATH}",
  "metricas": {
    "pylint": 0.0,
    "cc_promedio": 0.0,
    "mi_promedio": 0.0,
    "coverage": 0.0
  },
  "umbrales": {
    "pylint_min": 8.0,
    "cc_max": 10,
    "mi_min": 20,
    "coverage_min": 95.0
  },
  "estado": "APROBADO",
  "observaciones": []
}
```

> Reemplazá los valores `0.0` con los resultados reales de pylint, radon y pytest-cov.
> Leé los umbrales correctos del perfil activo con:
> ```bash
> cat .claude/skills/implement-us/config.json | jq '.quality_gates'
> ```
> Cambiá `"estado"` a `"RECHAZADO"` si alguna métrica no alcanza el umbral. Documentá la causa en `"observaciones"`.

Si el directorio no existe, crealo:

```bash
mkdir -p quality/reports
```

---

## ✅ Checklist de Salida

Antes de avanzar a Fase 8, confirmá que:
- [ ] `quality/reports/{US_ID}-quality.json` existe con estado `APROBADO`
- [ ] `quality/reports/{US_ID}-codeguard.json` existe con los 9 checks presentes
- [ ] Pylint ≥ umbral del perfil activo
- [ ] CC ≤ umbral del perfil activo
- [ ] Coverage ≥ umbral del perfil activo (en `clean-architecture-bc`: delegada al CI del PR)
- [ ] Tracking de Fase 7 cerrado

## 🔴 Acción Requerida — Verificar reporte antes de cerrar

Confirmá que el reporte de quality gates existe en disco antes de avanzar a Fase 8:

```bash
ls quality/reports/{US_ID}-quality.json
```

Si no existe, generalo con los valores reales obtenidos en los pasos anteriores (ver sección "Generar Reporte Consolidado").

Confirmá también que el reporte de `codeguard` existe y **no es parcial** — es decir, que
corrió en modo `full` y no cayó en el default `pre-commit` (ver nota más arriba):

```bash
python3 -c "
import json
d = json.load(open('quality/reports/{US_ID}-codeguard.json'))
esperados = {'Security','PEP8','Complexity','DeadCode','Maintainability','Pylint','Spelling','Types','UnusedImports'}
vistos = {r['check'] for r in d['results']}
faltantes = esperados - vistos
if faltantes:
    raise SystemExit(f'Reporte parcial — faltan checks: {sorted(faltantes)}. Volvé a correr codeguard con --analysis-type full.')
print('OK — 9/9 checks con resultados en el reporte.')
"
```

Si falla, **no avances** — volvé a correr el comando de `codeguard` de la sección anterior con
`--analysis-type full` explícito y regenerá el archivo.

---

## 🔴 Acción Requerida — Cerrar tracking

```bash
python .claude/tracking/tracker_cli.py end-phase 7
```

---

## Umbrales Ajustados por Perfil

Los umbrales de quality gates pueden ajustarse según el perfil del proyecto, basándose en la naturaleza del código y proyectos reales de referencia.

### Tabla Comparativa de Umbrales

| Métrica | PyQt MVC | FastAPI REST | Flask REST | Flask Webapp | Generic Python |
|---------|----------|--------------|------------|--------------|----------------|
| **Pylint mín** | 8.0 | 8.5 | 8.0 | 8.0 | 8.0 |
| **CC máx** | 12 | 10 | 10 | 10 | 10 |
| **MI mín** | 20 | 25 | 25 | 20 | 20 |
| **Coverage mín** | 90% | 95% | 95% | **90%** | 95% |

### Justificación de Ajustes

#### PyQt MVC (Desktop UI)
```json
{
  "pylint": { "min_score": 8.0 },
  "cc": { "max_per_function": 12 },
  "mi": { "min_score": 20 },
  "coverage": { "min_percent": 90.0 }
}
```

**Justificación:**
- **Coverage 90%**: Código UI es más difícil de testear (requiere mocks complejos de Qt)
- **CC 12**: Controladores pueden tener lógica de coordinación más compleja
- **Pylint 8.0**: Estándar general Python
- **MI 20**: Mínimo para código mantenible

**Proyecto de referencia:** `simapp_termostato` (PyQt6 + MVC)

---

#### FastAPI REST (Async APIs)
```json
{
  "pylint": { "min_score": 8.5 },
  "cc": { "max_per_function": 10 },
  "mi": { "min_score": 25 },
  "coverage": { "min_percent": 95.0 }
}
```

**Justificación:**
- **Pylint 8.5**: Código API debe ser muy limpio (interfaz pública)
- **Coverage 95%**: APIs críticas requieren alta cobertura
- **MI 25**: Código backend debe ser altamente mantenible
- **CC 10**: Endpoints deben ser simples (delegar a services)

**Características:**
- Async/await patterns
- Dependency injection
- Type hints estrictos (Pydantic)

---

#### Flask REST (Sync APIs)
```json
{
  "pylint": { "min_score": 8.0 },
  "cc": { "max_per_function": 10 },
  "mi": { "min_score": 25 },
  "coverage": { "min_percent": 95.0 }
}
```

**Justificación:**
- **Pylint 8.0**: Estándar Python (Flask es más flexible que FastAPI)
- **Coverage 95%**: APIs requieren alta cobertura de tests
- **MI 25**: Backend debe ser mantenible a largo plazo
- **CC 10**: Separación en capas mantiene funciones simples

**Proyecto de referencia:** `app_termostato` (Flask 3.1 + Layered)
- **Métricas reales:**
  - Pylint: 8.41/10 ✅
  - CC promedio: 1.75 ✅
  - MI: 92.21/100 ✅
  - Coverage: 100% ✅

**Características:**
- Sync (no async/await)
- Repository pattern con ABC
- Singleton pattern (Configurador)
- Blueprints pattern

---

#### Flask Webapp (Fullstack Webapps)
```json
{
  "pylint": { "min_score": 8.0 },
  "cc": { "max_per_function": 10 },
  "mi": { "min_score": 20 },
  "coverage": { "min_percent": 90.0 }
}
```

**Justificación:**
- **Coverage 90%**: Solo backend Python (routes, api_client, forms). Frontend JavaScript NO incluido en coverage.
- **Pylint 8.0**: Estándar Python para webapps
- **MI 20**: Mínimo para código mantenible
- **CC 10**: Routes pueden renderizar múltiples templates pero ideal mantener simple

**Proyecto de referencia:** `webapp_termostato` (Flask 3.1 + Jinja2 + Vanilla JS)

**Características:**
- BFF (Backend for Frontend) pattern
- Server-Side Rendering con Jinja2
- Vanilla JavaScript (ES6 modules)
- Flask-WTF forms + Flask-Bootstrap
- Coverage solo de Python (templates y JS no testeados con pytest)

**Nota importante sobre coverage:**
- ⚠️ Coverage 90% (no 95%) porque frontend JavaScript no se testea con pytest
- Scope: Solo Python backend (webapp/routes.py, webapp/api_client.py, webapp/forms.py)
- Frontend testing (opcional): Usar Jest/Vitest si hay mucha lógica JS

---

#### Generic Python
```json
{
  "pylint": { "min_score": 8.0 },
  "cc": { "max_per_function": 10 },
  "mi": { "min_score": 20 },
  "coverage": { "min_percent": 95.0 }
}
```

**Justificación:**
- **Defaults estándar Python** para máxima flexibilidad
- Se aplican a librerías, CLI tools, data science, etc.

---

### Cómo Consultar Umbrales del Proyecto

Los umbrales específicos se definen en el archivo de configuración del perfil:

```bash
# Leer umbrales del perfil activo
cat .claude/skills/implement-us/config.json | jq '.quality_gates'
```

**Ejemplo de output (Flask REST):**
```json
{
  "quality_gates": {
    "pylint": {
      "enabled": true,
      "min_score": 8.0
    },
    "cyclomatic_complexity": {
      "enabled": true,
      "max_per_function": 10
    },
    "maintainability_index": {
      "enabled": true,
      "min_score": 25
    },
    "coverage": {
      "enabled": true,
      "min_percent": 95.0
    }
  }
}
```

**Usar estos umbrales en la validación** en lugar de valores hardcodeados.

---

### Comandos de Validación

Leé primero los umbrales y la ruta del componente del perfil activo:

```bash
cat .claude/skills/implement-us/config.json | jq '.quality_gates'
```

Luego ejecutá con los valores obtenidos (reemplazá `{COMPONENT_PATH}`, `{COVERAGE_THRESHOLD}` y `{PYLINT_MIN}` con los valores del perfil):

```bash
# Coverage
pytest --cov={COMPONENT_PATH} --cov-fail-under={COVERAGE_THRESHOLD}

# Pylint
pylint {COMPONENT_PATH}/ --fail-under={PYLINT_MIN}

# CC por función (comparar cada función vs max_per_function del perfil)
radon cc {COMPONENT_PATH}/ -s

# Índice de Mantenibilidad (comparar vs mi_min del perfil)
radon mi {COMPONENT_PATH}/ -s
```

---

## 🚫 Si esta fase falla — Protocolo de recuperación

**Síntoma:** Una o más métricas están por debajo del umbral del perfil activo.

**Protocolo por métrica:**

- **Pylint < umbral** → corregí los issues reportados en el código (Fase 3), re-ejecutá pylint
- **CC > umbral** → identificá las funciones con CC alta, refactorizá en Fase 3, regresá a Fase 7
- **MI < umbral** → reducí tamaño de funciones o CC, corregí en Fase 3
- **Coverage < umbral** → identificá líneas no cubiertas con `pytest --cov-report=term-missing`, agregá tests en Fase 4, regresá a Fase 7

**Si el umbral no se alcanza después de correcciones razonables:**
- No ignorar silenciosamente
- Documentar como excepción justificada en el campo `observaciones` del reporte de calidad
- Informar al usuario antes de continuar

4. Re-ejecutá **todos** los quality gates después de cada corrección
5. No avances a Fase 8 hasta que el reporte tenga estado `APROBADO` o excepción documentada

---

## Resumen de la Fase

Al finalizar esta fase:

✅ Todas las métricas de calidad validadas contra umbrales del perfil activo
✅ Pylint ≥ umbral del perfil (código limpio y bien estructurado)
✅ CC ≤ umbral del perfil (código simple y testeable)
✅ MI > umbral del perfil (código mantenible)
✅ Coverage ≥ umbral del perfil (alta confianza en tests)
✅ Reporte JSON generado con estado APROBADO
✅ Código listo para producción

**Próxima fase:** Fase 8 - Actualización de Documentación

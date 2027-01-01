"""`US-12.2.2` y `US-12.2.4`: el esquema OpenAPI de la API no cambia con estas refactorizaciones.

La instantánea (`golden/openapi.json`) se generó antes del primer cambio de `US-12.2.2` (66 rutas y
91 esquemas). Si una historia cambia la API a propósito, se regenera y el cambio se explica en su
reporte; si cambia sin querer, este test lo atrapa.

`US-MF-01` suma las dos rutas de importación y sus 8 esquemas (68 y 99).
`US-MF-02` suma las dos rutas de eliminación y el esquema de su pedido (70 y 100).
`US-MF-03` suma la ruta de la constancia en PDF, sin esquemas nuevos (71 y 100).
`US-MF-04a` suma las dos rutas de cierre y reapertura de comisión, sin esquemas nuevos (73 y 100).
`US-MF-04b` suma el resultado final de una comisión y su reporte PDF, con 4 esquemas nuevos (75 y 104).
`US-MF-04c` suma los parámetros del cálculo (dos operaciones en una ruta) y la vista previa, con 3 esquemas (77 y 107).
`US-13.2.1` quita las dos rutas públicas de los selectores del autoregistro y sus 2 esquemas (75 y 105).
`US-13.2.2` suma la consulta de comisiones del estudiante y la ruta para anotarse, con 4 esquemas (77 y 109).
`US-13.2.3` suma dejar la materia y cambiar de comisión, con el esquema de una cursada anterior (79 y 110).
`US-13.2.4` agrega campos sin rutas ni esquemas nuevos: `materia_id` en la cursada anterior y `actividad_titulo` y
`actividad_apertura` en el detalle del desempeño.
`US-13.3.1` suma la ruta de la baja de un inscripto y el motivo `de_baja`, sin esquemas nuevos (80 y 110).
`US-13.3.2` suma las tres rutas del administrador sobre las inscripciones de una cuenta (83 y 110).
`US-13.3.3` no suma rutas ni esquemas: documenta el rechazo nuevo de reabrir y activar.
`US-13.3.4` retira las seis rutas de las invitaciones y del registro con link, y sus ocho esquemas (77 y 102).
`US-14.1.1` suma las siete rutas de los trabajos prácticos y sus once esquemas (84 y 113).
`US-14.1.2` suma las cinco rutas de los grupos y de sus docentes, con siete esquemas (89 y 120).
`US-14.2.1` suma el tablero y las cuatro operaciones de la evaluación, con siete esquemas (94 y 127).
`US-14.2.2` suma la revisión, el cierre y la reapertura, con ocho esquemas (97 y 135).
`US-14.3.1` suma las siete rutas de la entrega final y la nota final, con diez esquemas (104 y 145).
`US-14.3.2` suma el resumen, su PDF y los pendientes, con siete esquemas (107 y 152).
`US-14.3.3` suma las dos rutas del estudiante, con siete esquemas (109 y 159).
"""

from __future__ import annotations

import json
from pathlib import Path

from src.app import app

INSTANTANEA = Path(__file__).parent / "golden" / "openapi.json"


def _normalizado(esquema: dict) -> str:
    return json.dumps(esquema, sort_keys=True, ensure_ascii=False, indent=1)


def test_el_esquema_openapi_es_identico_a_la_instantanea() -> None:
    esperado = json.loads(INSTANTANEA.read_text(encoding="utf-8"))
    assert _normalizado(app.openapi()) == _normalizado(esperado)


def test_la_instantanea_tiene_las_cifras_medidas() -> None:
    esperado = json.loads(INSTANTANEA.read_text(encoding="utf-8"))
    assert len(esperado["paths"]) == 109
    assert len(esperado["components"]["schemas"]) == 159

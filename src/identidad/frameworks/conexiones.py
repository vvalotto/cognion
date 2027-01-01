"""Lo que Identidad necesita de otros contextos, conectado al armar la aplicación (`US-12.4.3`)."""

from __future__ import annotations

from src.identidad.entities.ports.evaluacion_consulta_port import EvaluacionConsultaPort
from src.identidad.entities.ports.materia_port import MateriaPort
from src.identidad.entities.ports.uso_de_comision_port import UsoDeComisionPort
from src.shared.frameworks.conexiones import Conexion

MATERIAS: Conexion[MateriaPort] = Conexion(
    "materias de Identidad (`MateriaPort`, de Banco de Preguntas)"
)
EVALUACIONES: Conexion[EvaluacionConsultaPort] = Conexion(
    "evaluaciones de Identidad (`EvaluacionConsultaPort`, de Actividad Evaluativa)"
)
USO_DE_COMISION: Conexion[UsoDeComisionPort] = Conexion(
    "uso de comisiones de Identidad (`UsoDeComisionPort`, de Trabajos prácticos)"
)

"""Lo que Identidad necesita de otros contextos, conectado al armar la aplicación (`US-12.4.3`)."""

from __future__ import annotations

from src.identidad.entities.ports.evaluacion_consulta_port import EvaluacionConsultaPort
from src.identidad.entities.ports.materia_port import MateriaPort
from src.identidad.entities.ports.uso_en_trabajos_port import UsoEnTrabajosPort
from src.shared.frameworks.conexiones import Conexion

MATERIAS: Conexion[MateriaPort] = Conexion(
    "materias de Identidad (`MateriaPort`, de Banco de Preguntas)"
)
EVALUACIONES: Conexion[EvaluacionConsultaPort] = Conexion(
    "evaluaciones de Identidad (`EvaluacionConsultaPort`, de Actividad Evaluativa)"
)
USO_EN_TRABAJOS: Conexion[UsoEnTrabajosPort] = Conexion(
    "uso en trabajos prácticos de Identidad (`UsoEnTrabajosPort`, de Trabajos prácticos)"
)

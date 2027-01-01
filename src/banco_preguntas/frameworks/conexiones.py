"""Lo que Banco de Preguntas necesita de otros contextos, conectado al armar la app (`US-RT-01`)."""

from __future__ import annotations

from src.banco_preguntas.entities.ports.uso_de_materia_port import UsoDeMateriaPort
from src.banco_preguntas.entities.ports.uso_de_preguntas_port import UsoDePreguntasPort
from src.shared.frameworks.conexiones import Conexion

USO_DE_PREGUNTAS: Conexion[UsoDePreguntasPort] = Conexion(
    "uso de preguntas de Banco (`UsoDePreguntasPort`, de Actividad Evaluativa)"
)
USO_DE_MATERIA: Conexion[UsoDeMateriaPort] = Conexion(
    "uso de materias de Banco (`UsoDeMateriaPort`, de Trabajos prácticos)"
)

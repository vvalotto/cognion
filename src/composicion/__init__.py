"""Composición de contextos (`ADR-033`, `US-12.4.3`).

Único código que puede importar la interfaz pública de cualquier contexto. Conecta las dependencias
que van al revés del orden `analytics → actividad_evaluativa y trabajos_practicos → banco_preguntas
→ identidad → notificaciones`: cada contexto declara en su `frameworks/conexiones.py` lo que
necesita y acá se registra quién lo contesta. Se llama al armar la aplicación (`src/app.py`); un
test o script que no importe la aplicación la llama explícitamente.
"""

from src.composicion.conectar import conectar_contextos

__all__ = ["conectar_contextos"]

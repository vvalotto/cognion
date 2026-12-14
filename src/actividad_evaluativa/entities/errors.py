"""Errores de infraestructura y de dominio del BC Actividad Evaluativa.

`ConcurrenciaOptimistaError` es un error del mecanismo de persistencia
(`BC-actividad-evaluativa-modelo.md` §6). Los demás son errores de dominio (INV-AE-*),
agregados aggregate por aggregate desde `US-3.1.2` en adelante.
"""

from __future__ import annotations

from datetime import datetime

from src.shared.entities.errors import Conflicto, NoAutorizado, NoEncontrado, ReglaViolada


class ConcurrenciaOptimistaError(Conflicto):
    """El `sequence_number` esperado no coincide con el último persistido del stream.

    Protege contra un doble `append` sobre el mismo stream (ej. un reintento de red del
    estudiante que reenvía el mismo comando) — ninguno de los eventos de la invocación en
    conflicto se persiste.
    """

    def __init__(
        self,
        aggregate_type: str,
        aggregate_id: object,
        expected_sequence_number: int,
        actual_sequence_number: int,
    ) -> None:
        """Guarda el stream y los números en conflicto, y arma el mensaje de la excepción."""
        self.aggregate_type = aggregate_type
        self.aggregate_id = aggregate_id
        self.expected_sequence_number = expected_sequence_number
        self.actual_sequence_number = actual_sequence_number
        super().__init__(
            f"Concurrencia optimista: el stream ({aggregate_type}, {aggregate_id}) esperaba "
            f"sequence_number={expected_sequence_number} pero el último persistido es "
            f"{actual_sequence_number}."
        )


class MateriaNoExiste(NoEncontrado):
    """Se referenció un `materia_id` que no corresponde a ninguna `Materia` existente."""

    def __init__(self, materia_id: object) -> None:
        """Guarda el id inexistente y arma el mensaje de la excepción."""
        self.materia_id = materia_id
        super().__init__(f"La materia '{materia_id}' no existe.")


class MateriaNoAutorizada(NoAutorizado):
    """El Docente solicitante no tiene ninguna Comisión asignada en esta materia (`US-ADJ-57`).

    Nivel de autorización de las actividades de período abierto (toda la materia) — mismo
    criterio que `MateriaNoAutorizada` de Banco de Preguntas; `ComisionNoAutorizada` (abajo)
    cubre el nivel más estrecho de las sesiones en vivo.
    """

    def __init__(self, materia_id: object) -> None:
        """Guarda el id de la materia ajena y arma el mensaje de la excepción."""
        self.materia_id = materia_id
        super().__init__(f"No tenés ninguna Comisión asignada en la materia '{materia_id}'.")


class RespuestaConFormaInvalida(ReglaViolada):
    """La respuesta no tiene la forma de su pregunta; el mensaje lo da Banco (`US-12.3.3`)."""


class ActividadSinPreguntasSuficientes(Conflicto):
    """Al iniciar una evaluación, el conjunto activo tiene menos preguntas de las que se sortean.

    Pasa si se dieron de baja preguntas después de crear la actividad (`US-RT-01`); el estudiante
    no puede resolverlo, por eso es un conflicto (409) y no una regla violada como
    `PreguntasInsuficientes`, que se da al crear.
    """

    def __init__(self, actividad_id: object, solicitadas: int, disponibles: int) -> None:
        """Guarda las cantidades y arma el mensaje de la excepción."""
        self.actividad_id = actividad_id
        self.solicitadas = solicitadas
        self.disponibles = disponibles
        super().__init__(
            f"La actividad sortea {solicitadas} preguntas pero hoy solo hay {disponibles} "
            "activas. Avisá a tu docente."
        )


class PreguntasInsuficientes(ReglaViolada):
    """`cantidad_preguntas` excede las `PreguntaPlantilla` activas de la materia (INV-AE-01)."""

    def __init__(self, cantidad_solicitada: int, cantidad_disponible: int) -> None:
        """Guarda las cantidades en conflicto y arma el mensaje de la excepción."""
        self.cantidad_solicitada = cantidad_solicitada
        self.cantidad_disponible = cantidad_disponible
        super().__init__(
            f"Se solicitaron {cantidad_solicitada} preguntas pero la materia solo tiene "
            f"{cantidad_disponible} preguntas activas."
        )


class PeriodoInvalido(ReglaViolada):
    """`fecha_apertura` no es anterior a `fecha_cierre` (INV-AE-02)."""

    def __init__(self, fecha_apertura: datetime, fecha_cierre: datetime) -> None:
        """Guarda las fechas en conflicto y arma el mensaje de la excepción."""
        self.fecha_apertura = fecha_apertura
        self.fecha_cierre = fecha_cierre
        super().__init__(
            f"La fecha de apertura ({fecha_apertura}) debe ser anterior a la fecha de cierre "
            f"({fecha_cierre})."
        )


class CantidadIntentosInvalida(ReglaViolada):
    """`cantidad_intentos_permitidos` es menor a 1 (INV-AE-03)."""

    def __init__(self, cantidad_intentos_permitidos: int) -> None:
        """Guarda la cantidad inválida y arma el mensaje de la excepción."""
        self.cantidad_intentos_permitidos = cantidad_intentos_permitidos
        super().__init__(
            f"La cantidad de intentos permitidos debe ser al menos 1, se recibió "
            f"{cantidad_intentos_permitidos}."
        )


class ActividadNoExiste(NoEncontrado):
    """Se referenció un `actividad_id` sin `ActividadEvaluativaPeriodoAbierto` en su stream."""

    def __init__(self, actividad_id: object) -> None:
        """Guarda el id inexistente y arma el mensaje de la excepción."""
        self.actividad_id = actividad_id
        super().__init__(f"La actividad '{actividad_id}' no existe.")


class NoSePuedeAcortarConEvaluacionesActivas(ReglaViolada):
    """`ModificarPeriodoDisponibilidad` acorta el plazo con `Evaluacion` activas (INV-AE-04)."""

    def __init__(self, actividad_id: object) -> None:
        """Guarda el id de la actividad y arma el mensaje de la excepción."""
        self.actividad_id = actividad_id
        super().__init__(
            f"No se puede acortar el plazo de la actividad '{actividad_id}': hay evaluaciones "
            "EnCurso o Suspendida en este momento."
        )


class ActividadYaCerrada(ReglaViolada):
    """La actividad ya fue cerrada manualmente — terminal (INV-AE-04b)."""

    def __init__(self, actividad_id: object) -> None:
        """Guarda el id de la actividad y arma el mensaje de la excepción."""
        self.actividad_id = actividad_id
        super().__init__(f"La actividad '{actividad_id}' ya fue cerrada manualmente.")


class EstudianteNoExiste(NoEncontrado):
    """`estudiante_id` no corresponde a ningún `Usuario` con rol Estudiante en BC Identidad."""

    def __init__(self, estudiante_id: object) -> None:
        """Guarda el id inválido y arma el mensaje de la excepción."""
        self.estudiante_id = estudiante_id
        super().__init__(f"El estudiante '{estudiante_id}' no existe.")


class FueraDePeriodo(ReglaViolada):
    """`ahora` no está dentro de la ventana vigente de la actividad, o está cerrada manualmente."""

    def __init__(self, actividad_id: object, ahora: datetime) -> None:
        """Guarda el id de la actividad y el instante rechazado, arma el mensaje."""
        self.actividad_id = actividad_id
        self.ahora = ahora
        super().__init__(
            f"La actividad '{actividad_id}' no admite iniciar una evaluación en este momento "
            f"({ahora})."
        )


class EvaluacionNoExiste(NoEncontrado):
    """`evaluacion_id` no corresponde a ninguna `Evaluacion` existente del estudiante."""

    def __init__(self, evaluacion_id: object) -> None:
        """Guarda el id inexistente y arma el mensaje de la excepción."""
        self.evaluacion_id = evaluacion_id
        super().__init__(f"La evaluación '{evaluacion_id}' no existe.")


class PreguntaNoAsignada(NoEncontrado):
    """`pregunta_id` no pertenece al set `preguntas_asignadas` de la `Evaluacion` (INV-AE-07)."""

    def __init__(self, evaluacion_id: object, pregunta_id: object) -> None:
        """Guarda los ids en conflicto y arma el mensaje de la excepción."""
        self.evaluacion_id = evaluacion_id
        self.pregunta_id = pregunta_id
        super().__init__(
            f"La pregunta '{pregunta_id}' no pertenece al set asignado de la evaluación "
            f"'{evaluacion_id}'."
        )


class IntentosAgotados(ReglaViolada):
    """Se superó `cantidad_intentos_permitidos` para `pregunta_id` (INV-AE-08)."""

    def __init__(self, pregunta_id: object, cantidad_intentos_permitidos: int) -> None:
        """Guarda la pregunta y el tope en conflicto, arma el mensaje de la excepción."""
        self.pregunta_id = pregunta_id
        self.cantidad_intentos_permitidos = cantidad_intentos_permitidos
        super().__init__(
            f"Se agotaron los {cantidad_intentos_permitidos} intentos permitidos para la "
            f"pregunta '{pregunta_id}'."
        )


class EvaluacionSuspendida(ReglaViolada):
    """`RegistrarRespuesta` requiere `Evaluacion` `EnCurso` — está `Suspendida` (INV-AE-12)."""

    def __init__(self, evaluacion_id: object) -> None:
        """Guarda el id de la evaluación y arma el mensaje de la excepción."""
        self.evaluacion_id = evaluacion_id
        super().__init__(
            f"La evaluación '{evaluacion_id}' está suspendida — hay que reanudarla primero."
        )


class EvaluacionYaFinalizada(ReglaViolada):
    """`RegistrarRespuesta` requiere `Evaluacion` `EnCurso` — está `Finalizada` (INV-AE-12)."""

    def __init__(self, evaluacion_id: object) -> None:
        """Guarda el id de la evaluación y arma el mensaje de la excepción."""
        self.evaluacion_id = evaluacion_id
        super().__init__(f"La evaluación '{evaluacion_id}' ya está finalizada.")


class EvaluacionYaSuspendida(ReglaViolada):
    """`SuspenderEvaluacion` requiere `Evaluacion` `EnCurso` — ya está `Suspendida` (INV-AE-12)."""

    def __init__(self, evaluacion_id: object) -> None:
        """Guarda el id de la evaluación y arma el mensaje de la excepción."""
        self.evaluacion_id = evaluacion_id
        super().__init__(f"La evaluación '{evaluacion_id}' ya está suspendida.")


class EvaluacionNoSuspendida(ReglaViolada):
    """`ReanudarEvaluacion` requiere `Evaluacion` `Suspendida` — está `EnCurso` (INV-AE-11)."""

    def __init__(self, evaluacion_id: object) -> None:
        """Guarda el id de la evaluación y arma el mensaje de la excepción."""
        self.evaluacion_id = evaluacion_id
        super().__init__(
            f"La evaluación '{evaluacion_id}' no está suspendida — no hay nada que reanudar."
        )


class EvaluacionNoFinalizada(ReglaViolada):
    """`ObtenerRevisionEvaluacion` requiere `Evaluacion` `Finalizada` (RF-13)."""

    def __init__(self, evaluacion_id: object) -> None:
        """Guarda el id de la evaluación y arma el mensaje de la excepción."""
        self.evaluacion_id = evaluacion_id
        super().__init__(
            f"La evaluación '{evaluacion_id}' todavía no fue finalizada — la revisión no está "
            "disponible."
        )


class ComisionNoExiste(NoEncontrado):
    """`comision_id` no corresponde a ninguna `Comision` existente en BC Identidad (`US-6.1.2`)."""

    def __init__(self, comision_id: object) -> None:
        """Guarda el id inexistente y arma el mensaje de la excepción."""
        self.comision_id = comision_id
        super().__init__(f"La comisión '{comision_id}' no existe.")


class ComisionCerrada(ReglaViolada):
    """La comisión está cerrada: no admite crear ni iniciar actividades o sesiones (`US-MF-04a`)."""

    codigo = "comision_cerrada"

    def __init__(self, comision_id: object) -> None:
        """Guarda el id de la comisión y arma el mensaje de la excepción."""
        self.comision_id = comision_id
        super().__init__("La comisión está cerrada.")


class ComisionesRequeridas(ReglaViolada):
    """Una actividad de período abierto necesita al menos una comisión (`US-RT-02`)."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__(
            "La actividad necesita al menos una comisión: solo sus estudiantes pueden rendirla."
        )


class EstudianteFueraDeLaActividad(NoAutorizado):
    """El estudiante no es de ninguna de las comisiones de la actividad (`US-RT-02`)."""

    def __init__(self, actividad_id: object) -> None:
        """Guarda el id de la actividad; el mensaje no revela de qué comisiones es."""
        self.actividad_id = actividad_id
        super().__init__("Esta actividad no es de tu comisión.")


class TiempoLimiteInvalido(ReglaViolada):
    """`tiempo_limite_por_pregunta_segundos` no es mayor a 0 (INV-AEV-02)."""

    def __init__(self, tiempo_limite_segundos: int) -> None:
        """Guarda el valor inválido y arma el mensaje de la excepción."""
        self.tiempo_limite_segundos = tiempo_limite_segundos
        super().__init__(
            f"El tiempo límite por pregunta debe ser mayor a 0 segundos, se recibió "
            f"{tiempo_limite_segundos}."
        )


class SesionNoExiste(NoEncontrado):
    """`sesion_id` no corresponde a ninguna `ActividadEvaluativaEnVivo` (`US-6.1.3`)."""

    def __init__(self, sesion_id: object) -> None:
        """Guarda el id inexistente y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        super().__init__(f"La sesión en vivo '{sesion_id}' no existe.")


class SesionYaFinalizada(ReglaViolada):
    """La sesión en vivo ya está `Finalizada` — no admite nuevas uniones (`US-6.1.3`)."""

    def __init__(self, sesion_id: object) -> None:
        """Guarda el id de la sesión y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        super().__init__(f"La sesión en vivo '{sesion_id}' ya está finalizada.")


class SesionYaIniciada(ReglaViolada):
    """La sesión en vivo ya no está `EnEspera` — está `EnCurso` o `Finalizada` (`US-6.1.4`)."""

    def __init__(self, sesion_id: object) -> None:
        """Guarda el id de la sesión y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        super().__init__(f"La sesión en vivo '{sesion_id}' ya fue iniciada.")


class SesionNoEnCurso(ReglaViolada):
    """La sesión en vivo no está `EnCurso` — está `EnEspera` o `Finalizada` (`US-6.2.2`)."""

    def __init__(self, sesion_id: object) -> None:
        """Guarda el id de la sesión y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        super().__init__(f"La sesión en vivo '{sesion_id}' no está en curso.")


class OpcionesYaMostradas(ReglaViolada):
    """Las opciones de la pregunta actual ya se mostraron (`US-6.2.2`, INV-AEV-09)."""

    def __init__(self, sesion_id: object) -> None:
        """Guarda el id de la sesión y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        super().__init__(
            f"Las opciones de la pregunta actual de la sesión '{sesion_id}' ya se mostraron."
        )


class ParticipacionNoExiste(NoEncontrado):
    """El Estudiante no se unió a la sesión en vivo: no tiene `ParticipacionEnVivo` (`US-6.2.4`)."""

    def __init__(self, sesion_id: object, estudiante_id: object) -> None:
        """Guarda los ids y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        self.estudiante_id = estudiante_id
        super().__init__(
            f"El estudiante '{estudiante_id}' no se unió a la sesión en vivo '{sesion_id}'."
        )


class PreguntaNoActual(ReglaViolada):
    """`pregunta_id` no es la pregunta actual de la sesión en vivo (`US-6.2.4`)."""

    def __init__(self, sesion_id: object, pregunta_id: object) -> None:
        """Guarda los ids y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        self.pregunta_id = pregunta_id
        super().__init__(
            f"La pregunta '{pregunta_id}' no es la pregunta actual de la sesión '{sesion_id}'."
        )


class OpcionesNoMostradasTodavia(ReglaViolada):
    """El Docente todavía no mostró las opciones de la pregunta actual (`US-6.2.4`)."""

    def __init__(self, sesion_id: object) -> None:
        """Guarda el id de la sesión y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        super().__init__(
            f"Las opciones de la pregunta actual de la sesión '{sesion_id}' todavía no se "
            "mostraron."
        )


class PreguntaYaCerrada(ReglaViolada):
    """El Docente ya cerró la pregunta actual de la sesión en vivo (`US-6.2.4`)."""

    def __init__(self, sesion_id: object) -> None:
        """Guarda el id de la sesión y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        super().__init__(f"La pregunta actual de la sesión '{sesion_id}' ya fue cerrada.")


class TiempoAgotado(ReglaViolada):
    """La respuesta llegó después del tiempo límite de la pregunta (`US-6.2.4`, INV-AEV-08)."""

    def __init__(self, sesion_id: object, tiempo_respuesta_segundos: float) -> None:
        """Guarda los datos del rechazo y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        self.tiempo_respuesta_segundos = tiempo_respuesta_segundos
        super().__init__(
            f"La respuesta llegó a los {tiempo_respuesta_segundos:.1f}s, fuera del tiempo límite "
            f"de la pregunta de la sesión '{sesion_id}'."
        )


class RespuestaYaRegistrada(ReglaViolada):
    """El Estudiante ya respondió esta pregunta — un solo intento (`US-6.2.4`, INV-AEV-07)."""

    def __init__(self, sesion_id: object, pregunta_id: object) -> None:
        """Guarda los ids y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        self.pregunta_id = pregunta_id
        super().__init__(
            f"Ya registraste tu respuesta a la pregunta '{pregunta_id}' de la sesión '{sesion_id}'."
        )


class PreguntaActualNoCerrada(ReglaViolada):
    """La pregunta actual no fue cerrada, no se puede avanzar (INV-AEV-03, `US-6.2.6`)."""

    def __init__(self, sesion_id: object) -> None:
        """Guarda el id de la sesión y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        super().__init__(f"La pregunta actual de la sesión '{sesion_id}' todavía no fue cerrada.")


class NoQuedanPreguntas(ReglaViolada):
    """La pregunta actual es la última del set — el Docente debe finalizar (`US-6.2.6`)."""

    def __init__(self, sesion_id: object) -> None:
        """Guarda el id de la sesión y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        super().__init__(f"La sesión '{sesion_id}' no tiene más preguntas: debe finalizarse.")


class RankingNoDisponible(NoAutorizado):
    """Un Estudiante pidió el ranking con la sesión en vivo todavía no `Finalizada` (`US-6.2.8`)."""

    def __init__(self, sesion_id: object) -> None:
        """Guarda el id de la sesión y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        super().__init__(
            f"El ranking de la sesión en vivo '{sesion_id}' se publica al finalizarla."
        )


class ComisionRequerida(ReglaViolada):
    """El Docente listó sesiones en vivo sin indicar `comision_id` (`US-6.3.2`)."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("El Docente debe indicar comision_id para listar sesiones en vivo.")


class ComisionNoAutorizada(NoAutorizado):
    """El Estudiante pidió sesiones en vivo de una Comisión que no es la propia (`US-6.3.2`)."""

    def __init__(self, comision_id: object) -> None:
        """Guarda el id pedido y arma el mensaje de la excepción."""
        self.comision_id = comision_id
        super().__init__(f"No podés ver las sesiones en vivo de la comisión '{comision_id}'.")


class EvaluacionNoAutorizada(NoAutorizado):
    """El Docente pidió la revisión de un estudiante que no es de ninguna de sus comisiones."""

    def __init__(self, evaluacion_id: object) -> None:
        """Guarda el id pedido y arma el mensaje de la excepción."""
        self.evaluacion_id = evaluacion_id
        super().__init__(f"No podés ver la revisión de la evaluación '{evaluacion_id}'.")


class SesionYaCancelada(ReglaViolada):
    """La sesión en vivo ya está `Cancelada` — estado terminal (`US-ADJ-58`, INV-AEV-10)."""

    def __init__(self, sesion_id: object) -> None:
        """Guarda el id de la sesión y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        super().__init__(f"La sesión en vivo '{sesion_id}' fue cancelada.")


class SinParticipantes(ReglaViolada):
    """`IniciarSesionEnVivo` sin ningún Estudiante unido (`US-ADJ-58`, INV-AEV-11)."""

    def __init__(self, sesion_id: object) -> None:
        """Guarda el id de la sesión y arma el mensaje de la excepción."""
        self.sesion_id = sesion_id
        super().__init__(
            f"La sesión en vivo '{sesion_id}' no tiene participantes: no se puede iniciar."
        )


class ActividadConEvaluaciones(ReglaViolada):
    """No se puede eliminar una actividad que algún estudiante ya inició (`US-MF-02`)."""

    def __init__(self, actividad_id: object) -> None:
        """Guarda el id de la actividad y arma el mensaje de la excepción."""
        self.actividad_id = actividad_id
        super().__init__(
            f"No se puede eliminar la actividad '{actividad_id}': ya hay estudiantes que la "
            "iniciaron."
        )


class MateriaDeshabilitada(ReglaViolada):
    """La materia está dada de baja: se consulta, pero no admite contenido nuevo (`US-RT-10`)."""

    def __init__(self, materia_id: object) -> None:
        """Guarda el id de la materia y arma el mensaje de la excepción."""
        self.materia_id = materia_id
        super().__init__("La materia está dada de baja: se puede consultar, pero no admite crear.")

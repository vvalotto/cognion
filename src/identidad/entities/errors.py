"""Errores de dominio del BC Identidad."""

from __future__ import annotations

import math
from dataclasses import asdict
from datetime import UTC, datetime
from typing import Any, ClassVar
from uuid import UUID

from src.identidad.entities.conflicto_de_apertura import EstudianteEnOtraComision
from src.identidad.entities.eventos import CuentaBloqueada
from src.shared.entities.errors import (
    Conflicto,
    NoAutenticado,
    NoAutorizado,
    NoEncontrado,
    ReglaViolada,
)


class EmailInvalido(ReglaViolada):
    """El correo no tiene formato de correo electrónico (`US-RT-04`)."""

    def __init__(self) -> None:
        """Arma el mensaje genérico, sin repetir lo que se escribió."""
        super().__init__("El correo no tiene un formato válido (ejemplo: nombre@dominio.com).")


class EmailYaRegistrado(Conflicto):
    """Se intentó registrar un usuario con un email ya existente."""

    def __init__(self, email: str) -> None:
        """Guarda el email en conflicto y arma el mensaje de la excepción."""
        self.email = email
        super().__init__(f"El email '{email}' ya está registrado.")


class UsuarioNoEsDocente(ReglaViolada):
    """Se intentó asignar como docente a un usuario que no tiene ese perfil."""

    def __init__(self, usuario_id: UUID) -> None:
        """Guarda el id del usuario en conflicto y arma el mensaje de la excepción."""
        self.usuario_id = usuario_id
        super().__init__(f"El usuario '{usuario_id}' no tiene perfil Docente.")


class ComisionNoExiste(NoEncontrado):
    """Se referenció una comisión que no está registrada."""

    def __init__(self, comision_id: UUID) -> None:
        """Guarda el id de la comisión en conflicto y arma el mensaje de la excepción."""
        self.comision_id = comision_id
        super().__init__(f"La comisión '{comision_id}' no existe.")


class ComisionYaCerrada(Conflicto):
    """Se intentó cerrar una comisión que ya está cerrada (`US-MF-04a`)."""

    def __init__(self, comision_id: UUID) -> None:
        """Guarda el id de la comisión y arma el mensaje de la excepción."""
        self.comision_id = comision_id
        super().__init__(f"La comisión '{comision_id}' ya está cerrada.")


class ComisionNoCerrada(Conflicto):
    """Se intentó reabrir una comisión que no está cerrada (`US-MF-04a`)."""

    def __init__(self, comision_id: UUID) -> None:
        """Guarda el id de la comisión y arma el mensaje de la excepción."""
        self.comision_id = comision_id
        super().__init__(f"La comisión '{comision_id}' no está cerrada.")


class ComisionDeshabilitada(ReglaViolada):
    """La comisión está dada de baja: no se cierra, reabre ni admite estudiantes (`US-RT-05`)."""

    codigo = "comision_deshabilitada"

    def __init__(self, comision_id: UUID) -> None:
        """Guarda el id de la comisión y arma el mensaje de la excepción."""
        self.comision_id = comision_id
        super().__init__("La comisión está deshabilitada.")


class ComisionCerrada(ReglaViolada):
    """La comisión está cerrada y no admite esta operación (`US-MF-04a`)."""

    codigo = "comision_cerrada"

    def __init__(self, comision_id: UUID) -> None:
        """Guarda el id de la comisión y arma el mensaje de la excepción."""
        self.comision_id = comision_id
        super().__init__("La comisión está cerrada.")


class ComisionSinDocente(ReglaViolada):
    """La comisión no tiene ningún docente asignado: no se ofrece para anotarse (`US-13.2.2`)."""

    codigo = "comision_sin_docente"

    def __init__(self, comision_id: UUID) -> None:
        """Guarda el id de la comisión y arma el mensaje de la excepción."""
        self.comision_id = comision_id
        super().__init__("La comisión todavía no tiene un docente asignado.")


class YaCursaLaMateria(Conflicto):
    """El estudiante ya tiene una inscripción activa en otra comisión abierta de la materia."""

    codigo = "ya_cursa_la_materia"

    def __init__(self, materia_id: UUID) -> None:
        """Guarda el id de la materia y arma el mensaje de la excepción."""
        self.materia_id = materia_id
        super().__init__("El estudiante ya cursa esta materia en otra comisión.")


class NoCursaLaMateria(ReglaViolada):
    """Se quiso cambiar de comisión en una materia que el estudiante no cursa (`US-13.2.3`)."""

    codigo = "no_cursa_la_materia"

    def __init__(self, materia_id: UUID) -> None:
        """Guarda el id de la materia y arma el mensaje de la excepción."""
        self.materia_id = materia_id
        super().__init__("No cursás esta materia: anotate en la comisión.")


class TieneEvaluacionSinTerminar(Conflicto):
    """El estudiante no puede irse de una comisión con una evaluación a medias (`US-13.2.3`)."""

    codigo = "tiene_evaluacion_sin_terminar"

    def __init__(self, comision_id: UUID, actividades: list[str], *, propia: bool = True) -> None:
        """Guarda la comisión y los títulos; `propia` elige a quién le habla el mensaje."""
        self.comision_id = comision_id
        self.actividades = actividades
        sujeto = "Tenés" if propia else "Tiene"
        super().__init__(f"{sujeto} sin terminar {', '.join(actividades)}.")

    def detalle(self) -> dict[str, Any]:
        """Suma los títulos, para que la pantalla arme su mensaje."""
        return {"codigo": self.codigo, "mensaje": str(self), "actividades": self.actividades}


class InscripcionNoActiva(Conflicto):
    """Se quiso dar de baja una inscripción que no existe o ya estaba dada de baja."""

    codigo = "inscripcion_no_activa"

    def __init__(self, comision_id: UUID) -> None:
        """Guarda el id de la comisión y arma el mensaje de la excepción."""
        self.comision_id = comision_id
        super().__init__("El estudiante no tiene una inscripción activa en la comisión.")


class ComisionConTrabajoEnCurso(ReglaViolada):
    """No se cierra una comisión con evaluaciones, sesiones en vivo o actividades sin terminar."""

    codigo = "comision_con_trabajo_en_curso"

    def __init__(
        self, comision_id: UUID, evaluaciones: int, sesiones: int, actividades: int
    ) -> None:
        """Guarda las cantidades y arma el mensaje de la excepción."""
        self.comision_id = comision_id
        self.evaluaciones = evaluaciones
        self.sesiones = sesiones
        self.actividades = actividades
        super().__init__(
            f"La comisión tiene trabajo en curso: {evaluaciones} evaluaciones, "
            f"{sesiones} sesiones en vivo y {actividades} actividades abiertas o programadas."
        )

    def detalle(self) -> dict[str, Any]:
        """Suma las cantidades al cuerpo de la respuesta para que la pantalla las muestre."""
        return {
            "codigo": self.codigo,
            "mensaje": str(self),
            "evaluaciones": self.evaluaciones,
            "sesiones": self.sesiones,
            "actividades": self.actividades,
        }


class ComisionConEstudiantesEnOtra(ReglaViolada):
    """Abrir la comisión dejaría a alguien en dos abiertas de la misma materia (`US-13.3.3`)."""

    codigo = "comision_con_estudiantes_en_otra"

    def __init__(self, comision_id: UUID, estudiantes: list[EstudianteEnOtraComision]) -> None:
        """Guarda la comisión y quiénes chocan, y arma el mensaje de la excepción."""
        self.comision_id = comision_id
        self.estudiantes = estudiantes
        super().__init__("Hay estudiantes que ya cursan la materia en otra comisión abierta.")

    def detalle(self) -> dict[str, Any]:
        """Suma quiénes chocan y en qué horario, para que la pantalla los liste."""
        return {
            "codigo": self.codigo,
            "mensaje": str(self),
            "estudiantes": [asdict(estudiante) for estudiante in self.estudiantes],
        }


class DocenteNoAsignadoAComision(ReglaViolada):
    """Se intentó generar una invitación con un docente que no está asignado a la comisión."""

    def __init__(self, docente_id: UUID, comision_id: UUID) -> None:
        """Guarda los ids en conflicto y arma el mensaje de la excepción."""
        self.docente_id = docente_id
        self.comision_id = comision_id
        super().__init__(
            f"El docente '{docente_id}' no está asignado a la comisión '{comision_id}'."
        )


class InvitacionInvalida(NoEncontrado):
    """Se intentó aceptar una invitación cuyo token no corresponde a ninguna existente."""

    def __init__(self, token: str) -> None:
        """Guarda el token en conflicto y arma el mensaje de la excepción."""
        self.token = token
        super().__init__(f"La invitación con token '{token}' no existe.")


class InvitacionVencida(ReglaViolada):
    """Se intentó aceptar una invitación cuyo `expira_en` ya pasó (INV-ID-03)."""

    def __init__(self, token: str) -> None:
        """Guarda el token en conflicto y arma el mensaje de la excepción."""
        self.token = token
        super().__init__(f"La invitación con token '{token}' ya venció.")


class InvitacionYaUsada(ReglaViolada):
    """Se intentó aceptar una invitación con `usada_en` no null (INV-ID-01)."""

    def __init__(self, token: str) -> None:
        """Guarda el token en conflicto y arma el mensaje de la excepción."""
        self.token = token
        super().__init__(f"La invitación con token '{token}' ya fue utilizada.")


class InvitacionRevocada(ReglaViolada):
    """Se intentó aceptar un link grupal que el Docente desactivó o reemplazó (`US-ADJ-67`)."""

    def __init__(self, token: str) -> None:
        """Guarda el token en conflicto y arma el mensaje de la excepción."""
        self.token = token
        super().__init__(f"La invitación con token '{token}' fue desactivada.")


class DuracionInvitacionInvalida(ReglaViolada):
    """La duración pedida para un link grupal no es una de las elegibles (`US-ADJ-67`)."""

    def __init__(self, minutos: int, permitidas: tuple[int, ...]) -> None:
        """Guarda la duración rechazada y arma el mensaje con las permitidas."""
        self.minutos = minutos
        opciones = ", ".join(str(m) for m in permitidas)
        super().__init__(
            f"La duración de {minutos} minutos no es válida; elegí una de: {opciones}."
        )


class MateriaNoExiste(NoEncontrado):
    """Se referenció una materia que no existe en BC Banco de Preguntas."""

    def __init__(self, materia_id: UUID) -> None:
        """Guarda el id de la materia en conflicto y arma el mensaje de la excepción."""
        self.materia_id = materia_id
        super().__init__(f"La materia '{materia_id}' no existe.")


class CredencialesInvalidas(NoAutenticado):
    """El email no existe o la contraseña no verifica contra el hash guardado.

    El mensaje no distingue entre ambos casos para no filtrar si una cuenta existe
    (`US-1.1.4`). Cuando el fallo es el 3er intento consecutivo, `evento_cuenta_bloqueada`
    lleva el evento `CuentaBloqueada` emitido junto con el rechazo (`US-2.2.1`).

    `intentos_restantes` vale 1 solo en el 2.º fallo consecutivo de una cuenta existente, para
    avisar que el próximo intento la bloquea (`US-ADJ-69`); en cualquier otro caso es `None`.
    Es una excepción consciente a "no filtrar si la cuenta existe": un email inexistente nunca
    lo lleva, así que el aviso permite distinguir las cuentas reales (trade-off aceptado el
    2026-11-08, uso interno de 30 a 60 estudiantes por comisión).
    """

    def __init__(self) -> None:
        """Arma el mensaje genérico de la excepción, sin datos del intento fallido."""
        self.evento_cuenta_bloqueada: CuentaBloqueada | None = None
        self.intentos_restantes: int | None = None
        super().__init__("Email o contraseña inválidos.")

    def detalle(self) -> str | dict[str, Any]:
        """Texto, o `{mensaje, intentos_restantes}` si el próximo intento bloquea la cuenta."""
        if self.intentos_restantes is None:
            return str(self)
        return {"mensaje": str(self), "intentos_restantes": self.intentos_restantes}


class CuentaBloqueadaError(NoAutorizado):
    """La cuenta llegó a 3 intentos fallidos consecutivos y está bloqueada (INV-ID-10).

    Solo se desbloquea mediante reseteo de contraseña por un Administrador (`US-2.2.4`).
    """

    def __init__(self, usuario_id: UUID) -> None:
        """Guarda el id de la cuenta bloqueada y arma el mensaje de la excepción."""
        self.usuario_id = usuario_id
        super().__init__("La cuenta está bloqueada. Contactá a un administrador.")


class CuentaDeshabilitadaError(NoAutorizado):
    """La cuenta fue dada de baja (`deshabilitada = true`) y no puede iniciar sesión (INV-ID-18).

    Distinta de `CuentaBloqueadaError`: la baja es una decisión manual del Administrador, no un
    efecto de intentos fallidos, y solo la revierte `Usuario.activar()` (`US-ADJ-59`).
    """

    codigo: ClassVar[str | None] = "cuenta_deshabilitada"

    def __init__(self, usuario_id: UUID) -> None:
        """Guarda el id de la cuenta deshabilitada y arma el mensaje de la excepción."""
        self.usuario_id = usuario_id
        super().__init__("La cuenta está deshabilitada. Contactá a un administrador.")


class CuentaBloqueadaTemporalmenteError(NoAutorizado):
    """El último Administrador operativo está bloqueado hasta `bloqueada_hasta` (INV-ID-21)."""

    def __init__(self, usuario_id: UUID, bloqueada_hasta: datetime) -> None:
        """Guarda el id de la cuenta y el instante en que vence el bloqueo."""
        self.usuario_id = usuario_id
        self.bloqueada_hasta = bloqueada_hasta
        super().__init__("La cuenta está bloqueada temporalmente. Volvé a intentar más tarde.")

    def segundos_restantes(self, ahora: datetime) -> int:
        """Segundos que faltan para que venza el bloqueo (mínimo 1)."""
        return max(1, math.ceil((self.bloqueada_hasta - ahora).total_seconds()))

    def detalle(self) -> dict[str, Any]:
        """`detail` con el código y los segundos que faltan para reintentar."""
        return {
            "codigo": "cuenta_bloqueada_temporal",
            "mensaje": str(self),
            "reintentar_en_segundos": self.segundos_restantes(datetime.now(UTC)),
        }


class UltimoAdministradorOperativoError(Conflicto):
    """Se intentó dar de baja al único Administrador operativo (INV-ID-20)."""

    codigo: ClassVar[str | None] = "ultimo_administrador_operativo"

    def __init__(self, usuario_id: UUID) -> None:
        """Guarda el id de la cuenta y arma el mensaje de la excepción."""
        self.usuario_id = usuario_id
        super().__init__(
            "No se puede deshabilitar al único Administrador operativo. "
            "Creá o reactivá otro Administrador primero."
        )


class UsuarioNoExiste(NoEncontrado):
    """Se referenció un usuario que no está registrado (`US-2.2.3`)."""

    def __init__(self, usuario_id: UUID) -> None:
        """Guarda el id del usuario en conflicto y arma el mensaje de la excepción."""
        self.usuario_id = usuario_id
        super().__init__(f"El usuario '{usuario_id}' no existe.")


class PasswordDemasiadoCorta(ReglaViolada):
    """La contraseña nueva no cumple el mínimo de 12 caracteres (INV-ID-11 ampliada)."""

    def __init__(self) -> None:
        """Arma el mensaje genérico de la excepción, sin datos de la contraseña rechazada."""
        super().__init__("La contraseña debe tener al menos 12 caracteres.")


class PasswordDemasiadoLarga(ReglaViolada):
    """La contraseña nueva supera los 72 bytes que admite el hash (`US-RT-04`, `IDE-DI-04`)."""

    def __init__(self) -> None:
        """Arma el mensaje genérico, sin datos de la contraseña rechazada."""
        super().__init__(
            "La contraseña no puede superar los 72 bytes "
            "(unos 72 caracteres; menos si lleva tildes o símbolos)."
        )


class PasswordSinComplejidadSuficiente(ReglaViolada):
    """La contraseña nueva no mezcla mayúscula, número y símbolo (INV-ID-11 ampliada).

    Se lanza solo cuando la contraseña ya cumple el mínimo de longitud — si es demasiado
    corta, `Usuario.validar_password_nueva` lanza `PasswordDemasiadoCorta` primero.
    """

    def __init__(self) -> None:
        """Arma el mensaje genérico de la excepción, sin datos de la contraseña rechazada."""
        super().__init__(
            "La contraseña debe incluir al menos una mayúscula, un número y un símbolo."
        )


class PasswordActualIncorrecta(NoAutenticado):
    """La contraseña actual provista no verifica contra el hash guardado (`US-2.2.5`).

    Cuando el fallo es el 3er intento consecutivo de este flujo, `evento_cuenta_bloqueada`
    lleva el evento `CuentaBloqueada` emitido junto con el rechazo (INV-ID-10).
    `intentos_restantes` lo fija el caller tras registrar el fallo — expuesto por la API
    (`US-2.2.8`) para que la UI muestre cuántos intentos quedan antes del bloqueo.
    """

    def __init__(self) -> None:
        """Arma el mensaje genérico de la excepción, sin datos del intento fallido."""
        self.evento_cuenta_bloqueada: CuentaBloqueada | None = None
        self.intentos_restantes: int | None = None
        super().__init__("La contraseña actual es incorrecta.")

    def detalle(self) -> dict[str, Any]:
        """`detail` con `bloqueada` si este fallo bloqueó la cuenta, o los `intentos_restantes`."""
        detalle: dict[str, Any] = {"mensaje": str(self)}
        if self.evento_cuenta_bloqueada is not None:
            detalle["bloqueada"] = True
        else:
            detalle["intentos_restantes"] = self.intentos_restantes
        return detalle


class TokenRecuperacionInvalido(ReglaViolada):
    """Se intentó canjear un token de recuperación cuyo valor no corresponde a ninguno existente."""

    def __init__(self, token: str) -> None:
        """Guarda el token en conflicto y arma el mensaje de la excepción."""
        self.token = token
        super().__init__(f"El token de recuperación '{token}' no existe.")


class TokenRecuperacionVencido(ReglaViolada):
    """Se intentó canjear un `TokenRecuperacionPassword` cuyo `expira_en` ya pasó (INV-ID-13)."""

    def __init__(self, token: str) -> None:
        """Guarda el token en conflicto y arma el mensaje de la excepción."""
        self.token = token
        super().__init__(f"El token de recuperación '{token}' ya venció.")


class TokenRecuperacionYaUsado(ReglaViolada):
    """Se intentó canjear un `TokenRecuperacionPassword` con `usado_en` no null."""

    def __init__(self, token: str) -> None:
        """Guarda el token en conflicto y arma el mensaje de la excepción."""
        self.token = token
        super().__init__(f"El token de recuperación '{token}' ya fue utilizado.")


class ComisionNoAutorizada(NoAutorizado):
    """El Docente autenticado no está asignado a esta comisión puntual (`US-ADJ-57`).

    Autorización (403), distinto de `DocenteNoAsignadoAComision` (422, valida el docente
    *destino* de una invitación, no a quien hace el pedido).
    """

    def __init__(self, comision_id: UUID) -> None:
        """Guarda el id en conflicto y arma el mensaje de la excepción."""
        self.comision_id = comision_id
        super().__init__(f"No estás asignado a la comisión '{comision_id}'.")


class MateriaNoAutorizada(NoAutorizado):
    """El Docente autenticado no tiene ninguna comisión asignada en esta materia (`US-ADJ-57`)."""

    def __init__(self, materia_id: UUID) -> None:
        """Guarda el id en conflicto y arma el mensaje de la excepción."""
        self.materia_id = materia_id
        super().__init__(f"No tenés ninguna comisión asignada en la materia '{materia_id}'.")


class AdministradorYaExiste(Conflicto):
    """Ya hay un Administrador operativo: el bootstrap del primero no corresponde (`US-8.1.5`)."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("Ya existe un Administrador operativo; no se crea otro.")


class CuentaInactiva(ReglaViolada):
    """No se inscribe ni se cambia de comisión a una cuenta dada de baja (`US-13.3.2`)."""

    def __init__(self, usuario_id: UUID) -> None:
        """Guarda el id de la cuenta y arma el mensaje de la excepción."""
        self.usuario_id = usuario_id
        super().__init__("La cuenta está inactiva: activala antes de inscribirla.")


class MateriaDeshabilitada(ReglaViolada):
    """La materia está dada de baja: se consulta, pero no admite contenido nuevo (`US-RT-10`)."""

    def __init__(self, materia_id: object) -> None:
        """Guarda el id de la materia y arma el mensaje de la excepción."""
        self.materia_id = materia_id
        super().__init__("La materia está dada de baja: se puede consultar, pero no admite crear.")

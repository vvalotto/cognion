"""Errores de dominio del BC Trabajos prácticos."""

from __future__ import annotations

from src.shared.entities.errors import Conflicto, NoAutorizado, NoEncontrado, ReglaViolada


class TrabajoPracticoNoExiste(NoEncontrado):
    """Se referenció un trabajo práctico inexistente."""

    def __init__(self, trabajo_id: object) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__(f"El trabajo práctico '{trabajo_id}' no existe.")


class EntregaNoExiste(NoEncontrado):
    """Se referenció una entrega que no es del trabajo práctico."""

    def __init__(self, entrega_id: object) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__(f"La entrega '{entrega_id}' no existe en este trabajo práctico.")


class ComisionNoExiste(NoEncontrado):
    """Se referenció una comisión inexistente."""

    def __init__(self, comision_id: object) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__(f"La comisión '{comision_id}' no existe.")


class TrabajoNoAplicado(NoEncontrado):
    """El trabajo práctico no está aplicado a esa comisión."""

    def __init__(self, comision_id: object) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__(f"El trabajo práctico no está aplicado a la comisión '{comision_id}'.")


class DocenteNoEsDeLaMateria(NoAutorizado):
    """El docente no tiene ninguna comisión asignada en la materia."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("No tenés ninguna comisión asignada en esta materia.")


class DocenteNoEsDeLaComision(NoAutorizado):
    """El docente no está asignado a la comisión."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("No estás asignado a esta comisión.")


class PesosInvalidos(ReglaViolada):
    """Los pesos no suman 100 o alguno es negativo (INV-TP-01)."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("Los pesos tienen que sumar 100 % y ninguno puede ser negativo.")


class NombreVacio(ReglaViolada):
    """El trabajo práctico o la entrega no tienen nombre."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("El nombre no puede estar vacío.")


class RubricaInvalida(ReglaViolada):
    """La rúbrica no tiene criterios, o alguno está vacío (INV-TP-02)."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("La rúbrica necesita al menos un criterio, y ninguno puede estar vacío.")


class ComisionDeOtraMateria(ReglaViolada):
    """La comisión no es de la materia del trabajo práctico."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("La comisión es de otra materia.")


class ComisionNoAdmiteCambios(ReglaViolada):
    """La comisión está cerrada o deshabilitada: su trabajo práctico queda solo para consultar."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("La comisión está cerrada o deshabilitada: no admite cambios.")


class FiltroInvalido(ReglaViolada):
    """El listado necesita una comisión o una materia, y no las dos."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("Indicá una comisión o una materia, no las dos.")


class RubricaFija(Conflicto):
    """Un docente ya confirmó una evaluación con esta rúbrica: no cambia más (INV-TP-03)."""

    codigo = "rubrica_fija"

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("La rúbrica quedó fija: un docente ya confirmó una evaluación con ella.")


class ComisionConTrabajo(Conflicto):
    """La comisión ya tiene un trabajo práctico (INV-TP-16)."""

    codigo = "comision_con_trabajo"

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("La comisión ya tiene un trabajo práctico.")


class EntregaYaAnulada(Conflicto):
    """La entrega ya estaba anulada en esa comisión (INV-TP-17)."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("La entrega ya está anulada en esta comisión.")

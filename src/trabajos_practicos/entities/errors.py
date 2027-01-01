"""Errores de dominio del BC Trabajos prácticos."""

from __future__ import annotations

from typing import Any
from uuid import UUID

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


class GrupoNoExiste(NoEncontrado):
    """Se referenció un grupo inexistente, o de otra comisión."""

    def __init__(self, grupo_id: object) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__(f"El grupo '{grupo_id}' no existe en esta comisión.")


class SinEstudiantes(ReglaViolada):
    """No se eligió ningún estudiante."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("Elegí al menos un estudiante.")


class EstudianteNoInscripto(ReglaViolada):
    """Alguno de los estudiantes no está inscripto en la comisión."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("Todos los estudiantes tienen que estar inscriptos en la comisión.")


class NoIntegraElGrupo(ReglaViolada):
    """El estudiante a cambiar no integra el grupo de origen, o el destino es el mismo."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("El estudiante tiene que integrar este grupo y pasar a otro distinto.")


class DocenteAjeno(ReglaViolada):
    """Alguno de los docentes no está asignado a la comisión."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("Todos los docentes tienen que estar asignados a la comisión.")


class SinDocentes(ReglaViolada):
    """Un cambio en una sola entrega necesita al menos un docente."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("Elegí al menos un docente para la entrega.")


class YaTieneGrupo(Conflicto):
    """Algún estudiante ya está en otro grupo (INV-TP-05)."""

    codigo = "ya_tiene_grupo"

    def __init__(self, nombres: list[str] | None = None) -> None:
        """Arma el mensaje con los nombres; la base no los da."""
        quienes = ", ".join(nombres) if nombres else "alguno de los estudiantes"
        super().__init__(f"Ya tienen grupo: {quienes}.")


class EvaluacionEmpezada(Conflicto):
    """Con una evaluación confirmada no se suman estudiantes (INV-TP-06)."""

    codigo = "evaluacion_empezada"

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("Ya hay evaluaciones confirmadas: no se pueden sumar estudiantes.")


class UnicoIntegrante(Conflicto):
    """El grupo se quedaría sin estudiantes."""

    codigo = "unico_integrante"

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("Es el único integrante: un grupo tiene que tener al menos un estudiante.")


class NoEvaluaAlGrupo(NoAutorizado):
    """El docente no tiene asignado el grupo en esa entrega."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("Este grupo lo evalúan otros docentes en esta entrega.")


class CriteriosSinMarcar(ReglaViolada):
    """No se confirma una evaluación con criterios sin marcar (INV-TP-08)."""

    codigo = "criterios_sin_marcar"

    def __init__(self, criterios: list[UUID]) -> None:
        """Arma el mensaje y guarda cuáles faltan, en el orden de la rúbrica."""
        cuantos = "un criterio" if len(criterios) == 1 else f"{len(criterios)} criterios"
        super().__init__(f"Falta marcar {cuantos}.")
        self.criterios = criterios

    def detalle(self) -> dict[str, Any]:
        """Suma los criterios que faltan."""
        return {
            "codigo": self.codigo,
            "mensaje": str(self),
            "criterios": [str(criterio) for criterio in self.criterios],
        }


class EntregaCerrada(Conflicto):
    """La entrega de ese grupo está cerrada: para cambiarla hay que reabrirla (INV-TP-11)."""

    codigo = "entrega_cerrada"

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("La entrega de este grupo está cerrada: para cambiarla hay que reabrirla.")


class EntregaNoCerrada(Conflicto):
    """Se quiso reabrir una entrega que no está cerrada."""

    codigo = "entrega_no_cerrada"

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("La entrega de este grupo no está cerrada.")


class NotaCambiada(Conflicto):
    """La nota ya no es la que vio quien quiso cerrar."""

    codigo = "nota_cambiada"

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("La nota cambió mientras la revisabas. Mirala antes de cerrar.")


class FaltaTuEvaluacion(NoAutorizado):
    """Cierra quien ya confirmó su evaluación (INV-TP-10)."""

    codigo = "falta_tu_evaluacion"

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("Para cerrar la entrega, primero confirmá tu evaluación.")


class RubricaCambiada(Conflicto):
    """Se marcó un criterio que la rúbrica ya no tiene."""

    codigo = "rubrica_cambiada"

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("Cambiaron la rúbrica: hay que volver a marcar los criterios.")


class NotaOralInvalida(ReglaViolada):
    """El oral se califica con un entero de 1 a 10."""

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("La nota del oral es un número entero de 1 a 10.")


class EstudianteNoIntegra(NoEncontrado):
    """El estudiante no integra el grupo."""

    def __init__(self, estudiante_id: object) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__(f"El estudiante '{estudiante_id}' no integra este grupo.")


class NotaFinalCerrada(Conflicto):
    """Con una nota final cerrada no cambia nada que la afecte (INV-TP-19 e INV-TP-20)."""

    codigo = "nota_final_cerrada"

    def __init__(self, grupos: list[str]) -> None:
        """Arma el mensaje con los grupos que hay que reabrir."""
        super().__init__(f"Primero hay que reabrir la nota final de: {', '.join(grupos)}.")


class NotaFinalNoCerrada(Conflicto):
    """Se quiso reabrir una nota final que no está cerrada."""

    codigo = "nota_final_no_cerrada"

    def __init__(self) -> None:
        """Arma el mensaje de la excepción."""
        super().__init__("La nota final de este grupo no está cerrada.")


class NotasPendientes(Conflicto):
    """No se cierra la nota final si a algún integrante le falta algo (INV-TP-13)."""

    codigo = "notas_pendientes"

    def __init__(self, faltas: dict[str, list[str]]) -> None:
        """Arma el mensaje con el nombre de cada uno y guarda qué le falta."""
        super().__init__(f"Falta completar la nota final de: {', '.join(faltas)}.")
        self.faltas = faltas

    def detalle(self) -> dict[str, Any]:
        """Suma qué le falta a cada estudiante."""
        return {
            "codigo": self.codigo,
            "mensaje": str(self),
            "pendientes": [
                {"estudiante": nombre, "falta": falta} for nombre, falta in self.faltas.items()
            ],
        }

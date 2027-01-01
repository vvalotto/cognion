"""La nota de un grupo en una entrega: quiénes la hacen, quién la ve, el cierre y la reapertura."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from fractions import Fraction
from uuid import UUID

from src.trabajos_practicos.entities.errors import FaltaTuEvaluacion, NotaCambiada
from src.trabajos_practicos.entities.evaluacion_abierta import EvaluacionAbierta
from src.trabajos_practicos.entities.evaluacion_de_entrega import Cierre, EstadoDeEntrega
from src.trabajos_practicos.entities.notas import nota_de_la_entrega, redondear


@dataclass(frozen=True)
class NotaDelGrupo:
    """La nota que resulta de una evaluación, para el docente que la abrió."""

    abierta: EvaluacionAbierta

    def cuentan(self) -> set[UUID]:
        """Los docentes que hacen la nota."""
        return self.abierta.evaluacion.cuentan(self.abierta.evaluadores())

    def valor(self) -> Fraction | None:
        """La nota; `None` si no confirmó nadie."""
        return nota_de_la_entrega(self.abierta.evaluacion, self.cuentan())

    def la_veo(self) -> bool:
        """Si quien la abrió ya puede ver lo que pusieron los demás (INV-TP-09)."""
        cerrada = self.abierta.evaluacion.estado is EstadoDeEntrega.CERRADA
        return cerrada or self.abierta.yo in self.cuentan()

    def integrantes(self) -> set[UUID]:
        """Para quiénes es: los del primer cierre o, si no hubo, los de hoy."""
        cierre = self.abierta.evaluacion.cierre
        return self.abierta.integrantes() if cierre is None else set(cierre.integrantes)

    def cerrar(self, nota_vista: Decimal) -> None:
        """Cierra con la nota que vio quien la abrió, para quienes integran hoy el grupo."""
        self.abierta.evaluacion.exigir_sin_cerrar()
        nota = self.valor()
        if nota is None or not self.abierta.mia.confirmada:
            raise FaltaTuEvaluacion()
        if redondear(nota) != nota_vista:
            raise NotaCambiada()
        firma = self.abierta.grupos.firma
        integrantes = frozenset(self.abierta.integrantes())
        self.abierta.evaluacion.cerrar(
            Cierre(firma.en, integrantes, frozenset(self.cuentan())), firma
        )

    def reabrir(self) -> None:
        """Permite volver a corregir."""
        self.abierta.evaluacion.reabrir(self.abierta.grupos.firma)

    def asentar(self) -> None:
        """Completa lo que va al historial con la nota que quedó."""
        nota, evaluacion = self.valor(), self.abierta.evaluacion
        vista = None if nota is None else redondear(nota)
        evaluacion.renglones = [replace(r, nota=vista) for r in evaluacion.renglones]

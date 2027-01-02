"""Quién puede consultar o cambiar un trabajo práctico, y cuándo (`US-14.1.1` §B)."""

from __future__ import annotations

from uuid import UUID

from src.trabajos_practicos.entities.errors import (
    ComisionNoAdmiteCambios,
    ComisionNoExiste,
    DocenteNoEsDeLaComision,
    DocenteNoEsDeLaMateria,
    TrabajoPracticoNoExiste,
)
from src.trabajos_practicos.entities.ports.comisiones_port import ComisionesPort, DatosDeComision
from src.trabajos_practicos.entities.ports.trabajo_practico_repository_port import (
    TrabajoPracticoRepositoryPort,
)
from src.trabajos_practicos.entities.trabajo_practico import TrabajoPractico
from src.trabajos_practicos.use_cases.pedidos import PedidoEnComision, PedidoSobreTrabajo


class PermisosDeComision:
    """Qué puede hacer un docente según las comisiones que tiene asignadas."""

    def __init__(self, comisiones: ComisionesPort) -> None:
        """Recibe la consulta de comisiones."""
        self._comisiones = comisiones

    async def exigir_docente_de_la_materia(self, docente_id: UUID, materia_id: UUID) -> None:
        """Levanta `DocenteNoEsDeLaMateria` si no tiene comisiones en ella."""
        if not await self._comisiones.es_docente_de_la_materia(docente_id, materia_id):
            raise DocenteNoEsDeLaMateria()

    async def comision_del_docente(self, docente_id: UUID, comision_id: UUID) -> DatosDeComision:
        """La comisión, si existe y el docente está asignado a ella."""
        comision = await self._comisiones.obtener(comision_id)
        if comision is None:
            raise ComisionNoExiste(comision_id)
        if not await self._comisiones.es_docente_de_la_comision(docente_id, comision_id):
            raise DocenteNoEsDeLaComision()
        return comision

    async def alguna_abierta(self, comisiones_ids: list[UUID]) -> bool:
        """Si al menos una de las comisiones admite cambios."""
        for comision_id in comisiones_ids:
            comision = await self._comisiones.obtener(comision_id)
            if comision is not None and comision.abierta:
                return True
        return False


class PermisosDeTrabajo:
    """Entrega un trabajo solo a los docentes de su materia."""

    def __init__(
        self, repositorio: TrabajoPracticoRepositoryPort, comisiones: PermisosDeComision
    ) -> None:
        """Recibe el repositorio de trabajos y los permisos por comisión."""
        self._repositorio = repositorio
        self._comisiones = comisiones

    async def para_consultar(self, pedido: PedidoSobreTrabajo) -> TrabajoPractico:
        """El trabajo, si existe y el docente es de su materia."""
        return await self._autorizado(pedido, await self._repositorio.obtener(pedido.trabajo_id))

    async def para_modificar(self, pedido: PedidoSobreTrabajo) -> TrabajoPractico:
        """Como `para_consultar`, y otro que quiera modificarlo espera a que termine este."""
        return await self._autorizado(
            pedido, await self._repositorio.obtener_para_modificar(pedido.trabajo_id)
        )

    async def para_editar(self, pedido: PedidoSobreTrabajo) -> TrabajoPractico:
        """Como `para_modificar`, si alguna de sus comisiones sigue abierta.

        El contenido es común a todas: con una sola abierta se puede cambiar, y sin ninguna el
        trabajo queda solo para consultar.
        """
        trabajo = await self.para_modificar(pedido)
        if not await self._comisiones.alguna_abierta(
            [aplicacion.comision_id for aplicacion in trabajo.aplicaciones]
        ):
            raise ComisionNoAdmiteCambios()
        return trabajo

    async def para_consultar_en(self, pedido: PedidoEnComision) -> TrabajoPractico:
        """El trabajo, para un docente de esa comisión, aunque esté cerrada."""
        comision_id = pedido.comision_id
        trabajo = await self.para_consultar(pedido)
        trabajo.aplicacion_en(comision_id)
        await self._comisiones.comision_del_docente(pedido.docente_id, comision_id)
        return trabajo

    async def para_modificar_en(self, pedido: PedidoEnComision) -> TrabajoPractico:
        """Como `para_modificar`, para un docente de esa comisión, si sigue abierta."""
        trabajo = await self.para_modificar(pedido)
        trabajo.aplicacion_en(pedido.comision_id)
        await self.exigir_destino(pedido, trabajo)
        return trabajo

    async def para_evaluar_en(self, pedido: PedidoEnComision) -> TrabajoPractico:
        """Como `para_modificar_en`, sin hacer esperar a otros docentes que evalúan."""
        trabajo = await self._autorizado(
            pedido,
            await self._repositorio.obtener_para_modificar(pedido.trabajo_id, compartido=True),
        )
        trabajo.aplicacion_en(pedido.comision_id)
        await self.exigir_destino(pedido, trabajo)
        return trabajo

    async def exigir_destino(self, pedido: PedidoEnComision, trabajo: TrabajoPractico) -> None:
        """La comisión del pedido es del docente, es de la misma materia y está abierta."""
        comision = await self._comisiones.comision_del_docente(
            pedido.docente_id, pedido.comision_id
        )
        comision.exigir_que_admita_cambios(trabajo.materia_id)

    async def _autorizado(
        self, pedido: PedidoSobreTrabajo, trabajo: TrabajoPractico | None
    ) -> TrabajoPractico:
        """Levanta si el trabajo no existe o si el docente no es de la materia."""
        if trabajo is None:
            raise TrabajoPracticoNoExiste(pedido.trabajo_id)
        await self._comisiones.exigir_docente_de_la_materia(pedido.docente_id, trabajo.materia_id)
        return trabajo

"""Inscripciones contra la base: repositorio, consultas y concurrencia (`US-13.1.1`)."""

from __future__ import annotations

import asyncio
import uuid

import pytest

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import YaCursaLaMateria
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_query_repository import (
    SQLAlchemyComisionQueryRepository,
)
from src.identidad.frameworks.repositories.comision_repository import SQLAlchemyComisionRepository
from src.identidad.frameworks.repositories.inscripcion_repository import (
    SQLAlchemyInscripcionRepository,
)
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.identidad.use_cases.dar_de_baja_inscripcion import DarDeBajaInscripcionUseCase
from src.identidad.use_cases.inscribir import InscribirUseCase
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from src.shared.frameworks.reloj import RelojDelSistema

pytestmark = pytest.mark.historia("US-13.1.1")


async def _escenario(session):
    """Un estudiante sin inscripciones y dos comisiones abiertas de la misma materia."""
    usuarios = SQLAlchemyUsuarioRepository(session)
    admin = Usuario.crear("Admin", f"a.{uuid.uuid4()}@x.com", "hash", TipoPerfil.ADMINISTRADOR)
    await usuarios.guardar(admin)
    materia = uuid.uuid4()
    comisiones = [Comision.crear(materia, h, admin.id) for h in ("lu 10-12", "ma 10-12")]
    for comision in comisiones:
        await SQLAlchemyComisionRepository(session).guardar(comision)
    estudiante = Usuario.crear_estudiante("Ana", f"ana.{uuid.uuid4()}@x.com", "hash")
    await usuarios.guardar(estudiante)
    await session.commit()
    return estudiante.id, comisiones


def _inscribir(session) -> InscribirUseCase:
    return InscribirUseCase(
        SQLAlchemyComisionRepository(session),
        SQLAlchemyInscripcionRepository(session),
        RelojDelSistema(),
    )


async def test_un_estudiante_sin_inscripciones_no_tiene_comision_vigente(session):
    """El perfil existe aunque no esté anotado en nada."""
    estudiante_id, _ = await _escenario(session)

    usuario = await SQLAlchemyUsuarioRepository(session).obtener_por_id(estudiante_id)

    assert usuario is not None and usuario.comision_vigente_id is None


async def test_la_vigente_prefiere_la_comision_abierta(session):
    """Con una inscripción en una comisión cerrada y otra en una abierta, manda la abierta."""
    estudiante_id, (vieja, nueva) = await _escenario(session)
    await _inscribir(session).execute(estudiante_id, vieja.id)
    vieja.cerrada = True
    await SQLAlchemyComisionRepository(session).actualizar(vieja)
    await _inscribir(session).execute(estudiante_id, nueva.id)

    usuario = await SQLAlchemyUsuarioRepository(session).obtener_por_id(estudiante_id)

    assert usuario is not None and usuario.comision_vigente_id == nueva.id


async def test_la_baja_saca_de_los_listados_pero_la_inscripcion_queda(session):
    """Ni el listado ni los destinatarios lo incluyen; la comisión sigue teniendo inscripciones."""
    estudiante_id, (comision, _) = await _escenario(session)
    await _inscribir(session).execute(estudiante_id, comision.id)
    baja = DarDeBajaInscripcionUseCase(SQLAlchemyInscripcionRepository(session), RelojDelSistema())
    await baja.execute(estudiante_id, comision.id, por=estudiante_id)

    consultas = SQLAlchemyComisionQueryRepository(session)
    assert await consultas.listar_estudiantes(comision.id) == []
    assert await consultas.listar_estudiantes_con_email(comision.id) == []
    assert await consultas.tiene_inscripciones(comision.id)
    guardada = await SQLAlchemyInscripcionRepository(session).obtener(estudiante_id, comision.id)
    assert guardada is not None and guardada.baja_por == estudiante_id


async def test_dos_inscripciones_simultaneas_en_la_misma_materia_dejan_una(session):
    """El bloqueo de la fila del estudiante serializa la validación de la regla."""
    estudiante_id, comisiones = await _escenario(session)

    async def _intentar(comision_id):
        async with unidad_de_trabajo() as propia:
            await _inscribir(propia).execute(estudiante_id, comision_id)
            await asyncio.sleep(0.2)  # mantiene abierta la transacción mientras llega la otra

    resultados = await asyncio.gather(
        *(_intentar(c.id) for c in comisiones), return_exceptions=True
    )

    assert sorted(type(r).__name__ for r in resultados) == ["NoneType", YaCursaLaMateria.__name__]

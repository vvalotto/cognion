"""La interfaz pública de Identidad (`US-12.4.2`, `ADR-033`, `ADR-034`).

Requiere una base descartable (`DATABASE_URL` inline).
"""

from __future__ import annotations

import uuid
from typing import Any

from src.identidad.entities.comision import Comision
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_repository import (
    SQLAlchemyComisionRepository,
)
from src.identidad.frameworks.repositories.usuario_repository import (
    SQLAlchemyUsuarioRepository,
)
from src.identidad.publico import (
    ComisionesDeIdentidad,
    ComisionPublicada,
    CuentasDeIdentidad,
    DestinatarioPublicado,
    EstudiantePublicado,
)
from src.shared.entities.tipo_perfil import TipoPerfil
from tests._estudiantes import estudiante_en, guardar_usuario


async def _sembrar(session: Any, sufijo: str) -> tuple[Comision, Usuario, Usuario]:
    """Una comisión con un docente asignado y un estudiante."""
    usuarios = SQLAlchemyUsuarioRepository(session)
    admin = Usuario.crear("Adm", f"adm.{sufijo}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR)
    docente = Usuario.crear("Doc", f"doc.{sufijo}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
    for usuario in (admin, docente):
        await usuarios.guardar(usuario)
    await session.commit()
    comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
    comisiones = SQLAlchemyComisionRepository(session)
    await comisiones.guardar(comision)
    await session.commit()
    comision.asignar_docente(docente.id)
    await comisiones.actualizar(comision)
    estudiante = estudiante_en("Ana", f"ana.{sufijo}@fiuner.edu.ar", "hash", comision.id)
    await guardar_usuario(usuarios, estudiante)
    await session.commit()
    return comision, docente, estudiante


class TestComisionesDeIdentidad:
    async def test_entrega_materia_comisiones_y_estudiantes_con_tipos_propios(self, session):
        comision, _, estudiante = await _sembrar(session, "p1")
        comisiones = ComisionesDeIdentidad(session)

        assert await comisiones.materia_de(comision.id) == comision.materia_id
        assert await comisiones.de_la_materia(comision.materia_id) == [
            ComisionPublicada(comision.id, "lu 10-12")
        ]
        assert await comisiones.estudiantes_de(comision.id) == [
            EstudiantePublicado(estudiante.id, "Ana")
        ]
        assert await comisiones.materia_tiene_comisiones(comision.materia_id) is True

    async def test_entrega_los_destinatarios_con_su_email(self, session):
        comision, _, estudiante = await _sembrar(session, "p5")
        comisiones = ComisionesDeIdentidad(session)

        assert await comisiones.destinatarios_de(comision.id) == [
            DestinatarioPublicado(estudiante.id, "Ana", estudiante.email)
        ]
        assert await comisiones.destinatarios_de(uuid.uuid4()) == []

    async def test_responde_si_el_docente_esta_en_la_materia_o_en_la_comision(self, session):
        comision, docente, estudiante = await _sembrar(session, "p2")
        comisiones = ComisionesDeIdentidad(session)

        assert await comisiones.docente_esta_en_materia(docente.id, comision.materia_id) is True
        assert await comisiones.docente_esta_en_comision(docente.id, comision.id) is True
        assert await comisiones.docente_esta_en_materia(docente.id, uuid.uuid4()) is False
        assert await comisiones.docente_esta_en_comision(estudiante.id, comision.id) is False

    async def test_lo_que_no_existe_es_none_vacio_o_falso(self, session):
        comisiones, otra = ComisionesDeIdentidad(session), uuid.uuid4()

        assert await comisiones.materia_de(otra) is None
        assert await comisiones.de_la_materia(otra) == []
        assert await comisiones.estudiantes_de(otra) == []
        assert await comisiones.materia_tiene_comisiones(otra) is False


class TestCuentasDeIdentidad:
    async def test_distingue_estudiantes_de_docentes_y_entrega_su_comision(self, session):
        comision, docente, estudiante = await _sembrar(session, "p3")
        cuentas = CuentasDeIdentidad(session)

        assert await cuentas.es_estudiante(estudiante.id) is True
        assert await cuentas.es_estudiante(docente.id) is False
        assert await cuentas.es_estudiante(uuid.uuid4()) is False
        [inscripcion] = await cuentas.inscripciones_de(estudiante.id)
        assert inscripcion.comision_id == comision.id
        assert inscripcion.materia_id == comision.materia_id
        assert (inscripcion.activa, inscripcion.abierta) == (True, True)
        assert await cuentas.inscripciones_de(docente.id) == []
        assert await cuentas.inscripciones_de(uuid.uuid4()) == []

    async def test_nombres_por_lote_sin_los_inexistentes(self, session):
        _, docente, estudiante = await _sembrar(session, "p4")
        cuentas = CuentasDeIdentidad(session)

        assert await cuentas.nombres([]) == {}
        assert await cuentas.nombres([estudiante.id, docente.id, uuid.uuid4()]) == {
            estudiante.id: "Ana",
            docente.id: "Doc",
        }

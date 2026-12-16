"""`US-RT-06` contra la base: los avisos no llegan a las cuentas deshabilitadas."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import pytest

from src.identidad.entities.comision import Comision
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_query_repository import (
    SQLAlchemyComisionQueryRepository,
)
from src.identidad.frameworks.repositories.comision_repository import SQLAlchemyComisionRepository
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.notificaciones import publico
from src.shared.entities.tipo_perfil import TipoPerfil
from tests._estudiantes import estudiante_en, guardar_usuario

pytestmark = pytest.mark.historia("US-RT-06")


class _Canal:
    enviados: list[tuple[str, str, str]] = []

    async def enviar(self, destinatario_email, asunto, cuerpo, materia_id=None) -> None:
        self.enviados.append((destinatario_email, asunto, cuerpo))


async def _comision_con_dos_estudiantes(session):
    """Una comisión con Ana habilitada y Bruno con la cuenta deshabilitada."""
    usuarios = SQLAlchemyUsuarioRepository(session)
    admin = Usuario.crear("Admin", f"a.{uuid.uuid4()}@x.com", "hash", TipoPerfil.ADMINISTRADOR)
    await usuarios.guardar(admin)
    comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
    await SQLAlchemyComisionRepository(session).guardar(comision)
    ana = estudiante_en("Ana", f"ana.{uuid.uuid4()}@x.com", "hash", comision.id)
    bruno = estudiante_en("Bruno", f"bruno.{uuid.uuid4()}@x.com", "hash", comision.id)
    await guardar_usuario(usuarios, ana)
    await guardar_usuario(usuarios, bruno)
    bruno.deshabilitar()
    await usuarios.actualizar(bruno)
    await session.commit()
    return comision, ana, bruno


async def test_la_consulta_de_destinatarios_excluye_a_la_cuenta_deshabilitada(session):
    comision, ana, _ = await _comision_con_dos_estudiantes(session)

    destinatarios = await SQLAlchemyComisionQueryRepository(session).listar_estudiantes_con_email(
        comision.id
    )

    assert [d.id for d in destinatarios] == [ana.id]


async def test_la_lista_de_estudiantes_sin_email_sigue_incluyendo_a_la_deshabilitada(session):
    comision, _, _ = await _comision_con_dos_estudiantes(session)

    todos = await SQLAlchemyComisionQueryRepository(session).listar_estudiantes(comision.id)

    assert len(todos) == 2  # la baja no saca a nadie de la comisión


async def test_el_aviso_de_apertura_llega_solo_al_estudiante_habilitado(session, monkeypatch):
    comision, ana, _ = await _comision_con_dos_estudiantes(session)
    canal = _Canal()
    canal.enviados = []
    monkeypatch.setattr(publico, "SmtpCanalEnvio", lambda **_: canal)
    ahora = datetime.now(UTC)

    await publico.AvisosDeNotificaciones(session).avisar_apertura(
        uuid.uuid4(),
        comision.materia_id,
        "Ingeniería",
        "Parcial",
        ahora + timedelta(days=2),
        ahora + timedelta(days=3),
        [comision.id],
    )

    assert [e for e, _, _ in canal.enviados] == [ana.email]
    assert canal.enviados[0][1] == "Nueva actividad programada: Parcial"

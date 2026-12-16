"""Los tres puertos que van al revés, contestados por la composición contra la base (`US-12.4.3`).

Con la aplicación armada (`conectar_contextos()` la registra la suite), cada puerto responde con lo
mismo que respondía antes de moverlo. Requiere una base descartable (`DATABASE_URL` inline).
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, patch

from src.actividad_evaluativa.entities.ports.event_store_port import EventoParaAlmacenar
from src.actividad_evaluativa.frameworks.event_store.sqlalchemy_event_store import (
    SQLAlchemyEventStore,
)
from src.actividad_evaluativa.publico import EvaluacionesDeActividad
from src.banco_preguntas.entities.materia import Materia
from src.banco_preguntas.frameworks.repositories.materia_repository import (
    SQLAlchemyMateriaRepository,
)
from src.identidad.entities.comision import Comision
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.conexiones import EVALUACIONES, MATERIAS
from src.identidad.frameworks.repositories.comision_repository import (
    SQLAlchemyComisionRepository,
)
from src.identidad.frameworks.repositories.usuario_repository import (
    SQLAlchemyUsuarioRepository,
)
from src.notificaciones.frameworks.conexiones import COMISIONES
from src.notificaciones.publico import AvisosDeNotificaciones, EmailsDeNotificaciones
from src.shared.entities.tipo_perfil import TipoPerfil
from tests._estudiantes import estudiante_en, guardar_usuario


async def _estudiante_en_comision(session, sufijo: str) -> tuple[Comision, Usuario]:
    usuarios = SQLAlchemyUsuarioRepository(session)
    admin = Usuario.crear("Adm", f"adm.{sufijo}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR)
    await usuarios.guardar(admin)
    await session.commit()
    comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
    await SQLAlchemyComisionRepository(session).guardar(comision)
    await session.commit()
    ana = estudiante_en("Ana", f"ana.{sufijo}@fiuner.edu.ar", "hash", comision.id)
    await guardar_usuario(usuarios, ana)
    await session.commit()
    return comision, ana


class TestMateriasDeIdentidadContestadasPorBanco:
    async def test_obtiene_y_lista_materias_de_banco(self, session):
        materia = Materia.crear(f"Materia {uuid.uuid4()}")
        await SQLAlchemyMateriaRepository(session).guardar(materia)
        await session.commit()
        puerto = MATERIAS.obtener(session)

        obtenida = await puerto.obtener(materia.id)

        assert obtenida is not None
        assert (obtenida.id, obtenida.nombre) == (materia.id, materia.nombre)
        assert materia.id in {m.id for m in await puerto.listar()}
        assert await puerto.obtener(uuid.uuid4()) is None


class TestEvaluacionesDeIdentidadContestadasPorActividadEvaluativa:
    async def test_responde_si_el_estudiante_inicio_alguna_evaluacion(self, session):
        con, sin = uuid.uuid4(), uuid.uuid4()
        await SQLAlchemyEventStore(session).append(
            "Evaluacion",
            uuid.uuid4(),
            0,
            [EventoParaAlmacenar("EvaluacionIniciada", {"estudiante_id": str(con)})],
        )
        puerto = EVALUACIONES.obtener(session)

        assert await puerto.tiene_evaluaciones(con) is True
        assert await puerto.tiene_evaluaciones(sin) is False
        assert await EvaluacionesDeActividad(session).estudiante_tiene_evaluaciones(con) is True


class TestComisionesDeNotificacionesContestadasPorIdentidad:
    async def test_lista_comisiones_y_destinatarios_sin_repetidos(self, session):
        comision, ana = await _estudiante_en_comision(session, "c1")
        puerto = COMISIONES.obtener(session)

        destinatarios = await puerto.listar_destinatarios([comision.id, comision.id])

        assert [(d.estudiante_id, d.nombre, d.email) for d in destinatarios] == [
            (ana.id, "Ana", ana.email)
        ]
        assert await puerto.listar_comisiones_por_materia(comision.materia_id) == [comision.id]
        assert await puerto.listar_comisiones_por_materia(uuid.uuid4()) == []


class TestInterfazPublicaDeNotificaciones:
    async def test_el_aviso_de_apertura_llega_a_los_estudiantes_de_la_comision(self, session):
        comision, ana = await _estudiante_en_comision(session, "n1")
        ahora = datetime.now(UTC)

        with patch(
            "src.notificaciones.publico.SmtpCanalEnvio.enviar", new_callable=AsyncMock
        ) as enviar:
            await AvisosDeNotificaciones(session).avisar_apertura(
                uuid.uuid4(),
                comision.materia_id,
                "Ingeniería de Software",
                "Parcial 1",
                ahora,
                ahora + timedelta(days=7),
                [comision.id],
            )

        assert [llamada.args[0] for llamada in enviar.await_args_list] == [ana.email]

    async def test_el_aviso_de_cierre_no_propaga_un_fallo_de_envio(self, session):
        comision, _ = await _estudiante_en_comision(session, "n2")

        with patch(
            "src.notificaciones.publico.SmtpCanalEnvio.enviar",
            new_callable=AsyncMock,
            side_effect=RuntimeError("SMTP caído"),
        ):
            await AvisosDeNotificaciones(session).avisar_cierre(
                uuid.uuid4(),
                comision.materia_id,
                "Ingeniería de Software",
                "Parcial 1",
                [comision.id],
            )

    async def test_un_email_suelto_se_envia_con_destinatario_asunto_y_cuerpo(self):
        with patch(
            "src.notificaciones.publico.SmtpCanalEnvio.enviar", new_callable=AsyncMock
        ) as enviar:
            await EmailsDeNotificaciones().enviar("ana@fiuner.edu.ar", "Asunto", "Cuerpo")

        enviar.assert_awaited_once_with("ana@fiuner.edu.ar", "Asunto", "Cuerpo")

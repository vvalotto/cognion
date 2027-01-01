"""Punto de entrada de la API FastAPI de Cognion."""

import asyncio
import contextlib
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from src.actividad_evaluativa.frameworks.api.actividades_router import router as actividades_router
from src.actividad_evaluativa.frameworks.api.constancia_router import router as constancia_router
from src.actividad_evaluativa.frameworks.api.eliminacion_router import router as eliminacion_router
from src.actividad_evaluativa.frameworks.api.evaluaciones_router import (
    router as evaluaciones_router,
)
from src.actividad_evaluativa.frameworks.api.revision_router import router as revision_router
from src.actividad_evaluativa.frameworks.api.sesiones_en_vivo_router import (
    router as sesiones_en_vivo_router,
)
from src.actividad_evaluativa.frameworks.dependencies import (
    build_verificar_vencimientos_use_case,
)
from src.analytics.frameworks.api.analytics_router import router as analytics_router
from src.banco_preguntas.frameworks.api.bancos_router import router as bancos_router
from src.banco_preguntas.frameworks.api.importacion_router import router as importacion_router
from src.banco_preguntas.frameworks.api.materias_router import router as materias_router
from src.banco_preguntas.frameworks.api.preguntas_router import router as preguntas_router
from src.composicion import conectar_contextos
from src.identidad.frameworks.api.auth_router import router as auth_router
from src.identidad.frameworks.api.autoregistro_router import router as autoregistro_router
from src.identidad.frameworks.api.baja_de_estudiante_router import (
    router as baja_de_estudiante_router,
)
from src.identidad.frameworks.api.cambio_de_inscripcion_router import (
    router as cambio_de_inscripcion_router,
)
from src.identidad.frameworks.api.comision_cierre_router import router as comision_cierre_router
from src.identidad.frameworks.api.comisiones_router import router as comisiones_router
from src.identidad.frameworks.api.cuentas_router import router as cuentas_router
from src.identidad.frameworks.api.estudiante_router import router as estudiante_router
from src.identidad.frameworks.api.inscripcion_router import router as inscripcion_router
from src.identidad.frameworks.api.inscripciones_de_cuenta_router import (
    router as inscripciones_de_cuenta_router,
)
from src.identidad.frameworks.api.materias_comisiones_router import (
    router as identidad_materias_comisiones_router,
)
from src.identidad.frameworks.api.perfil_router import router as perfil_router
from src.identidad.frameworks.api.recuperacion_password_router import (
    router as recuperacion_password_router,
)
from src.identidad.frameworks.api.usuarios_router import router as usuarios_router
from src.settings import settings
from src.shared.frameworks.api.errores import registrar_manejador
from src.shared.frameworks.db import SessionLocal
from src.shared.frameworks.despachador_de_envios import obtener_despachador
from src.shared.frameworks.logging_config import configurar_logging
from src.shared.frameworks.salud import comprobar_base
from src.shared.frameworks.version import obtener_version
from src.trabajos_practicos.frameworks.api.aplicaciones_router import router as aplicaciones_router
from src.trabajos_practicos.frameworks.api.evaluaciones_router import (
    router as evaluaciones_de_trabajos_router,
)
from src.trabajos_practicos.frameworks.api.final_router import router as final_router
from src.trabajos_practicos.frameworks.api.grupos_router import router as grupos_router
from src.trabajos_practicos.frameworks.api.mis_trabajos_router import (
    router as mis_trabajos_router,
)
from src.trabajos_practicos.frameworks.api.reparto_router import router as reparto_router
from src.trabajos_practicos.frameworks.api.resumen_router import router as resumen_router
from src.trabajos_practicos.frameworks.api.revision_router import (
    router as revision_de_trabajos_router,
)
from src.trabajos_practicos.frameworks.api.trabajos_practicos_router import (
    router as trabajos_practicos_router,
)

configurar_logging(settings.log_level, settings.log_format)
conectar_contextos()

logger = logging.getLogger(__name__)


CLAVE_BLOQUEO_VERIFICADOR = 0x434F474E5645
"""Clave del bloqueo consultivo de PostgreSQL del verificador (`IM-05`): "COGNVE" en ASCII."""


async def ejecutar_corrida_del_verificador() -> bool:
    """Corre una vez `VerificarVencimientosUseCase` si ningún otro proceso lo está corriendo.

    Toma un bloqueo consultivo de PostgreSQL en una sesión aparte (`pg_try_advisory_xact_lock`) y lo
    sostiene durante toda la corrida: con más de un proceso, el segundo salta la corrida en vez de
    duplicarla (`IM-05`). El bloqueo es de transacción y está en una sesión propia, no en la del
    caso de uso, por dos razones: el event store confirma por su cuenta y soltaría un bloqueo atado
    a esa transacción a mitad de la corrida, y un bloqueo de sesión podría quedar retenido por una
    conexión devuelta al pool. Devuelve `True` si corrió y `False` si la saltó.
    """
    async with SessionLocal() as sesion_del_bloqueo:
        resultado = await sesion_del_bloqueo.execute(
            text("SELECT pg_try_advisory_xact_lock(:clave)"), {"clave": CLAVE_BLOQUEO_VERIFICADOR}
        )
        if not resultado.scalar_one():
            logger.debug(
                "El verificador de vencimientos ya corre en otro proceso: se salta la corrida"
            )
            return False
        async with SessionLocal() as session:
            await build_verificar_vencimientos_use_case(session).execute()
        return True


async def _verificar_vencimientos_periodicamente() -> None:
    """Corre `VerificarVencimientosUseCase` cada `verificador_vencimientos_cadencia_segundos`.

    Background task del `VerificadorDeVencimientos` (`US-3.2.4`) — abre su propia sesión por
    corrida, ya que no hay un ciclo request/response de FastAPI del que colgarse. Una corrida
    fallida (ej. error transitorio de conexión a la BD) se loguea y no mata el loop.
    """
    while True:
        await asyncio.sleep(settings.verificador_vencimientos_cadencia_segundos)
        try:
            await ejecutar_corrida_del_verificador()
        except Exception:
            logger.exception("VerificarVencimientosUseCase falló en una corrida periódica")


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    """Arranca el verificador de vencimientos (`US-3.2.4`); al apagar espera los envíos."""
    tarea = asyncio.create_task(_verificar_vencimientos_periodicamente())
    yield
    tarea.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await tarea
    # `US-RT-09`: los correos que quedaron en el despachador tienen unos segundos para salir.
    await obtener_despachador().esperar_pendientes(settings.envio_espera_apagado_segundos)


app = FastAPI(title="Cognion", version=obtener_version(), lifespan=lifespan)
registrar_manejador(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    # Sin esto el navegador no lee el nombre del PDF de la constancia (`US-MF-03`) entre orígenes.
    expose_headers=["Content-Disposition"],
)

app.include_router(usuarios_router)
app.include_router(cuentas_router)
app.include_router(perfil_router)
app.include_router(comisiones_router)
app.include_router(comision_cierre_router)
app.include_router(identidad_materias_comisiones_router)
app.include_router(estudiante_router)
app.include_router(inscripcion_router)
app.include_router(cambio_de_inscripcion_router)
app.include_router(baja_de_estudiante_router)
app.include_router(inscripciones_de_cuenta_router)
app.include_router(autoregistro_router)
app.include_router(recuperacion_password_router)
app.include_router(auth_router)
app.include_router(materias_router)
app.include_router(preguntas_router)
app.include_router(importacion_router)
app.include_router(bancos_router)
app.include_router(actividades_router)
app.include_router(evaluaciones_router)
app.include_router(revision_router)
app.include_router(constancia_router)
app.include_router(sesiones_en_vivo_router)
app.include_router(eliminacion_router)
app.include_router(trabajos_practicos_router)
app.include_router(aplicaciones_router)
app.include_router(grupos_router)
app.include_router(reparto_router)
app.include_router(evaluaciones_de_trabajos_router)
app.include_router(revision_de_trabajos_router)
app.include_router(final_router)
app.include_router(resumen_router)
app.include_router(mis_trabajos_router)
app.include_router(analytics_router)


@app.get("/health", tags=["infra"])
async def health() -> dict[str, str]:
    """Reporta que el servicio está arriba y qué versión corre (`US-10.2.1`)."""
    return {"status": "ok", "version": obtener_version()}


@app.get("/health/ready", tags=["infra"])
async def health_ready(base_disponible: bool = Depends(comprobar_base)) -> JSONResponse:
    """Reporta si la aplicación puede atender pedidos: comprueba que la base de datos responde.

    A diferencia de `/health` (el proceso está vivo), responde 503 si la base no está disponible.
    El cuerpo no incluye el motivo; el error real queda en el log, sin credenciales (`US-8.3.3`).
    """
    if base_disponible:
        return JSONResponse({"status": "ok", "base_de_datos": "ok"})
    return JSONResponse(
        {"status": "error", "base_de_datos": "no disponible"},
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
    )

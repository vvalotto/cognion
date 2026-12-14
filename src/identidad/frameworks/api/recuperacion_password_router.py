"""Router FastAPI de recuperación de contraseña por autoservicio (`US-ADJ-38`, `US-ADJ-39`)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request, status

from src.identidad.frameworks.api.schemas import (
    ConfirmarRecuperacionPasswordRequest,
    ConfirmarRecuperacionPasswordResponse,
    SolicitarRecuperacionPasswordRequest,
    SolicitarRecuperacionPasswordResponse,
)
from src.identidad.frameworks.dependencies import get_recuperacion_password_controller
from src.identidad.interface_adapters.controllers.recuperacion_password_controller import (
    RecuperacionPasswordController,
)

router = APIRouter(prefix="/identidad", tags=["identidad"])


@router.post(
    "/recuperar-password/solicitar",
    response_model=SolicitarRecuperacionPasswordResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def solicitar_recuperacion_password(
    request: Request,
    body: SolicitarRecuperacionPasswordRequest,
    controller: RecuperacionPasswordController = Depends(get_recuperacion_password_controller),
) -> SolicitarRecuperacionPasswordResponse:
    """Solicita la recuperación de contraseña; endpoint público, sin JWT.

    Responde siempre 202 con el mismo mensaje genérico, exista o no una cuenta con ese email
    (INV-ID-17) — no hay ninguna excepción de dominio que mapear a un status distinto. Los
    pedidos de más por correo o por origen (`US-RT-09`) responden igual y no mandan nada.
    """
    origen = request.client.host if request.client else "desconocido"
    await controller.solicitar(body.email, origen)
    return SolicitarRecuperacionPasswordResponse()


@router.post(
    "/recuperar-password/confirmar",
    response_model=ConfirmarRecuperacionPasswordResponse,
    status_code=status.HTTP_200_OK,
)
async def confirmar_recuperacion_password(
    body: ConfirmarRecuperacionPasswordRequest,
    controller: RecuperacionPasswordController = Depends(get_recuperacion_password_controller),
) -> ConfirmarRecuperacionPasswordResponse:
    """Canjea un token de recuperación por una contraseña nueva; endpoint público, sin JWT.

    Responde 422 si el token no es válido (inexistente, vencido o ya usado — mismo status y
    criterio que `InvitacionInvalida`/`InvitacionVencida`/`InvitacionYaUsada` en
    `registro_router.py`) o si `password_nueva` no cumple INV-ID-11 ampliada. Desbloquea la
    cuenta y resetea sus contadores de intentos fallidos (`US-ADJ-62`); no reactiva una cuenta
    deshabilitada.
    """
    await controller.confirmar(body.token, body.password_nueva)
    return ConfirmarRecuperacionPasswordResponse()

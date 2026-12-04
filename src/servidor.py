"""Servidor de despliegue: la API bajo `/api` y el frontend compilado en la raíz (`US-8.1.6`).

La API no tiene prefijo y comparte rutas con el frontend (`/materias`, `/comisiones`...), por eso
se monta bajo `/api`, el mismo contrato que el proxy de desarrollo de Vite. `src.app.app` no cambia.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from starlette.datastructures import MutableHeaders
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import PlainTextResponse, Response
from starlette.staticfiles import StaticFiles
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from src.app import app as api

DIRECTORIO_FRONTEND = Path(__file__).resolve().parent.parent / "frontend" / "dist"

# La documentación interactiva carga su código de un CDN que la política de contenido bloquea: acá
# no se publica (`RI-06`). `/api/openapi.json` sigue disponible y en desarrollo (`src.app`) nada
# cambia.
_SIN_PUBLICAR = ("/api/docs", "/api/docs/oauth2-redirect", "/api/redoc")


# `FE-04`, `ADR-013`: la página solo carga y se conecta a su propio origen. El token vive en
# `localStorage`, así que cualquier script que corra acá lo puede leer; esta cabecera impide que
# corra uno ajeno. `data:` es por las fuentes chicas que el build embebe; `connect-src 'self'`
# alcanza también al WebSocket del mismo origen.
POLITICA_DE_CONTENIDO = "; ".join(
    (
        "default-src 'self'",
        "script-src 'self'",
        "style-src 'self'",
        "img-src 'self' data:",
        "font-src 'self' data:",
        "connect-src 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
    )
)


class _ConPoliticaDeContenido:
    """Agrega `Content-Security-Policy` a las respuestas HTTP; WebSocket y lifespan pasan igual."""

    def __init__(self, app: ASGIApp) -> None:
        self._app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        """Envuelve el envío de la respuesta para sumarle la cabecera."""
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return

        async def enviar(mensaje: Message) -> None:
            if mensaje["type"] == "http.response.start":
                MutableHeaders(scope=mensaje)["Content-Security-Policy"] = POLITICA_DE_CONTENIDO
            await send(mensaje)

        await self._app(scope, receive, enviar)


class _ArchivosEstaticosSpa(StaticFiles):
    """Sirve los archivos del build y devuelve `index.html` para las rutas del SPA.

    Una ruta con extensión que no existe (`/assets/x.js`) sigue siendo 404: devolver `index.html`
    ahí ocultaría un build roto.
    """

    async def get_response(self, path: str, scope: Scope) -> Response:
        """Resuelve el archivo; si es una ruta del SPA sin archivo, responde `index.html`."""
        try:
            return await super().get_response(path, scope)
        except HTTPException as error:
            if error.status_code == 404 and "." not in Path(path).name:
                return await super().get_response("index.html", scope)
            raise


async def _no_publicada(_: Request) -> Response:
    """Responde 404 en una ruta de la API que este servidor no publica."""
    return PlainTextResponse("Not Found", status_code=404)


def crear_servidor(directorio_frontend: Path) -> FastAPI:
    """Arma el servidor: API en `/api` y, si existe `directorio_frontend`, el SPA en `/`."""
    # Starlette no ejecuta el `lifespan` de una app montada: se propaga el de la API para que siga
    # corriendo el `VerificadorDeVencimientos` (`US-3.2.4`).
    aplicacion = FastAPI(
        lifespan=api.router.lifespan_context, openapi_url=None, docs_url=None, redoc_url=None
    )
    aplicacion.add_middleware(_ConPoliticaDeContenido)
    for ruta in _SIN_PUBLICAR:  # antes del mount, que si no las atendería la API
        aplicacion.add_route(ruta, _no_publicada, include_in_schema=False)
    aplicacion.mount("/api", api)
    if directorio_frontend.is_dir():
        aplicacion.mount("/", _ArchivosEstaticosSpa(directory=directorio_frontend, html=True))
    return aplicacion


servidor = crear_servidor(DIRECTORIO_FRONTEND)

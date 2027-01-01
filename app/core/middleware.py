from starlette.datastructures import Headers
from starlette.types import ASGIApp, Receive, Scope, Send
from starlette.responses import JSONResponse

from app.core.config import get_settings


class SecurityHeadersMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_with_headers(message: dict) -> None:
            if message["type"] == "http.response.start":
                headers = Headers(raw=message.get("headers", []))
                raw = list(headers.raw)
                raw.extend([
                    (b"x-content-type-options", b"nosniff"),
                    (b"x-frame-options", b"DENY"),
                    (b"referrer-policy", b"strict-origin-when-cross-origin"),
                    (b"permissions-policy", b"camera=(), microphone=(), geolocation=()"),
                ])
                message["headers"] = raw
            await send(message)

        await self.app(scope, receive, send_with_headers)


class OriginValidationMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app
        self.allowed_origins = set(get_settings().cors_origins)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        method = scope.get("method", "GET").upper()
        if method in {"POST", "PUT", "PATCH", "DELETE"}:
            headers = dict(
                (key.decode("latin-1").lower(), value.decode("latin-1"))
                for key, value in scope.get("headers", [])
            )
            origin = headers.get("origin")
            if origin and origin not in self.allowed_origins:
                await JSONResponse(
                    status_code=403,
                    content={
                        "error": {
                            "code": "ORIGIN_NOT_ALLOWED",
                            "message": "The request origin is not allowed.",
                        }
                    },
                )(scope, receive, send)
                return
        await self.app(scope, receive, send)

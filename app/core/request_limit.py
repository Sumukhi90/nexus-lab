from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from app.core.config import get_settings


class RequestSizeMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app
        self.limit = get_settings().max_request_body_bytes

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        length = scope.get("headers", [])
        content_length = next(
            (int(value.decode("latin-1")) for key, value in length if key.lower() == b"content-length"),
            None,
        )
        if content_length is not None and content_length > self.limit:
            await JSONResponse(
                status_code=413,
                content={
                    "error": {
                        "code": "REQUEST_TOO_LARGE",
                        "message": "The request body exceeds the configured size limit.",
                    }
                },
            )(scope, receive, send)
            return
        await self.app(scope, receive, send)

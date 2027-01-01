import time
from collections import defaultdict, deque

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from app.core.config import get_settings


class RateLimitMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app
        settings = get_settings()
        self.limit = settings.rate_limit_per_minute
        self.requests: dict[str, deque[float]] = defaultdict(deque)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        client = scope.get("client")
        identity = client[0] if client else "unknown"
        now = time.monotonic()
        window = self.requests[identity]
        while window and now - window[0] > 60:
            window.popleft()
        if len(window) >= self.limit:
            response = JSONResponse(
                status_code=429,
                content={
                    "error": {
                        "code": "RATE_LIMITED",
                        "message": "Too many requests. Try again shortly.",
                    }
                },
            )
            await response(scope, receive, send)
            return
        window.append(now)
        await self.app(scope, receive, send)

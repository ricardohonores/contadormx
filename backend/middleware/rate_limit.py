"""Rate limiting middleware con Redis.

Limites por ruta:
- POST /auth/login:      5 req / 5 min  (proteccion brute-force)
- POST /auth/register:   3 req / hora   (prevencion spam)
- POST /auth/refresh:   10 req / min
- POST /chat:           10 req / min    (LLM costoso)
- Default:              60 req / min
- Exentos:              /, /health, /docs, /openapi.json, /redoc
"""

import logging

import redis.asyncio as aioredis
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from config import settings

logger = logging.getLogger(__name__)

# (max_requests, window_seconds)
ROUTE_LIMITS: dict[str, tuple[int, int]] = {
    "POST:/auth/login": (5, 300),
    "POST:/auth/register": (3, 3600),
    "POST:/auth/refresh": (10, 60),
    "POST:/chat": (10, 60),
}

EXEMPT_PATHS = frozenset({"/", "/health", "/docs", "/openapi.json", "/redoc"})

DEFAULT_LIMIT = (60, 60)


def _get_client_ip(request: Request) -> str:
    """Obtiene la IP real del cliente (soporta X-Forwarded-For)."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _find_limit(method: str, path: str) -> tuple[int, int] | None:
    """Retorna (max_requests, window_seconds) o None si exento."""
    if path in EXEMPT_PATHS:
        return None

    key = f"{method}:{path}"
    if key in ROUTE_LIMITS:
        return ROUTE_LIMITS[key]

    return DEFAULT_LIMIT


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware de rate limiting usando Redis como backend."""

    def __init__(self, app, redis_url: str | None = None, enabled: bool = True):
        super().__init__(app)
        self.enabled = enabled
        self._redis: aioredis.Redis | None = None
        if enabled:
            try:
                self._redis = aioredis.from_url(
                    redis_url or settings.REDIS_URL,
                    decode_responses=True,
                )
            except Exception as e:
                logger.warning(f"Redis no disponible para rate limiting: {e}")
                self._redis = None

    async def dispatch(self, request: Request, call_next):
        if not self.enabled or not self._redis:
            return await call_next(request)

        method = request.method
        path = request.url.path

        limit = _find_limit(method, path)
        if limit is None:
            return await call_next(request)

        max_requests, window = limit
        client_ip = _get_client_ip(request)
        redis_key = f"rl:{client_ip}:{method}:{path}"

        try:
            current = await self._redis.get(redis_key)
            if current is not None and int(current) >= max_requests:
                ttl = await self._redis.ttl(redis_key)
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "Demasiadas solicitudes. Intente de nuevo mas tarde.",
                        "retry_after": max(ttl, 1),
                    },
                )

            pipe = self._redis.pipeline()
            pipe.incr(redis_key)
            if current is None:
                pipe.expire(redis_key, window)
            await pipe.execute()

        except Exception as e:
            logger.warning(f"Error en rate limiting (permitiendo request): {e}")

        response = await call_next(request)
        return response

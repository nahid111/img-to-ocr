import logging

from fastapi import FastAPI
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.core.settings import settings
from app.exception_handlers import (
    global_exception_handler,
    timeout_exception_handler,
)
from app.midlewares import TimeoutMiddleware
from app.routes import limiter, router


def setup_logging() -> None:
    """Setup application logging."""
    logging.basicConfig(
        level=getattr(logging, settings.log_level),
        format=settings.log_format,
    )


def create_app() -> FastAPI:
    """Create and configure FastAPI application.

    Returns:
        Configured FastAPI application instance
    """
    setup_logging()

    app = FastAPI(
        title=settings.app_name,
        description=settings.app_description,
        version=settings.app_version,
        docs_url=settings.docs_url if not settings.is_production() else None,
        redoc_url=settings.redoc_url if not settings.is_production() else None,
        openapi_url=settings.openapi_url
        if not settings.is_production()
        else None,
        debug=settings.debug,
    )

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    app.add_exception_handler(TimeoutError, timeout_exception_handler)

    for exc_type in [ValueError, TypeError, RuntimeError, Exception]:
        app.add_exception_handler(exc_type, global_exception_handler)

    app.add_middleware(TimeoutMiddleware, timeout=settings.request_timeout)

    app.include_router(router)

    return app


app = create_app()

if __name__ == '__main__':
    import uvicorn

    uvicorn.run(
        'app.main:app',
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
        timeout_keep_alive=settings.worker_timeout,
        reload=settings.debug,
    )

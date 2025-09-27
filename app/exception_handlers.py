import logging
import traceback

from fastapi import Request
from fastapi.responses import JSONResponse


async def global_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    """Global exception handler for unhandled exceptions.

    Args:
        request: The incoming request
        exc: The unhandled exception

    Returns:
        JSONResponse with 500 status code and error details
    """
    logger = logging.getLogger(__name__)
    logger.error(
        f'Unhandled exception occurred: {exc!s}\n{traceback.format_exc()}'
    )
    return JSONResponse(status_code=500, content={'detail': str(exc)})


async def timeout_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    """Handle timeout exceptions.

    Args:
        request: The incoming request
        exc: The timeout exception

    Returns:
        JSONResponse with 504 status code and error details
    """
    logger = logging.getLogger(__name__)
    logger.error(
        f'Timeout exception occurred: {exc!s}\n{traceback.format_exc()}'
    )
    return JSONResponse(
        status_code=504, content={'detail': 'Request timed out'}
    )

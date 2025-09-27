import asyncio

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class TimeoutMiddleware:
    """Middleware to enforce a timeout on requests."""

    def __init__(self, app: FastAPI, timeout: float = 5.0):
        self.app = app
        self.timeout = timeout

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            await self.app(scope, receive, send)
            return

        async def call_next() -> None:
            request = Request(scope, receive)
            return await self.app(scope, receive, send)

        try:
            await asyncio.wait_for(call_next(), timeout=self.timeout)
        except asyncio.TimeoutError:
            response = JSONResponse(
                status_code=504,
                content={'detail': 'Request timed out'},
            )
            await response(scope, receive, send)

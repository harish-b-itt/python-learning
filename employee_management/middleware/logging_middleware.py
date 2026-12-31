import logging

from time import perf_counter
from uuid import uuid4
from fastapi import Request
from fastapi.responses import JSONResponse
from ..core.logging import request_id_context


logger = logging.getLogger(__name__)


async def request_logging_middleware(
    request: Request,
    call_next
):
    request_id = uuid4().hex
    request.state.request_id = request_id

    # ContextVar makes the ID available to service and dependency logs.
    context_token = request_id_context.set(request_id)
    start_time = perf_counter()

    try:
        logger.info("Request started | %s %s", request.method, request.url.path)
        try:
            response = await call_next(request)
        except Exception as exc:
            # Do not log raw exception messages: SQL errors may contain personal data.
            logger.error("Unhandled request error | Type=%s", type(exc).__name__)
            response = JSONResponse(status_code=500, content={"detail": "Internal server error"})

        duration = (perf_counter() - start_time) * 1000
        response.headers["X-Request-ID"] = request_id
        logger.info("Request completed | Status=%s | Duration=%.2fms", response.status_code, duration)
        return response
    finally:
        request_id_context.reset(context_token)

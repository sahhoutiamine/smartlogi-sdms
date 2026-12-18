import logging
from time import perf_counter
from uuid import uuid4

from fastapi import Request


logger = logging.getLogger("smartlogi.requests")


async def log_requests(request: Request, call_next):

    request_id = uuid4().hex
    request.state.request_id = request_id

    start = perf_counter()

    response = await call_next(request)

    duration = (perf_counter() - start) * 1000

    response.headers["X-Request-ID"] = request_id

    route = request.scope.get("route")
    path = getattr(route, "path", "unmatched")

    logger.info(
        "%s %s | status=%s | duration=%.2fms | request_id=%s",
        request.method,
        path,
        response.status_code,
        duration,
        request_id
    )

    return response
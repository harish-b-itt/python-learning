import logging
import sys
from contextvars import ContextVar

# Each request has its own ID, even when requests run concurrently.
request_id_context: ContextVar[str] = ContextVar("request_id", default="-")


class RequestIDFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_context.get()
        return True


def setup_logging(log_level: str = "INFO"):

    handler = logging.StreamHandler(sys.stdout)
    handler.addFilter(RequestIDFilter())

    logging.basicConfig(
        level=log_level.upper(),
        format=(
            "%(asctime)s | "
            "%(levelname)s | "
            "%(name)s | "
            "Request ID=%(request_id)s | "
            "%(message)s"
        ),
        handlers=[
            handler
        ]
    )

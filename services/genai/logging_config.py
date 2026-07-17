import logging
from pythonjsonlogger import jsonlogger
from opentelemetry.trace import get_current_span


class TraceIdFilter(logging.Filter):

    def filter(self, record):

        span = get_current_span()
        ctx = span.get_span_context()

        record.trace_id = format(
            ctx.trace_id,
            "032x"
        )

        record.span_id = format(
            ctx.span_id,
            "016x"
        )

        return True


logger = logging.getLogger()

handler = logging.StreamHandler()

formatter = jsonlogger.JsonFormatter()

handler.setFormatter(formatter)

logger.addHandler(handler)

logger.addFilter(TraceIdFilter())

logger.setLevel(logging.INFO)

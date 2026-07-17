from fastapi import FastAPI
from fastapi import Response
from fastapi import HTTPException

import random
import time
import logging

from prometheus_client import generate_latest
from prometheus_fastapi_instrumentator import Instrumentator

from telemetry import init_tracing
from logging_config import *

from opentelemetry.instrumentation.fastapi import (
    FastAPIInstrumentor
)

init_tracing("order-service")

app = FastAPI()

FastAPIInstrumentor.instrument_app(app)

Instrumentator().instrument(app).expose(app)

logger = logging.getLogger(__name__)


@app.get("/order/{id}")
def get_order(id: int):

    latency = random.uniform(0.2, 2.5)

    time.sleep(latency)

    if random.random() < 0.1:
        raise HTTPException(
            status_code=500,
            detail="Database timeout"
        )

    logger.info(f"Processing order {id}")

    return {
        "order_id": id,
        "latency": latency
    }


@app.get("/metrics")
def metrics():
    return Response(
        generate_latest(),
        media_type="text/plain"
    )

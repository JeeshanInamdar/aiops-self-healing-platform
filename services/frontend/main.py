from fastapi import FastAPI
from fastapi import Response
import requests
import logging

from prometheus_client import generate_latest
from prometheus_fastapi_instrumentator import Instrumentator

from telemetry import init_tracing
from logging_config import *

from opentelemetry.instrumentation.fastapi import (
    FastAPIInstrumentor
)

from opentelemetry.instrumentation.requests import (
    RequestsInstrumentor
)

init_tracing("frontend-service")

app = FastAPI()

FastAPIInstrumentor.instrument_app(app)
RequestsInstrumentor().instrument()

# Prometheus HTTP metrics
Instrumentator().instrument(app).expose(app)

logger = logging.getLogger(__name__)


@app.get("/")
def home():
    return {"status": "running"}


@app.get("/checkout")
def checkout():

    logger.info("Checkout started")

    order = requests.get(
        "http://order:8000/order/1"
    ).json()

    ai = requests.get(
        "http://genai:8000/generate"
    ).json()

    return {
        "order": order,
        "genai": ai
    }


@app.get("/metrics")
def metrics():
    return Response(
        generate_latest(),
        media_type="text/plain"
    )

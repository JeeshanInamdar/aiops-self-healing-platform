from fastapi import FastAPI
from fastapi import Response
from fastapi import HTTPException

import random
import logging
import time

from prometheus_client import generate_latest
from prometheus_fastapi_instrumentator import Instrumentator

from telemetry import init_tracing
from logging_config import *

from opentelemetry.instrumentation.fastapi import (
    FastAPIInstrumentor
)

init_tracing("genai-service")

app = FastAPI()

FastAPIInstrumentor.instrument_app(app)

Instrumentator().instrument(app).expose(app)

logger = logging.getLogger(__name__)


@app.get("/generate")
def generate():

    latency = random.uniform(0.1, 2.0)
    time.sleep(latency)

    prompt_tokens = random.randint(20, 50)
    response_tokens = random.randint(50, 150)

    if random.random() < 0.05:
        raise HTTPException(
            status_code=500,
            detail="LLM generation failed"
        )

    logger.info("Generating AI response")

    return {
        "response": "Mock AI Text",
        "prompt_tokens": prompt_tokens,
        "response_tokens": response_tokens,
        "latency": latency
    }


@app.get("/metrics")
def metrics():
    return Response(
        generate_latest(),
        media_type="text/plain"
    )

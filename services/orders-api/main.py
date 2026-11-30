import asyncio
import json
import logging
import os
import random
import time
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Request
from prometheus_fastapi_instrumentator import Instrumentator


APP_NAME = "orders-api"

ERROR_RATE = float(os.getenv("ERROR_RATE", "0"))
LATENCY_MS = int(os.getenv("LATENCY_MS", "0"))

if not 0 <= ERROR_RATE <= 1:
    raise ValueError("ERROR_RATE must be between 0 and 1")

if LATENCY_MS < 0:
    raise ValueError("LATENCY_MS cannot be negative")


logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
)

logger = logging.getLogger(APP_NAME)

app = FastAPI(title=APP_NAME)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    status_code = 500

    try:
        response = await call_next(request)
        status_code = response.status_code
        return response

    finally:
        duration = time.perf_counter() - start

        logger.log(
            logging.ERROR if status_code >= 500 else logging.INFO,
            json.dumps({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "service": APP_NAME,
                "method": request.method,
                "path": request.url.path,
                "status_code": status_code,
                "duration_ms": round(duration * 1000, 2),
            }),
        )


@app.get("/")
async def root():
    return {
        "service": APP_NAME,
        "status": "running",
    }


@app.get("/healthz")
async def health():
    return {"status": "healthy"}


@app.get("/readyz")
async def readiness():
    return {"status": "ready"}


@app.get("/orders")
async def get_orders():
    if LATENCY_MS > 0:
        await asyncio.sleep(LATENCY_MS / 1000)

    if random.random() < ERROR_RATE:
        raise HTTPException(
            status_code=503,
            detail="Simulated downstream service failure",
        )

    return {
        "orders": [
            {"id": 1, "status": "completed"},
            {"id": 2, "status": "pending"},
        ]
    }


Instrumentator(
    excluded_handlers=[
        "/metrics",
        "/healthz",
        "/readyz",
    ]
).instrument(app).expose(app)
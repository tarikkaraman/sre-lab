import time
import asyncio
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.responses import Response
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

app = FastAPI(title="sre-lab", version="0.1.0")

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)

REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["method", "path"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0),
)

INFLIGHT = Gauge(
    "http_inflight_requests",
    "Current in-flight HTTP requests",
)

MAX_DELAY_MS = 2000


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    path = request.url.path
    method = request.method

    INFLIGHT.inc()
    start = time.perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        duration = time.perf_counter() - start
        INFLIGHT.dec()

        if path != "/metrics":
            REQUEST_LATENCY.labels(method=method, path=path).observe(duration)
            REQUEST_COUNT.labels(method=method, path=path, status=str(status_code)).inc()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
async def root(delay_ms: Optional[int] = 0):
    delay_ms = max(0, min(int(delay_ms or 0), MAX_DELAY_MS))
    if delay_ms:
        await asyncio.sleep(delay_ms / 1000.0)
    return {"message": "sre-lab running", "delay_ms": delay_ms}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

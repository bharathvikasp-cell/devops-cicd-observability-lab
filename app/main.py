import os
import time
from collections import Counter
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse, Response

app = FastAPI(
    title="DevOps CI/CD Observability Lab",
    description="Small service used to demonstrate Docker, CI, health checks, metrics, and monitoring.",
    version="1.0.0",
)

REQUEST_COUNT: Counter[str] = Counter()
REQUEST_LATENCY_MS: list[float] = []
STARTED_AT = time.time()


@app.middleware("http")
async def metrics_middleware(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    started = time.perf_counter()
    response = await call_next(request)
    elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
    route_key = f"{request.method}_{request.url.path}_{response.status_code}"
    REQUEST_COUNT[route_key] += 1
    REQUEST_LATENCY_MS.append(elapsed_ms)
    response.headers["X-Process-Time-Ms"] = str(elapsed_ms)
    return response


@app.get("/health", tags=["Operations"])
def health() -> dict[str, str]:
    return {"status": "healthy", "service": "observability-api"}


@app.get("/ready", tags=["Operations"])
def ready() -> dict[str, str]:
    return {"status": "ready", "environment": os.getenv("ENVIRONMENT", "local")}


@app.get("/work", tags=["Demo"])
def work(units: int = 5) -> dict[str, int | str]:
    bounded_units = max(1, min(units, 50))
    total = sum(i * i for i in range(bounded_units * 1000))
    return {"status": "completed", "units": bounded_units, "checksum": total}


@app.get("/metrics", response_class=PlainTextResponse, tags=["Operations"])
def metrics() -> str:
    latency_count = len(REQUEST_LATENCY_MS)
    avg_latency = round(sum(REQUEST_LATENCY_MS) / latency_count, 2) if latency_count else 0.0
    lines = [
        "# HELP app_uptime_seconds Application uptime in seconds",
        "# TYPE app_uptime_seconds gauge",
        f"app_uptime_seconds {round(time.time() - STARTED_AT, 2)}",
        "# HELP app_requests_total HTTP requests by route and status",
        "# TYPE app_requests_total counter",
    ]
    for key, value in REQUEST_COUNT.items():
        method, path, status = key.split("_", 2)
        lines.append(f'app_requests_total{{method="{method}",path="{path}",status="{status}"}} {value}')
    lines.extend(
        [
            "# HELP app_request_latency_avg_ms Average request latency in milliseconds",
            "# TYPE app_request_latency_avg_ms gauge",
            f"app_request_latency_avg_ms {avg_latency}",
        ]
    )
    return "\n".join(lines) + "\n"

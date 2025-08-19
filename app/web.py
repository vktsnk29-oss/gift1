from __future__ import annotations
import time, asyncio, logging, os
from fastapi import FastAPI, Request, Response, status
from fastapi.responses import PlainTextResponse
from prometheus_client import Counter, Gauge, Histogram, generate_latest, CONTENT_TYPE_LATEST
from telegram import Update
from app.bot import build_application
from app.config import Config

log = logging.getLogger(__name__)

fastapi_app = FastAPI(title="AutoGifts Stars Bot")
app = build_application()

# Metrics
REQS = Counter("http_requests_total", "Total HTTP requests", ["path", "method", "code"])
UPTIME = Gauge("process_uptime_seconds", "Process uptime in seconds")
LATENCY = Histogram("http_request_duration_seconds", "HTTP request duration", ["path"])
START_TS = time.time()

@fastapi_app.on_event("startup")
async def on_startup():
    # Initialize bot app
    await app.initialize()
    await app.start()
    # Setup commands (once)
    from app.bot import set_commands
    await set_commands(app)

@fastapi_app.on_event("shutdown")
async def on_shutdown():
    await app.stop()
    await app.shutdown()

@fastapi_app.get("/healthz")
async def healthz():
    UPTIME.set(time.time() - START_TS)
    return PlainTextResponse("ok")

@fastapi_app.get("/metrics")
async def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@fastapi_app.post(Config.URL_PATH.rstrip("/") + "/{bot_id}")
async def tg_webhook(bot_id: str, request: Request):
    # Check secret token header
    secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token")
    if secret != Config.WEBHOOK_SECRET_TOKEN:
        REQS.labels(path="webhook", method="POST", code="403").inc()
        return PlainTextResponse("forbidden", status_code=status.HTTP_403_FORBIDDEN)

    body = await request.json()
    update = Update.de_json(body, app.bot)
    await app.process_update(update)
    REQS.labels(path="webhook", method="POST", code="200").inc()
    return PlainTextResponse("ok")

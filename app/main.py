"""FastAPI application entrypoint."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.chat import router as chat_router
from app.services.gemini_client import client_provider


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize and tear down the shared Gemini client."""
    await client_provider.start()
    try:
        yield
    finally:
        await client_provider.stop()


app = FastAPI(
    title="Rev Gemini API",
    version="0.1.0",
    description="OpenAI-compatible chat completions proxy for Gemini",
    lifespan=lifespan,
)

app.include_router(chat_router, prefix="/v1")


@app.get("/_health")
async def healthcheck() -> dict[str, str]:
    """Basic readiness signal for process supervisors."""
    return {"status": "ok"}

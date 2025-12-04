"""Gemini client lifecycle helpers."""
from __future__ import annotations

import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from gemini_webapi import GeminiClient

from app.core.config import Settings, settings


class GeminiClientProvider:
    """Owns a singleton GeminiClient shared across requests."""

    def __init__(self, settings: Settings = settings) -> None:
        self._settings = settings
        self._client: GeminiClient | None = None

    async def start(self) -> None:
        """Instantiate the GeminiClient once during app startup."""
        if self._client is not None:
            return
        if self._settings.gemini_cookie_path:
            os.environ.setdefault("GEMINI_COOKIE_PATH", str(self._settings.gemini_cookie_path))

        self._client = GeminiClient(
            secure_1psid=self._settings.gemini_secure_1psid,
            secure_1psidts=self._settings.gemini_secure_1psidts,
            proxy=str(self._settings.gemini_proxy) if self._settings.gemini_proxy else None,
        )
        await self._client.init(
            auto_close=self._settings.auto_close,
            close_delay=self._settings.close_delay,
            auto_refresh=self._settings.auto_refresh,
        )

    async def stop(self) -> None:
        """Close the GeminiClient if it was initialized."""
        if self._client is None:
            return
        await self._client.close()
        self._client = None

    async def get_client(self) -> GeminiClient:
        """Retrieve the live GeminiClient or raise if not started."""
        if self._client is None:
            raise RuntimeError("GeminiClient requested before startup")
        return self._client

    @asynccontextmanager
    async def session(self) -> AsyncIterator[GeminiClient]:
        """Context manager style access for tasks outside FastAPI DI."""
        client = await self.get_client()
        yield client


def gemini_client_dependency(provider: GeminiClientProvider) -> Any:
    """FastAPI dependency factory for wiring the singleton client."""

    async def _dependency() -> GeminiClient:
        return await provider.get_client()

    return _dependency


client_provider = GeminiClientProvider()

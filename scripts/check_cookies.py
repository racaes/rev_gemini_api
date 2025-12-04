"""Quick credential check for Gemini cookies."""
from __future__ import annotations

import asyncio

import os

from gemini_webapi import GeminiClient

from app.core.config import Settings


async def main() -> None:
    settings = Settings()
    if settings.gemini_cookie_path:
        os.environ.setdefault("GEMINI_COOKIE_PATH", str(settings.gemini_cookie_path))

    client = GeminiClient(
        secure_1psid=settings.gemini_secure_1psid,
        secure_1psidts=settings.gemini_secure_1psidts,
        proxy=str(settings.gemini_proxy) if settings.gemini_proxy else None,
    )
    await client.init(auto_refresh=False)
    await client.close()
    print("Gemini cookies accepted.")


if __name__ == "__main__":
    asyncio.run(main())

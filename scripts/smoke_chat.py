"""Send a sample request to the local Rev Gemini API instance."""
from __future__ import annotations

import asyncio
import json
import os

import httpx

DEFAULT_URL = "http://127.0.0.1:8787"


async def main() -> None:
    base_url = os.environ.get("REV_GEMINI_BASE_URL", DEFAULT_URL)
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "You are a brief assistant."},
            {"role": "user", "content": "List two benefits of FastAPI."},
        ],
        "max_tokens": 256,
    }

    print(f"→ POST {base_url}/v1/chat/completions (timeout 120 s) …")
    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(f"{base_url}/v1/chat/completions", json=payload)
        response.raise_for_status()
    print(json.dumps(response.json(), indent=2))


if __name__ == "__main__":
    asyncio.run(main())

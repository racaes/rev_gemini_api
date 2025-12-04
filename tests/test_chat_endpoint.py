from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services.gemini_client import GeminiClientProvider


@pytest.fixture(autouse=True)
def stub_gemini_client(monkeypatch):
    class StubClient:
        async def generate_content(self, *_, **__):
            return SimpleNamespace(
                text="Hello from stub",
                usage=SimpleNamespace(
                    prompt_tokens=12, candidates_tokens=4, total_tokens=16
                ),
                system_fingerprint="stub-fingerprint",
            )

    async def fake_start(self):
        self._client = StubClient()

    async def fake_stop(self):
        self._client = None

    async def fake_get_client(self):
        if getattr(self, "_client", None) is None:
            self._client = StubClient()
        return self._client

    monkeypatch.setattr(GeminiClientProvider, "start", fake_start, raising=False)
    monkeypatch.setattr(GeminiClientProvider, "stop", fake_stop, raising=False)
    monkeypatch.setattr(GeminiClientProvider, "get_client", fake_get_client, raising=False)
    yield


def test_chat_completion_endpoint():
    client = TestClient(app)
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "system", "content": "You are friendly."},
            {"role": "user", "content": "Hi"},
        ],
    }

    response = client.post("/v1/chat/completions", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["choices"][0]["message"]["content"][0]["text"] == "Hello from stub"
    assert data["usage"]["total_tokens"] == 16

# Rev Gemini API – Copilot Guide

## Mission & Architecture

Build a lightweight FastAPI service exposing `POST /v1/chat/completions` that mirrors OpenAI responses but proxies calls through `gemini_webapi`. This enables VS Code Copilot, Continue.dev, and other OpenAI-compatible clients to use Google Gemini.

### Project Structure
```
app/
├── main.py              # FastAPI lifespan + router mount
├── api/chat.py          # Routes + SSE streaming + tool call handling
├── services/
│   ├── gemini_client.py # Singleton GeminiClient wrapper
│   └── transforms.py    # Message collapsing + tool call parsing
├── schemas/openai.py    # Pydantic models (OpenAI-compatible)
└── core/config.py       # Settings via pydantic-settings
```

## Current Features (Implemented)

### ✅ SSE Streaming
- Full Server-Sent Events support for VS Code Copilot compatibility
- Simulates streaming by chunking Gemini's complete response
- Proper `[DONE]` marker and `finish_reason` handling

### ✅ Tool Calling (Prompt Injection)
- Emulates OpenAI function calling via prompt injection
- Tool definitions are prepended to prompts with JSON format instructions
- Response parser handles:
  - Clean JSON tool call responses
  - Markdown-wrapped JSON (```json...```)
  - Text-prefixed JSON responses
  - Nested braces and escaped strings
- Tool results (`role: "tool"`) formatted as `[Tool Result for {name}]` blocks

### ✅ Model Aliasing
```python
"gpt-4o-mini"  → "gemini-2.5-flash"  # Fast and efficient
"gpt-4o"       → "gemini-2.5-pro"    # Advanced reasoning
"gpt-4.1-mini" → "gemini-3.0-pro"    # Latest capabilities
"gemini-flash" → "gemini-2.5-flash"
"gemini-pro"   → "gemini-2.5-pro"
"gemini-3-pro" → "gemini-3.0-pro"
```

### ✅ Auto Cookie Import
- Uses `browser-cookie3` to import cookies from local browsers
- Falls back to manual `.env` configuration
- Auto-refreshes expired cookies

## Gemini Web API Specifics

```python
from gemini_webapi import GeminiClient

# Available models (from gemini_webapi.constants.Model):
# - G_3_0_PRO    = "gemini-3.0-pro"
# - G_2_5_PRO    = "gemini-2.5-pro"  
# - G_2_5_FLASH  = "gemini-2.5-flash"

await client.generate_content(prompt, model="gemini-3.0-pro")
```

## OpenAI Compatibility Contract

### Supported Request Fields
- `model` - Required, mapped via aliases
- `messages` - Array of {role, content} objects
- `stream` - Boolean, enables SSE streaming
- `tools` - Array of function definitions
- `tool_choice` - "auto", "none", or specific function

### Response Format
```json
{
  "id": "chatcmpl-{uuid}",
  "object": "chat.completion",
  "created": 1234567890,
  "model": "gemini-flash",
  "choices": [{
    "index": 0,
    "message": {
      "role": "assistant",
      "content": "...",
      "tool_calls": [...]  // if applicable
    },
    "finish_reason": "stop"  // or "tool_calls"
  }],
  "usage": {...}
}
```

## Configuration

### Environment Variables
| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_SECURE_1PSID` | No* | Primary auth cookie |
| `GEMINI_SECURE_1PSIDTS` | No | Secondary auth cookie |
| `GEMINI_COOKIE_PATH` | No | Path to persist cookies |
| `GEMINI_PROXY` | No | HTTP proxy URL |
| `DEFAULT_MODEL` | No | Default model (gemini-2.5-flash) |
| `LOG_LEVEL` | No | Logging level (INFO) |

*Not required if `browser-cookie3` can import from your browser.

## Development Workflow

```powershell
# Install dependencies
pip install -e .[dev]

# Run with auto-reload
uvicorn app.main:app --host 127.0.0.1 --port 8787 --reload

# Or use the PowerShell script
.\scripts\start_api.ps1

# Run tests
pytest -q

# Lint
ruff check app tests
```

## Best Practices

### DO:
- Use async/await consistently
- Reuse the singleton GeminiClient (injected via FastAPI dependencies)
- Handle tool calls via `transforms.parse_tool_calls()`
- Return proper HTTP status codes (422 for validation, 502 for Gemini errors)
- Use `extra="allow"` in Pydantic models for forward compatibility

### DON'T:
- Log raw cookie values or full request payloads
- Create new GeminiClient instances per request
- Block the event loop with synchronous operations
- Hardcode model names (use `settings.resolve_model()`)

## Troubleshooting

### Tool calls appearing as text
- Model may not follow JSON format instructions
- Use `gemini-2.5-pro` or `gemini-3.0-pro` for better instruction following
- Check if response contains `"tool_calls"` string but wasn't parsed

### Cookie authentication failed
- Ensure you're logged into gemini.google.com in your browser
- Run `python scripts/check_cookies.py` to validate
- Try clearing browser cookies and re-logging

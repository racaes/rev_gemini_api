# Rev Gemini API

OpenAI-compatible FastAPI gateway that proxies requests to Google's Gemini web client through [`gemini_webapi`](https://github.com/HanaokaYuzu/Gemini-API). Point VS Code Copilot, Continue.dev, or any OpenAI-compatible client to your personal Gemini session.

## ✨ Features

- **OpenAI-compatible API** – Drop-in replacement for `/v1/chat/completions`
- **SSE Streaming** – Real-time response streaming for VS Code Copilot compatibility
- **Tool Calling** – Function calling support via prompt injection (works with MCP tools)
- **Auto Cookie Import** – Automatically imports cookies from your browser (via `browser-cookie3`)
- **Model Aliasing** – Use familiar names like `gpt-4o-mini` → `gemini-2.5-flash`
- **Desktop Shortcut** – One-click startup on Windows

## 🚀 Quick Start

### 1. Clone & Setup Environment

```powershell
git clone https://github.com/racaes/rev_gemini_api.git
cd rev_gemini_api
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -U pip
pip install -e .[dev]
```

### 2. Configure (Optional)

The API can automatically import cookies from your browser. If you prefer manual configuration:

```powershell
copy .env.example .env
# Edit .env with your cookie values (optional)
```

### 3. Validate Authentication

```powershell
python scripts/check_cookies.py
```

### 4. Start the Server

```powershell
# Option A: PowerShell script (recommended)
.\scripts\start_api.ps1

# Option B: Direct uvicorn
uvicorn app.main:app --host 127.0.0.1 --port 8787 --reload
```

### 5. Create Desktop Shortcut (Windows)

```powershell
.\scripts\create_shortcut.ps1
```

## 📋 Available Models

| Model Name | Alias | Description |
|------------|-------|-------------|
| `gemini-3.0-pro` | `gpt-4.1-mini` | **Gemini 3.0 Pro** - Latest and most capable |
| `gemini-2.5-pro` | `gpt-4o`, `gemini-pro` | Gemini 2.5 Pro - Advanced reasoning |
| `gemini-2.5-flash` | `gpt-4o-mini`, `gemini-flash` | Gemini 2.5 Flash - Fast and efficient (default) |

### Using Gemini 3.0 Pro

To use the latest Gemini 3.0 Pro model, set the model in your request:

```json
{
  "model": "gemini-3.0-pro",
  "messages": [{"role": "user", "content": "Hello!"}]
}
```

Or use the alias `gpt-4.1-mini` if your client doesn't support custom model names.

## 🔧 VS Code Copilot Integration

### Configure Custom Model Provider

Add to your VS Code `settings.json`:

```json
{
  "github.copilot.chat.models": [
    {
      "id": "gemini-flash",
      "vendor": "copilot",
      "family": "gemini-flash",
      "url": "http://localhost:8787/v1/chat/completions",
      "modelOverride": "gemini-flash",
      "toolCalling": true
    },
    {
      "id": "gemini-pro",
      "vendor": "copilot", 
      "family": "gemini-pro",
      "url": "http://localhost:8787/v1/chat/completions",
      "modelOverride": "gemini-pro",
      "toolCalling": true
    },
    {
      "id": "gemini-3-pro",
      "vendor": "copilot",
      "family": "gemini-3-pro", 
      "url": "http://localhost:8787/v1/chat/completions",
      "modelOverride": "gemini-3.0-pro",
      "toolCalling": true
    }
  ]
}
```

### Using Tools in Chat

Copilot will automatically use tools when needed. You can also force tool usage with `#` references:

```text
#fetch https://example.com - Summarize this page
#file:app/main.py - Explain this file
#codebase - Search for X in the codebase
```

## 📡 API Usage

### Basic Request

```bash
curl -X POST http://localhost:8787/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-flash",
    "messages": [
      {"role": "system", "content": "You are a helpful assistant."},
      {"role": "user", "content": "Hello!"}
    ]
  }'
```

### Streaming Request

```bash
curl -X POST http://localhost:8787/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-flash",
    "messages": [{"role": "user", "content": "Tell me a story"}],
    "stream": true
  }'
```

### Tool Calling Request

```bash
curl -X POST http://localhost:8787/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-pro",
    "messages": [{"role": "user", "content": "What time is it in Tokyo?"}],
    "tools": [{
      "type": "function",
      "function": {
        "name": "get_time",
        "description": "Get current time in a timezone",
        "parameters": {
          "type": "object",
          "properties": {
            "timezone": {"type": "string"}
          },
          "required": ["timezone"]
        }
      }
    }]
  }'
```

## 🏗️ Architecture

```text
rev_gemini_api/
├── app/
│   ├── main.py              # FastAPI app + lifespan hooks
│   ├── api/
│   │   └── chat.py          # POST /v1/chat/completions endpoint
│   ├── core/
│   │   └── config.py        # Settings + model aliases
│   ├── schemas/
│   │   └── openai.py        # Pydantic models (OpenAI-compatible)
│   └── services/
│       ├── gemini_client.py # GeminiClient singleton + DI
│       └── transforms.py    # Message collapsing + tool call parsing
├── scripts/
│   ├── start_api.ps1        # Windows launcher script
│   ├── create_shortcut.ps1  # Desktop shortcut creator
│   ├── check_cookies.py     # Cookie validation
│   └── smoke_chat.py        # API smoke test
└── tests/
    ├── test_health.py       # Health check tests
    └── test_chat_endpoint.py # Chat endpoint tests
```

## ⚙️ Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GEMINI_SECURE_1PSID` | Primary auth cookie (optional if browser-cookie3 installed) | - |
| `GEMINI_SECURE_1PSIDTS` | Secondary auth cookie | - |
| `GEMINI_COOKIE_PATH` | Path to persist refreshed cookies | `.gemini_cookies` |
| `GEMINI_PROXY` | HTTP proxy URL | - |
| `DEFAULT_MODEL` | Default model when none specified | `gemini-2.5-flash` |
| `LOG_LEVEL` | Logging level | `INFO` |

### Custom Model Aliases

Edit `app/core/config.py` to add your own model aliases:

```python
model_aliases: dict[str, str] = Field(
    default_factory=lambda: {
        "gpt-4o-mini": "gemini-2.5-flash",
        "gpt-4o": "gemini-2.5-pro",
        "gpt-4.1-mini": "gemini-3.0-pro",
        "my-custom-alias": "gemini-2.5-pro",
    }
)
```

## 🧪 Testing

```powershell
# Run all tests
pytest -q

# Run specific test
pytest tests/test_chat_endpoint.py -v

# Smoke test against running server
python scripts/smoke_chat.py

# Test tool calling
python scripts/test_tools.py
```

## 🔍 Troubleshooting

### Cookie Authentication Failed

1. Make sure you're logged into [Gemini](https://gemini.google.com) in your browser
2. Run `python scripts/check_cookies.py` to validate
3. If using Firefox/Chrome, cookies are auto-imported via `browser-cookie3`
4. For manual setup, get `__Secure-1PSID` from browser DevTools → Application → Cookies

### Model Not Found

Use one of the supported model names or aliases listed in the [Available Models](#-available-models) section.

### Streaming Not Working

Make sure you're using `"stream": true` in your request. The API implements SSE (Server-Sent Events) compatible with OpenAI's streaming format.

### Tool Calls Appearing as Text

This can happen if Gemini doesn't follow the JSON format instructions. Try:

1. Using a more capable model (`gemini-2.5-pro` or `gemini-3.0-pro`)
2. Being more explicit in your prompt about using tools
3. Checking server logs for parsing errors

## 📜 License

MIT License - See [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- [HanaokaYuzu/Gemini-API](https://github.com/HanaokaYuzu/Gemini-API) - The reverse-engineered Gemini client
- [browser-cookie3](https://github.com/borisbabic/browser_cookie3) - Browser cookie extraction

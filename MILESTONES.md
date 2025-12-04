# Rev Gemini API - Development Milestones

## ✅ M0 – Bootstrap (Complete)

- [x] Repository scaffold with FastAPI skeleton, config, and OpenAI-compatible schema
- [x] Local PowerShell starter script plus cookie verification CLI
- [x] Basic e2e test hitting `/v1/chat/completions` (smoke_chat.py)
- [x] Auto cookie import via browser-cookie3

## ✅ M1 – Tool Calling + Compatibility (Complete)

- [x] OpenAI-compatible tool calling via prompt injection and response parsing
- [x] SSE streaming support for VS Code Copilot compatibility
- [x] Tool call parsing with robust JSON extraction (handles markdown, nested braces)
- [x] Model alias registry (`gpt-4o-mini` → `gemini-2.5-flash`, etc.)
- [x] Desktop shortcut creation script for Windows
- [ ] Support `tool_choice: "required"` and specific function forcing
- [ ] Translate structured message parts (images) into Gemini-friendly file uploads
- [ ] Expose `/v1/models` discovery endpoint
- [ ] Add structured logging + redaction filters

## 🚧 M2 – Multi-turn + Persistence (In Progress)

- [ ] Use `GeminiClient.start_chat` + metadata to preserve conversation state
- [ ] Persist conversation transcripts for session continuity
- [ ] Improve multi-turn context handling

## 📋 M3 – Operations & Distribution (Planned)

- [ ] Docker image + optional systemd/Windows service instructions
- [ ] Metrics endpoint (OpenTelemetry or Prometheus)
- [ ] Load tests + guidance on scaling horizontally

---

## Implementation Notes

### Tool Calling Architecture

The tool calling feature uses **prompt injection** to emulate OpenAI's function calling since `gemini_webapi` doesn't natively support tools:

1. **Request Handling**: When `tools` are provided, their JSON schemas are prepended to the prompt with instructions telling Gemini to respond with a specific JSON format.

2. **Response Parsing**: The response is scanned for JSON blocks containing `{"tool_calls": [...]}`. The parser handles:
   - Clean JSON responses
   - Markdown-wrapped JSON (```json...```)
   - Text-prefixed JSON
   - Nested braces and escaped strings

3. **Tool Results**: When the client sends back tool results (`role: "tool"`), they're formatted as `[Tool Result for {name}]` blocks in the prompt.

### SSE Streaming

Since `gemini_webapi` doesn't support true streaming, we simulate it:

1. Get complete response from Gemini
2. Parse for tool calls if applicable
3. Return response as SSE chunks in OpenAI format
4. Send `[DONE]` marker

### Model Mapping

```text
gpt-4o-mini    → gemini-2.5-flash (fast, efficient)
gpt-4o         → gemini-2.5-pro   (advanced reasoning)
gpt-4.1-mini   → gemini-3.0-pro   (latest capabilities)
gemini-flash   → gemini-2.5-flash
gemini-pro     → gemini-2.5-pro
```

### Reliability Notes

- Works best with Gemini 2.5 Pro/Flash and 3.0 Pro models
- The model may occasionally respond with text instead of JSON tool calls
- Use `gemini-2.5-pro` or `gemini-3.0-pro` for better instruction following
- Complex nested tool arguments are supported

### Future: Native Tool Support

For cleaner integration, consider forking `HanaokaYuzu/Gemini-API` to add native tool support:

```python
# Proposed API extension
response = await client.generate_content(
    prompt,
    model=Model.G_3_0_PRO,
    tools=[...],  # OpenAI-style tool definitions
    tool_choice="auto",
)
# response.tool_calls would be natively populated
```

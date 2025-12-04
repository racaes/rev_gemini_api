"""Chat completion endpoints."""
from __future__ import annotations

import json
import traceback
import logging
import time
from typing import AsyncGenerator
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import ValidationError
from gemini_webapi import GeminiClient

from app.core.config import settings
from app.schemas.openai import ChatCompletionRequest, ChatCompletionResponse
from app.services import transforms
from app.services.gemini_client import client_provider, gemini_client_dependency

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["chat"])


async def generate_sse_response(
    text: str,
    model: str,
    request_id: str,
    include_usage: bool = False,
) -> AsyncGenerator[str, None]:
    """Generate SSE chunks that simulate streaming for a complete response."""
    created = int(time.time())
    
    # Split text into chunks (simulate streaming by sending in small pieces)
    # For now, send the entire response as one chunk since Gemini doesn't stream
    chunk_data = {
        "id": request_id,
        "object": "chat.completion.chunk",
        "created": created,
        "model": model,
        "choices": [{
            "index": 0,
            "delta": {
                "role": "assistant",
                "content": text,
            },
            "finish_reason": None,
        }],
    }
    yield f"data: {json.dumps(chunk_data)}\n\n"
    
    # Send finish chunk
    finish_chunk = {
        "id": request_id,
        "object": "chat.completion.chunk",
        "created": created,
        "model": model,
        "choices": [{
            "index": 0,
            "delta": {},
            "finish_reason": "stop",
        }],
    }
    if include_usage:
        finish_chunk["usage"] = {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        }
    yield f"data: {json.dumps(finish_chunk)}\n\n"
    
    # Send done marker
    yield "data: [DONE]\n\n"


async def generate_sse_tool_response(
    tool_calls: list,
    model: str,
    request_id: str,
    include_usage: bool = False,
) -> AsyncGenerator[str, None]:
    """Generate SSE chunks for tool call responses."""
    created = int(time.time())
    
    # Send tool calls
    for i, tc in enumerate(tool_calls):
        chunk_data = {
            "id": request_id,
            "object": "chat.completion.chunk",
            "created": created,
            "model": model,
            "choices": [{
                "index": 0,
                "delta": {
                    "role": "assistant",
                    "tool_calls": [{
                        "index": i,
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }],
                },
                "finish_reason": None,
            }],
        }
        yield f"data: {json.dumps(chunk_data)}\n\n"
    
    # Send finish chunk
    finish_chunk = {
        "id": request_id,
        "object": "chat.completion.chunk",
        "created": created,
        "model": model,
        "choices": [{
            "index": 0,
            "delta": {},
            "finish_reason": "tool_calls",
        }],
    }
    if include_usage:
        finish_chunk["usage"] = {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
        }
    yield f"data: {json.dumps(finish_chunk)}\n\n"
    
    yield "data: [DONE]\n\n"


@router.post("/completions")
async def create_chat_completion(
    request: Request,
    client: GeminiClient = Depends(gemini_client_dependency(client_provider)),
):
    """Translate OpenAI-style chat completions into Gemini responses."""
    # Parse raw body first
    try:
        raw_body = await request.json()
    except Exception as e:
        logger.error(f"Failed to parse request JSON: {e}")
        raise HTTPException(status_code=400, detail=f"Invalid JSON: {e}")
    
    is_streaming = raw_body.get("stream", False)
    include_usage = raw_body.get("stream_options", {}).get("include_usage", False)
    
    # Force stream to False for validation (we handle streaming ourselves)
    raw_body["stream"] = False
    
    # Validate against our schema
    try:
        payload = ChatCompletionRequest.model_validate(raw_body)
    except ValidationError as e:
        logger.error(f"Validation error: {e}")
        error_details = []
        for err in e.errors():
            error_details.append({
                "loc": err.get("loc"),
                "msg": err.get("msg"),
                "type": err.get("type"),
            })
        raise HTTPException(
            status_code=422,
            detail={
                "error": "Validation failed",
                "details": error_details,
            }
        )
    
    try:
        model_name = settings.resolve_model(payload.model)
        prompt = transforms.collapse_messages(payload)
        request_id = f"chatcmpl-{uuid4().hex}"

        try:
            raw_response = await client.generate_content(
                prompt,
                model=model_name,
            )
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Gemini generation failed: {exc}",
            ) from exc

        # Parse for tool calls
        text = raw_response.text or ""
        tool_calls = []
        if payload.tools and payload.tool_choice != "none":
            tool_calls, text = transforms.parse_tool_calls(text)
        
        if is_streaming:
            # Return SSE streaming response
            if tool_calls:
                return StreamingResponse(
                    generate_sse_tool_response(
                        tool_calls, 
                        payload.model or model_name,
                        request_id,
                        include_usage,
                    ),
                    media_type="text/event-stream",
                    headers={
                        "Cache-Control": "no-cache",
                        "Connection": "keep-alive",
                    },
                )
            else:
                return StreamingResponse(
                    generate_sse_response(
                        text,
                        payload.model or model_name,
                        request_id,
                        include_usage,
                    ),
                    media_type="text/event-stream",
                    headers={
                        "Cache-Control": "no-cache",
                        "Connection": "keep-alive",
                    },
                )
        else:
            # Return regular JSON response
            return transforms.to_chat_completion_response(raw_response, payload, model_name)
            
    except HTTPException:
        raise
    except Exception as exc:
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal error: {type(exc).__name__}: {exc}",
        ) from exc

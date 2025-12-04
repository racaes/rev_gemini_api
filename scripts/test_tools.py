#!/usr/bin/env python
"""Test tool calling functionality with the gateway."""
from __future__ import annotations

import asyncio
import json
import os
import sys

import httpx


API_URL = os.getenv("API_URL", "http://127.0.0.1:8787/v1/chat/completions")


async def test_tool_call() -> None:
    """Test that the model returns tool calls when appropriate."""
    
    # Define a simple tool
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "Get the current weather in a given location",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "string",
                            "description": "The city and state, e.g. San Francisco, CA",
                        },
                        "unit": {
                            "type": "string",
                            "enum": ["celsius", "fahrenheit"],
                            "description": "Temperature unit",
                        },
                    },
                    "required": ["location"],
                },
            },
        }
    ]
    
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "user", "content": "What's the weather like in Seattle?"}
        ],
        "tools": tools,
        "tool_choice": "auto",
    }
    
    print("=" * 60)
    print("TEST 1: Tool call request")
    print("=" * 60)
    print(f"POST {API_URL}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    print("-" * 60)
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(API_URL, json=payload)
        
    print(f"Status: {response.status_code}")
    
    if response.status_code != 200:
        print(f"Error: {response.text}")
        sys.exit(1)
    
    data = response.json()
    print(f"Response:\n{json.dumps(data, indent=2)}")
    
    # Check if we got tool calls
    choice = data["choices"][0]
    if choice.get("finish_reason") == "tool_calls":
        print("\n✅ SUCCESS: Model returned tool calls!")
        tool_calls = choice["message"].get("tool_calls", [])
        for tc in tool_calls:
            print(f"   Tool: {tc['function']['name']}")
            print(f"   Args: {tc['function']['arguments']}")
    else:
        print("\n⚠️  Model responded with text instead of tool call:")
        content = choice["message"].get("content")
        if isinstance(content, list):
            text = content[0].get("text", "") if content else ""
        else:
            text = content or ""
        print(f"   {text[:200]}...")
    
    print()


async def test_tool_result_followup() -> None:
    """Test sending tool results back to the model."""
    
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "Get the current weather in a given location",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {"type": "string"},
                    },
                    "required": ["location"],
                },
            },
        }
    ]
    
    # Simulate a conversation with tool results
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "user", "content": "What's the weather in Seattle?"},
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call_abc123",
                        "type": "function",
                        "function": {
                            "name": "get_weather",
                            "arguments": '{"location": "Seattle, WA"}',
                        },
                    }
                ],
            },
            {
                "role": "tool",
                "tool_call_id": "call_abc123",
                "name": "get_weather",
                "content": '{"temperature": 52, "unit": "fahrenheit", "condition": "cloudy"}',
            },
        ],
        "tools": tools,
    }
    
    print("=" * 60)
    print("TEST 2: Tool result follow-up")
    print("=" * 60)
    print(f"Sending conversation with tool result...")
    print("-" * 60)
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(API_URL, json=payload)
    
    print(f"Status: {response.status_code}")
    
    if response.status_code != 200:
        print(f"Error: {response.text}")
        sys.exit(1)
    
    data = response.json()
    print(f"Response:\n{json.dumps(data, indent=2)}")
    
    choice = data["choices"][0]
    content = choice["message"].get("content")
    if isinstance(content, list):
        text = content[0].get("text", "") if content else ""
    else:
        text = content or ""
    
    if "52" in text or "cloudy" in text.lower() or "seattle" in text.lower():
        print("\n✅ SUCCESS: Model incorporated tool result in response!")
    else:
        print("\n⚠️  Response may not have used tool result")
    
    print()


async def test_no_tool_needed() -> None:
    """Test that regular queries don't trigger tool calls."""
    
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "Get the current weather in a given location",
                "parameters": {
                    "type": "object",
                    "properties": {"location": {"type": "string"}},
                    "required": ["location"],
                },
            },
        }
    ]
    
    payload = {
        "model": "gpt-4o-mini",
        "messages": [
            {"role": "user", "content": "What is 2 + 2?"}
        ],
        "tools": tools,
    }
    
    print("=" * 60)
    print("TEST 3: Query that shouldn't need tools")
    print("=" * 60)
    print(f"Asking: 'What is 2 + 2?' (should NOT call get_weather)")
    print("-" * 60)
    
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(API_URL, json=payload)
    
    print(f"Status: {response.status_code}")
    
    if response.status_code != 200:
        print(f"Error: {response.text}")
        return
    
    data = response.json()
    
    choice = data["choices"][0]
    if choice.get("finish_reason") == "stop":
        print("✅ SUCCESS: Model responded with text (no tool call)")
        content = choice["message"].get("content")
        if isinstance(content, list):
            text = content[0].get("text", "") if content else ""
        else:
            text = content or ""
        print(f"   Answer: {text[:100]}")
    else:
        print("⚠️  Model made a tool call for a math question")
    
    print()


async def main() -> None:
    print("\n🔧 Tool Calling Test Suite\n")
    
    await test_tool_call()
    await test_tool_result_followup()
    await test_no_tool_needed()
    
    print("=" * 60)
    print("Tests complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())

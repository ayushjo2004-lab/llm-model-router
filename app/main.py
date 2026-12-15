from fastapi import FastAPI, HTTPException
from app.schemas import ChatCompletionRequest
from app.routers.model_router import select_model
from app.providers.mock_provider import generate_response

from uuid import uuid4
from datetime import datetime, timezone


app = FastAPI(
    title="LLM Model Router & Cost Gateway",
    description="An intelligent gateway for routing LLM requests.",
    version="0.2.0"
)


@app.get("/")
def home():
    return {
        "message": "LLM Model Router is running!",
        "status": "healthy"
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/v1/chat/completions")
def chat_completions(request: ChatCompletionRequest):

    if not request.messages:
        raise HTTPException(
            status_code=400,
            detail="At least one message is required."
        )

    user_messages = [
        message.content
        for message in request.messages
        if message.role == "user"
    ]

    if not user_messages:
        raise HTTPException(
            status_code=400,
            detail="At least one user message is required."
        )

    prompt = user_messages[-1]

    # 1. Select the appropriate model.
    routing = select_model(prompt)

    # 2. Generate a response using the selected model.
    result = generate_response(
        model=routing["selected_model"],
        prompt=prompt
    )

    # 3. Return an OpenAI-style response.
    return {
        "id": f"chatcmpl-{uuid4().hex}",
        "object": "chat.completion",
        "created": int(datetime.now(timezone.utc).timestamp()),
        "model": result["model"],
        "choices": [
            {
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": result["response"]
                },
                "finish_reason": "stop"
            }
        ],
        "usage": {
            "prompt_tokens": result["prompt_tokens"],
            "completion_tokens": result["completion_tokens"],
            "total_tokens": result["total_tokens"]
        },
        "routing": {
            "complexity": routing["complexity"],
            "selected_model": routing["selected_model"],
            "latency_ms": result["latency_ms"]
        }
    }

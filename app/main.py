
from fastapi import FastAPI, HTTPException
from app.schemas import ChatCompletionRequest
from app.routers.model_router import select_model
from app.routers.fallback import generate_with_fallback

from uuid import uuid4
from datetime import datetime, timezone


app = FastAPI(
    title="LLM Model Router & Cost Gateway",
    description="An intelligent gateway for routing LLM requests.",
    version="0.3.0"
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

    # 1. Classify prompt and select initial model.
    routing = select_model(prompt)

    # 2. Generate response with automatic fallback.
    result = generate_with_fallback(
        prompt=prompt,
        initial_model=routing["selected_model"]
    )

    answer = result["response"]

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
                    "content": answer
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
            "initial_model": routing["selected_model"],
            "final_model": result["model"],
            "fallback_used": result["fallback_used"],
            "latency_ms": result["latency_ms"]
        },
        "quality": result["quality"],
        "attempts": result["attempts"]
    }

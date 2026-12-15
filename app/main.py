from fastapi import FastAPI, HTTPException
from app.schemas import ChatCompletionRequest
from uuid import uuid4
from datetime import datetime, timezone

app = FastAPI(
    title="LLM Model Router & Cost Gateway",
    description="An intelligent gateway for routing LLM requests.",
    version="0.1.0"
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

    answer = (
        f"This is a mock LLM response. "
        f"You asked: {prompt}"
    )

    return {
        "id": f"chatcmpl-{uuid4().hex}",
        "object": "chat.completion",
        "created": int(datetime.now(timezone.utc).timestamp()),
        "model": "mock-small-v1",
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
            "prompt_tokens": len(prompt.split()),
            "completion_tokens": len(answer.split()),
            "total_tokens": len(prompt.split()) + len(answer.split())
        }
    }

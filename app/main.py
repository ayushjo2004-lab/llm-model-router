
from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse

from app.schemas import ChatCompletionRequest
from app.routers.model_router import select_model
from app.routers.fallback import generate_with_fallback

from uuid import uuid4
from datetime import datetime, timezone

from app.database.database import (
    initialize_database,
    save_request,
    get_all_requests
)

from app.analytics.cost_tracker import calculate_cost
from app.analytics.metrics import get_analytics


# =========================================================
# FASTAPI APPLICATION
# =========================================================

app = FastAPI(
    title="LLM Model Router & Cost Gateway",
    description="An intelligent gateway for routing real LLM requests.",
    version="0.5.0"
)


# =========================================================
# ROOT REDIRECT TO SWAGGER
# =========================================================

@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse(url="/docs")


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

@app.on_event("startup")
def startup_event():
    initialize_database()


# =========================================================
# HEALTH CHECK
# =========================================================

@app.get("/health")
def health_check():
    return {"status": "ok"}


# =========================================================
# OPENAI-COMPATIBLE CHAT COMPLETIONS
# =========================================================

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
    try:
        result = generate_with_fallback(
            prompt=prompt,
            initial_model=routing["selected_model"]
        )

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail=f"All model attempts failed: {str(error)}"
        )

    # 3. Generate unique request ID.
    request_id = f"chatcmpl-{uuid4().hex}"

    # 4. Calculate cost when pricing is available.
    estimated_cost = calculate_cost(
        model=result["model"],
        prompt_tokens=result["prompt_tokens"],
        completion_tokens=result["completion_tokens"]
    )

    # 5. Save request details in SQLite.
    save_request({
        "request_id": request_id,
        "prompt": prompt,
        "complexity": routing["complexity"],
        "initial_model": routing["selected_model"],
        "final_model": result["model"],
        "prompt_tokens": result["prompt_tokens"],
        "completion_tokens": result["completion_tokens"],
        "total_tokens": result["total_tokens"],
        "latency_ms": result["latency_ms"],
        "estimated_cost": estimated_cost,
        "fallback_used": result["fallback_used"],
        "quality_score": result["quality"]["quality_score"]
    })

    # 6. Return OpenAI-style response.
    return {
        "id": request_id,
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
                "finish_reason": result.get("finish_reason") or "stop"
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
        "attempts": result["attempts"],
        "cost": {
            "estimated_cost": estimated_cost,
            "currency": "USD",
            "pricing_available": estimated_cost is not None
        }
    }


# =========================================================
# REQUEST HISTORY
# =========================================================

@app.get("/analytics/requests")
def request_history():
    requests = get_all_requests()

    return {
        "total_requests": len(requests),
        "requests": requests
    }


# =========================================================
# ANALYTICS SUMMARY
# =========================================================

@app.get("/analytics/summary")
def analytics_summary():
    return get_analytics()


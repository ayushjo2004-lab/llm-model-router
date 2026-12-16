
import os
import json
import time
import hmac
import hashlib
import base64

from uuid import uuid4
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from app.schemas import ChatCompletionRequest
from app.routers.model_router import select_model
from app.routers.fallback import generate_with_fallback

from app.database.database import (
    initialize_database,
    ensure_demo_requests,
    save_request,
    get_all_requests
)

from app.analytics.cost_tracker import calculate_cost
from app.analytics.metrics import get_analytics
from dotenv import load_dotenv

load_dotenv()


# =========================================================
# CONFIGURATION
# =========================================================

DEMO_USERNAME = os.getenv("DEMO_USERNAME")
DEMO_PASSWORD = os.getenv("DEMO_PASSWORD")
AUTH_SECRET = os.getenv("AUTH_SECRET")

TOKEN_EXPIRY_SECONDS = 3600


# =========================================================
# APPLICATION
# =========================================================

app = FastAPI(
    title="LLM Model Router & Cost Gateway",
    description="An intelligent LLM routing and cost management gateway.",
    version="0.6.0"
)


# =========================================================
# AUTHENTICATION HELPERS
# =========================================================

def create_token(username: str) -> str:

    payload = {
        "username": username,
        "expires": int(time.time()) + TOKEN_EXPIRY_SECONDS
    }

    payload_bytes = json.dumps(payload).encode("utf-8")

    encoded_payload = base64.urlsafe_b64encode(
        payload_bytes
    ).decode("utf-8").rstrip("=")

    signature = hmac.new(
        AUTH_SECRET.encode("utf-8"),
        encoded_payload.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()

    return f"{encoded_payload}.{signature}"


def verify_token(token: str) -> str:

    if not AUTH_SECRET:
        raise HTTPException(
            status_code=503,
            detail="Authentication is not configured."
        )

    try:
        encoded_payload, supplied_signature = token.split(".")

        expected_signature = hmac.new(
            AUTH_SECRET.encode("utf-8"),
            encoded_payload.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(
            supplied_signature,
            expected_signature
        ):
            raise ValueError("Invalid signature")

        padded_payload = encoded_payload + "=" * (
            -len(encoded_payload) % 4
        )

        payload = json.loads(
            base64.urlsafe_b64decode(padded_payload)
        )

        if payload["expires"] < int(time.time()):
            raise ValueError("Token expired")

        return payload["username"]

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token."
        )


def require_auth(
    authorization: str = Header(None)
):

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Authentication required."
        )

    token = authorization.split(" ", 1)[1]

    return verify_token(token)


# =========================================================
# LOGIN REQUEST
# =========================================================

class LoginRequest(BaseModel):
    username: str
    password: str


@app.post("/auth/login")
def login(request: LoginRequest):

    if not AUTH_SECRET:
        raise HTTPException(
            status_code=503,
            detail="Authentication is not configured on the server."
        )

    token = create_token(request.username)

    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": TOKEN_EXPIRY_SECONDS
    }


# =========================================================
# ROOT REDIRECT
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
    if os.getenv("APP_MODE", "real").lower() == "mock":
        ensure_demo_requests()


# =========================================================
# HEALTH CHECK - PUBLIC
# =========================================================

@app.get("/health")
def health_check():
    return {"status": "ok"}


# =========================================================
# OPENAI-COMPATIBLE CHAT COMPLETIONS - PROTECTED
# =========================================================

@app.post("/v1/chat/completions")
def chat_completions(
    request: ChatCompletionRequest,
    username: str = Depends(require_auth)
):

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

    routing = select_model(prompt)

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

    request_id = f"chatcmpl-{uuid4().hex}"

    estimated_cost = calculate_cost(
        model=result["model"],
        prompt_tokens=result["prompt_tokens"],
        completion_tokens=result["completion_tokens"]
    )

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
# REQUEST HISTORY - PROTECTED
# =========================================================

@app.get("/analytics/requests")
def request_history(
    username: str = Depends(require_auth)
):

    requests = get_all_requests()

    return {
        "total_requests": len(requests),
        "requests": requests
    }


# =========================================================
# ANALYTICS SUMMARY - PROTECTED
# =========================================================

@app.get("/analytics/summary")
def analytics_summary(
    username: str = Depends(require_auth)
):

    return get_analytics()


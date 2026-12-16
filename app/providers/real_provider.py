
import os
import time
from typing import Optional

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

BASE_URL = os.getenv("FREELLMAPI_BASE_URL")
API_KEY = os.getenv("FREELLMAPI_API_KEY")

if not BASE_URL or not API_KEY:
    raise ValueError(
        "FreeLLMAPI configuration missing from .env"
    )

client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY
)


def generate_real_response(
    model: str,
    prompt: str,
    max_tokens: int = 2000,
    messages: Optional[list] = None
) -> dict:

    start_time = time.perf_counter()

    request_messages = messages or [
        {
            "role": "user",
            "content": prompt
        }
    ]

    response = client.chat.completions.create(
        model=model,
        messages=request_messages,
        temperature=0.3,
        max_tokens=max_tokens
    )

    latency = round(
        (time.perf_counter() - start_time) * 1000,
        2
    )

    choice = response.choices[0]

    message = choice.message.content or ""
    finish_reason = choice.finish_reason

    usage = response.usage

    prompt_tokens = (
        usage.prompt_tokens if usage else 0
    )

    completion_tokens = (
        usage.completion_tokens if usage else 0
    )

    return {
        "model": response.model,
        "response": message,
        "latency_ms": latency,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": prompt_tokens + completion_tokens,
        "finish_reason": finish_reason
    }


import os

from app.providers.mock_provider import generate_response
from app.evaluation.quality_checker import evaluate_response


APP_MODE = os.getenv("APP_MODE", "real").lower()


# =========================================================
# REAL MODEL CONFIGURATION
# =========================================================

MODEL_ORDER = [
    "gpt-oss-20b",
    "gemini-3.5-flash-lite",
    "gpt-oss-120b"
]

MODEL_TOKEN_LIMITS = {
    "gpt-oss-20b": 1200,
    "gemini-3.5-flash-lite": 2000,
    "gpt-oss-120b": 4000
}

MAX_CONTINUATIONS = 2


# =========================================================
# MOCK MODE
# =========================================================

def generate_mock_with_fallback(
    prompt: str,
    initial_model: str
) -> dict:

    mock_models = [
        "mock-small-v1",
        "mock-medium-v1",
        "mock-large-v1"
    ]

    if initial_model not in mock_models:
        raise ValueError(
            f"Unsupported mock model: {initial_model}"
        )

    start_index = mock_models.index(initial_model)
    attempts = []

    for model in mock_models[start_index:]:

        try:
            result = generate_response(model, prompt)

            quality = evaluate_response(
                prompt=prompt,
                response=result["response"]
            )

            attempts.append({
                "model": model,
                "quality_score": quality.get(
                    "quality_score", 0
                ),
                "passed": quality.get("passed", False),
                "finish_reason": "stop",
                "continuation_count": 0,
                "error": None
            })

            if quality.get("passed", False):
                return {
                    **result,
                    "quality": quality,
                    "fallback_used": model != initial_model,
                    "continuation_count": 0,
                    "finish_reason": "stop",
                    "attempts": attempts
                }

        except Exception as error:
            attempts.append({
                "model": model,
                "quality_score": 0,
                "passed": False,
                "finish_reason": None,
                "continuation_count": 0,
                "error": str(error)
            })

    raise RuntimeError(
        f"All mock models failed. Attempts: {attempts}"
    )


# =========================================================
# REAL MODE
# =========================================================

def generate_real_with_fallback(
    prompt: str,
    initial_model: str
) -> dict:

    # Import only when real mode is actually used.
    from app.providers.real_provider import (
        generate_real_response
    )

    def continue_response(
        model,
        previous_response,
        max_tokens
    ):

        messages = [
            {"role": "user", "content": prompt},
            {
                "role": "assistant",
                "content": previous_response
            },
            {
                "role": "user",
                "content": (
                    "Continue exactly where you stopped. "
                    "Do not repeat previous content. "
                    "Complete the original answer."
                )
            }
        ]

        return generate_real_response(
            model=model,
            prompt=prompt,
            max_tokens=max_tokens,
            messages=messages
        )

    if initial_model not in MODEL_ORDER:
        raise ValueError(
            f"Unsupported model: {initial_model}"
        )

    start_index = MODEL_ORDER.index(initial_model)
    models_to_try = MODEL_ORDER[start_index:]

    attempts = []
    last_result = None
    last_quality = None

    for model in models_to_try:

        try:
            token_limit = MODEL_TOKEN_LIMITS[model]

            result = generate_real_response(
                model=model,
                prompt=prompt,
                max_tokens=token_limit
            )

            combined_response = result.get("response", "")
            total_latency = result.get("latency_ms", 0)
            total_prompt_tokens = result.get("prompt_tokens", 0)
            total_completion_tokens = result.get(
                "completion_tokens", 0
            )
            finish_reason = result.get("finish_reason")

            continuation_count = 0

            while (
                finish_reason == "length"
                and continuation_count < MAX_CONTINUATIONS
            ):

                continuation_count += 1

                continuation = continue_response(
                    model=model,
                    previous_response=combined_response,
                    max_tokens=token_limit
                )

                continuation_text = continuation.get(
                    "response", ""
                )

                total_latency += continuation.get(
                    "latency_ms", 0
                )

                total_prompt_tokens += continuation.get(
                    "prompt_tokens", 0
                )

                total_completion_tokens += continuation.get(
                    "completion_tokens", 0
                )

                finish_reason = continuation.get(
                    "finish_reason"
                )

                if not continuation_text.strip():
                    break

                combined_response += (
                    "\n\n" + continuation_text
                )

                if finish_reason != "length":
                    break

            result["response"] = combined_response
            result["latency_ms"] = round(total_latency, 2)
            result["prompt_tokens"] = total_prompt_tokens
            result["completion_tokens"] = total_completion_tokens
            result["total_tokens"] = (
                total_prompt_tokens + total_completion_tokens
            )
            result["finish_reason"] = finish_reason
            result["continuation_count"] = continuation_count

            quality = evaluate_response(
                prompt=prompt,
                response=combined_response
            )

            if finish_reason == "length":
                quality["passed"] = False
                quality["quality_score"] = min(
                    quality.get("quality_score", 0),
                    50
                )
                quality.setdefault("issues", []).append(
                    "Response remains truncated after continuation attempts."
                )

            attempts.append({
                "model": result.get("model", model),
                "quality_score": quality.get("quality_score", 0),
                "passed": quality.get("passed", False),
                "finish_reason": finish_reason,
                "continuation_count": continuation_count,
                "error": None
            })

            last_result = result
            last_quality = quality

            if (
                quality.get("passed", False)
                and finish_reason != "length"
            ):
                return {
                    **result,
                    "quality": quality,
                    "fallback_used": model != initial_model,
                    "attempts": attempts
                }

        except Exception as error:

            attempts.append({
                "model": model,
                "quality_score": 0,
                "passed": False,
                "finish_reason": None,
                "continuation_count": 0,
                "error": str(error)
            })

    if last_result is None:
        raise RuntimeError(
            f"All real models failed. Attempts: {attempts}"
        )

    return {
        **last_result,
        "quality": last_quality,
        "fallback_used": len(attempts) > 1,
        "attempts": attempts
    }


# =========================================================
# PUBLIC ENTRY POINT
# =========================================================

def generate_with_fallback(
    prompt: str,
    initial_model: str
) -> dict:

    if APP_MODE == "mock":
        return generate_mock_with_fallback(
            prompt,
            initial_model
        )

    if APP_MODE == "real":
        return generate_real_with_fallback(
            prompt,
            initial_model
        )

    raise ValueError(
        f"Invalid APP_MODE: {APP_MODE}. Use 'mock' or 'real'."
    )

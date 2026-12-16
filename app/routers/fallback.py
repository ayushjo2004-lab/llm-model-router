
from app.providers.real_provider import generate_real_response
from app.evaluation.quality_checker import evaluate_response


# =========================================================
# MODEL CONFIGURATION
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
# RESPONSE CONTINUATION
# =========================================================

def continue_response(
    model: str,
    prompt: str,
    previous_response: str,
    max_tokens: int
) -> dict:

    messages = [
        {
            "role": "user",
            "content": prompt
        },
        {
            "role": "assistant",
            "content": previous_response
        },
        {
            "role": "user",
            "content": (
                "Your previous response was cut off because "
                "the output token limit was reached. Continue "
                "exactly where you stopped. Do not repeat any "
                "previous content. Complete the remaining "
                "sections and finish the original answer."
            )
        }
    ]

    return generate_real_response(
        model=model,
        prompt=prompt,
        max_tokens=max_tokens,
        messages=messages
    )


# =========================================================
# MAIN FALLBACK ENGINE
# =========================================================

def generate_with_fallback(
    prompt: str,
    initial_model: str
) -> dict:

    if initial_model not in MODEL_ORDER:
        raise ValueError(
            f"Unsupported model: {initial_model}"
        )

    start_index = MODEL_ORDER.index(initial_model)

    attempts = []

    last_result = None
    last_quality = None

    # Try the initially selected model, followed by fallback models.
    models_to_try = MODEL_ORDER[start_index:]

    for model in models_to_try:

        try:

            token_limit = MODEL_TOKEN_LIMITS.get(
                model,
                2000
            )

            # -------------------------------------------------
            # 1. INITIAL GENERATION
            # -------------------------------------------------

            result = generate_real_response(
                model=model,
                prompt=prompt,
                max_tokens=token_limit
            )

            combined_response = result.get(
                "response",
                ""
            )

            total_latency = result.get(
                "latency_ms",
                0
            )

            total_prompt_tokens = result.get(
                "prompt_tokens",
                0
            )

            total_completion_tokens = result.get(
                "completion_tokens",
                0
            )

            finish_reason = result.get(
                "finish_reason"
            )

            continuation_count = 0

            # -------------------------------------------------
            # 2. SAME-MODEL CONTINUATION
            # -------------------------------------------------

            while (
                finish_reason == "length"
                and continuation_count < MAX_CONTINUATIONS
            ):

                continuation_count += 1

                continuation = continue_response(
                    model=model,
                    prompt=prompt,
                    previous_response=combined_response,
                    max_tokens=token_limit
                )

                continuation_text = continuation.get(
                    "response",
                    ""
                )

                total_latency += continuation.get(
                    "latency_ms",
                    0
                )

                total_prompt_tokens += continuation.get(
                    "prompt_tokens",
                    0
                )

                total_completion_tokens += continuation.get(
                    "completion_tokens",
                    0
                )

                finish_reason = continuation.get(
                    "finish_reason"
                )

                # Append only non-empty continuation text.
                if continuation_text.strip():

                    combined_response += (
                        "\n\n" + continuation_text
                    )

                else:
                    # Stop if the provider returns an empty response.
                    break

                # Stop if the model reports a completed response.
                if finish_reason != "length":
                    break

            # -------------------------------------------------
            # 3. UPDATE COMBINED RESPONSE DATA
            # -------------------------------------------------

            result["response"] = combined_response

            result["latency_ms"] = round(
                total_latency,
                2
            )

            result["prompt_tokens"] = (
                total_prompt_tokens
            )

            result["completion_tokens"] = (
                total_completion_tokens
            )

            result["total_tokens"] = (
                total_prompt_tokens
                + total_completion_tokens
            )

            result["finish_reason"] = finish_reason

            result["continuation_count"] = (
                continuation_count
            )

            # -------------------------------------------------
            # 4. QUALITY EVALUATION
            # -------------------------------------------------

            quality = evaluate_response(
                prompt=prompt,
                response=combined_response
            )

            # Never accept a response that is still truncated.
            if finish_reason == "length":

                quality["passed"] = False

                quality["quality_score"] = min(
                    quality.get("quality_score", 0),
                    50
                )

                quality.setdefault(
                    "issues",
                    []
                )

                quality["issues"].append(
                    "Response remains truncated after "
                    "maximum continuation attempts."
                )

            # -------------------------------------------------
            # 5. RECORD ATTEMPT
            # -------------------------------------------------

            attempt = {
                "model": result.get(
                    "model",
                    model
                ),
                "quality_score": quality.get(
                    "quality_score",
                    0
                ),
                "passed": quality.get(
                    "passed",
                    False
                ),
                "finish_reason": finish_reason,
                "continuation_count": continuation_count,
                "error": None
            }

            attempts.append(attempt)

            last_result = result
            last_quality = quality

            # -------------------------------------------------
            # 6. RETURN SUCCESSFUL RESPONSE
            # -------------------------------------------------

            if (
                quality.get("passed", False)
                and finish_reason != "length"
            ):

                return {
                    **result,
                    "quality": quality,
                    "fallback_used": (
                        model != initial_model
                    ),
                    "continuation_count": continuation_count,
                    "attempts": attempts
                }

            # If quality fails or response remains truncated,
            # the loop tries the next model.

        except Exception as error:

            attempts.append({
                "model": model,
                "quality_score": 0,
                "passed": False,
                "finish_reason": None,
                "continuation_count": 0,
                "error": str(error)
            })

    # =========================================================
    # 7. ALL MODELS FAILED
    # =========================================================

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

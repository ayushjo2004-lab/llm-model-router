
from app.providers.real_provider import generate_real_response
from app.evaluation.quality_checker import evaluate_response


MODEL_ORDER = [
    "gpt-oss-20b",
    "gemini-3.5-flash-lite",
    "gpt-oss-120b"
]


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

    for model in MODEL_ORDER[start_index:]:

        try:

            result = generate_real_response(
                model=model,
                prompt=prompt
            )

            quality = evaluate_response(
                prompt=prompt,
                response=result["response"]
            )

            finish_reason = result.get("finish_reason")

            # Reject responses stopped by the token limit.
            if finish_reason == "length":

                quality["passed"] = False
                quality["quality_score"] = min(
                    quality["quality_score"],
                    50
                )

                quality["issues"].append(
                    "Response may be truncated: token limit reached."
                )

            attempts.append({
                "model": result["model"],
                "quality_score": quality["quality_score"],
                "passed": quality["passed"],
                "finish_reason": finish_reason,
                "error": None
            })

            last_result = result
            last_quality = quality

            if quality["passed"]:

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

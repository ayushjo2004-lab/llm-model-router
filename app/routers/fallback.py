
from app.providers.mock_provider import generate_response
from app.evaluation.quality_checker import evaluate_response


# Escalation order.
MODEL_ORDER = [
    "mock-small-v1",
    "mock-medium-v1",
    "mock-large-v1"
]


def generate_with_fallback(prompt: str, initial_model: str) -> dict:

    start_index = MODEL_ORDER.index(initial_model)

    attempts = []

    for model in MODEL_ORDER[start_index:]:

        result = generate_response(
            model=model,
            prompt=prompt
        )

        quality = evaluate_response(
            prompt=prompt,
            response=result["response"]
        )

        attempts.append({
            "model": model,
            "quality_score": quality["quality_score"],
            "passed": quality["passed"]
        })

        if quality["passed"]:
            return {
                **result,
                "quality": quality,
                "fallback_used": model != initial_model,
                "attempts": attempts
            }

    # Return the final attempt even if it failed.
    return {
        **result,
        "quality": quality,
        "fallback_used": len(attempts) > 1,
        "attempts": attempts
    }

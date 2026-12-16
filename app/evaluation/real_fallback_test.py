
from unittest.mock import patch

import app.routers.fallback as fallback


def fake_generate_response(model: str, prompt: str) -> dict:

    # First model returns a low-quality response.
    if model == "gpt-oss-20b":
        response = "LOW_QUALITY_TEST_RESPONSE"
        finish_reason = "stop"

    # Second model simulates a truncated response.
    elif model == "gemini-3.5-flash-lite":
        response = (
            "Python is a programming language used for "
            "web development and automation."
        )
        finish_reason = "length"

    # Third model returns a complete, good-quality response.
    else:
        response = (
            "Python is a high-level programming language. "
            "It supports procedural, object-oriented, and "
            "functional programming. Python is widely used "
            "in web development, data science, automation, "
            "and artificial intelligence."
        )
        finish_reason = "stop"

    return {
        "model": model,
        "response": response,
        "latency_ms": 100,
        "prompt_tokens": 10,
        "completion_tokens": 20,
        "total_tokens": 30,
        "finish_reason": finish_reason
    }


def fake_quality_check(prompt: str, response: str) -> dict:

    if response == "LOW_QUALITY_TEST_RESPONSE":
        return {
            "quality_score": 20,
            "passed": False,
            "issues": ["Simulated low-quality response"],
            "checks": {}
        }

    return {
        "quality_score": 95,
        "passed": True,
        "issues": [],
        "checks": {}
    }


def run_test():

    with (
        patch.object(
            fallback,
            "generate_real_response",
            side_effect=fake_generate_response
        ),
        patch.object(
            fallback,
            "evaluate_response",
            side_effect=fake_quality_check
        )
    ):

        result = fallback.generate_with_fallback(
            prompt="Explain Python.",
            initial_model="gpt-oss-20b"
        )

    print("\n===== FALLBACK TEST RESULTS =====")

    for index, attempt in enumerate(result["attempts"], start=1):
        print(f"\nAttempt {index}")
        print("Model:", attempt["model"])
        print("Quality:", attempt["quality_score"])
        print("Passed:", attempt["passed"])
        print("Finish reason:", attempt["finish_reason"])
        print("Error:", attempt["error"])

    print("\n===== FINAL RESULT =====")
    print("Final model:", result["model"])
    print("Fallback used:", result["fallback_used"])
    print("Final quality:", result["quality"]["quality_score"])
    print("Final finish reason:", result["finish_reason"])

    # Verify quality rejection.
    assert result["attempts"][0]["passed"] is False

    # Verify token-limit rejection.
    assert result["attempts"][1]["finish_reason"] == "length"
    assert result["attempts"][1]["passed"] is False

    # Verify successful third attempt.
    assert result["attempts"][2]["passed"] is True
    assert result["attempts"][2]["finish_reason"] == "stop"

    assert result["model"] == "gpt-oss-120b"
    assert result["fallback_used"] is True

    print("\nSUCCESS: Quality fallback and truncation fallback work!")


if __name__ == "__main__":
    run_test()

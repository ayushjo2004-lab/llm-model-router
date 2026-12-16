
from app.routers import fallback


# =========================================================
# MOCK RESPONSES
# =========================================================

call_count = 0


def fake_generate_response(
    model,
    prompt,
    max_tokens=2000,
    messages=None
):
    global call_count
    call_count += 1

    if model == "gpt-oss-20b":
        return {
            "model": model,
            "response": "I cannot answer this properly.",
            "latency_ms": 100,
            "prompt_tokens": 100,
            "completion_tokens": 50,
            "total_tokens": 150,
            "finish_reason": "stop"
        }

    elif model == "gemini-3.5-flash-lite":
        if messages is None:
            return {
                "model": model,
                "response": "This is a partially generated answer.",
                "latency_ms": 200,
                "prompt_tokens": 100,
                "completion_tokens": 100,
                "total_tokens": 200,
                "finish_reason": "length"
            }

        return {
            "model": model,
            "response": "Continuation of the answer.",
            "latency_ms": 100,
            "prompt_tokens": 150,
            "completion_tokens": 50,
            "total_tokens": 200,
            "finish_reason": "stop"
        }

    elif model == "gpt-oss-120b":
        return {
            "model": model,
            "response": (
                "Python is a programming language. "
                "It supports automation, web development, "
                "data science, and machine learning."
            ),
            "latency_ms": 300,
            "prompt_tokens": 100,
            "completion_tokens": 100,
            "total_tokens": 200,
            "finish_reason": "stop"
        }

    raise ValueError(f"Unexpected model: {model}")


# =========================================================
# RUN SIMULATED FALLBACK TEST
# =========================================================

fallback.generate_real_response = fake_generate_response

result = fallback.generate_with_fallback(
    prompt="Explain Python programming",
    initial_model="gpt-oss-20b"
)

print("\n===== FALLBACK TEST RESULTS =====")

for index, attempt in enumerate(result["attempts"], start=1):
    print(
        f"Attempt {index}:",
        "Model:", attempt["model"],
        "| Quality:", attempt["quality_score"],
        "| Passed:", attempt["passed"],
        "| Finish:", attempt["finish_reason"],
        "| Error:", attempt["error"]
    )

print("\nFinal model:", result["model"])
print("Fallback used:", result["fallback_used"])
print("Final quality:", result["quality"]["quality_score"])
print("Final finish reason:", result["finish_reason"])
print("Continuation count:", result["continuation_count"])

assert result["fallback_used"] is True
assert result["quality"]["passed"] is True
assert result["finish_reason"] == "stop"
assert result["model"] == "gpt-oss-120b"

print("\nSUCCESS: Fallback simulation passed!")

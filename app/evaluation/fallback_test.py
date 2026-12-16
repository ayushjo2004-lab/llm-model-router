
import app.routers.fallback as fallback


def fake_generate_response(model: str, prompt: str) -> dict:
    if model == "mock-small-v1":
        answer = "The weather is sunny today."

    else:
        answer = (
            "Python programming is widely used for software development. "
            "It provides simple syntax, reusable libraries, automation "
            "capabilities, and tools for building applications."
        )

    return {
        "model": model,
        "response": answer,
        "latency_ms": 10,
        "prompt_tokens": len(prompt.split()),
        "completion_tokens": len(answer.split()),
        "total_tokens": len(prompt.split()) + len(answer.split())
    }


# Replace the real provider temporarily for this test.
fallback.generate_response = fake_generate_response

result = fallback.generate_with_fallback(
    prompt="Explain Python programming",
    initial_model="mock-small-v1"
)

print("\n===== FALLBACK TEST RESULTS =====")
print("Final model:", result["model"])
print("Fallback used:", result["fallback_used"])
print("Quality score:", result["quality"]["quality_score"])
print("Attempts:", result["attempts"])

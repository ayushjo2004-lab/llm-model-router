
from app.providers.mock_provider import generate_response

result = generate_response(
    model="mock-large-v1",
    prompt="Explain how an LLM model router works."
)

print("Model:", result["model"])
print("Response:", result["response"])
print("Latency:", result["latency_ms"], "ms")
print("Total tokens:", result["total_tokens"])

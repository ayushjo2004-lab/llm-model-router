
from app.routers.fallback import generate_with_fallback

result = generate_with_fallback(
    prompt="Explain how an LLM router works.",
    initial_model="mock-small-v1"
)

print("Selected model:", result["model"])
print("Response:", result["response"])
print("Quality:", result["quality"])
print("Fallback used:", result["fallback_used"])
print("Attempts:", result["attempts"])

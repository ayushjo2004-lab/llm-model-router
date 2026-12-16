from app.providers.real_provider import generate_real_response

MODELS = [
    "gpt-oss-20b",
    "gemini-3.5-flash-lite",
    "gpt-oss-120b"
]

prompt = "Explain how a REST API works in two short sentences."

for model in MODELS:
    print(f"\n===== TESTING {model} =====")

    try:
        result = generate_real_response(
            model=model,
            prompt=prompt,
            max_tokens=120
        )

        print("Actual model:", result["model"])
        print("Response:", result["response"])
        print("Latency:", result["latency_ms"], "ms")
        print("Total tokens:", result["total_tokens"])

    except Exception as error:
        print("FAILED:", type(error).__name__, str(error))

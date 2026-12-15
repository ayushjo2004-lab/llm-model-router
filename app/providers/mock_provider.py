
import time


def generate_response(model: str, prompt: str) -> dict:
    """
    Simulates an LLM provider response.
    """

    start_time = time.perf_counter()

    if model == "mock-small-v1":
        answer = f"[Small Model] Quick response to: {prompt}"

    elif model == "mock-medium-v1":
        answer = (
            f"[Medium Model] Here is an explanation "
            f"of your request: {prompt}"
        )

    elif model == "mock-large-v1":
        answer = (
            f"[Large Model] Detailed analysis and reasoning "
            f"for your request: {prompt}"
        )

    else:
        raise ValueError(f"Unknown model: {model}")

    latency = round(
        (time.perf_counter() - start_time) * 1000, 2
    )

    # Word counts are temporary token estimates.
    prompt_tokens = len(prompt.split())
    completion_tokens = len(answer.split())

    return {
        "model": model,
        "response": answer,
        "latency_ms": latency,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": prompt_tokens + completion_tokens
    }

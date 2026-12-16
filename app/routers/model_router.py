
import os

from app.classifiers.complexity import classify_complexity


REAL_MODELS = {
    "simple": "gpt-oss-20b",
    "medium": "gemini-3.5-flash-lite",
    "complex": "gpt-oss-120b"
}

MOCK_MODELS = {
    "simple": "mock-small-v1",
    "medium": "mock-medium-v1",
    "complex": "mock-large-v1"
}


def select_model(prompt: str) -> dict:

    complexity = classify_complexity(prompt)

    app_mode = os.getenv("APP_MODE", "real").lower()

    if app_mode == "mock":
        models = MOCK_MODELS
    elif app_mode == "real":
        models = REAL_MODELS
    else:
        raise ValueError(f"Invalid APP_MODE: {app_mode}")

    selected_model = models[complexity]

    return {
        "complexity": complexity,
        "selected_model": selected_model
    }

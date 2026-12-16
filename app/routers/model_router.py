
from app.classifiers.complexity import classify_complexity

MODELS = {
    "simple": "gpt-oss-20b",
    "medium": "gemini-3.5-flash-lite",
    "complex": "gpt-oss-120b"
}


def select_model(prompt: str) -> dict:

    complexity = classify_complexity(prompt)

    selected_model = MODELS[complexity]

    return {
        "complexity": complexity,
        "selected_model": selected_model
    }

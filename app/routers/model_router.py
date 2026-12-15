from app.classifiers.complexity import classify_complexity

MODELS = {
    "simple": "mock-small-v1",
    "medium": "mock-medium-v1",
    "complex": "mock-large-v1"
}


def select_model(prompt: str) -> dict:

    complexity = classify_complexity(prompt)

    selected_model = MODELS[complexity]

    return {
        "complexity": complexity,
        "selected_model": selected_model
    }

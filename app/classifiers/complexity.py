
import re


def classify_complexity(prompt: str) -> str:
    """
    Classifies a prompt into simple, medium, or complex.
    """

    text = prompt.lower()
    words = text.split()

    score = 0

    # 1. Longer prompts may require more processing.
    if len(words) > 50:
        score += 2
    elif len(words) > 20:
        score += 1

    # 2. Detect reasoning-heavy keywords.
    complex_keywords = [
        "analyze", "architecture", "optimize",
        "debug", "algorithm", "system design",
        "multiple steps", "compare and evaluate"
    ]

    medium_keywords = [
        "explain", "difference", "example",
        "write code", "implement", "compare"
    ]

    for keyword in complex_keywords:
        if keyword in text:
            score += 2

    for keyword in medium_keywords:
        if keyword in text:
            score += 1

    # 3. Detect code-like prompts.
    if re.search(r"```|def |class |import ", prompt):
        score += 2

    # Final classification.
    if score >= 4:
        return "complex"
    elif score >= 1:
        return "medium"

    return "simple"

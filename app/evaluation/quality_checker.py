
def evaluate_response(prompt: str, response: str) -> dict:
    """
    Basic rule-based quality evaluation.
    """

    score = 100
    issues = []

    # Check whether the response is empty.
    if not response.strip():
        score -= 100
        issues.append("Empty response")

    # Check whether the response is too short.
    elif len(response.split()) < 5:
        score -= 40
        issues.append("Response is too short")

    # Check whether the response contains the original prompt.
    if prompt.lower() == response.lower():
        score -= 30
        issues.append("Response repeats the prompt")

    score = max(score, 0)

    return {
        "quality_score": score,
        "passed": score >= 60,
        "issues": issues
    }

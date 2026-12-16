def evaluate_response(prompt: str, response: str) -> dict:
    score = 100
    issues = []

    prompt_words = set(prompt.lower().split())
    response_words = set(response.lower().split())

    # 1. Empty response check
    if not response.strip():
        return {
            "quality_score": 0,
            "passed": False,
            "issues": ["Empty response"],
            "checks": {
                "relevance": 0,
                "completeness": 0,
                "structure": 0
            }
        }

    # 2. Relevance check (basic keyword overlap)
    overlap = prompt_words.intersection(response_words)
    relevance = len(overlap) / max(len(prompt_words), 1)

    if relevance < 0.15:
        score -= 30
        issues.append("Low keyword relevance")

    # 3. Completeness check (response length heuristic)
    word_count = len(response.split())

    if word_count < 5:
        score -= 30
        issues.append("Response is too short")
    elif word_count < 15:
        score -= 10
        issues.append("Response may lack detail")

    # 4. Structure check
    structure = 100

    if len(response.strip()) < 20:
        structure -= 30

    if "\n" not in response and word_count > 40:
        structure -= 20
        issues.append("Long response lacks paragraph breaks")

    # 5. Repetition check
    if prompt.strip().lower() == response.strip().lower():
        score -= 30
        issues.append("Response repeats the prompt")

    score = max(0, min(score, 100))

    completeness = min(100, word_count * 5)

    return {
        "quality_score": score,
        "passed": score >= 60 and relevance >= 0.15,
        "issues": issues,
        "checks": {
            "relevance": round(relevance * 100, 2),
            "completeness": completeness,
            "structure": structure
        }
    }

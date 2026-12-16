
import re


def classify_complexity(prompt: str) -> str:
    text = prompt.lower().strip()
    words = text.split()

    # 1. Complex task indicators
    complex_patterns = [
        r"\barchitecture\b",
        r"\bdistributed\b",
        r"\bscalable\b",
        r"\boptimi[sz]",
        r"\bdebug\b",
        r"\brace condition\b",
        r"\bconcurrent\b",
        r"\bbottleneck\b",
        r"\bfault[- ]tolerant\b",
        r"\bmulti[- ]tenant\b",
        r"\bsecurity risks\b",
        r"\brecovery strategy\b",
        r"\bdesign a system\b",
        r"\bsystem design\b",
        r"\bhigh[- ]traffic\b",
        r"\bsharding\b",
        r"\breplication\b",
        r"\btrade[- ]offs?\b",
        r"\binference latency\b",
        r"\bmultiple services\b"
    ]

    complex_score = sum(
        2 for pattern in complex_patterns
        if re.search(pattern, text)
    )

    if len(words) >= 35:
        complex_score += 2

    if re.search(r"```|def |class |import ", prompt):
        complex_score += 2

    if complex_score >= 4:
        return "complex"

    # 2. Basic definition questions
    basic_question = re.match(
        r"^(what is|define|explain what|what does)\b",
        text
    )

    if basic_question:
        # A definition remains simple even if extra
        # instructions such as "step by step" are added.
        return "simple"

    # 3. Medium task indicators
    medium_patterns = [
        r"\bwrite code\b",
        r"\bimplement\b",
        r"\bbuild\b",
        r"\bcreate\b",
        r"\bdevelop\b",
        r"\bshow how to\b",
        r"\bcompare\b",
        r"\bdifference between\b",
        r"\bexplain how\b",
        r"\bdescribe the steps\b",
        r"\bhow does\b",
        r"\badvantages and disadvantages\b",
        r"\busing pandas\b",
        r"\busing python\b"
    ]

    medium_score = sum(
        1 for pattern in medium_patterns
        if re.search(pattern, text)
    )

    if medium_score >= 1:
        return "medium"

    return "simple"


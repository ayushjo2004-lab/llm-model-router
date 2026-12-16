
import re


def classify_complexity(prompt: str) -> str:
    text = prompt.lower().strip()
    words = text.split()

    # 1. Complex task indicators
    complex_patterns = [
        r"\bdesign\b",
        r"\barchitecture\b",
        r"\bscalable\b",
        r"\bdistributed\b",
        r"\banaly[sz]e\b",
        r"\boptimi[sz]",
        r"\bdebug\b",
        r"\brace condition\b",
        r"\bconcurrent\b",
        r"\bbottleneck\b",
        r"\bfault[- ]tolerant\b",
        r"\brecovery strategy\b",
        r"\bsystem design\b",
        r"\bhigh[- ]traffic\b",
        r"\bsharding\b",
        r"\breplication\b",
        r"\binference latency\b",
        r"\bbalancing cost\b",
        r"\bmultiple services\b",
        r"\bcaching\b",
        r"\bfallback mechanisms\b",
        r"\bsecurity risks\b",
        r"\bmulti[- ]tenant\b",
        r"\bpropose a recovery\b"
    ]

    complex_score = sum(
        2 for pattern in complex_patterns
        if re.search(pattern, text)
    )

    if complex_score >= 4:
        return "complex"

    # 2. Medium task indicators
    medium_patterns = [
        r"\bwrite\b",
        r"\bcode\b",
        r"\bimplement\b",
        r"\bbuild\b",
        r"\bcreate\b",
        r"\bdevelop\b",
        r"\bshow how\b",
        r"\bexplain how\b",
        r"\bdescribe\b",
        r"\bcompare\b",
        r"\bdifference between\b",
        r"\busing pandas\b",
        r"\busing python\b",
        r"\bhow does\b"
    ]

    if any(re.search(pattern, text) for pattern in medium_patterns):
        return "medium"

    # 3. Basic definitions
    return "simple"



# Illustrative mock pricing per 1 million tokens.
# These are NOT actual provider prices.

MODEL_PRICING = {
    "mock-small-v1": {
        "input": 0.15,
        "output": 0.60
    },
    "mock-medium-v1": {
        "input": 0.50,
        "output": 2.00
    },
    "mock-large-v1": {
        "input": 1.50,
        "output": 6.00
    }
}


def calculate_cost(
    model: str,
    prompt_tokens: int,
    completion_tokens: int
):
    pricing = MODEL_PRICING.get(model)

    # Real models have no verified pricing configured.
    if pricing is None:
        return None

    input_cost = (
        prompt_tokens * pricing["input"] / 1_000_000
    )

    output_cost = (
        completion_tokens * pricing["output"] / 1_000_000
    )

    return round(input_cost + output_cost, 10)

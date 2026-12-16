
from app.database.database import get_all_requests
from app.analytics.cost_tracker import calculate_cost


def get_analytics():

    requests = get_all_requests()

    if not requests:
        return {
            "total_requests": 0,
            "real_requests": 0,
            "mock_requests": 0,
            "priced_requests": 0,
            "unpriced_requests": 0,
            "total_estimated_cost": None,
            "large_model_baseline_cost": None,
            "estimated_savings": None,
            "fallback_requests": 0,
            "average_latency_ms": 0,
            "average_quality_score": 0,
            "model_usage": {}
        }

    real_requests = [
        r for r in requests
        if not str(r["final_model"]).startswith("mock-")
    ]

    mock_requests = [
        r for r in requests
        if str(r["final_model"]).startswith("mock-")
    ]

    priced_requests = [
        r for r in requests
        if r["estimated_cost"] is not None
    ]

    unpriced_requests = [
        r for r in requests
        if r["estimated_cost"] is None
    ]

    total_cost = sum(
        r["estimated_cost"]
        for r in priced_requests
    )

    baseline_cost = sum(
        calculate_cost(
            "mock-large-v1",
            r["prompt_tokens"],
            r["completion_tokens"]
        )
        for r in mock_requests
    )

    mock_actual_cost = sum(
        r["estimated_cost"] or 0
        for r in mock_requests
    )

    model_usage = {}

    for request in requests:
        model = request["final_model"]

        model_usage[model] = (
            model_usage.get(model, 0) + 1
        )

    count = len(requests)

    return {
        "total_requests": count,
        "real_requests": len(real_requests),
        "mock_requests": len(mock_requests),
        "priced_requests": len(priced_requests),
        "unpriced_requests": len(unpriced_requests),

        "total_estimated_cost": round(
            total_cost, 10
        ),

        "large_model_baseline_cost": round(
            baseline_cost, 10
        ),

        "estimated_savings": round(
            max(0, baseline_cost - mock_actual_cost), 10
        ),

        "fallback_requests": sum(
            1 for r in requests
            if r["fallback_used"]
        ),

        "average_latency_ms": round(
            sum(r["latency_ms"] for r in requests) / count,
            2
        ),

        "average_quality_score": round(
            sum(r["quality_score"] for r in requests) / count,
            2
        ),

        "model_usage": model_usage
    }

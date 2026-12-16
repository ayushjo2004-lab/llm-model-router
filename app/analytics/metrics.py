
from app.database.database import get_all_requests
from app.analytics.cost_tracker import calculate_cost


def get_analytics():
    requests = get_all_requests()

    if not requests:
        return {
            "total_requests": 0,
            "total_estimated_cost": 0,
            "large_model_baseline_cost": 0,
            "estimated_savings": 0,
            "fallback_requests": 0,
            "average_latency_ms": 0,
            "average_quality_score": 0,
            "model_usage": {}
        }

    total_cost = sum(r["estimated_cost"] for r in requests)

    baseline_cost = sum(
        calculate_cost(
            "mock-large-v1",
            r["prompt_tokens"],
            r["completion_tokens"]
        )
        for r in requests
    )

    model_usage = {}

    for request in requests:
        model = request["final_model"]
        model_usage[model] = model_usage.get(model, 0) + 1

    count = len(requests)

    return {
        "total_requests": count,
        "total_estimated_cost": round(total_cost, 10),
        "large_model_baseline_cost": round(baseline_cost, 10),
        "estimated_savings": round(
            max(0, baseline_cost - total_cost), 10
        ),
        "fallback_requests": sum(
            1 for r in requests if r["fallback_used"]
        ),
        "average_latency_ms": round(
            sum(r["latency_ms"] for r in requests) / count, 2
        ),
        "average_quality_score": round(
            sum(r["quality_score"] for r in requests) / count, 2
        ),
        "model_usage": model_usage
    }


import json
from pathlib import Path

from app.providers.mock_provider import generate_response
from app.evaluation.quality_checker import evaluate_response
from app.analytics.cost_tracker import calculate_cost


DATASET_PATH = (
    Path(__file__).resolve().parents[2]
    / "datasets"
    / "test_prompts.json"
)

MODELS = [
    "mock-small-v1",
    "mock-medium-v1",
    "mock-large-v1"
]


def run_ab_benchmark():

    with open(DATASET_PATH, "r", encoding="utf-8-sig") as file:
        dataset = json.load(file)

    # Store metrics for each model
    metrics = {
        model: {
            "total_prompts": 0,
            "passed": 0,
            "quality_scores": [],
            "total_cost": 0,
            "latencies": []
        }
        for model in MODELS
    }

    detailed_results = []

    # Run every prompt through every model
    for index, item in enumerate(dataset, start=1):

        prompt = item["prompt"]

        for model in MODELS:

            response = generate_response(
                model=model,
                prompt=prompt
            )

            quality = evaluate_response(
                prompt=prompt,
                response=response["response"]
            )

            cost = calculate_cost(
                model,
                response["prompt_tokens"],
                response["completion_tokens"]
            )

            current = metrics[model]

            current["total_prompts"] += 1
            current["passed"] += int(quality["passed"])
            current["quality_scores"].append(
                quality["quality_score"]
            )
            current["total_cost"] += cost
            current["latencies"].append(
                response["latency_ms"]
            )

            detailed_results.append({
                "prompt_id": index,
                "prompt": prompt,
                "model": model,
                "quality_score": quality["quality_score"],
                "passed": quality["passed"],
                "estimated_cost": cost,
                "latency_ms": response["latency_ms"]
            })

    # Calculate final model comparisons
    comparison = {}

    for model, data in metrics.items():

        total = data["total_prompts"]

        comparison[model] = {
            "total_prompts": total,
            "average_quality": round(
                sum(data["quality_scores"]) / total, 2
            ) if total else 0,

            "pass_rate_percentage": round(
                data["passed"] / total * 100, 2
            ) if total else 0,

            "estimated_total_cost": round(
                data["total_cost"], 10
            ),

            "average_latency_ms": round(
                sum(data["latencies"]) / total, 2
            ) if total else 0
        }

    report = {
        "total_dataset_prompts": len(dataset),
        "models_tested": MODELS,
        "evaluation_type": "heuristic_mock_simulation",
        "comparison": comparison,
        "detailed_results": detailed_results
    }

    output_path = DATASET_PATH.with_name(
        "ab_benchmark_results.json"
    )

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    # Display comparison
    print("\n===== A/B MODEL COMPARISON =====")
    print("Dataset prompts:", len(dataset))
    print("Models tested:", len(MODELS))
    print("Total model evaluations:", len(detailed_results))

    for model, result in comparison.items():

        print(f"\n===== {model} =====")
        print("Average quality:", result["average_quality"])
        print("Pass rate:", result["pass_rate_percentage"], "%")
        print("Estimated cost:", result["estimated_total_cost"])
        print("Average latency:", result["average_latency_ms"], "ms")

    print("\nResults saved to:", output_path)

    return report


if __name__ == "__main__":
    run_ab_benchmark()

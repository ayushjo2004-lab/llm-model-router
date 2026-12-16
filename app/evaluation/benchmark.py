
import json
from pathlib import Path
from collections import Counter

from app.classifiers.complexity import classify_complexity
from app.providers.mock_provider import generate_response
from app.evaluation.quality_checker import evaluate_response
from app.analytics.cost_tracker import calculate_cost


DATASET_PATH = (
    Path(__file__).resolve().parents[2]
    / "datasets"
    / "test_prompts.json"
)

MOCK_MODELS = {
    "simple": "mock-small-v1",
    "medium": "mock-medium-v1",
    "complex": "mock-large-v1"
}


def run_benchmark():

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    correct = 0
    intelligent_cost = 0
    large_model_cost = 0
    quality_scores = []

    results = []

    for item in dataset:

        prompt = item["prompt"]
        expected = item["label"]

        predicted = classify_complexity(prompt)

        if predicted == expected:
            correct += 1

        # Benchmark uses mock models independently
        # from the real-provider API router.
        selected_model = MOCK_MODELS[predicted]

        response = generate_response(
            model=selected_model,
            prompt=prompt
        )

        quality = evaluate_response(
            prompt=prompt,
            response=response["response"]
        )

        intelligent_cost += calculate_cost(
            selected_model,
            response["prompt_tokens"],
            response["completion_tokens"]
        )

        large_model_cost += calculate_cost(
            "mock-large-v1",
            response["prompt_tokens"],
            response["completion_tokens"]
        )

        quality_scores.append(
            quality["quality_score"]
        )

        results.append({
            "prompt": prompt,
            "expected": expected,
            "predicted": predicted,
            "selected_model": selected_model,
            "quality_score": quality["quality_score"]
        })

    total = len(dataset)

    accuracy = (
        correct / total * 100
        if total else 0
    )

    savings = (
        (large_model_cost - intelligent_cost)
        / large_model_cost * 100
        if large_model_cost else 0
    )

    confusion = Counter(
        (item["expected"], item["predicted"])
        for item in results
    )

    report = {
        "total_prompts": total,
        "correct_predictions": correct,
        "classification_accuracy": round(accuracy, 2),

        "average_quality": round(
            sum(quality_scores) / len(quality_scores), 2
        ) if quality_scores else 0,

        "intelligent_routing_cost": round(
            intelligent_cost, 10
        ),

        "large_model_only_cost": round(
            large_model_cost, 10
        ),

        "estimated_savings_percentage": round(
            savings, 2
        ),

        "classification_breakdown": {
            f"{expected}_to_{predicted}": count
            for (expected, predicted), count in confusion.items()
        },

        "results": results
    }

    output_path = DATASET_PATH.with_name(
        "benchmark_results.json"
    )

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n===== MOCK ROUTING BENCHMARK =====")
    print("Total prompts:", total)
    print("Correct predictions:", correct)
    print("Classification accuracy:", round(accuracy, 2), "%")
    print("Average quality:", report["average_quality"])
    print("Intelligent routing cost:", round(intelligent_cost, 10))
    print("Large model only cost:", round(large_model_cost, 10))
    print("Estimated savings:", round(savings, 2), "%")

    print("\n===== CLASSIFICATION BREAKDOWN =====")

    for (expected, predicted), count in sorted(confusion.items()):
        print(
            f"Expected: {expected:8} | "
            f"Predicted: {predicted:8} | "
            f"Count: {count}"
        )

    print("\nResults saved to:", output_path)

    return report


if __name__ == "__main__":
    run_benchmark()

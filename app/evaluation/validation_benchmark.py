
import json
from pathlib import Path
from collections import Counter

from app.classifiers.complexity import classify_complexity

DATASET_PATH = (
    Path(__file__).resolve().parents[2]
    / "datasets"
    / "validation_prompts.json"
)


def run_validation():
    with open(DATASET_PATH, "r", encoding="utf-8-sig") as file:
        dataset = json.load(file)

    correct = 0
    results = []

    for item in dataset:
        expected = item["label"]
        predicted = classify_complexity(item["prompt"])

        if expected == predicted:
            correct += 1

        results.append({
            "prompt": item["prompt"],
            "expected": expected,
            "predicted": predicted
        })

    total = len(dataset)
    accuracy = correct / total * 100 if total else 0

    confusion = Counter(
        (item["expected"], item["predicted"])
        for item in results
    )

    print("\n===== INDEPENDENT VALIDATION =====")
    print("Total prompts:", total)
    print("Correct predictions:", correct)
    print("Accuracy:", round(accuracy, 2), "%")

    print("\n===== CLASSIFICATION BREAKDOWN =====")
    for (expected, predicted), count in sorted(confusion.items()):
        print(
            f"Expected: {expected:8} | "
            f"Predicted: {predicted:8} | "
            f"Count: {count}"
        )

    print("\n===== MISCLASSIFIED PROMPTS =====")
    for item in results:
        if item["expected"] != item["predicted"]:
            print("\nPrompt:", item["prompt"])
            print("Expected:", item["expected"])
            print("Predicted:", item["predicted"])


if __name__ == "__main__":
    run_validation()

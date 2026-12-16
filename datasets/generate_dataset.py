
import json
from pathlib import Path


simple_prompts = [
    "What is Python?",
    "Define machine learning.",
    "What is an API?",
    "Explain what SQL stands for.",
    "What is a database?",
    "Define artificial intelligence.",
    "What is an LLM?",
    "What is cloud computing?",
    "Explain what an algorithm is.",
    "What is a Python function?"
]

medium_prompts = [
    "Explain the difference between SQL and NoSQL.",
    "Write Python code to reverse a string.",
    "Explain how REST APIs work with an example.",
    "Compare lists and tuples in Python.",
    "Explain how a neural network learns.",
    "Describe the steps involved in data cleaning.",
    "Explain how FastAPI handles HTTP requests.",
    "Compare supervised and unsupervised learning.",
    "Show how to read a CSV file using pandas.",
    "Explain how embeddings work in RAG systems."
]

complex_prompts = [
    "Analyze a distributed system architecture and identify performance bottlenecks.",
    "Design a scalable RAG pipeline with caching and fallback mechanisms.",
    "Debug a race condition in a concurrent Python application.",
    "Compare database sharding and replication for a high-traffic system.",
    "Design a fault-tolerant microservices architecture.",
    "Optimize a machine learning pipeline for memory and inference latency.",
    "Evaluate security risks in a multi-tenant API gateway.",
    "Design an LLM routing system balancing cost, latency and response quality.",
    "Analyze a data pipeline failure and propose a recovery strategy.",
    "Develop a deployment architecture for a scalable AI application."
]

variations = [
    " Give a clear answer.",
    " Include a practical example.",
    " Explain it step by step.",
    " Keep the response structured.",
    " Include important considerations.",
    " Use simple language.",
    " Provide a concise but complete answer."
]


def generate_group(prompts, label, count):
    results = []

    for i in range(count):
        base = prompts[i % len(prompts)]
        variation = variations[i // len(prompts)]

        results.append({
            "prompt": base + variation,
            "label": label
        })

    return results


dataset = (
    generate_group(simple_prompts, "simple", 67)
    + generate_group(medium_prompts, "medium", 67)
    + generate_group(complex_prompts, "complex", 66)
)

output_path = Path(__file__).with_name("test_prompts.json")

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(dataset, file, indent=4, ensure_ascii=False)

print("Dataset generated successfully!")
print("Total prompts:", len(dataset))
print("Simple:", sum(p["label"] == "simple" for p in dataset))
print("Medium:", sum(p["label"] == "medium" for p in dataset))
print("Complex:", sum(p["label"] == "complex" for p in dataset))
print("Saved to:", output_path)
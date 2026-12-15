from app.classifiers.complexity import classify_complexity

prompts = [
    "What is Python?",
    "Explain the difference between SQL and NoSQL.",
    "Analyze this distributed system architecture and optimize its performance."
]

for prompt in prompts:
    result = classify_complexity(prompt)
    print(f"Prompt: {prompt}")
    print(f"Complexity: {result}\n")

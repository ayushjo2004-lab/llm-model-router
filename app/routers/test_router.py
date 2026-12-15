
from app.routers.model_router import select_model

prompts = [
    "What is Python?",
    "Explain the difference between SQL and NoSQL.",
    "Analyze this distributed system architecture and optimize its performance."
]

for prompt in prompts:
    result = select_model(prompt)

    print("Prompt:", prompt)
    print("Complexity:", result["complexity"])
    print("Selected model:", result["selected_model"])
    print("-" * 40)

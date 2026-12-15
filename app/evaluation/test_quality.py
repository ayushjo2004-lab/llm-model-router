
from app.evaluation.quality_checker import evaluate_response

prompt = "Explain how an LLM router works."

good_response = (
    "An LLM router analyzes incoming prompts "
    "and selects an appropriate language model "
    "based on complexity, cost and performance."
)

bad_response = "Hi"

print("Good response:")
print(evaluate_response(prompt, good_response))

print("\nBad response:")
print(evaluate_response(prompt, bad_response))

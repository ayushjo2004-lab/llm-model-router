
# ⚡ LLM Model Router & Cost Gateway

An intelligent LLM gateway that classifies prompts by complexity, routes requests to suitable language models, evaluates response quality, and automatically falls back to alternative models when needed.

The project also tracks token usage, latency, request history, and estimated costs through a FastAPI backend, SQLite database, and Streamlit analytics dashboard.

---

## 🚀 Project Overview

Large Language Models differ in capability, speed, and cost. Using the most powerful model for every request can lead to unnecessary resource consumption.

This project explores an intelligent routing approach:

- Simple prompts are routed to smaller models.
- Medium-complexity prompts are routed to balanced models.
- Complex prompts are routed to more capable models.
- Responses are evaluated before being returned.
- Failed quality checks trigger fallback to subsequent models.
- Truncated responses can be continued using the same model.

The gateway exposes an OpenAI-compatible chat completion endpoint.

---

## ✨ Key Features

- **Intelligent Model Routing:** Classifies prompts into simple, medium, and complex categories.
- **Multi-Model Integration:** Supports multiple real LLMs through an OpenAI-compatible provider interface.
- **Automatic Quality Fallback:** Evaluates generated responses and escalates to subsequent models when quality checks fail.
- **Response Continuation:** Detects token-limit truncation and attempts to continue generation using the same model.
- **Truncation Detection:** Uses provider finish reasons to identify incomplete responses.
- **Quality Evaluation:** Uses heuristic checks to assess response relevance and completeness.
- **Cost Tracking:** Calculates estimated costs when model pricing information is available.
- **Request Logging:** Stores prompts, model selections, token usage, latency, quality scores, and fallback information.
- **Analytics Dashboard:** Displays request statistics, model usage, cost estimates, and routing performance.
- **Benchmark Evaluation:** Evaluates classification using a labelled dataset of 200 prompts.
- **A/B Model Comparison:** Compares three mock models using the same benchmark dataset.

---

## 🏗️ Architecture

```text
                 User / Client
                       |
                       v
              FastAPI Gateway
                       |
                       v
              Prompt Complexity
                 Classifier
                       |
                       v
                 Model Router
                       |
                       v
              Selected LLM Model
                       |
                       v
              Response Generation
                       |
                       v
               Quality Evaluator
                       |
              +--------+--------+
              |                 |
          Quality Pass      Quality Fail
              |                 |
              v                 v
          Return Result     Fallback Model
                                |
                                v
                         Quality Evaluation
                                |
                                v
                         Return Result
                       
              Truncated Response?
                       |
                       v
                Same-Model
                 Continuation

                       |
                       v
                SQLite Database
                       |
             +---------+---------+
             |                   |
             v                   v
        Cost Analytics      Streamlit
                           Dashboard
```

---

## 🧠 Model Routing Strategy

The router selects a model based on prompt complexity.

| Complexity | Configured Model | Intended Use |
|---|---|---|
| Simple | `gpt-oss-20b` | Short factual questions and basic tasks |
| Medium | `gemini-3.5-flash-lite` | Explanations, coding, and moderate reasoning |
| Complex | `gpt-oss-120b` | Multi-step reasoning and complex technical tasks |

Model selection is performed through a rule-based complexity classifier.

The configured model IDs are provider-specific and may need updating depending on provider availability.

---

## 🔄 Fallback and Continuation

The gateway includes two response recovery mechanisms.

### 1. Quality-based fallback

1. The router selects an initial model.
2. The model generates a response.
3. The response is evaluated.
4. If the quality check fails, the gateway tries the next configured model.
5. The process continues until a response passes or all available models are exhausted.

### 2. Same-model continuation

When the provider reports that a response ended because of its token limit:

1. The gateway detects the `length` finish reason.
2. It sends the previous conversation and generated response back to the same model.
3. The model is instructed to continue without repeating previous content.
4. The gateway combines the response segments.
5. It evaluates the completed response.

Continuation is limited to two additional attempts per model generation.

If a response remains truncated, it is rejected and the fallback process can continue.

**Important:** Fallback follows the configured model order. The final model in that order has no further escalation option.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Backend | Python |
| API Framework | FastAPI |
| API Documentation | Swagger UI |
| LLM Integration | OpenAI Python SDK |
| Provider Gateway | FreeLLMAPI |
| Database | SQLite |
| Dashboard | Streamlit |
| Data Analysis | Pandas |
| Benchmarking | Python |
| Environment Configuration | python-dotenv |
| Version Control | Git and GitHub |

---

## 📁 Project Structure

```text
llm-model-router/
│
├── app/
│   ├── analytics/
│   │   ├── cost_tracker.py
│   │   └── metrics.py
│   │
│   ├── classifiers/
│   │   └── complexity.py
│   │
│   ├── database/
│   │   └── database.py
│   │
│   ├── evaluation/
│   │   ├── quality_checker.py
│   │   ├── validation_benchmark.py
│   │   └── real_fallback_test.py
│   │
│   ├── providers/
│   │   ├── mock_provider.py
│   │   └── real_provider.py
│   │
│   ├── routers/
│   │   ├── model_router.py
│   │   └── fallback.py
│   │
│   ├── main.py
│   └── schemas.py
│
├── dashboard/
│   └── dashboard.py
│
├── datasets/
│   ├── benchmark_results.json
│   ├── validation_prompts.json
│   └── ab_benchmark_results.json
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

The structure above highlights the main project modules; additional files may be present in the repository.

---

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/ayushjo2004-lab/llm-model-router.git

cd llm-model-router
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
FREELLMAPI_BASE_URL=http://127.0.0.1:31415/v1
FREELLMAPI_API_KEY=your_api_key_here
```

Replace the example key with your own provider key.

The local FreeLLMAPI application must be running and exposing the configured endpoint.

**Security:** Never commit `.env` or expose API keys in source code, screenshots, or public repositories.

---

## ▶️ Running the Application

### Start the FastAPI backend

```bash
uvicorn app.main:app --reload
```

Backend:

`http://127.0.0.1:8000`

Swagger documentation:

`http://127.0.0.1:8000/docs`

### Start the Streamlit dashboard

Open another terminal:

```bash
python -m streamlit run dashboard/dashboard.py
```

The dashboard provides five sections:

1. Overview
2. Cost Intelligence
3. Routing Analytics
4. Request Explorer
5. A/B Model Comparison

---

## 🔌 API Usage

### Endpoint

```http
POST /v1/chat/completions
```

### Example request

```json
{
  "model": "auto",
  "messages": [
    {
      "role": "user",
      "content": "Explain how Python works."
    }
  ]
}
```

### Example cURL

```bash
curl -X POST "http://127.0.0.1:8000/v1/chat/completions" \
-H "Content-Type: application/json" \
-d "{\"model\":\"auto\",\"messages\":[{\"role\":\"user\",\"content\":\"What is Python?\"}]}"
```

The gateway classifies the prompt, selects a model, generates a response, evaluates its quality, and records request analytics.

The API returns an OpenAI-style chat completion response with additional routing and quality metadata.

---

## 📊 Benchmark Results

### 1. Complexity Classification Benchmark

The classifier was evaluated against a synthetic dataset of 200 labelled prompts.

| Metric | Result |
|---|---:|
| Total prompts | 200 |
| Correct predictions | 200 |
| Classification accuracy | 100% |
| Average quality score | 97.0 |
| Intelligent routing estimated savings | 45.74% |

These results reflect the current synthetic benchmark and should not be interpreted as real-world classification accuracy.

### 2. Independent Validation

A separate validation dataset of 50 prompts produced:

| Metric | Result |
|---|---:|
| Validation prompts | 50 |
| Classification accuracy | 98% |

This is a small validation set, not a broad production evaluation.

### 3. A/B Model Comparison

Three mock models were evaluated against the same 200-prompt dataset.

| Model | Average Quality | Pass Rate | Illustrative Cost |
|---|---:|---:|---:|
| mock-small-v1 | 96.2 | 100% | $0.00219225 |
| mock-medium-v1 | 100 | 100% | $0.0089075 |
| mock-large-v1 | 100 | 100% | $0.0267225 |

Total evaluations: 600.

These results are generated using mock responses and illustrative pricing. They do not represent actual provider performance or real-world savings.

---

## 💰 Cost Tracking

The gateway collects:

- Prompt tokens
- Completion tokens
- Total tokens
- Model name
- Request latency
- Estimated cost, when pricing is available

Mock models use illustrative pricing for benchmark comparisons.

For real provider models, the current integration does not have verified pricing configured. Therefore, real-provider estimated costs are stored as `null` rather than inventing a price.

---

## 🧪 Testing

### Run the validation benchmark

```bash
python -m app.evaluation.validation_benchmark
```

### Run the fallback simulation

```bash
python -m app.evaluation.real_fallback_test
```

### Compile the application

```bash
python -m compileall app dashboard
```

### Verified test scenarios

- Simple prompt routing.
- Medium prompt routing.
- Complex prompt routing.
- Real provider inference.
- Token usage collection.
- SQLite request logging.
- Dashboard execution.
- Quality-based fallback simulation.
- Truncation detection.
- Same-model response continuation.

The fallback simulation uses mocked responses to test the fallback logic without consuming real provider requests.

---

## ⚖️ Design Decisions and Limitations

- The complexity classifier currently uses rule-based heuristics rather than a trained machine learning model.
- Synthetic benchmark results may be influenced by the patterns used to construct the dataset.
- The quality evaluator uses heuristic checks and is not a semantic judge or human evaluation system.
- Mock provider latency is not representative of real inference latency.
- Mock pricing is illustrative and must not be treated as actual provider pricing.
- Real-provider pricing is not currently configured, so real request costs may be unavailable.
- Continuation is limited to two additional attempts per generation.
- Fallback proceeds through subsequent models in the configured order. The final model has no further escalation option.
- The local FreeLLMAPI endpoint is designed for local development and is not directly suitable for public cloud deployment.
- Provider rate limits, model availability, and response formats may change.

---

## 🔮 Future Improvements

- Semantic response caching.
- More advanced prompt classification.
- Semantic response quality evaluation.
- Provider health checks.
- Per-team usage budgets and alerts.
- Configurable provider pricing.
- Improved model selection based on latency and quality.
- Authentication and rate limiting.
- Cloud deployment with secure provider configuration.
- Broader evaluation using real-world datasets.

---

## 🤖 AI Tools Disclosure

AI-assisted development tools were used during implementation, debugging, code review, and documentation.

The project was developed iteratively, with implementation and testing performed by the repository owner.

The repository owner is responsible for reviewing, testing, and maintaining the submitted implementation.

---

## 👨‍💻 Author

**Ayush Joshi**

B.Tech Computer Science

GitHub: [ayushjo2004-lab](https://github.com/ayushjo2004-lab)

Project Repository: [LLM Model Router & Cost Gateway](https://github.com/ayushjo2004-lab/llm-model-router)

---

## 📄 License

Add a license file if you intend to distribute this project under an open-source license.

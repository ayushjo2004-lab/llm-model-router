# ⚡ LLM Model Router & Cost Gateway

An intelligent LLM routing and cost-management gateway that automatically selects language models based on prompt complexity, evaluates response quality, and escalates requests when necessary.

The goal is to reduce unnecessary usage of expensive models while maintaining response quality through intelligent routing and fallback mechanisms.

**Built with:** Python · FastAPI · Streamlit · SQLite · OpenAI SDK · FreeLLMAPI

---

## 🚀 Key Features

- **Intelligent Model Routing:** Classifies incoming prompts into simple, medium, and complex categories.
- **Multi-Model Integration:** Routes requests across multiple real LLMs.
- **Automatic Quality Fallback:** Evaluates generated responses and escalates to another model when quality checks fail.
- **Truncation Detection:** Detects responses that stop because the token limit was reached.
- **Cost Tracking:** Calculates estimated token costs when pricing information is available.
- **Request Logging:** Stores model usage, token counts, latency, quality scores, and fallback information in SQLite.
- **Analytics Dashboard:** Visualizes usage, cost estimates, latency, model distribution, and fallback activity.
- **Benchmark Evaluation:** Tests classification against a labelled dataset of 200 prompts.
- **A/B Model Comparison:** Compares three mock models against the same 200-prompt dataset.

---

## 🏗️ Architecture

```text
                 User / Application
                         |
                         v
                  FastAPI Gateway
                         |
                         v
                Complexity Classifier
                         |
             +-----------+-----------+
             |           |           |
             v           v           v
           Simple      Medium      Complex
             |           |           |
             v           v           v
         GPT-OSS-20B  Gemini Flash  GPT-OSS-120B
             |           |           |
             +-----------+-----------+
                         |
                         v
                  Quality Evaluator
                         |
                 Quality Check Failed?
                    /          \
                  Yes           No
                   |             |
                   v             v
              Fallback       Final Response
                   |
                   v
              Next Model
                         |
                         v
                Cost & Usage Tracker
                         |
                         v
                    SQLite DB
                         |
                         v
                Streamlit Dashboard
```

*Architecture illustrates the intended request flow. Actual fallback attempts depend on the initial model and response evaluation.*

---

## 🧰 Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| FastAPI | OpenAI-compatible API gateway |
| Streamlit | Analytics dashboard |
| SQLite | Request and usage storage |
| OpenAI Python SDK | LLM provider communication |
| FreeLLMAPI | Local unified LLM API endpoint |
| Pandas | Data processing and analytics |
| Scikit-style heuristic logic | Prompt complexity classification and evaluation |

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
│   ├── schemas.py
│   └── main.py
│
├── dashboard/
│   └── dashboard.py
│
├── datasets/
│   ├── benchmark_prompts.json
│   ├── validation_prompts.json
│   ├── benchmark_results.json
│   └── ab_benchmark_results.json
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation & Setup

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

The application uses a locally running FreeLLMAPI service. Configure and start that service before making real LLM requests.

**Security:** Never commit your `.env` file or expose your API key.

### 5. Start the FastAPI server

```bash
uvicorn app.main:app --reload
```

Open the interactive API documentation:

http://127.0.0.1:8000/docs

---

## 🔌 API Usage

The gateway exposes an OpenAI-compatible chat completion endpoint:

```http
POST /v1/chat/completions
```

Example request:

```json
{
  "model": "auto",
  "messages": [
    {
      "role": "user",
      "content": "What is Python?"
    }
  ]
}
```

The gateway:

1. Extracts the user prompt.
2. Classifies its complexity.
3. Selects an initial model.
4. Generates a response.
5. Evaluates response quality.
6. Attempts fallback when necessary.
7. Tracks usage, latency, and available cost information.
8. Returns an OpenAI-style response.

---

## 📊 Benchmark Results

### 200-Prompt Classification Benchmark

The current synthetic benchmark produced:

| Metric | Result |
|---|---:|
| Total prompts | 200 |
| Correct predictions | 200 |
| Classification accuracy | 100% |
| Average quality score | 97.0 |
| Intelligent routing cost | $0.013627 |
| Large-model-only baseline | $0.0251145 |
| Estimated savings | 45.74% |

**Important:** These results are from a synthetic benchmark. They demonstrate performance on the current dataset and should not be interpreted as a guarantee of real-world classification accuracy or production cost savings.

### A/B Model Comparison

Three mock models were evaluated against the same 200 prompts.

| Model | Average Quality | Pass Rate |
|---|---:|---:|
| mock-small-v1 | 96.2 | 100% |
| mock-medium-v1 | 100 | 100% |
| mock-large-v1 | 100 | 100% |

Total evaluations: **600**

The mock benchmark uses illustrative pricing and simulated responses. It is intended to demonstrate the comparison pipeline, not establish the actual performance of real providers.

---

## 💰 Cost Tracking & Pricing

The project supports token-based cost estimation using configurable illustrative pricing.

Current mock pricing assumptions:

| Mock Model | Input / 1M Tokens | Output / 1M Tokens |
|---|---:|---:|
| mock-small-v1 | $0.15 | $0.60 |
| mock-medium-v1 | $0.50 | $2.00 |
| mock-large-v1 | $1.50 | $6.00 |

Real provider requests are logged with token usage when returned by the provider.

**Real provider pricing is not currently configured.** Requests using real model IDs are therefore marked as unpriced instead of assigning invented costs.

---

## 📈 Dashboard

The Streamlit dashboard provides five main sections:

1. **Overview** – Request volume, quality, latency, and usage summary.
2. **Cost Intelligence** – Estimated costs and mock baseline comparisons.
3. **Routing Analytics** – Model distribution and routing activity.
4. **Request Explorer** – Inspect individual logged requests.
5. **A/B Model Comparison** – Compare benchmark performance across models.

Start the dashboard in a separate terminal:

```bash
python -m streamlit run dashboard/dashboard.py
```

Open:

http://localhost:8501

---

## 🧪 Testing

Run the benchmark and validation scripts from the project root:

```bash
python -m app.evaluation.validation_benchmark
```

Run the fallback simulation:

```bash
python -m app.evaluation.real_fallback_test
```

These tests cover classification performance and simulated quality-based fallback, including response truncation detection.

Real provider calls are required to test actual inference and provider availability.

---

## ⚖️ Design Decisions & Limitations

- Complexity classification currently uses heuristic rules rather than a trained machine-learning classifier.
- Response quality evaluation uses heuristic checks, not a human evaluation or a dedicated semantic judge.
- Benchmark prompts are synthetic and may align with the classifier's rules.
- Mock-provider latency and pricing are illustrative.
- Real provider pricing is not configured, so real-model costs are not estimated.
- Provider rate limits and availability can affect fallback behavior.
- The current implementation is a prototype and has not been validated for production-scale traffic.

---

## 🔮 Future Improvements

- Semantic caching to reduce repeated LLM calls.
- Team-level budgets and spending alerts.
- Provider health checks and circuit breakers.
- Dynamic pricing configuration for real providers.
- More robust semantic response evaluation.
- Expanded real-world evaluation datasets.
- Deployment with monitoring and authentication.

---

## 👨‍💻 Author

**Ayush Joshi**

Computer Science Graduate | Python | Generative AI | LLMs | RAG | FastAPI

- GitHub: https://github.com/ayushjo2004-lab
- LinkedIn: https://www.linkedin.com/in/ayush-joshi-287b37215/

---

## 📜 License

This project is intended for educational and portfolio demonstration purposes. Add a license file if you intend to distribute it under a specific open-source license.

---

*Built to explore intelligent LLM orchestration, model selection, response quality evaluation, and cost-aware AI infrastructure.*

import sqlite3

from app.analytics.cost_tracker import calculate_cost

DATABASE_PATH = "llm_router.db"

DEMO_REQUESTS = [
    ("simple", "What is an API?", 8, 32, 118, 97),
    ("simple", "Give me three ways to stay focused while studying.", 12, 42, 135, 96),
    ("simple", "Explain the difference between weather and climate.", 10, 39, 124, 98),
    ("simple", "What does HTTP 404 mean?", 7, 28, 109, 97),
    ("simple", "Suggest a simple healthy breakfast.", 8, 35, 121, 95),
    ("simple", "Summarize what a database index does.", 9, 37, 130, 96),
    ("medium", "Compare lists and tuples in Python, with examples.", 14, 86, 265, 96),
    ("medium", "Write a short email asking to reschedule a meeting.", 13, 61, 224, 98),
    ("medium", "Describe how a REST API handles a request.", 12, 73, 251, 95),
    ("medium", "Give me a weekly study plan for learning SQL.", 13, 78, 270, 97),
    ("medium", "Explain the main steps in a basic data cleaning workflow.", 15, 92, 296, 96),
    ("medium", "Show a Python function that removes duplicates while preserving order.", 16, 70, 280, 94),
    ("complex", "Compare caching strategies for a read-heavy web application.", 19, 142, 498, 95),
    ("complex", "Outline a fault-tolerant design for a small service that calls two APIs.", 21, 158, 552, 96),
    ("complex", "Analyze the tradeoffs between SQLite and PostgreSQL for a growing app.", 20, 149, 531, 94),
    ("complex", "Design an evaluation plan for comparing model quality, latency, and cost.", 22, 171, 585, 97),
    ("complex", "Explain how to make a data pipeline reliable when inputs can be incomplete.", 23, 164, 568, 95),
]

MOCK_MODELS = {
    "simple": "mock-small-v1",
    "medium": "mock-medium-v1",
    "complex": "mock-large-v1",
}

DEMO_FALLBACKS = {
    8: "mock-large-v1",
    14: "mock-large-v1",
}


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS request_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            request_id TEXT,
            prompt TEXT,
            complexity TEXT,
            initial_model TEXT,
            final_model TEXT,
            prompt_tokens INTEGER,
            completion_tokens INTEGER,
            total_tokens INTEGER,
            latency_ms REAL,
            estimated_cost REAL,
            fallback_used BOOLEAN,
            quality_score INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def ensure_demo_requests(target_count: int = 17):
    """Keep mock-mode dashboards populated with labeled sample traffic."""
    connection = get_connection()
    existing_count = connection.execute(
        "SELECT COUNT(*) FROM request_logs"
    ).fetchone()[0]

    if existing_count >= target_count:
        connection.close()
        return

    existing_ids = {
        row[0]
        for row in connection.execute(
            "SELECT request_id FROM request_logs"
        ).fetchall()
    }

    for index, (complexity, prompt, prompt_tokens, completion_tokens,
                latency_ms, quality_score) in enumerate(DEMO_REQUESTS, start=1):
        if existing_count >= target_count:
            break

        request_id = f"demo-seed-{index:02d}"
        if request_id in existing_ids:
            continue

        initial_model = MOCK_MODELS[complexity]
        final_model = DEMO_FALLBACKS.get(index, initial_model)
        estimated_cost = calculate_cost(
            final_model,
            prompt_tokens,
            completion_tokens
        )

        connection.execute("""
            INSERT INTO request_logs (
                request_id, prompt, complexity,
                initial_model, final_model,
                prompt_tokens, completion_tokens,
                total_tokens, latency_ms,
                estimated_cost, fallback_used,
                quality_score
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            request_id,
            f"[Demo sample] {prompt}",
            complexity,
            initial_model,
            final_model,
            prompt_tokens,
            completion_tokens,
            prompt_tokens + completion_tokens,
            latency_ms,
            estimated_cost,
            final_model != initial_model,
            quality_score
        ))
        existing_count += 1
        existing_ids.add(request_id)

    connection.commit()
    connection.close()


def save_request(data: dict):
    connection = get_connection()

    connection.execute("""
        INSERT INTO request_logs (
            request_id, prompt, complexity,
            initial_model, final_model,
            prompt_tokens, completion_tokens,
            total_tokens, latency_ms,
            estimated_cost, fallback_used,
            quality_score
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["request_id"],
        data["prompt"],
        data["complexity"],
        data["initial_model"],
        data["final_model"],
        data["prompt_tokens"],
        data["completion_tokens"],
        data["total_tokens"],
        data["latency_ms"],
        data["estimated_cost"],
        data["fallback_used"],
        data["quality_score"]
    ))

    connection.commit()
    connection.close()


def get_all_requests():
    connection = get_connection()

    rows = connection.execute("""
        SELECT * FROM request_logs
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return [dict(row) for row in rows]

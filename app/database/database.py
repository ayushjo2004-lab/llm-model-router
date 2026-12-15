
import sqlite3

DATABASE_PATH = "llm_router.db"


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

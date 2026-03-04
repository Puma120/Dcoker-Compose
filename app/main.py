import os
from time import sleep

import psycopg2
import redis
from flask import Flask, jsonify, request

app = Flask(__name__)

DB_URL = os.environ.get("DATABASE_URL")
CACHE_HOST = os.environ.get("REDIS_HOST", "redis")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_db():
    return psycopg2.connect(DB_URL)


def get_cache():
    return redis.Redis(host=CACHE_HOST, port=6379, decode_responses=True)


def setup_db(retries: int = 15) -> None:
    for _ in range(retries):
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id   SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL
                );
                """
            )
            conn.commit()
            cur.close()
            conn.close()
            return
        except Exception:
            sleep(1)
    raise RuntimeError("Database did not become available in time.")


def record_visit() -> None:
    try:
        get_cache().incr("visit_count")
    except Exception:
        pass  


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/", methods=["GET"])
def index():
    record_visit()
    return jsonify({
        "message": "API running — Python + Postgres + Redis on Docker Compose",
        "endpoints": {
            "GET  /health": "Service health check",
            "GET  /visits": "Total visit count",
            "GET  /users": "List all users",
            "POST /users": "Register a user  {\"name\": \"Alice\"}",
        },
    })


@app.route("/health", methods=["GET"])
def health_check():
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT NOW();")
        db_time = str(cur.fetchone()[0])
        cur.close()
        conn.close()

        pong = get_cache().ping()
        return jsonify({"status": "ok", "db_time": db_time, "redis": pong})
    except Exception as exc:
        return jsonify({"status": "error", "detail": str(exc)}), 500


@app.route("/users", methods=["GET", "POST"])
def handle_users():
    try:
        conn = get_db()
        cur = conn.cursor()

        if request.method == "POST":
            body = request.get_json(silent=True) or {}
            name = body.get("name", "").strip()
            if not name:
                return jsonify({"error": "Field 'name' is required."}), 400

            cur.execute(
                "INSERT INTO users (name) VALUES (%s) RETURNING id;", (name,)
            )
            new_id = cur.fetchone()[0]
            conn.commit()
            cur.close()
            conn.close()
            record_visit()
            return jsonify({"id": new_id, "name": name}), 201

        # GET
        cur.execute("SELECT id, name FROM users ORDER BY id;")
        rows = [{"id": r[0], "name": r[1]} for r in cur.fetchall()]
        cur.close()
        conn.close()
        record_visit()
        return jsonify({"users": rows, "total": len(rows)})

    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/visits", methods=["GET"])
def visit_count():
    try:
        raw = get_cache().get("visit_count") or 0
        return jsonify({"visits": int(raw)})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    setup_db()
    app.run(host="0.0.0.0", port=8000, debug=False)

if __name__ == "__main__":
    wait_for_db()
    app.run(host = "0.0.0.0", port = 8000)
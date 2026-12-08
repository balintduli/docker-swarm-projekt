from flask import Flask, request, jsonify
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
import os
import time

app = Flask(__name__)


def load_db_password():
    password_file = os.getenv("DB_PASSWORD_FILE")
    if password_file and os.path.exists(password_file):
        with open(password_file, "r", encoding="utf-8") as f:
            return f.read().strip()

    env_password = os.getenv("DB_PASSWORD")
    if env_password:
        return env_password.strip()

    raise RuntimeError("Hianyzik az adatbazis jelszo (DB_PASSWORD_FILE vagy DB_PASSWORD).")


# Adatbázis beállítások
DB_HOST = os.getenv("DB_HOST", "database")
DB_NAME = os.getenv("DB_NAME", "tasksdb")
DB_USER = os.getenv("DB_USER", "admin")
DB_PASSWORD = load_db_password()


# Adatbázis kapcsolat kezelése
@contextmanager
def get_db_connection():
    conn = psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        connect_timeout=5
    )
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


# Adatbázis inicializálása
def init_db():
    for attempt in range(30):
        try:
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        CREATE TABLE IF NOT EXISTS tasks (
                            id SERIAL PRIMARY KEY,
                            title VARCHAR(255) NOT NULL,
                            completed BOOLEAN NOT NULL DEFAULT FALSE
                        )
                    """)

            print("Adatbazis sikeresen inicializalva!")
            return

        except psycopg2.OperationalError:
            print("Varakozas az adatbazisra...")
            time.sleep(2)

    raise RuntimeError("Nem sikerult kapcsolodni az adatbazishoz.")


# Healthcheck
@app.route("/health")
def health():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")

        return jsonify({"status": "ok", "database": "connected"}), 200

    except psycopg2.Error:
        return jsonify({"status": "error", "database": "disconnected"}), 503


# Feladatok lekerdezese
@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    with get_db_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("""
                SELECT id, title, completed
                FROM tasks
                ORDER BY id
            """)
            tasks = cur.fetchall()

    return jsonify([dict(task) for task in tasks])


# Uj feladat hozzaadasa
@app.route("/api/tasks", methods=["POST"])
def add_task():
    data = request.get_json(silent=True) or {}
    title = data.get("title")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "A feladat neve kotelezo!"}), 400

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO tasks (title)
                VALUES (%s)
                RETURNING id
                """,
                (title.strip(),)
            )
            task_id = cur.fetchone()[0]

    return jsonify({
        "id": task_id,
        "title": title.strip(),
        "completed": False
    }), 201


# Feladat teljesitettse tetele
@app.route("/api/tasks/<int:task_id>", methods=["PATCH"])
def update_task(task_id):
    data = request.get_json(silent=True) or {}

    if not isinstance(data.get("completed"), bool):
        return jsonify({"error": "Ervenytelen completed ertek!"}), 400

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE tasks
                SET completed = %s
                WHERE id = %s
                RETURNING id, title, completed
                """,
                (data["completed"], task_id)
            )
            task = cur.fetchone()

    if task is None:
        return jsonify({"error": "A feladat nem talalhato!"}), 404

    return jsonify({
        "id": task[0],
        "title": task[1],
        "completed": task[2]
    })


# Feladat torlese
@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM tasks WHERE id = %s RETURNING id",
                (task_id,)
            )
            deleted = cur.fetchone()

    if deleted is None:
        return jsonify({"error": "A feladat nem talalhato!"}), 404

    return jsonify({"message": "Feladat torolve!"})


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
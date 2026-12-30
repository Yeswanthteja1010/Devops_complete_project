import logging
import os
from database import get_db_connection
from flask import Flask, jsonify, request

app = Flask(__name__)

APP_ENV = os.getenv("APP_ENV", "development")
APP_PORT = int(os.getenv("APP_PORT", "5000"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s"
)

logger = logging.getLogger(__name__)

@app.errorhandler(500)
def internal_server_error(error):
    logger.exception("Unexpected application error")

    return jsonify({
        "error": "Internal server error"
    }), 500


# Health check endpoint
@app.route("/health", methods=["GET"])
def health():
    logger.info("Health endpoint called")

    return jsonify({
        "status": "healthy",
        "application": "Task Manager API",
        "environment": APP_ENV
    }), 200


@app.route("/tasks", methods=["GET"])
def get_tasks():
    conn = get_db_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, title, completed
                FROM tasks
                ORDER BY id;
            """)

            rows = cur.fetchall()

            tasks = [
                {
                    "id": row[0],
                    "title": row[1],
                    "completed": row[2]
                }
                for row in rows
            ]

        return jsonify(tasks), 200

    finally:
        conn.close()



# Create a new task
@app.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A valid JSON object is required"}), 400

    if not isinstance(data.get("title"), str) or not data["title"].strip():
        logger.warning("Task creation rejected: invalid title")
        return jsonify({"error": "A valid task title is required"}), 400

    conn = get_db_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO tasks (title)
                VALUES (%s)
                RETURNING id, title, completed;
            """, (data["title"].strip(),))

            row = cur.fetchone()
            conn.commit()

            new_task = {
                "id": row[0],
                "title": row[1],
                "completed": row[2]
            }

        logger.info("Task created successfully: task_id=%s", new_task["id"])

        return jsonify(new_task), 201

    finally:
        conn.close()


# Update an existing task
@app.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "A valid JSON object is required"}), 400

    updates = []
    values = []

    if "title" in data:
        if not isinstance(data["title"], str) or not data["title"].strip():
            return jsonify({"error": "Invalid title"}), 400

        updates.append("title = %s")
        values.append(data["title"].strip())

    if "completed" in data:
        if not isinstance(data["completed"], bool):
            return jsonify({"error": "Completed must be true or false"}), 400

        updates.append("completed = %s")
        values.append(data["completed"])

    conn = get_db_connection()

    try:
        with conn.cursor() as cur:

            if updates:
                values.append(task_id)

                query = f"""
                    UPDATE tasks
                    SET {", ".join(updates)}
                    WHERE id = %s
                    RETURNING id, title, completed;
                """

                cur.execute(query, values)
                row = cur.fetchone()
                conn.commit()

            else:
                cur.execute("""
                    SELECT id, title, completed
                    FROM tasks
                    WHERE id = %s;
                """, (task_id,))

                row = cur.fetchone()

            if row is None:
                return jsonify({"error": "Task not found"}), 404

            updated_task = {
                "id": row[0],
                "title": row[1],
                "completed": row[2]
            }

        return jsonify(updated_task), 200

    finally:
        conn.close()


# Delete a task
@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    conn = get_db_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                DELETE FROM tasks
                WHERE id = %s
                RETURNING id;
            """, (task_id,))

            row = cur.fetchone()
            conn.commit()

            if row is None:
                return jsonify({"error": "Task not found"}), 404

        logger.info("Task deleted successfully: task_id=%s", task_id)

        return jsonify({"message": "Task deleted"}), 200

    finally:
        conn.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=APP_PORT, debug=False)


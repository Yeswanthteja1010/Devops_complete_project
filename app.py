import logging
import os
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

# Temporary in-memory task storage
tasks = [
    {"id": 1, "title": "Learn Linux", "completed": False},
    {"id": 2, "title": "Learn Docker", "completed": False}
]

# Health check endpoint
@app.route("/health", methods=["GET"])
def health():
    logger.info("Health endpoint called")

    return jsonify({
        "status": "healthy",
        "application": "Task Manager API",
        "environment": APP_ENV
    }), 200


# Get all tasks
@app.route("/tasks", methods=["GET"])
def get_tasks():
    return jsonify(tasks), 200


# Create a new task
@app.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json(silent=True) or {}

    if not isinstance(data.get("title"), str) or not data["title"].strip():
        logger.warning("Task creation rejected: invalid title")
        return jsonify({"error": "A valid task title is required"}), 400

    new_task = {
        "id": max((task["id"] for task in tasks), default=0) + 1,
        "title": data["title"].strip(),
        "completed": False
    }

    tasks.append(new_task)
    logger.info("Task created successfully: task_id=%s", new_task["id"])
    return jsonify(new_task), 201


# Update an existing task
@app.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json(silent=True) or {}

    for task in tasks:
        if task["id"] == task_id:
            if "title" in data:
                if not isinstance(data["title"], str) or not data["title"].strip():
                    return jsonify({"error": "Invalid title"}), 400
                task["title"] = data["title"].strip()

            if "completed" in data:
                if not isinstance(data["completed"], bool):
                    return jsonify({"error": "Completed must be true or false"}), 400
                task["completed"] = data["completed"]

            return jsonify(task), 200

    return jsonify({"error": "Task not found"}), 404


# Delete a task
@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    for task in tasks:
        if task["id"] == task_id:
            tasks.remove(task)
            return jsonify({"message": "Task deleted"}), 200

    return jsonify({"error": "Task not found"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=APP_PORT, debug=False)

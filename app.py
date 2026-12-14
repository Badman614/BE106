import sqlite3
from pathlib import Path

from flask import Flask, jsonify, request


DATABASE = Path(__file__).with_name("be106.db")


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(DATABASE=DATABASE)

    if test_config:
        app.config.update(test_config)

    def get_db():
        connection = sqlite3.connect(app.config["DATABASE"])
        connection.row_factory = sqlite3.Row
        return connection

    def init_db():
        with get_db() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0
                )
                """
            )

    init_db()

    def task_to_dict(row):
        return {
            "id": row["id"],
            "title": row["title"],
            "completed": bool(row["completed"]),
        }

    @app.get("/api/health")
    def health():
        return jsonify(status="ok"), 200

    @app.get("/api/tasks")
    def list_tasks():
        with get_db() as connection:
            rows = connection.execute(
                "SELECT id, title, completed FROM tasks ORDER BY id"
            ).fetchall()
        return jsonify([task_to_dict(row) for row in rows]), 200

    @app.post("/api/tasks")
    def create_task():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="Request body must be a JSON object"), 400

        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            return jsonify(error="Title is required"), 400

        completed = data.get("completed", False)
        if not isinstance(completed, bool):
            return jsonify(error="Completed must be a boolean"), 400

        with get_db() as connection:
            cursor = connection.execute(
                "INSERT INTO tasks (title, completed) VALUES (?, ?)",
                (title.strip(), completed),
            )
            row = connection.execute(
                "SELECT id, title, completed FROM tasks WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()
        return jsonify(task_to_dict(row)), 201

    @app.get("/api/tasks/<int:task_id>")
    def get_task(task_id):
        with get_db() as connection:
            row = connection.execute(
                "SELECT id, title, completed FROM tasks WHERE id = ?",
                (task_id,),
            ).fetchone()
        if row is None:
            return jsonify(error="Task not found"), 404
        return jsonify(task_to_dict(row)), 200

    @app.put("/api/tasks/<int:task_id>")
    def update_task(task_id):
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify(error="Request body must be a JSON object"), 400

        with get_db() as connection:
            row = connection.execute(
                "SELECT id, title, completed FROM tasks WHERE id = ?",
                (task_id,),
            ).fetchone()
            if row is None:
                return jsonify(error="Task not found"), 404

            title = data.get("title", row["title"])
            completed = data.get("completed", bool(row["completed"]))
            if not isinstance(title, str) or not title.strip():
                return jsonify(error="Title is required"), 400
            if not isinstance(completed, bool):
                return jsonify(error="Completed must be a boolean"), 400

            connection.execute(
                "UPDATE tasks SET title = ?, completed = ? WHERE id = ?",
                (title.strip(), completed, task_id),
            )
            updated = connection.execute(
                "SELECT id, title, completed FROM tasks WHERE id = ?",
                (task_id,),
            ).fetchone()
        return jsonify(task_to_dict(updated)), 200

    @app.delete("/api/tasks/<int:task_id>")
    def delete_task(task_id):
        with get_db() as connection:
            cursor = connection.execute(
                "DELETE FROM tasks WHERE id = ?",
                (task_id,),
            )
        if cursor.rowcount == 0:
            return jsonify(error="Task not found"), 404
        return "", 204

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)

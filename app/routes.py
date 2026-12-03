from flask import Blueprint, current_app, jsonify, request
from . import db

bp = Blueprint("api", __name__)

MAX_TITLE = 200


def _conn():
    return db.connect(current_app.config["DB_PATH"])


@bp.get("/healthz")
def healthz():
    """Процесс жив (для liveness-проверки)."""
    return jsonify(status="ok")


@bp.get("/readyz")
def readyz():
    """Приложение готово принимать трафик: база отвечает."""
    try:
        with _conn() as conn:
            conn.execute("SELECT 1")
    except Exception:
        return jsonify(status="db unavailable"), 503
    return jsonify(status="ready")


@bp.get("/version")
def version():
    return jsonify(version=current_app.config["APP_VERSION"])


@bp.get("/tasks")
def list_tasks():
    with _conn() as conn:
        rows = conn.execute("SELECT * FROM tasks ORDER BY id").fetchall()
    return jsonify([db.row_to_dict(r) for r in rows])


@bp.post("/tasks")
def create_task():
    data = request.get_json(silent=True) or {}
    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        return jsonify(error="title is required"), 400
    title = title.strip()
    if len(title) > MAX_TITLE:
        return jsonify(error=f"title longer than {MAX_TITLE}"), 400
    with _conn() as conn:
        cur = conn.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (cur.lastrowid,)).fetchone()
    return jsonify(db.row_to_dict(row)), 201


@bp.get("/tasks/<int:task_id>")
def get_task(task_id: int):
    with _conn() as conn:
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if row is None:
        return jsonify(error="not found"), 404
    return jsonify(db.row_to_dict(row))


@bp.patch("/tasks/<int:task_id>")
def update_task(task_id: int):
    data = request.get_json(silent=True) or {}
    if "done" not in data or not isinstance(data["done"], bool):
        return jsonify(error="done (bool) is required"), 400
    with _conn() as conn:
        cur = conn.execute("UPDATE tasks SET done = ? WHERE id = ?", (int(data["done"]), task_id))
        if cur.rowcount == 0:
            return jsonify(error="not found"), 404
        row = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    return jsonify(db.row_to_dict(row))


@bp.delete("/tasks/<int:task_id>")
def delete_task(task_id: int):
    with _conn() as conn:
        cur = conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    if cur.rowcount == 0:
        return jsonify(error="not found"), 404
    return "", 204


@bp.get("/cd-test")
def cd_test():
    return jsonify(
        status="ok",
        message="Argo CD automatic deployment works!",
        release="cd-test-v2",
    )

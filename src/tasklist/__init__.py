"""TaskList: локальное приложение для списка задач."""
from pathlib import Path

from flask import abort, Flask, redirect, render_template, request, url_for

from . import db as storage


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(DATABASE=Path(__file__).resolve().parents[2] / "data" / "tasklist.db")
    if test_config is not None:
        app.config.update(test_config)

    app.teardown_appcontext(storage.close_db)
    with app.app_context():
        storage.init_db()

    @app.get("/")
    def index():
        return render_template("index.html", tasks=storage.list_tasks(), error=None, title="")

    @app.post("/tasks")
    def create_task():
        title = request.form.get("title", "").strip()
        if not 1 <= len(title) <= 120:
            return render_template(
                "index.html", tasks=storage.list_tasks(),
                error="Введите название от 1 до 120 символов.", title=title,
            ), 400
        storage.add_task(title)
        return redirect(url_for("index"), code=303)

    @app.post("/tasks/<int:task_id>/status")
    def toggle_status(task_id):
        if not storage.toggle_task(task_id):
            abort(404)
        return redirect(url_for("index"), code=303)

    @app.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
    def edit_task(task_id):
        task = storage.get_task(task_id)
        if task is None:
            abort(404)
        title = task["title"]
        if request.method == "POST":
            title = request.form.get("title", "").strip()
            if not 1 <= len(title) <= 120:
                return render_template("edit.html", task=task, title=title,
                                       error="Введите название от 1 до 120 символов."), 400
            if not storage.rename_task(task_id, title):
                abort(404)
            return redirect(url_for("index"), code=303)
        return render_template("edit.html", task=task, title=title, error=None)

    return app

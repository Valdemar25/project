"""SQLite: создание схемы, чтение и добавление задач."""
import sqlite3
from pathlib import Path

from flask import current_app, g


def get_db():
    if "db" not in g:
        path = Path(current_app.config["DATABASE"])
        path.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(path)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db():
    connection = get_db()
    connection.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL CHECK(length(trim(title)) BETWEEN 1 AND 120),
            status TEXT NOT NULL DEFAULT 'active'
                CHECK(status IN ('active', 'done')),
            priority TEXT NOT NULL DEFAULT 'normal'
                CHECK(priority IN ('low', 'normal', 'high')),
            due_date TEXT
        )
    """)
    connection.commit()


def list_tasks():
    return get_db().execute(
        "SELECT id, title, status, priority, due_date FROM tasks ORDER BY id DESC"
    ).fetchall()


def add_task(title):
    connection = get_db()
    connection.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
    connection.commit()



def toggle_task(task_id):
    connection = get_db()
    result = connection.execute(
        "UPDATE tasks SET status = CASE status WHEN 'active' THEN 'done' ELSE 'active' END WHERE id = ?",
        (task_id,),
    )
    connection.commit()
    return result.rowcount == 1



def get_task(task_id):
    return get_db().execute(
        "SELECT id, title, status, priority, due_date FROM tasks WHERE id = ?", (task_id,)
    ).fetchone()


def rename_task(task_id, title):
    connection = get_db()
    result = connection.execute("UPDATE tasks SET title = ? WHERE id = ?", (title, task_id))
    connection.commit()
    return result.rowcount == 1

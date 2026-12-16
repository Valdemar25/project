import sqlite3

import pytest

from tasklist import create_app


@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "DATABASE": tmp_path / "test.db"})


def test_empty_list(app):
    response = app.test_client().get("/")
    assert response.status_code == 200
    assert "Задач пока нет" in response.get_data(as_text=True)


def test_create_and_view(app):
    client = app.test_client()
    response = client.post("/tasks", data={"title": "  Подготовить отчёт  "}, follow_redirects=True)
    assert response.status_code == 200
    assert "Подготовить отчёт" in response.get_data(as_text=True)
    with sqlite3.connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT title, status, priority, due_date FROM tasks").fetchall() == [
            ("Подготовить отчёт", "active", "normal", None)
        ]


@pytest.mark.parametrize("title", ["", "   ", "a" * 121])
def test_invalid_title(app, title):
    response = app.test_client().post("/tasks", data={"title": title})
    assert response.status_code == 400
    assert "Введите название" in response.get_data(as_text=True)
    with sqlite3.connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT COUNT(*) FROM tasks").fetchone() == (0,)


def test_persistence(app):
    app.test_client().post("/tasks", data={"title": "Сохранённая задача"})
    reopened = create_app({"TESTING": True, "DATABASE": app.config["DATABASE"]})
    assert "Сохранённая задача" in reopened.test_client().get("/").get_data(as_text=True)


def test_multiple_tasks_and_escaping(app):
    client = app.test_client()
    client.post("/tasks", data={"title": "Первая задача"})
    value = "<script>alert('test')</script>"
    client.post("/tasks", data={"title": value})
    html = client.get("/").get_data(as_text=True)
    assert "Первая задача" in html
    assert "&lt;script&gt;" in html
    assert value not in html
    with sqlite3.connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT COUNT(*) FROM tasks").fetchone() == (2,)


def test_quoted_title(app):
    response = app.test_client().post("/tasks", data={"title": "Задача 'пример'"})
    assert response.status_code == 303
    with sqlite3.connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT title FROM tasks").fetchone() == ("Задача 'пример'",)



def test_toggle_status_and_persistence(app):
    client = app.test_client()
    client.post("/tasks", data={"title": "Проверить статус"})
    client.post("/tasks", data={"title": "Другая задача"})
    assert client.post("/tasks/1/status").status_code == 303
    with sqlite3.connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT status FROM tasks ORDER BY id").fetchall() == [("done",), ("active",)]
    reopened = create_app({"TESTING": True, "DATABASE": app.config["DATABASE"]})
    assert "Выполнена" in reopened.test_client().get("/").get_data(as_text=True)
    assert client.post("/tasks/1/status").status_code == 303
    with sqlite3.connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT status FROM tasks WHERE id=1").fetchone() == ("active",)


def test_toggle_unknown_task(app):
    assert app.test_client().post("/tasks/999/status").status_code == 404



def test_edit_and_persistence(app):
    client = app.test_client()
    client.post("/tasks", data={"title": "Старое название"})
    client.post("/tasks/1/status")
    assert "Старое название" in client.get("/tasks/1/edit").get_data(as_text=True)
    assert client.post("/tasks/1/edit", data={"title": "  Новое название  "}).status_code == 303
    reopened = create_app({"TESTING": True, "DATABASE": app.config["DATABASE"]})
    assert "Новое название" in reopened.test_client().get("/").get_data(as_text=True)
    with sqlite3.connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT title, status FROM tasks").fetchall() == [("Новое название", "done")]


@pytest.mark.parametrize("title", ["", "   ", "a" * 121])
def test_edit_invalid_title(app, title):
    client = app.test_client()
    client.post("/tasks", data={"title": "Исходное название"})
    assert client.post("/tasks/1/edit", data={"title": title}).status_code == 400
    with sqlite3.connect(app.config["DATABASE"]) as db:
        assert db.execute("SELECT title FROM tasks").fetchone() == ("Исходное название",)


def test_edit_unknown_task(app):
    client = app.test_client()
    assert client.get("/tasks/999/edit").status_code == 404
    assert client.post("/tasks/999/edit", data={"title": "Название"}).status_code == 404

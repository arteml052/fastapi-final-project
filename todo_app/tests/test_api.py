from fastapi.testclient import TestClient

from main import app


def test_todo_crud_and_persistence(monkeypatch, tmp_path):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "todo.db"))

    with TestClient(app) as client:
        created = client.post(
            "/items",
            json={"title": "Finish FastAPI homework", "description": "Before the deadline"},
        )
        assert created.status_code == 201
        item_id = created.json()["id"]

        assert client.get("/items").json()[0]["title"] == "Finish FastAPI homework"
        updated = client.put(f"/items/{item_id}", json={"completed": True})
        assert updated.status_code == 200
        assert updated.json()["completed"] is True

    # A fresh application lifespan uses the same SQLite file: the task remains.
    with TestClient(app) as restarted_client:
        assert restarted_client.get(f"/items/{item_id}").status_code == 200
        deleted = restarted_client.delete(f"/items/{item_id}")
        assert deleted.status_code == 204
        assert restarted_client.get(f"/items/{item_id}").status_code == 404

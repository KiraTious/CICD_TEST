import pytest


def test_empty_list(client):
    assert client.get("/tasks").get_json() == []


def test_create_and_get(client):
    resp = client.post("/tasks", json={"title": "  купить молоко "})
    assert resp.status_code == 201
    created = resp.get_json()
    assert created["title"] == "купить молоко"
    assert created["done"] is False

    got = client.get(f"/tasks/{created['id']}")
    assert got.status_code == 200
    assert got.get_json() == created


@pytest.mark.parametrize("payload", [{}, {"title": ""}, {"title": "   "}, {"title": 5}, {"title": "x" * 201}])
def test_create_invalid(client, payload):
    assert client.post("/tasks", json=payload).status_code == 400


def test_create_without_json(client):
    assert client.post("/tasks", data="not json").status_code == 400


def test_mark_done(client):
    task_id = client.post("/tasks", json={"title": "a"}).get_json()["id"]
    resp = client.patch(f"/tasks/{task_id}", json={"done": True})
    assert resp.status_code == 200
    assert resp.get_json()["done"] is True


def test_patch_invalid_and_missing(client):
    task_id = client.post("/tasks", json={"title": "a"}).get_json()["id"]
    assert client.patch(f"/tasks/{task_id}", json={"done": "yes"}).status_code == 400
    assert client.patch("/tasks/999", json={"done": True}).status_code == 404


def test_delete(client):
    task_id = client.post("/tasks", json={"title": "a"}).get_json()["id"]
    assert client.delete(f"/tasks/{task_id}").status_code == 204
    assert client.get(f"/tasks/{task_id}").status_code == 404
    assert client.delete(f"/tasks/{task_id}").status_code == 404


def test_list_order(client):
    for t in ("a", "b", "c"):
        client.post("/tasks", json={"title": t})
    assert [t["title"] for t in client.get("/tasks").get_json()] == ["a", "b", "c"]

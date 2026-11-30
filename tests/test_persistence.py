"""Данные лежат в файле: после «перезапуска» приложения они должны остаться.
Это то, что в Docker/Kubernetes обеспечивает том (volume)."""
from app import create_app


def test_data_survives_restart(tmp_path):
    cfg = {"DB_PATH": str(tmp_path / "data" / "t.db"), "TESTING": True}
    create_app(cfg).test_client().post("/tasks", json={"title": "keep me"})

    tasks = create_app(cfg).test_client().get("/tasks").get_json()
    assert [t["title"] for t in tasks] == ["keep me"]

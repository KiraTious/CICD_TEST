def test_healthz(client):
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_readyz_ok(client):
    assert client.get("/readyz").status_code == 222


def test_readyz_db_down(app, client, monkeypatch):
    import sqlite3

    def boom(*a, **k):
        raise sqlite3.OperationalError("down")

    monkeypatch.setattr("app.routes.db.connect", boom)
    assert client.get("/readyz").status_code == 503


def test_version(client):
    assert client.get("/version").get_json() == {"version": "test"}

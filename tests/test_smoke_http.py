"""Смоук-тест против РАБОТАЮЩЕГО приложения (контейнер, стенд, прод).
Обычный pytest его пропускает; в пайплайне запускай так:
    SMOKE_URL=http://localhost:8000 pytest -m smoke
"""
import os

import pytest
import requests

pytestmark = pytest.mark.smoke
URL = os.environ.get("SMOKE_URL")


@pytest.mark.skipif(not URL, reason="SMOKE_URL не задан")
def test_service_is_up():
    assert requests.get(f"{URL}/readyz", timeout=5).status_code == 200


@pytest.mark.skipif(not URL, reason="SMOKE_URL не задан")
def test_create_task_roundtrip():
    created = requests.post(f"{URL}/tasks", json={"title": "smoke"}, timeout=5).json()
    got = requests.get(f"{URL}/tasks/{created['id']}", timeout=5).json()
    assert got["title"] == "smoke"
    requests.delete(f"{URL}/tasks/{created['id']}", timeout=5)


@pytest.mark.skipif(not URL, reason="SMOKE_URL не задан")
def test_expected_version():
    expected = os.environ.get("EXPECTED_VERSION")
    if not expected:
        pytest.skip("EXPECTED_VERSION не задан")
    assert requests.get(f"{URL}/version", timeout=5).json()["version"] == expected

import os

from fastapi.testclient import TestClient

os.environ["API_KEY"] = "test-secret"

from api.main import app
from api.routers.matkul import DATA

client = TestClient(app)


def setup_function() -> None:
    DATA[:] = [
        {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
        {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
        {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
        {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
    ]


def test_list_filters_by_sks_and_caps_default_at_six() -> None:
    assert len(client.get("/matkul").json()) == 4
    assert len(client.get("/matkul", params={"sks": 3}).json()) == 3
    assert client.get("/matkul", params={"batas": 1}).status_code == 200


def test_detail_returns_404_for_unknown_code() -> None:
    assert client.get("/matkul/IF25-99999").status_code == 404


def test_create_validation_conflict_and_authentication() -> None:
    payload = {"kode": "IF25-22050", "nama": "Pemrograman Web", "sks": 4}
    assert client.post("/matkul", json=payload).status_code == 401
    headers = {"X-Kunci": "test-secret"}
    assert client.post("/matkul", json={**payload, "sks": 9}, headers=headers).status_code == 422
    assert client.post("/matkul", json=payload, headers=headers).status_code == 201
    assert client.post("/matkul", json=payload, headers=headers).status_code == 409


def test_update_delete_and_missing_resource() -> None:
    headers = {"X-Kunci": "test-secret"}
    payload = {"kode": "IF25-22014", "nama": "Aplikasi Web Lanjut", "sks": 4}
    assert client.put("/matkul/IF25-22014", json=payload, headers=headers).status_code == 200
    assert client.delete("/matkul/IF25-22014", headers=headers).status_code == 204
    assert client.delete("/matkul/IF25-22014", headers=headers).status_code == 404

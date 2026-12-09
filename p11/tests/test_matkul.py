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
    DATA.extend(
        [
            {"kode": "IF25-22020", "nama": "Pemrograman Web", "sks": 3},
            {"kode": "IF25-22021", "nama": "Rekayasa Perangkat Lunak", "sks": 4},
            {"kode": "IF25-22022", "nama": "Interaksi Manusia Komputer", "sks": 3},
        ]
    )
    assert len(client.get("/matkul").json()) == 6
    assert len(client.get("/matkul", params={"sks": 3}).json()) == 5
    assert client.get("/matkul", params={"batas": 1}).status_code == 200


def test_home_greeting_and_cors() -> None:
    assert client.get("/").json() == {"pesan": "API KRS berjalan"}
    assert client.get("/halo/Dhani").json() == {"pesan": "Halo, Dhani!"}
    response = client.get("/matkul", headers={"Origin": "http://localhost:3000"})
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_invalid_query_and_bodies_return_422() -> None:
    query_response = client.get("/matkul", params={"sks": "tiga"})
    assert query_response.status_code == 422
    assert query_response.json()["detail"][0]["loc"] == ["query", "sks"]

    invalid_payloads = [
        ({"kode": "IFX-12345", "nama": "Pemrograman Web", "sks": 3}, "kode"),
        ({"kode": "IF25-22050", "nama": "", "sks": 3}, "nama"),
        ({"kode": "IF25-22050", "nama": "Pemrograman Web", "sks": 0}, "sks"),
        ({"kode": "IF25-22050", "nama": "Pemrograman Web", "sks": 7}, "sks"),
    ]
    for payload, field in invalid_payloads:
        response = client.post(
            "/matkul", json=payload, headers={"X-Kunci": "test-secret"}
        )
        assert response.status_code == 422
        assert response.json()["detail"][0]["loc"] == ["body", field]
        assert response.json()["detail"][0]["msg"]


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

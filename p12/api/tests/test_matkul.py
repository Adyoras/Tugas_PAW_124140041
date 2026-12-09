import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Matkul

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSession = sessionmaker(bind=engine, autoflush=False)


@pytest.fixture(autouse=True)
def database():
    Base.metadata.create_all(engine)
    with TestSession() as session:
        session.add(Matkul(kode="IF25-22014", nama="Pengembangan Aplikasi Web", sks=3))
        session.commit()

    def override_get_db():
        with TestSession() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)


def test_list_and_filter():
    client = TestClient(app)
    assert len(client.get("/matkul").json()) == 1
    assert client.get("/matkul?sks=2").json() == []


def test_create_validation_and_duplicate_conflict():
    client = TestClient(app)
    payload = {"kode": "IF25-22050", "nama": "Pemrograman Web", "sks": 4}
    response = client.post("/matkul", json=payload)
    assert response.status_code == 201
    assert response.json()["id"] == 2
    assert client.post("/matkul", json=payload).status_code == 409
    assert client.post("/matkul", json={**payload, "sks": 9}).status_code == 422


def test_update_and_delete_matkul_return_404_when_missing():
    client = TestClient(app)
    payload = {"kode": "IF25-22014", "nama": "Aplikasi Web Lanjut", "sks": 4}
    response = client.put("/matkul/IF25-22014", json=payload)
    assert response.status_code == 200
    assert response.json()["nama"] == "Aplikasi Web Lanjut"
    assert client.put("/matkul/IF25-99999", json=payload).status_code == 404
    assert client.delete("/matkul/IF25-22014").status_code == 204
    assert client.delete("/matkul/IF25-22014").status_code == 404


def test_pos_category_and_item_crud():
    client = TestClient(app)
    category_response = client.post("/categories", json={"nama": "Minuman"})
    assert category_response.status_code == 201
    category_id = category_response.json()["id"]
    assert len(client.get("/categories").json()) == 1

    payload = {
        "kode": "ODA-001",
        "nama": "Es Kopi Susu",
        "kategori_id": category_id,
        "harga": "18000.00",
        "stok": 12,
        "deskripsi": "Kopi susu dingin",
    }
    created = client.post("/items", json=payload)
    assert created.status_code == 201
    item_id = created.json()["id"]
    assert client.get("/items").status_code == 200
    assert client.get(f"/items/{item_id}").json()["kode"] == "ODA-001"

    updated_payload = {**payload, "nama": "Es Kopi Gula Aren", "harga": "20000.00"}
    assert client.put(f"/items/{item_id}", json=updated_payload).status_code == 200
    assert client.get(f"/items/{item_id}").json()["nama"] == "Es Kopi Gula Aren"
    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.get(f"/items/{item_id}").status_code == 404
    assert client.put("/items/999", json=payload).status_code == 404
    assert client.delete("/items/999").status_code == 404


def test_pos_validation_and_conflicts():
    client = TestClient(app)
    category = client.post("/categories", json={"nama": "Makanan"}).json()
    payload = {
        "kode": "ODA-002",
        "nama": "Roti Bakar",
        "kategori_id": category["id"],
        "harga": "12000",
        "stok": 5,
    }
    assert client.post("/items", json={**payload, "harga": "-1"}).status_code == 422
    assert client.post("/items", json={**payload, "kategori_id": 999}).status_code == 404
    assert client.post("/items", json=payload).status_code == 201
    assert client.post("/items", json=payload).status_code == 409

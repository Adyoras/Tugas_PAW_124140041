import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import KategoriResep, Matkul, Resep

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
        utama = KategoriResep(id=1, nama="Makanan Utama")
        kudapan = KategoriResep(id=2, nama="Kudapan")
        session.add_all([utama, kudapan])
        session.flush()
        session.add_all([
            Resep(
                judul="Rendang", kategori_id=utama.id, daerah_asal="Sumatera Selatan",
                waktu_masak=320, tingkat_kesulitan="Sulit",
            ),
            Resep(
                judul="Pempek", kategori_id=kudapan.id, daerah_asal="Sumatera Barat",
                waktu_masak=60, tingkat_kesulitan="Sedang",
            ),
        ])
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


def test_recipe_categories_and_crud():
    client = TestClient(app)
    categories = client.get("/categories").json()
    assert [category["nama"] for category in categories] == ["Kudapan", "Makanan Utama"]
    assert client.post("/categories", json={"nama": "Kudapan"}).status_code == 409

    recipes = client.get("/recipes").json()
    assert {recipe["judul"] for recipe in recipes} == {"Pempek", "Rendang"}
    assert [recipe["judul"] for recipe in client.get("/recipes?kategori_id=2").json()] == ["Pempek"]
    assert [recipe["judul"] for recipe in client.get("/recipes?tingkat_kesulitan=Sulit").json()] == ["Rendang"]
    assert [recipe["judul"] for recipe in client.get("/recipes?q=empe").json()] == ["Pempek"]

    payload = {
        "judul": "Gulai Ikan Patin",
        "kategori_id": 1,
        "daerahAsal": "Jambi",
        "waktuMasak": 60,
        "tingkatKesulitan": "Sedang",
    }
    created = client.post("/recipes", json=payload)
    assert created.status_code == 201
    recipe_id = created.json()["id"]
    assert created.json()["kategori"] == "Makanan Utama"
    assert client.get(f"/recipes/{recipe_id}").json()["judul"] == "Gulai Ikan Patin"

    updated_payload = {**payload, "judul": "Gulai Patin Tempoyak", "kategori_id": 2}
    updated = client.put(f"/recipes/{recipe_id}", json=updated_payload)
    assert updated.status_code == 200
    assert updated.json()["kategori"] == "Kudapan"
    assert client.get(f"/recipes/{recipe_id}").json()["judul"] == "Gulai Patin Tempoyak"
    assert client.delete(f"/recipes/{recipe_id}").status_code == 204
    assert client.get(f"/recipes/{recipe_id}").status_code == 404
    assert client.put("/recipes/999", json=payload).status_code == 404
    assert client.delete("/recipes/999").status_code == 404


def test_recipe_validation_and_missing_category():
    client = TestClient(app)
    payload = {
        "judul": "Sate Nusantara",
        "kategori_id": 1,
        "daerahAsal": "Jawa",
        "waktuMasak": 45,
        "tingkatKesulitan": "Sedang",
    }
    assert client.post("/recipes", json={**payload, "waktuMasak": 0}).status_code == 422
    assert client.post("/recipes", json={**payload, "tingkatKesulitan": "Ekstrem"}).status_code == 422
    assert client.post("/recipes", json={**payload, "kategori_id": 999}).status_code == 404

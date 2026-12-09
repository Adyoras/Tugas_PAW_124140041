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

from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routers.matkul import router as matkul_router

load_dotenv(Path(__file__).resolve().parent / ".env")

app = FastAPI(title="API KRS", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def beranda() -> dict[str, str]:
    return {"pesan": "API KRS berjalan"}


@app.get("/halo/{nama}")
def halo(nama: str) -> dict[str, str]:
    return {"pesan": f"Halo, {nama}!"}


app.include_router(matkul_router)

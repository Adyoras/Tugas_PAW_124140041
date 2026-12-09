from fastapi import Depends, FastAPI, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Matkul

app = FastAPI(title="API KRS dengan PostgreSQL", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class MatkulIn(BaseModel):
    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$", max_length=12)
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)
    deskripsi: str | None = None


class MatkulOut(MatkulIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(
    sks: int | None = Query(default=None, ge=1, le=6),
    batas: int = Query(default=6, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[Matkul]:
    query = db.query(Matkul)
    if sks is not None:
        query = query.filter(Matkul.sks == sks)
    return query.order_by(Matkul.nama).limit(batas).all()


@app.post("/matkul", response_model=MatkulOut, status_code=status.HTTP_201_CREATED)
def tambah_matkul(data: MatkulIn, db: Session = Depends(get_db)) -> Matkul:
    item = Matkul(**data.model_dump())
    db.add(item)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail="Kode mata kuliah sudah digunakan") from error
    db.refresh(item)
    return item

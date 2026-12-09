from fastapi import Depends, FastAPI, HTTPException, Query, Response, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Matkul
from app.recipes import router as recipes_router

app = FastAPI(title="API KRS dan Resep Nusantara", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(recipes_router)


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


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, data: MatkulIn, db: Session = Depends(get_db)) -> Matkul:
    item = db.query(Matkul).filter(Matkul.kode == kode).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    for field, value in data.model_dump().items():
        setattr(item, field, value)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail="Kode mata kuliah sudah digunakan") from error
    db.refresh(item)
    return item


@app.delete("/matkul/{kode}", status_code=status.HTTP_204_NO_CONTENT)
def hapus_matkul(kode: str, db: Session = Depends(get_db)) -> Response:
    item = db.query(Matkul).filter(Matkul.kode == kode).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    db.delete(item)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

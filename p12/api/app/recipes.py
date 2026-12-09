from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import KategoriResep, Resep

router = APIRouter(tags=["Resep Nusantara"])
TingkatKesulitan = Literal["Mudah", "Sedang", "Sulit"]


class KategoriResepIn(BaseModel):
    nama: str = Field(min_length=2, max_length=80)


class KategoriResepOut(KategoriResepIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ResepIn(BaseModel):
    judul: str = Field(min_length=3, max_length=120)
    kategori_id: int = Field(gt=0)
    daerahAsal: str = Field(min_length=2, max_length=80)
    waktuMasak: int = Field(gt=0, le=1440)
    tingkatKesulitan: TingkatKesulitan


class ResepOut(ResepIn):
    id: int
    kategori: str


def tampilkan_resep(resep: Resep) -> ResepOut:
    return ResepOut(
        id=resep.id,
        judul=resep.judul,
        kategori_id=resep.kategori_id,
        kategori=resep.kategori.nama,
        daerahAsal=resep.daerah_asal,
        waktuMasak=resep.waktu_masak,
        tingkatKesulitan=resep.tingkat_kesulitan,
    )


@router.get("/categories", response_model=list[KategoriResepOut])
def daftar_kategori(db: Session = Depends(get_db)) -> list[KategoriResep]:
    return list(db.scalars(select(KategoriResep).order_by(KategoriResep.nama)).all())


@router.post(
    "/categories",
    response_model=KategoriResepOut,
    status_code=status.HTTP_201_CREATED,
)
def tambah_kategori(
    data: KategoriResepIn,
    db: Session = Depends(get_db),
) -> KategoriResep:
    kategori = KategoriResep(nama=data.nama.strip())
    db.add(kategori)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail="Nama kategori sudah digunakan") from error
    db.refresh(kategori)
    return kategori


@router.get("/recipes", response_model=list[ResepOut])
def daftar_resep(
    kategori_id: int | None = Query(default=None, gt=0),
    tingkat_kesulitan: TingkatKesulitan | None = None,
    q: str | None = Query(default=None, max_length=120),
    db: Session = Depends(get_db),
) -> list[ResepOut]:
    query = select(Resep).options(selectinload(Resep.kategori))
    if kategori_id is not None:
        query = query.where(Resep.kategori_id == kategori_id)
    if tingkat_kesulitan is not None:
        query = query.where(Resep.tingkat_kesulitan == tingkat_kesulitan)
    if q and q.strip():
        query = query.where(Resep.judul.ilike(f"%{q.strip()}%"))
    recipes = db.scalars(query.order_by(Resep.judul)).all()
    return [tampilkan_resep(resep) for resep in recipes]


@router.get("/recipes/{recipe_id}", response_model=ResepOut)
def detail_resep(recipe_id: int, db: Session = Depends(get_db)) -> ResepOut:
    resep = db.scalar(
        select(Resep).options(selectinload(Resep.kategori)).where(Resep.id == recipe_id)
    )
    if resep is None:
        raise HTTPException(status_code=404, detail="Resep tidak ditemukan")
    return tampilkan_resep(resep)


@router.post("/recipes", response_model=ResepOut, status_code=status.HTTP_201_CREATED)
def tambah_resep(data: ResepIn, db: Session = Depends(get_db)) -> ResepOut:
    kategori = db.get(KategoriResep, data.kategori_id)
    if kategori is None:
        raise HTTPException(status_code=404, detail="Kategori resep tidak ditemukan")
    resep = Resep(
        judul=data.judul.strip(),
        kategori=kategori,
        daerah_asal=data.daerahAsal.strip(),
        waktu_masak=data.waktuMasak,
        tingkat_kesulitan=data.tingkatKesulitan,
    )
    db.add(resep)
    db.commit()
    db.refresh(resep)
    return tampilkan_resep(resep)


@router.put("/recipes/{recipe_id}", response_model=ResepOut)
def ubah_resep(recipe_id: int, data: ResepIn, db: Session = Depends(get_db)) -> ResepOut:
    resep = db.scalar(
        select(Resep).options(selectinload(Resep.kategori)).where(Resep.id == recipe_id)
    )
    if resep is None:
        raise HTTPException(status_code=404, detail="Resep tidak ditemukan")
    kategori = db.get(KategoriResep, data.kategori_id)
    if kategori is None:
        raise HTTPException(status_code=404, detail="Kategori resep tidak ditemukan")
    resep.judul = data.judul.strip()
    resep.kategori = kategori
    resep.daerah_asal = data.daerahAsal.strip()
    resep.waktu_masak = data.waktuMasak
    resep.tingkat_kesulitan = data.tingkatKesulitan
    db.commit()
    db.refresh(resep)
    return tampilkan_resep(resep)


@router.delete("/recipes/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def hapus_resep(recipe_id: int, db: Session = Depends(get_db)) -> Response:
    resep = db.get(Resep, recipe_id)
    if resep is None:
        raise HTTPException(status_code=404, detail="Resep tidak ditemukan")
    db.delete(resep)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

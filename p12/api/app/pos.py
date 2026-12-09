from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Item, Kategori

router = APIRouter(tags=["Oda-Ading POS"])


class KategoriIn(BaseModel):
    nama: str = Field(min_length=2, max_length=80)
    deskripsi: str | None = None


class KategoriOut(KategoriIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


class ItemIn(BaseModel):
    kode: str = Field(pattern=r"^ODA-\d{3}$", max_length=20)
    nama: str = Field(min_length=2, max_length=120)
    kategori_id: int = Field(gt=0)
    harga: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    stok: int = Field(ge=0)
    deskripsi: str | None = None


class ItemOut(ItemIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


@router.get("/categories", response_model=list[KategoriOut])
def daftar_kategori(db: Session = Depends(get_db)) -> list[Kategori]:
    return db.query(Kategori).order_by(Kategori.nama).all()


@router.post(
    "/categories",
    response_model=KategoriOut,
    status_code=status.HTTP_201_CREATED,
)
def tambah_kategori(data: KategoriIn, db: Session = Depends(get_db)) -> Kategori:
    kategori = Kategori(**data.model_dump())
    db.add(kategori)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail="Nama kategori sudah digunakan") from error
    db.refresh(kategori)
    return kategori


@router.get("/items", response_model=list[ItemOut])
def daftar_item(
    kategori_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
) -> list[Item]:
    query = db.query(Item)
    if kategori_id is not None:
        query = query.filter(Item.kategori_id == kategori_id)
    return query.order_by(Item.nama).all()


@router.get("/items/{item_id}", response_model=ItemOut)
def detail_item(item_id: int, db: Session = Depends(get_db)) -> Item:
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Barang tidak ditemukan")
    return item


@router.post("/items", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
def tambah_item(data: ItemIn, db: Session = Depends(get_db)) -> Item:
    if db.get(Kategori, data.kategori_id) is None:
        raise HTTPException(status_code=404, detail="Kategori tidak ditemukan")
    item = Item(**data.model_dump())
    db.add(item)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail="Kode barang sudah digunakan") from error
    db.refresh(item)
    return item


@router.put("/items/{item_id}", response_model=ItemOut)
def ubah_item(item_id: int, data: ItemIn, db: Session = Depends(get_db)) -> Item:
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Barang tidak ditemukan")
    if db.get(Kategori, data.kategori_id) is None:
        raise HTTPException(status_code=404, detail="Kategori tidak ditemukan")
    for field, value in data.model_dump().items():
        setattr(item, field, value)
    try:
        db.commit()
    except IntegrityError as error:
        db.rollback()
        raise HTTPException(status_code=409, detail="Kode barang sudah digunakan") from error
    db.refresh(item)
    return item


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
def hapus_item(item_id: int, db: Session = Depends(get_db)) -> Response:
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Barang tidak ditemukan")
    db.delete(item)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

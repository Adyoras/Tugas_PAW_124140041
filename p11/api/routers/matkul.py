import os
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, Field, field_validator

router = APIRouter(prefix="/matkul", tags=["Mata kuliah"])

DATA: list[dict[str, object]] = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22017", "nama": "Pengembangan Aplikasi Mobile", "sks": 3},
    {"kode": "IF25-21012", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-21099", "nama": "Kerja Praktik", "sks": 2},
]


class MatkulIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    kode: str = Field(pattern=r"^IF\d{2}-\d{5}$")
    nama: str = Field(min_length=3)
    sks: int = Field(ge=1, le=6)

    @field_validator("nama")
    @classmethod
    def nama_bukan_spasi(cls, value: str) -> str:
        if len(value.strip()) < 3:
            raise ValueError("Nama mata kuliah minimal 3 karakter")
        return value


class MatkulOut(MatkulIn):
    pass


def require_key(x_kunci: Annotated[str | None, Header()] = None) -> None:
    expected = os.getenv("API_KEY", "rahasia-124140041")
    if x_kunci != expected:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="X-Kunci tidak valid")


@router.get("", response_model=list[MatkulOut])
def daftar_matkul(
    sks: int | None = Query(default=None, ge=1, le=6),
    batas: int = Query(default=6, ge=1, le=100),
) -> list[dict[str, object]]:
    hasil = DATA if sks is None else [item for item in DATA if item["sks"] == sks]
    return hasil[:batas]


@router.get("/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str) -> dict[str, object]:
    for item in DATA:
        if item["kode"] == kode:
            return item
    raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")


@router.post("", response_model=MatkulOut, status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_key)])
def tambah_matkul(data: MatkulIn) -> dict[str, object]:
    if any(item["kode"] == data.kode for item in DATA):
        raise HTTPException(status_code=409, detail="Kode mata kuliah sudah digunakan")
    item = data.model_dump()
    DATA.append(item)
    return item


@router.put("/{kode}", response_model=MatkulOut, dependencies=[Depends(require_key)])
def ubah_matkul(kode: str, data: MatkulIn) -> dict[str, object]:
    index = next((i for i, item in enumerate(DATA) if item["kode"] == kode), None)
    if index is None:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    if data.kode != kode and any(item["kode"] == data.kode for item in DATA):
        raise HTTPException(status_code=409, detail="Kode mata kuliah sudah digunakan")
    DATA[index] = data.model_dump()
    return DATA[index]


@router.delete("/{kode}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_key)])
def hapus_matkul(kode: str) -> Response:
    index = next((i for i, item in enumerate(DATA) if item["kode"] == kode), None)
    if index is None:
        raise HTTPException(status_code=404, detail="Mata kuliah tidak ditemukan")
    DATA.pop(index)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

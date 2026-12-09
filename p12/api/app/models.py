from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Matkul(Base):
    __tablename__ = "matkul"
    __table_args__ = (
        CheckConstraint("sks BETWEEN 1 AND 6", name="ck_matkul_sks"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    kode: Mapped[str] = mapped_column(String(12), unique=True, nullable=False)
    nama: Mapped[str] = mapped_column(Text, nullable=False)
    sks: Mapped[int] = mapped_column(Integer, nullable=False)
    deskripsi: Mapped[str | None] = mapped_column(Text, nullable=True)


class UmpanBalik(Base):
    __tablename__ = "umpan_balik"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fitur: Mapped[str] = mapped_column(String(40), nullable=False)
    berguna: Mapped[bool] = mapped_column(Boolean, nullable=False)
    dibuat_pada: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class Kategori(Base):
    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nama: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    deskripsi: Mapped[str | None] = mapped_column(Text, nullable=True)
    items: Mapped[list[Item]] = relationship(back_populates="kategori", passive_deletes=True)


class Item(Base):
    __tablename__ = "item"
    __table_args__ = (
        CheckConstraint("harga >= 0", name="ck_item_harga_nonnegative"),
        CheckConstraint("stok >= 0", name="ck_item_stok_nonnegative"),
        UniqueConstraint("kode", name="uq_item_kode"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    kode: Mapped[str] = mapped_column(String(20), nullable=False)
    nama: Mapped[str] = mapped_column(String(120), nullable=False)
    kategori_id: Mapped[int] = mapped_column(
        ForeignKey("kategori.id", ondelete="RESTRICT"), nullable=False
    )
    harga: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    stok: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    deskripsi: Mapped[str | None] = mapped_column(Text, nullable=True)
    kategori: Mapped[Kategori] = relationship(back_populates="items")

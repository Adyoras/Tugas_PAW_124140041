from __future__ import annotations

from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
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


class KategoriResep(Base):
    __tablename__ = "kategori_resep"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nama: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    resep: Mapped[list[Resep]] = relationship(back_populates="kategori", passive_deletes=True)


class Resep(Base):
    __tablename__ = "resep"
    __table_args__ = (
        CheckConstraint("waktu_masak > 0", name="ck_resep_waktu_masak_positive"),
        CheckConstraint(
            "tingkat_kesulitan IN ('Mudah', 'Sedang', 'Sulit')",
            name="ck_resep_tingkat_kesulitan",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    judul: Mapped[str] = mapped_column(String(120), nullable=False)
    kategori_id: Mapped[int] = mapped_column(
        ForeignKey("kategori_resep.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    daerah_asal: Mapped[str] = mapped_column(String(80), nullable=False)
    waktu_masak: Mapped[int] = mapped_column(Integer, nullable=False)
    tingkat_kesulitan: Mapped[str] = mapped_column(String(20), nullable=False)
    kategori: Mapped[KategoriResep] = relationship(back_populates="resep")

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Matkul(Base):
    __tablename__ = "matkul"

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

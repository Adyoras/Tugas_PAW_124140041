from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class UmpanBalik(Base):
    __tablename__ = "umpan_balik"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    fitur: Mapped[str] = mapped_column(String(40), nullable=False)
    berguna: Mapped[bool] = mapped_column(Boolean, nullable=False)
    dibuat_pada: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

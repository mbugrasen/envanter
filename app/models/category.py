from __future__ import annotations

from typing import Optional

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db


class Category(db.Model):
    """Envanter kalemi kategorisi."""

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255), default="")

    # ── Relationships ───────────────────────────────────────
    items: Mapped[list["InventoryItem"]] = relationship(  # noqa: F821
        back_populates="category", lazy="select",
    )

    def __repr__(self) -> str:
        return f"<Category {self.name}>"

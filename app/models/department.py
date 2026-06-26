from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db


class Department(db.Model):
    """Departman / birim."""

    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(String(255), default="")

    # ── Relationships ───────────────────────────────────────
    users: Mapped[list["User"]] = relationship(  # noqa: F821
        back_populates="department", lazy="select",
    )

    def __repr__(self) -> str:
        return f"<Department {self.name}>"

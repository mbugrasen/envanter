from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db


class RequestLog(db.Model):
    """Talep durum değişikliği günlüğü."""

    __tablename__ = "request_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    request_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("inventory_requests.id"), nullable=True, index=True,
    )
    changed_by: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False,
    )
    old_status: Mapped[str] = mapped_column(String(20), nullable=False)
    new_status: Mapped[str] = mapped_column(String(20), nullable=False)
    note: Mapped[Optional[str]] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(
        default=func.now(), server_default=func.now(),
    )

    # ── Relationships ───────────────────────────────────────
    request: Mapped["InventoryRequest"] = relationship(  # noqa: F821
        back_populates="logs", lazy="select",
    )
    user: Mapped["User"] = relationship(lazy="select")  # noqa: F821

    def __repr__(self) -> str:
        return f"<RequestLog req={self.request_id} {self.old_status}->{self.new_status}>"

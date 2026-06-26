from __future__ import annotations

import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import Enum, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db


class RequestStatus(str, enum.Enum):
    """Talep durum seçenekleri."""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class InventoryRequest(db.Model):
    """Bir kullanıcının envanter kalemi talebi."""

    __tablename__ = "inventory_requests"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"), nullable=False, index=True,
    )
    item_id: Mapped[int] = mapped_column(
        ForeignKey("inventory_items.id"), nullable=False, index=True,
    )
    quantity: Mapped[int] = mapped_column(nullable=False)
    status: Mapped[RequestStatus] = mapped_column(
        Enum(RequestStatus, name="request_status", values_callable=lambda x: [e.value for e in x]),
        default=RequestStatus.PENDING,
        server_default=RequestStatus.PENDING.value,
        index=True,
    )
    request_note: Mapped[Optional[str]] = mapped_column(Text, default="")
    manager_note: Mapped[Optional[str]] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(
        default=func.now(), server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        default=func.now(), server_default=func.now(), onupdate=func.now(),
    )

    # ── Relationships ───────────────────────────────────────
    user: Mapped["User"] = relationship(  # noqa: F821
        back_populates="requests", lazy="select",
    )
    item: Mapped["InventoryItem"] = relationship(  # noqa: F821
        back_populates="requests", lazy="select",
    )
    logs: Mapped[list["RequestLog"]] = relationship(  # noqa: F821
        back_populates="request", lazy="select",
        cascade="all, delete-orphan", order_by="RequestLog.created_at",
    )

    def __repr__(self) -> str:
        return f"<InventoryRequest #{self.id} status={self.status.value}>"

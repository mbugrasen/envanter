from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import CheckConstraint, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.extensions import db


class InventoryItem(db.Model):
    """Envanter kalemi."""

    __tablename__ = "inventory_items"
    __table_args__ = (
        CheckConstraint("quantity >= 0", name="ck_inventory_items_qty_non_negative"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, default="")
    category_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("categories.id"), index=True,
    )
    quantity: Mapped[int] = mapped_column(default=0)
    critical_stock_level: Mapped[int] = mapped_column(default=0)
    location: Mapped[Optional[str]] = mapped_column(String(150), default="")
    created_at: Mapped[datetime] = mapped_column(
        default=func.now(), server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        default=func.now(), server_default=func.now(), onupdate=func.now(),
    )

    # ── Relationships ───────────────────────────────────────
    category: Mapped[Optional["Category"]] = relationship(  # noqa: F821
        back_populates="items", lazy="select",
    )
    requests: Mapped[list["InventoryRequest"]] = relationship(  # noqa: F821
        back_populates="item", lazy="select",
    )

    # ── Helpers ─────────────────────────────────────────────
    @property
    def is_critical(self) -> bool:
        """Stok kritik seviyenin altında mı?"""
        return self.quantity <= self.critical_stock_level

    def __repr__(self) -> str:
        return f"<InventoryItem {self.name} qty={self.quantity}>"

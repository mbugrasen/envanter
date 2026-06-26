from __future__ import annotations

import enum
from datetime import datetime
from typing import Optional

from flask_login import UserMixin
from sqlalchemy import Enum, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash, generate_password_hash

from app.extensions import db, login_manager


class UserRole(str, enum.Enum):
    """Kullanıcı rol seçenekleri."""

    USER = "user"
    INVENTORY_MANAGER = "inventory_manager"
    ADMIN = "admin"


class User(UserMixin, db.Model):
    """Uygulama kullanıcısı."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(
        String(64), unique=True, nullable=False, index=True,
    )
    email: Mapped[str] = mapped_column(
        String(120), unique=True, nullable=False, index=True,
    )
    password_hash: Mapped[str] = mapped_column(String(256), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role", values_callable=lambda x: [e.value for e in x]),
        default=UserRole.USER,
        server_default=UserRole.USER.value,
    )
    department_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("departments.id"), index=True,
    )
    is_active: Mapped[bool] = mapped_column(default=True, server_default="true")
    created_at: Mapped[datetime] = mapped_column(
        default=func.now(), server_default=func.now(),
    )

    # ── Relationships ───────────────────────────────────────
    department: Mapped[Optional["Department"]] = relationship(  # noqa: F821
        back_populates="users", lazy="select",
    )
    requests: Mapped[list["InventoryRequest"]] = relationship(  # noqa: F821
        back_populates="user", lazy="select",
    )

    # ── Password helpers ────────────────────────────────────
    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def __repr__(self) -> str:
        return f"<User {self.username}>"


@login_manager.user_loader
def load_user(user_id: str):
    return db.session.get(User, int(user_id))

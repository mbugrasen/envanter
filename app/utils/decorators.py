"""Reusable role-based access control decorators.

Usage:
    from app.utils.decorators import role_required, admin_required

    @role_required(UserRole.INVENTORY_MANAGER, UserRole.ADMIN)
    def some_view(): ...

    @admin_required
    def admin_only_view(): ...
"""

from functools import wraps

from flask import abort
from flask_login import current_user, login_required

from app.models.user import UserRole


def role_required(*roles: UserRole):
    """Restrict a view to users whose role is in *roles*.

    Accepts one or more ``UserRole`` enum members.  The decorator
    automatically stacks ``@login_required`` so the view is also
    protected from anonymous access.

    Example::

        @bp.route("/manage")
        @role_required(UserRole.INVENTORY_MANAGER, UserRole.ADMIN)
        def manage():
            ...
    """

    def decorator(f):
        @wraps(f)
        @login_required
        def decorated_function(*args, **kwargs):
            if current_user.role not in roles:
                abort(403)
            return f(*args, **kwargs)

        return decorated_function

    return decorator


# Convenience shortcuts for common role checks
admin_required = role_required(UserRole.ADMIN)
manager_or_admin_required = role_required(
    UserRole.INVENTORY_MANAGER, UserRole.ADMIN,
)

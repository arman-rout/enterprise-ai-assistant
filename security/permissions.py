from fastapi import Depends, HTTPException

from database.models import User
from security.auth import current_user

ROLES = ("employee", "support", "hr", "admin")

# Which document access levels each role can read
DOCUMENT_ACCESS = {
    "employee": {"employee"},
    "support": {"employee", "support"},
    "hr": {"employee", "hr"},
    "admin": {"employee", "support", "hr", "admin"},
}


def allowed_levels(role: str) -> set[str]:
    return DOCUMENT_ACCESS.get(role, set())


def require_roles(*roles: str):
    def check(user: User = Depends(current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(403, "You do not have permission for this action")
        return user

    return check

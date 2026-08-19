from enum import Enum

from fastapi import Header, HTTPException


class UserRole(str, Enum):
    PLANT_SUPERVISOR = "PLANT_SUPERVISOR"
    SALES_MANAGER = "SALES_MANAGER"
    FINANCE = "FINANCE"
    VIEWER = "VIEWER"


def get_user_role(
    x_user_role: UserRole = Header(..., alias="X-User-Role"),
) -> UserRole:
    return x_user_role


def require_ticket_permission(role: UserRole):
    if role == UserRole.VIEWER:
        raise HTTPException(
            status_code=403,
            detail="VIEWER role is not allowed to create tickets",
        )

    return role
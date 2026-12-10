from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import AdminUser
from app.db.session import get_db
from app.models.user import User
from app.schemas.users import AccountStatusUpdateRequest, AdminUserResponse, RoleUpdateRequest

router = APIRouter(prefix="/users", tags=["user administration"])
DbSession = Annotated[AsyncSession, Depends(get_db)]

@router.get("/", response_model=list[AdminUserResponse])
async def list_users(
    _admin: AdminUser,
    db: DbSession,
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
) -> list[AdminUserResponse]:
    result = await db.scalars(select(User).order_by(User.created_at.desc()).offset(offset).limit(limit))
    return [AdminUserResponse.model_validate(user) for user in result.all()]

@router.patch("/{user_id}/role", response_model=AdminUserResponse)
async def update_user_role(
    user_id: UUID,
    payload: RoleUpdateRequest,
    admin: AdminUser,
    db: DbSession,
) -> AdminUserResponse:
    if user_id == admin.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Administrators cannot change their own role")
    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.role = payload.role
    await db.commit()
    await db.refresh(user)
    return AdminUserResponse.model_validate(user)

@router.patch("/{user_id}/status", response_model=AdminUserResponse)
async def update_user_status(
    user_id: UUID,
    payload: AccountStatusUpdateRequest,
    admin: AdminUser,
    db: DbSession,
) -> AdminUserResponse:
    if user_id == admin.id and not payload.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Administrators cannot deactivate their own account")
    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.is_active = payload.is_active
    await db.commit()
    await db.refresh(user)
    return AdminUserResponse.model_validate(user)

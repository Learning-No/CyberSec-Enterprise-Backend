from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field
import uuid

class RoleUpdateRequest(BaseModel):
    role: Literal["learner", "instructor", "admin"]

class AccountStatusUpdateRequest(BaseModel):
    is_active: bool

class AdminUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    email: EmailStr
    full_name: str
    role: str
    is_active: bool

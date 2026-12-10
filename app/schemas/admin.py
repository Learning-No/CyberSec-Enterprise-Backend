from datetime import datetime
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

class AdminOverview(BaseModel):
    total_users: int
    active_users: int
    learner_count: int
    instructor_count: int
    admin_count: int
    pending_content_reviews: int
    pending_assignment_reviews: int

class ContentReleaseCreate(BaseModel):
    module_id: str = Field(min_length=3, max_length=120)
    title: str = Field(min_length=3, max_length=180)
    version: str = Field(min_length=1, max_length=40)
    change_notes: str = Field(min_length=20, max_length=6000)

class ContentReleaseReview(BaseModel):
    status: Literal["approved", "changes_requested", "rejected"]
    reviewer_notes: str = Field(min_length=5, max_length=3000)

class ContentReleaseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    module_id: str
    title: str
    version: str
    change_notes: str
    status: str
    submitted_by: UUID
    reviewed_by: UUID | None
    reviewer_notes: str | None
    created_at: datetime
    reviewed_at: datetime | None

class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    actor_id: UUID | None
    action: str
    target_type: str
    target_id: str
    details: dict
    created_at: datetime

from datetime import datetime
from typing import Literal
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field

class BookmarkCreate(BaseModel):
    module_id: str = Field(min_length=3, max_length=120)
    section_title: str = Field(min_length=1, max_length=180)

class BookmarkResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    module_id: str
    section_title: str
    created_at: datetime

class AssignmentCreate(BaseModel):
    module_id: str = Field(min_length=3, max_length=120)
    title: str = Field(min_length=3, max_length=180)
    response_text: str = Field(min_length=20, max_length=12000)

class AssignmentReview(BaseModel):
    status: Literal["reviewed", "revision_requested"]
    feedback: str = Field(min_length=5, max_length=5000)

class AssignmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    user_id: UUID
    module_id: str
    title: str
    response_text: str
    status: str
    feedback: str | None
    reviewed_by: UUID | None
    created_at: datetime
    reviewed_at: datetime | None

class LearningHistoryItem(BaseModel):
    module_id: str
    is_completed: bool
    assessment_score: int | None
    updated_at: datetime
    completed_at: datetime | None

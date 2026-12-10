from datetime import datetime, timezone
from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import CurrentUser, require_roles
from app.db.session import get_db
from app.models.assignment import AssignmentSubmission
from app.models.bookmark import LessonBookmark
from app.models.module_progress import ModuleProgress
from app.schemas.learning import AssignmentCreate, AssignmentResponse, AssignmentReview, BookmarkCreate, BookmarkResponse, LearningHistoryItem

router = APIRouter(tags=["learning management"])
DbSession = Annotated[AsyncSession, Depends(get_db)]
InstructorUser = Annotated[object, Depends(require_roles("instructor", "admin"))]

def ensure_module_exists(module_id: str) -> None:
    from pathlib import Path
    import json
    catalog_path = Path(__file__).resolve().parents[3] / "content" / "catalog.json"
    with catalog_path.open(encoding="utf-8") as stream:
        modules = json.load(stream)["modules"]
    if not any(module["id"] == module_id for module in modules):
        raise HTTPException(status_code=404, detail="Module not found")

@router.get("/bookmarks/me", response_model=list[BookmarkResponse])
async def list_bookmarks(user: CurrentUser, db: DbSession):
    result = await db.scalars(select(LessonBookmark).where(LessonBookmark.user_id == user.id).order_by(LessonBookmark.created_at.desc()))
    return result.all()

@router.post("/bookmarks/me", response_model=BookmarkResponse, status_code=status.HTTP_201_CREATED)
async def create_bookmark(payload: BookmarkCreate, user: CurrentUser, db: DbSession):
    ensure_module_exists(payload.module_id)
    existing = await db.scalar(select(LessonBookmark).where(
        LessonBookmark.user_id == user.id,
        LessonBookmark.module_id == payload.module_id,
        LessonBookmark.section_title == payload.section_title,
    ))
    if existing:
        return existing
    bookmark = LessonBookmark(user_id=user.id, module_id=payload.module_id, section_title=payload.section_title)
    db.add(bookmark)
    await db.commit()
    await db.refresh(bookmark)
    return bookmark

@router.delete("/bookmarks/{bookmark_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_bookmark(bookmark_id: UUID, user: CurrentUser, db: DbSession):
    bookmark = await db.scalar(select(LessonBookmark).where(LessonBookmark.id == bookmark_id, LessonBookmark.user_id == user.id))
    if bookmark is None:
        raise HTTPException(status_code=404, detail="Bookmark not found")
    await db.delete(bookmark)
    await db.commit()

@router.post("/assignments", response_model=AssignmentResponse, status_code=status.HTTP_201_CREATED)
async def submit_assignment(payload: AssignmentCreate, user: CurrentUser, db: DbSession):
    ensure_module_exists(payload.module_id)
    submission = AssignmentSubmission(
        user_id=user.id, module_id=payload.module_id, title=payload.title,
        response_text=payload.response_text, status="submitted",
    )
    db.add(submission)
    await db.commit()
    await db.refresh(submission)
    return submission

@router.get("/assignments/me", response_model=list[AssignmentResponse])
async def list_my_assignments(user: CurrentUser, db: DbSession):
    result = await db.scalars(select(AssignmentSubmission).where(AssignmentSubmission.user_id == user.id).order_by(AssignmentSubmission.created_at.desc()))
    return result.all()

@router.get("/instructor/assignments", response_model=list[AssignmentResponse])
async def list_assignments(_instructor: InstructorUser, db: DbSession):
    result = await db.scalars(select(AssignmentSubmission).order_by(AssignmentSubmission.created_at.asc()).limit(200))
    return result.all()

@router.patch("/instructor/assignments/{submission_id}", response_model=AssignmentResponse)
async def review_assignment(submission_id: UUID, payload: AssignmentReview, instructor: InstructorUser, db: DbSession):
    submission = await db.get(AssignmentSubmission, submission_id)
    if submission is None:
        raise HTTPException(status_code=404, detail="Assignment submission not found")
    submission.status = payload.status
    submission.feedback = payload.feedback
    submission.reviewed_by = instructor.id
    submission.reviewed_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(submission)
    return submission

@router.get("/history/me", response_model=list[LearningHistoryItem])
async def learning_history(user: CurrentUser, db: DbSession):
    result = await db.scalars(select(ModuleProgress).where(ModuleProgress.user_id == user.id).order_by(ModuleProgress.updated_at.desc()).limit(100))
    return [
        LearningHistoryItem(
            module_id=item.module_id,
            is_completed=item.is_completed,
            assessment_score=item.assessment_score,
            updated_at=item.updated_at,
            completed_at=item.completed_at,
        ) for item in result.all()
    ]

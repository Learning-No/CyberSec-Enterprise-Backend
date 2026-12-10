from datetime import datetime, timezone
from typing import Annotated
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import AdminUser, CurrentUser
from app.db.session import get_db
from app.models.assignment import AssignmentSubmission
from app.models.audit_log import AuditLog
from app.models.content_release import ContentRelease
from app.models.user import User
from app.schemas.admin import AdminOverview, AuditLogResponse, ContentReleaseCreate, ContentReleaseResponse, ContentReleaseReview

router = APIRouter(prefix="/admin", tags=["platform administration"])
DbSession = Annotated[AsyncSession, Depends(get_db)]

async def record_event(db: AsyncSession, actor_id: UUID, action: str, target_type: str, target_id: str, details: dict | None = None) -> None:
    db.add(AuditLog(actor_id=actor_id, action=action, target_type=target_type, target_id=target_id, details=details or {}))

@router.get("/overview", response_model=AdminOverview)
async def overview(_admin: AdminUser, db: DbSession):
    total = await db.scalar(select(func.count()).select_from(User)) or 0
    active = await db.scalar(select(func.count()).select_from(User).where(User.is_active.is_(True))) or 0
    learners = await db.scalar(select(func.count()).select_from(User).where(User.role == "learner")) or 0
    instructors = await db.scalar(select(func.count()).select_from(User).where(User.role == "instructor")) or 0
    admins = await db.scalar(select(func.count()).select_from(User).where(User.role == "admin")) or 0
    pending_content = await db.scalar(select(func.count()).select_from(ContentRelease).where(ContentRelease.status == "pending")) or 0
    pending_assignments = await db.scalar(select(func.count()).select_from(AssignmentSubmission).where(AssignmentSubmission.status == "submitted")) or 0
    return AdminOverview(total_users=total, active_users=active, learner_count=learners, instructor_count=instructors, admin_count=admins, pending_content_reviews=pending_content, pending_assignment_reviews=pending_assignments)

@router.get("/audit-logs", response_model=list[AuditLogResponse])
async def audit_logs(_admin: AdminUser, db: DbSession, offset: int = Query(default=0, ge=0), limit: int = Query(default=50, ge=1, le=100)):
    rows = await db.scalars(select(AuditLog).order_by(AuditLog.created_at.desc()).offset(offset).limit(limit))
    return rows.all()

@router.post("/content-releases", response_model=ContentReleaseResponse, status_code=status.HTTP_201_CREATED)
async def submit_content_release(payload: ContentReleaseCreate, user: CurrentUser, db: DbSession):
    if user.role not in {"instructor", "admin"}:
        raise HTTPException(status_code=403, detail="Instructor access is required to submit content for review")
    from pathlib import Path
    import json
    catalog_path = Path(__file__).resolve().parents[3] / "content" / "catalog.json"
    with catalog_path.open(encoding="utf-8") as stream:
        module_ids = {item["id"] for item in json.load(stream)["modules"]}
    if payload.module_id not in module_ids:
        raise HTTPException(status_code=404, detail="Module not found")
    release = ContentRelease(module_id=payload.module_id, title=payload.title, version=payload.version, change_notes=payload.change_notes, submitted_by=user.id)
    db.add(release)
    await db.flush()
    await record_event(db, user.id, "content_release.submitted", "content_release", str(release.id), {"module_id": release.module_id, "version": release.version})
    await db.commit()
    await db.refresh(release)
    return release

@router.get("/content-releases", response_model=list[ContentReleaseResponse])
async def list_content_releases(_admin: AdminUser, db: DbSession, state: str | None = Query(default=None, pattern="^(pending|approved|changes_requested|rejected)$"), offset: int = Query(default=0, ge=0), limit: int = Query(default=50, ge=1, le=100)):
    query = select(ContentRelease).order_by(ContentRelease.created_at.desc()).offset(offset).limit(limit)
    if state:
        query = query.where(ContentRelease.status == state)
    rows = await db.scalars(query)
    return rows.all()

@router.patch("/content-releases/{release_id}", response_model=ContentReleaseResponse)
async def review_content_release(release_id: UUID, payload: ContentReleaseReview, admin: AdminUser, db: DbSession):
    release = await db.scalar(select(ContentRelease).where(ContentRelease.id == release_id).with_for_update())
    if release is None:
        raise HTTPException(status_code=404, detail="Content release request not found")
    if release.status != "pending":
        raise HTTPException(status_code=409, detail="This content release has already been reviewed")
    release.status = payload.status
    release.reviewer_notes = payload.reviewer_notes
    release.reviewed_by = admin.id
    release.reviewed_at = datetime.now(timezone.utc)
    await record_event(db, admin.id, "content_release.reviewed", "content_release", str(release.id), {"status": payload.status, "module_id": release.module_id})
    await db.commit()
    await db.refresh(release)
    return release

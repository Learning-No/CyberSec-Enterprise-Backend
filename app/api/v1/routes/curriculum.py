import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import CurrentUser
from app.db.session import get_db
from app.models.module_progress import ModuleProgress
from app.schemas.curriculum import AssessmentResponse, AssessmentSubmission, AssessmentResult, CompleteModuleResponse, ModuleDetail, ModuleSummary, ProgressItem, ProgressSummary

router = APIRouter(tags=["curriculum"])
DbSession = Annotated[AsyncSession, Depends(get_db)]
APP_CONTENT = Path(__file__).resolve().parents[3] / "content"
CATALOG_PATH = APP_CONTENT / "catalog.json"
ASSESSMENTS_PATH = APP_CONTENT / "assessments.json"

def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as content_file:
        return json.load(content_file)

def load_catalog() -> dict:
    return load_json(CATALOG_PATH)

def get_module_or_404(module_id: str) -> dict:
    module = next((item for item in load_catalog()["modules"] if item["id"] == module_id), None)
    if module is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Module not found")
    return module

def get_assessment_or_404(module_id: str) -> dict:
    assessment = load_json(ASSESSMENTS_PATH).get(module_id)
    if assessment is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Assessment is not available for this module yet")
    return assessment

@router.get("/modules", response_model=list[ModuleSummary])
async def list_modules(user: CurrentUser, db: DbSession) -> list[ModuleSummary]:
    result = await db.scalars(select(ModuleProgress).where(ModuleProgress.user_id == user.id))
    progress_by_module = {item.module_id: item for item in result.all()}
    response = []
    for module in load_catalog()["modules"]:
        progress = progress_by_module.get(module["id"])
        response.append(ModuleSummary(
            **{key: module[key] for key in ("id", "domain", "title", "level", "objectives")},
            is_completed=bool(progress and progress.is_completed),
            assessment_score=progress.assessment_score if progress else None,
        ))
    return response

@router.get("/modules/{module_id}", response_model=ModuleDetail)
async def read_module(module_id: str, user: CurrentUser, db: DbSession) -> ModuleDetail:
    module = get_module_or_404(module_id)
    progress = await db.scalar(select(ModuleProgress).where(ModuleProgress.user_id == user.id, ModuleProgress.module_id == module_id))
    lesson = module["lesson"]
    return ModuleDetail(
        **{key: module[key] for key in ("id", "domain", "title", "level", "objectives")},
        summary=lesson["summary"],
        sections=lesson["sections"],
        takeaways=lesson["takeaways"],
        is_completed=bool(progress and progress.is_completed),
        assessment_score=progress.assessment_score if progress else None,
    )

@router.get("/modules/{module_id}/assessment", response_model=AssessmentResponse)
async def read_assessment(module_id: str, user: CurrentUser) -> AssessmentResponse:
    get_module_or_404(module_id)
    assessment = get_assessment_or_404(module_id)
    return AssessmentResponse(
        module_id=module_id,
        title=assessment["title"],
        pass_mark=assessment["pass_mark"],
        questions=[{key: question[key] for key in ("id", "prompt", "choices")} for question in assessment["questions"]],
    )

@router.post("/modules/{module_id}/assessment/submit", response_model=AssessmentResult)
async def submit_assessment(module_id: str, payload: AssessmentSubmission, user: CurrentUser, db: DbSession) -> AssessmentResult:
    get_module_or_404(module_id)
    assessment = get_assessment_or_404(module_id)
    questions = assessment["questions"]
    valid_ids = {question["id"] for question in questions}
    if set(payload.answers) != valid_ids:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Submit one answer for every assessment question")
    correct = sum(1 for question in questions if payload.answers.get(question["id"]) == question["answer"])
    score = round(correct * 100 / len(questions)) if questions else 0
    passed = score >= assessment["pass_mark"]
    feedback = [{"question_id": question["id"], "explanation": question["explanation"]} for question in questions]
    progress = await db.scalar(select(ModuleProgress).where(ModuleProgress.user_id == user.id, ModuleProgress.module_id == module_id))
    now = datetime.now(timezone.utc)
    if progress is None:
        progress = ModuleProgress(user_id=user.id, module_id=module_id, is_completed=passed, assessment_score=score, completed_at=now if passed else None)
        db.add(progress)
    else:
        progress.assessment_score = score
        if passed:
            progress.is_completed = True
            progress.completed_at = progress.completed_at or now
        progress.updated_at = now
    await db.commit()
    return AssessmentResult(
        module_id=module_id,
        score=score,
        passed=passed,
        pass_mark=assessment["pass_mark"],
        correct_answers=correct,
        total_questions=len(questions),
        feedback=feedback,
    )

@router.post("/modules/{module_id}/complete", response_model=CompleteModuleResponse)
async def complete_module(module_id: str, user: CurrentUser, db: DbSession) -> CompleteModuleResponse:
    get_module_or_404(module_id)
    progress = await db.scalar(select(ModuleProgress).where(ModuleProgress.user_id == user.id, ModuleProgress.module_id == module_id))
    now = datetime.now(timezone.utc)
    if progress is None:
        progress = ModuleProgress(user_id=user.id, module_id=module_id, is_completed=True, completed_at=now)
        db.add(progress)
    else:
        progress.is_completed = True
        progress.completed_at = progress.completed_at or now
        progress.updated_at = now
    await db.commit()
    return CompleteModuleResponse(module_id=module_id, is_completed=True, completed_at=progress.completed_at, message="Module marked as completed.")

@router.get("/progress/me", response_model=ProgressSummary)
async def read_my_progress(user: CurrentUser, db: DbSession) -> ProgressSummary:
    modules = load_catalog()["modules"]
    result = await db.scalars(select(ModuleProgress).where(ModuleProgress.user_id == user.id))
    progress_by_module = {item.module_id: item for item in result.all()}
    items = []
    for module in modules:
        progress = progress_by_module.get(module["id"])
        items.append(ProgressItem(
            module_id=module["id"],
            is_completed=bool(progress and progress.is_completed),
            assessment_score=progress.assessment_score if progress else None,
            completed_at=progress.completed_at if progress else None,
        ))
    completed = sum(1 for item in items if item.is_completed)
    return ProgressSummary(
        total_modules=len(modules),
        completed_modules=completed,
        completion_percent=round(completed * 100 / len(modules)) if modules else 0,
        items=items,
    )

from datetime import datetime
from pydantic import BaseModel

class ModuleSummary(BaseModel):
    id: str
    domain: str
    title: str
    level: str
    objectives: list[str]
    is_completed: bool = False
    assessment_score: int | None = None

class ModuleDetail(ModuleSummary):
    summary: str
    sections: list[dict[str, str]]
    takeaways: list[str]

class ProgressItem(BaseModel):
    module_id: str
    is_completed: bool
    assessment_score: int | None
    completed_at: datetime | None

class ProgressSummary(BaseModel):
    total_modules: int
    completed_modules: int
    completion_percent: int
    items: list[ProgressItem]

class CompleteModuleResponse(BaseModel):
    module_id: str
    is_completed: bool
    completed_at: datetime
    message: str

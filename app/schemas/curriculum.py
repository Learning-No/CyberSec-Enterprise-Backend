from datetime import datetime
from pydantic import BaseModel, Field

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

class AssessmentQuestion(BaseModel):
    id: str
    prompt: str
    choices: list[str]

class AssessmentResponse(BaseModel):
    module_id: str
    title: str
    pass_mark: int
    questions: list[AssessmentQuestion]

class AssessmentSubmission(BaseModel):
    answers: dict[str, str] = Field(min_length=1)

class AssessmentResult(BaseModel):
    module_id: str
    score: int
    passed: bool
    pass_mark: int
    correct_answers: int
    total_questions: int
    feedback: list[dict[str, str]]

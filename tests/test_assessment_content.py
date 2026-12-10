import json
from pathlib import Path

def test_all_curriculum_modules_have_valid_assessments():
    path = Path(__file__).resolve().parents[1] / "app" / "content" / "assessments.json"
    assessments = json.loads(path.read_text(encoding="utf-8"))
    assert len(assessments) == 16
    for module_id, assessment in assessments.items():
        assert assessment["pass_mark"] == 75
        assert len(assessment["questions"]) >= 4
        question_ids = [question["id"] for question in assessment["questions"]]
        assert len(question_ids) == len(set(question_ids))
        for question in assessment["questions"]:
            assert question["answer"] in question["choices"]
            assert question["explanation"]
            assert len(question["choices"]) == 4

def test_assessment_answers_are_not_part_of_public_question_schema():
    from app.schemas.curriculum import AssessmentQuestion
    assert set(AssessmentQuestion.model_fields) == {"id", "prompt", "choices"}

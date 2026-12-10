import pytest
from pydantic import ValidationError
from app.schemas.learning import AssignmentCreate, AssignmentReview, BookmarkCreate

def test_assignment_rejects_too_short_response():
    with pytest.raises(ValidationError):
        AssignmentCreate(module_id="web-security-foundations", title="Review", response_text="too short")

def test_assignment_accepts_bounded_response():
    payload = AssignmentCreate(
        module_id="web-security-foundations",
        title="Security review summary",
        response_text="This is a sufficiently detailed response describing controls and remediation.",
    )
    assert payload.module_id == "web-security-foundations"

def test_review_status_is_restricted():
    with pytest.raises(ValidationError):
        AssignmentReview(status="approved", feedback="Looks good and complete.")

def test_bookmark_requires_a_section():
    with pytest.raises(ValidationError):
        BookmarkCreate(module_id="web-security-foundations", section_title="")

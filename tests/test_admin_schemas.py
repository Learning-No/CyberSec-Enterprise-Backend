import pytest
from pydantic import ValidationError
from app.models import AuditLog, ContentRelease
from app.schemas.admin import ContentReleaseCreate, ContentReleaseReview

def test_content_release_requires_substantial_change_notes():
    with pytest.raises(ValidationError):
        ContentReleaseCreate(module_id="vapt-web", title="Lesson update", version="1.1", change_notes="tiny")

def test_content_release_accepts_bounded_proposal():
    item = ContentReleaseCreate(
        module_id="vapt-web-foundations",
        title="Update learning objectives",
        version="1.1.0",
        change_notes="Clarifies learning outcomes, adds references, and updates defensive validation guidance.",
    )
    assert item.version == "1.1.0"

def test_content_release_review_only_allows_defined_decisions():
    with pytest.raises(ValidationError):
        ContentReleaseReview(status="published", reviewer_notes="This is approved for release.")
    review = ContentReleaseReview(status="approved", reviewer_notes="Reviewed for clarity, accuracy, and safety.")
    assert review.status == "approved"

def test_admin_models_are_registered_for_migrations():
    assert AuditLog.__tablename__ == "audit_logs"
    assert ContentRelease.__tablename__ == "content_releases"
    assert "audit_logs" in AuditLog.metadata.tables
    assert "content_releases" in ContentRelease.metadata.tables

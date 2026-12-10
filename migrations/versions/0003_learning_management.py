"""Add learner bookmarks and assignment review workflow.

Revision ID: 0003_learning_management
Revises: 0002_module_progress
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "0003_learning_management"
down_revision = "0002_module_progress"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        "lesson_bookmarks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("module_id", sa.String(length=120), nullable=False),
        sa.Column("section_title", sa.String(length=180), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("user_id", "module_id", "section_title", name="uq_bookmark_user_module_section"),
    )
    op.create_index("ix_lesson_bookmarks_user_id", "lesson_bookmarks", ["user_id"])
    op.create_index("ix_lesson_bookmarks_module_id", "lesson_bookmarks", ["module_id"])
    op.create_table(
        "assignment_submissions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("module_id", sa.String(length=120), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("response_text", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False, server_default="submitted"),
        sa.Column("feedback", sa.Text(), nullable=True),
        sa.Column("reviewed_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_assignment_submissions_user_id", "assignment_submissions", ["user_id"])
    op.create_index("ix_assignment_submissions_module_id", "assignment_submissions", ["module_id"])

def downgrade() -> None:
    op.drop_index("ix_assignment_submissions_module_id", table_name="assignment_submissions")
    op.drop_index("ix_assignment_submissions_user_id", table_name="assignment_submissions")
    op.drop_table("assignment_submissions")
    op.drop_index("ix_lesson_bookmarks_module_id", table_name="lesson_bookmarks")
    op.drop_index("ix_lesson_bookmarks_user_id", table_name="lesson_bookmarks")
    op.drop_table("lesson_bookmarks")

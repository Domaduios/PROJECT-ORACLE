"""add applied_fixes table and enable PostgreSQL RLS

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-06 22:47:00
"""
from alembic import op
import sqlalchemy as sa


revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None

ALL_TABLES = [
    "alembic_version",
    "users",
    "audit_events",
    "projects",
    "analysis_jobs",
    "requirements",
    "scenarios",
    "test_runs",
    "test_cases",
    "applied_fixes",
    "improvement_suggestions",
    "test_plans",
    "generated_test_cases",
]


def upgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)

    if not insp.has_table("applied_fixes"):
        op.create_table(
            "applied_fixes",
            sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("analysis_id", sa.Integer(), nullable=True),
            sa.Column("file_path", sa.String(length=500), nullable=False),
            sa.Column("rule_id", sa.String(length=60), nullable=True),
            sa.Column("severity", sa.String(length=20), nullable=True),
            sa.Column("title", sa.String(length=300), nullable=True),
            sa.Column("problem", sa.Text(), nullable=True),
            sa.Column("explanation", sa.Text(), nullable=True),
            sa.Column("source", sa.String(length=80), nullable=True),
            sa.Column("diff", sa.Text(), nullable=True),
            sa.Column("original_content", sa.Text(), nullable=False),
            sa.Column("reverted_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        )
        op.create_index("ix_applied_fixes_project_id", "applied_fixes", ["project_id"])
        op.create_index("ix_applied_fixes_user_id", "applied_fixes", ["user_id"])

    if bind.dialect.name == "postgresql":
        for tbl in ALL_TABLES:
            op.execute(sa.text(f'ALTER TABLE public."{tbl}" ENABLE ROW LEVEL SECURITY'))


def downgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if insp.has_table("applied_fixes"):
        op.drop_table("applied_fixes")

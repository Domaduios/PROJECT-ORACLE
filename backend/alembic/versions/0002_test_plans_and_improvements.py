"""add improvement_suggestions, test_plans, and generated_test_cases

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-06 19:48:00
"""
from alembic import op
import sqlalchemy as sa


revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)

    if not insp.has_table("improvement_suggestions"):
        op.create_table(
            "improvement_suggestions",
            sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
            sa.Column("analysis_id", sa.Integer(), sa.ForeignKey("analysis_jobs.id", ondelete="SET NULL"), nullable=True),
            sa.Column("batch_id", sa.String(length=64), nullable=False),
            sa.Column("title", sa.String(length=300), nullable=False),
            sa.Column("description", sa.Text(), nullable=False),
            sa.Column("impact", sa.Text(), nullable=True),
            sa.Column("category", sa.String(length=60), nullable=True),
            sa.Column("priority", sa.String(length=20), nullable=False, server_default="medium"),
            sa.Column("health_score", sa.Float(), nullable=True),
            sa.Column("linked_file", sa.String(length=500), nullable=True),
            sa.Column("linked_rule_id", sa.String(length=80), nullable=True),
            sa.Column("status", sa.String(length=30), nullable=False, server_default="new"),
            sa.Column("source", sa.String(length=80), nullable=False, server_default="ai"),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        )
        op.create_index("ix_improvement_suggestions_project_id", "improvement_suggestions", ["project_id"])
        op.create_index("ix_improvement_suggestions_analysis_id", "improvement_suggestions", ["analysis_id"])
        op.create_index("ix_improvement_suggestions_batch_id", "improvement_suggestions", ["batch_id"])

    if not insp.has_table("test_plans"):
        op.create_table(
            "test_plans",
            sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
            sa.Column("analysis_id", sa.Integer(), sa.ForeignKey("analysis_jobs.id", ondelete="SET NULL"), nullable=True),
            sa.Column("title", sa.String(length=255), nullable=False),
            sa.Column("framework", sa.String(length=30), nullable=False),
            sa.Column("summary", sa.Text(), nullable=True),
            sa.Column("source_snapshot", sa.JSON(), nullable=True),
            sa.Column("status", sa.String(length=30), nullable=False, server_default="ready_for_review"),
            sa.Column("last_run_id", sa.Integer(), sa.ForeignKey("test_runs.id", ondelete="SET NULL"), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        )
        op.create_index("ix_test_plans_project_id", "test_plans", ["project_id"])
        op.create_index("ix_test_plans_analysis_id", "test_plans", ["analysis_id"])

    if not insp.has_table("generated_test_cases"):
        op.create_table(
            "generated_test_cases",
            sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
            sa.Column("plan_id", sa.Integer(), sa.ForeignKey("test_plans.id", ondelete="CASCADE"), nullable=False),
            sa.Column("project_id", sa.Integer(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
            sa.Column("name", sa.String(length=255), nullable=False),
            sa.Column("description", sa.Text(), nullable=False),
            sa.Column("target_file", sa.String(length=500), nullable=False),
            sa.Column("target_symbol", sa.String(length=200), nullable=True),
            sa.Column("category", sa.String(length=40), nullable=False),
            sa.Column("priority", sa.String(length=20), nullable=False, server_default="medium"),
            sa.Column("expected_behavior", sa.Text(), nullable=False),
            sa.Column("reason", sa.Text(), nullable=False),
            sa.Column("origin", sa.String(length=30), nullable=False, server_default="ai_generated"),
            sa.Column("executable", sa.Boolean(), nullable=False, server_default=sa.true()),
            sa.Column("non_executable_reason", sa.Text(), nullable=True),
            sa.Column("assumptions", sa.JSON(), nullable=True),
            sa.Column("code", sa.Text(), nullable=True),
            sa.Column("nodeid", sa.String(length=400), nullable=True),
            sa.Column("review_status", sa.String(length=30), nullable=False, server_default="needs_review"),
            sa.Column("execution_status", sa.String(length=30), nullable=False, server_default="not_run"),
            sa.Column("last_run_id", sa.Integer(), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        )
        op.create_index("ix_generated_test_cases_plan_id", "generated_test_cases", ["plan_id"])
        op.create_index("ix_generated_test_cases_project_id", "generated_test_cases", ["project_id"])


def downgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if insp.has_table("generated_test_cases"):
        op.drop_table("generated_test_cases")
    if insp.has_table("test_plans"):
        op.drop_table("test_plans")
    if insp.has_table("improvement_suggestions"):
        op.drop_table("improvement_suggestions")

"""add project lifecycle, github sync tracking, source_commit, and performance indexes

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-06 23:18:30
"""
from alembic import op
import sqlalchemy as sa


revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def _add_col_if_missing(insp, table: str, column: sa.Column):
    cols = {c["name"] for c in insp.get_columns(table)}
    if column.name not in cols:
        op.add_column(table, column)


def _create_idx_if_missing(insp, idx_name: str, table: str, columns: list[str]):
    existing = {i["name"] for i in insp.get_indexes(table)}
    if idx_name not in existing:
        op.create_index(idx_name, table, columns)


def upgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)

    # Project lifecycle + indexing + GitHub sync columns
    for col in [
        sa.Column("lifecycle_status", sa.String(length=40), nullable=False, server_default="created"),
        sa.Column("lifecycle_error", sa.Text(), nullable=True),
        sa.Column("source_metadata", sa.JSON(), nullable=True),
        sa.Column("last_indexed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("repo_owner", sa.String(length=120), nullable=True),
        sa.Column("repo_name", sa.String(length=150), nullable=True),
        sa.Column("last_synced_commit", sa.String(length=100), nullable=True),
        sa.Column("last_synced_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("sync_status", sa.String(length=40), nullable=False, server_default="idle"),
        sa.Column("sync_error", sa.Text(), nullable=True),
        sa.Column("remote_commit", sa.String(length=100), nullable=True),
        sa.Column("reanalysis_required", sa.Boolean(), nullable=False, server_default=sa.false()),
    ]:
        _add_col_if_missing(insp, "projects", col)

    _add_col_if_missing(insp, "analysis_jobs", sa.Column("source_commit", sa.String(length=100), nullable=True))
    _add_col_if_missing(insp, "test_runs", sa.Column("source_commit", sa.String(length=100), nullable=True))

    # Performance indexes matching dashboard, list, and history query patterns
    _create_idx_if_missing(insp, "ix_projects_owner_status", "projects", ["owner_id", "status"])
    _create_idx_if_missing(insp, "ix_analysis_jobs_project_status_id", "analysis_jobs", ["project_id", "status", "id"])
    _create_idx_if_missing(insp, "ix_test_runs_project_id_desc", "test_runs", ["project_id", "id"])
    _create_idx_if_missing(insp, "ix_scenarios_project_id_desc", "scenarios", ["project_id", "id"])
    _create_idx_if_missing(insp, "ix_test_plans_project_id_desc", "test_plans", ["project_id", "id"])
    _create_idx_if_missing(insp, "ix_improvement_suggestions_project_status", "improvement_suggestions", ["project_id", "status"])
    _create_idx_if_missing(insp, "ix_audit_events_project_user_id", "audit_events", ["project_id", "user_id", "id"])


def downgrade():
    bind = op.get_bind()
    insp = sa.inspect(bind)
    for idx_name, tbl in [
        ("ix_audit_events_project_user_id", "audit_events"),
        ("ix_improvement_suggestions_project_status", "improvement_suggestions"),
        ("ix_test_plans_project_id_desc", "test_plans"),
        ("ix_scenarios_project_id_desc", "scenarios"),
        ("ix_test_runs_project_id_desc", "test_runs"),
        ("ix_analysis_jobs_project_status_id", "analysis_jobs"),
        ("ix_projects_owner_status", "projects"),
    ]:
        existing = {i["name"] for i in insp.get_indexes(tbl)}
        if idx_name in existing:
            op.drop_index(idx_name, table_name=tbl)

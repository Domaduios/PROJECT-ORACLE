"""
All SQLAlchemy models for PROJECT ORACLE.

Ownership: every resource hangs off a Project, and every Project has an
owner_id. All queries go through app.api.deps.get_owned_project.
"""
import enum
from pathlib import Path

from sqlalchemy import (
    JSON, Boolean, Column, DateTime, Enum as SQLEnum, Float, ForeignKey, Integer, String, Text, func,
)
from sqlalchemy.orm import relationship

from app.core.database import Base
from app.models.audit import AuditEvent  # noqa: F401  (register table)


class ProjectStatus(str, enum.Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    DELETED = "deleted"


class JobStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TestStatus(str, enum.Enum):
    AWAITING_APPROVAL = "awaiting_approval"
    QUEUED = "queued"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    BLOCKED = "blocked"
    CANCELLED = "cancelled"
    ERROR = "error"


class SuggestionStatus(str, enum.Enum):
    SUGGESTED = "suggested"  # AI/demo draft, not reviewed
    APPROVED = "approved"
    REJECTED = "rejected"


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    # Non-secret AI preferences (keys live only in server env)
    ai_provider = Column(String(50), nullable=True)
    ai_model = Column(String(100), nullable=True)
    ai_send_source = Column(Boolean, default=False, nullable=False)  # data minimisation: off by default
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    projects = relationship("Project", back_populates="owner", cascade="all, delete-orphan")


class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(SQLEnum(ProjectStatus), default=ProjectStatus.ACTIVE, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    is_demo = Column(Boolean, default=False, nullable=False)
    repository_url = Column(String(500), nullable=True)
    repository_type = Column(String(50), nullable=True)  # upload | git | demo
    repository_branch = Column(String(100), nullable=True)
    repository_commit = Column(String(100), nullable=True)
    repository_path = Column(String(500), nullable=True)
    lifecycle_status = Column(String(40), default="created", nullable=False)
    lifecycle_error = Column(Text, nullable=True)
    source_metadata = Column(JSON, nullable=True)
    last_indexed_at = Column(DateTime(timezone=True), nullable=True)
    repo_owner = Column(String(120), nullable=True)
    repo_name = Column(String(150), nullable=True)
    last_synced_commit = Column(String(100), nullable=True)
    last_synced_at = Column(DateTime(timezone=True), nullable=True)
    sync_status = Column(String(40), default="idle", nullable=False)
    sync_error = Column(Text, nullable=True)
    remote_commit = Column(String(100), nullable=True)
    reanalysis_required = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    owner = relationship("User", back_populates="projects")
    analysis_jobs = relationship("AnalysisJob", back_populates="project", cascade="all, delete-orphan")
    scenarios = relationship("Scenario", back_populates="project", cascade="all, delete-orphan")
    requirements = relationship("Requirement", back_populates="project", cascade="all, delete-orphan")
    test_runs = relationship("TestRun", back_populates="project", cascade="all, delete-orphan")
    improvement_suggestions = relationship("ImprovementSuggestion", back_populates="project", cascade="all, delete-orphan")
    test_plans = relationship("TestPlan", back_populates="project", cascade="all, delete-orphan")

    @property
    def has_repository(self) -> bool:
        return bool(self.repository_path and Path(self.repository_path).is_dir())

    @property
    def source_status(self) -> str:
        if self.has_repository:
            if self.repository_type == "git":
                return "github_connected" if "github.com" in (self.repository_url or "").lower() else "git_connected"
            return "zip_uploaded"
        if self.repository_type in ("git", "upload"):
            return "source_missing"
        return "empty"


class AnalysisJob(Base):
    __tablename__ = "analysis_jobs"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(SQLEnum(JobStatus), default=JobStatus.PENDING, nullable=False)
    findings = Column(JSON, nullable=True)  # list[Finding] with provenance
    metrics = Column(JSON, nullable=True)
    graph = Column(JSON, nullable=True)  # {nodes, edges}
    coverage = Column(JSON, nullable=True)  # per-language analyzer coverage + limitations
    summary = Column(Text, nullable=True)
    ai_summary = Column(Text, nullable=True)
    ai_source = Column(String(50), nullable=True)  # "openai:gpt-4o-mini" | None
    source_commit = Column(String(100), nullable=True)
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", back_populates="analysis_jobs")


class Scenario(Base):
    __tablename__ = "scenarios"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    batch_id = Column(String(64), nullable=False, index=True)  # groups alternatives for one change request
    change_description = Column(Text, nullable=False)
    title = Column(String(255), nullable=False)
    approach = Column(Text, nullable=False)
    complexity = Column(Float, nullable=True)  # 1-10 (estimate)
    risk = Column(Float, nullable=True)  # 1-10 (estimate)
    performance_impact = Column(Text, nullable=True)
    maintainability = Column(Float, nullable=True)  # 1-10 (estimate)
    effort_hours_low = Column(Float, nullable=True)
    effort_hours_high = Column(Float, nullable=True)
    pros = Column(JSON, nullable=True)
    cons = Column(JSON, nullable=True)
    assumptions = Column(JSON, nullable=True)
    affected_files = Column(JSON, nullable=True)  # each: {path, evidence: "graph"|"ai"}
    test_impact = Column(JSON, nullable=True)
    confidence = Column(Float, nullable=True)  # 0-1
    confidence_reason = Column(Text, nullable=True)
    source = Column(String(80), nullable=False, default="demo")  # provider:model or "demo"
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", back_populates="scenarios")


class Requirement(Base):
    __tablename__ = "requirements"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    key = Column(String(30), nullable=False)  # e.g. REQ-1
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    acceptance_criteria = Column(Text, nullable=True)
    priority = Column(String(20), default="medium", nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", back_populates="requirements")
    test_cases = relationship("TestCase", back_populates="requirement", cascade="all, delete-orphan")


class TestCase(Base):
    __tablename__ = "test_cases"
    id = Column(Integer, primary_key=True, index=True)
    requirement_id = Column(Integer, ForeignKey("requirements.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    kind = Column(String(20), nullable=False)  # positive | negative | boundary | security
    steps = Column(Text, nullable=True)
    expected_result = Column(Text, nullable=True)
    status = Column(SQLEnum(SuggestionStatus), default=SuggestionStatus.SUGGESTED, nullable=False)
    source = Column(String(80), nullable=False, default="manual")  # manual | demo | provider:model
    linked_test_id = Column(String(300), nullable=True)  # e.g. tests/test_cart.py::test_total
    last_result = Column(String(20), nullable=True)  # passed | failed | not_run
    last_run_id = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    requirement = relationship("Requirement", back_populates="test_cases")


class TestRun(Base):
    __tablename__ = "test_runs"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(SQLEnum(TestStatus), default=TestStatus.AWAITING_APPROVAL, nullable=False)
    framework = Column(String(30), nullable=False)  # allowlisted key, e.g. "pytest"
    command_display = Column(String(300), nullable=False)  # human-readable, NOT executed as a string
    plan = Column(JSON, nullable=True)
    runner = Column(String(30), nullable=True)  # docker | disabled
    exit_code = Column(Integer, nullable=True)
    stdout = Column(Text, nullable=True)
    stderr = Column(Text, nullable=True)
    output_truncated = Column(Boolean, default=False, nullable=False)
    duration_seconds = Column(Float, nullable=True)
    tests_total = Column(Integer, nullable=True)
    tests_passed = Column(Integer, nullable=True)
    tests_failed = Column(Integer, nullable=True)
    tests_skipped = Column(Integer, nullable=True)
    results = Column(JSON, nullable=True)  # [{nodeid, outcome}]
    blocked_reason = Column(Text, nullable=True)
    source_commit = Column(String(100), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    project = relationship("Project", back_populates="test_runs")


class AppliedFix(Base):
    """An AI fix written to a repository file. Keeps the original text so it can be undone."""
    __tablename__ = "applied_fixes"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    analysis_id = Column(Integer, nullable=True)
    file_path = Column(String(500), nullable=False)
    rule_id = Column(String(60), nullable=True)
    severity = Column(String(20), nullable=True)
    title = Column(String(300), nullable=True)
    problem = Column(Text, nullable=True)
    explanation = Column(Text, nullable=True)
    source = Column(String(80), nullable=True)
    diff = Column(Text, nullable=True)
    original_content = Column(Text, nullable=False)
    reverted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ImprovementSuggestion(Base):
    __tablename__ = "improvement_suggestions"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    analysis_id = Column(Integer, ForeignKey("analysis_jobs.id", ondelete="SET NULL"), nullable=True, index=True)
    batch_id = Column(String(64), nullable=False, index=True)
    title = Column(String(300), nullable=False)
    description = Column(Text, nullable=False)
    impact = Column(Text, nullable=True)
    category = Column(String(60), nullable=True)
    priority = Column(String(20), default="medium", nullable=False)
    health_score = Column(Float, nullable=True)
    linked_file = Column(String(500), nullable=True)
    linked_rule_id = Column(String(80), nullable=True)
    status = Column(String(30), default="new", nullable=False)  # new | reviewed | approved | rejected | in_progress | completed
    source = Column(String(80), default="ai", nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    project = relationship("Project", back_populates="improvement_suggestions")


class TestPlan(Base):
    __tablename__ = "test_plans"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    analysis_id = Column(Integer, ForeignKey("analysis_jobs.id", ondelete="SET NULL"), nullable=True, index=True)
    title = Column(String(255), nullable=False)
    framework = Column(String(30), nullable=False)  # pytest | node-test | manual
    summary = Column(Text, nullable=True)
    source_snapshot = Column(JSON, nullable=True)
    status = Column(String(30), default="ready_for_review", nullable=False)  # ready_for_review | approved | executed
    last_run_id = Column(Integer, ForeignKey("test_runs.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    project = relationship("Project", back_populates="test_plans")
    cases = relationship("GeneratedTestCase", back_populates="plan", cascade="all, delete-orphan")


class GeneratedTestCase(Base):
    __tablename__ = "generated_test_cases"
    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("test_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    target_file = Column(String(500), nullable=False)
    target_symbol = Column(String(200), nullable=True)
    category = Column(String(40), nullable=False)
    priority = Column(String(20), default="medium", nullable=False)
    expected_behavior = Column(Text, nullable=False)
    reason = Column(Text, nullable=False)
    origin = Column(String(30), default="ai_generated", nullable=False)  # existing | ai_generated
    executable = Column(Boolean, default=True, nullable=False)
    non_executable_reason = Column(Text, nullable=True)
    assumptions = Column(JSON, nullable=True)
    code = Column(Text, nullable=True)
    nodeid = Column(String(400), nullable=True)
    review_status = Column(String(30), default="needs_review", nullable=False)  # needs_review | approved | rejected | not_executable
    execution_status = Column(String(30), default="not_run", nullable=False)  # not_run | passed | failed | skipped | error | not_executable
    last_run_id = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    plan = relationship("TestPlan", back_populates="cases")


__all__ = [
    "AuditEvent", "User", "Project", "ProjectStatus", "AnalysisJob", "JobStatus", "Scenario",
    "Requirement", "TestCase", "SuggestionStatus", "TestRun", "TestStatus", "AppliedFix",
    "ImprovementSuggestion", "TestPlan", "GeneratedTestCase",
]

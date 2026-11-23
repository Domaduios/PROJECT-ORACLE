"""
Pydantic request/response schemas. Request models use extra="forbid" so
unknown fields (e.g. owner_id, is_superuser) are rejected — mass-assignment defence.
"""
from datetime import datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class _Req(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class _Resp(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---- auth
class UserCreate(_Req):
    email: EmailStr
    username: str = Field(min_length=3, max_length=50, pattern=r"^[A-Za-z0-9_.-]+$")
    password: str = Field(min_length=10, max_length=128)
    full_name: Optional[str] = Field(default=None, max_length=120)


class UserLogin(_Req):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserResponse(_Resp):
    id: int
    email: str
    username: str
    full_name: Optional[str]
    is_active: bool
    created_at: Optional[datetime]


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"  # nosec B105 - OAuth token type, not a secret
    user: UserResponse


class UserUpdate(_Req):
    full_name: Optional[str] = Field(default=None, max_length=120)


# ---- projects
class ProjectCreate(_Req):
    name: str = Field(min_length=1, max_length=120)
    description: Optional[str] = Field(default=None, max_length=2000)
    repository_url: Optional[str] = Field(default=None, max_length=500)


class ProjectUpdate(_Req):
    name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    description: Optional[str] = Field(default=None, max_length=2000)
    status: Optional[Literal["active", "archived"]] = None


class ProjectResponse(_Resp):
    id: int
    name: str
    description: Optional[str]
    status: str
    is_demo: bool
    repository_url: Optional[str]
    repository_type: Optional[str]
    repository_branch: Optional[str]
    repository_commit: Optional[str]
    created_at: Optional[datetime]

    @field_validator("status", mode="before")
    @classmethod
    def _enum(cls, v: Any) -> str:
        return getattr(v, "value", v)


class GitConnectRequest(_Req):
    url: str = Field(min_length=10, max_length=300)
    branch: Optional[str] = Field(default=None, max_length=100)


class RepoFileResponse(BaseModel):
    path: str
    size: int


# ---- analysis
class AnalysisJobResponse(_Resp):
    id: int
    project_id: int
    status: str
    findings: Optional[list[dict]]
    metrics: Optional[dict]
    coverage: Optional[dict]
    summary: Optional[str]
    ai_summary: Optional[str]
    ai_source: Optional[str]
    error_message: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: Optional[datetime]

    @field_validator("status", mode="before")
    @classmethod
    def _enum(cls, v: Any) -> str:
        return getattr(v, "value", v)


class AnalysisJobSummary(_Resp):
    id: int
    status: str
    metrics: Optional[dict]
    created_at: Optional[datetime]
    completed_at: Optional[datetime]
    ai_source: Optional[str]

    @field_validator("status", mode="before")
    @classmethod
    def _enum(cls, v: Any) -> str:
        return getattr(v, "value", v)


# ---- scenarios
class ScenarioRequest(_Req):
    change_description: str = Field(min_length=10, max_length=4000)


class ScenarioResponse(_Resp):
    id: int
    batch_id: str
    change_description: str
    title: str
    approach: str
    complexity: Optional[float]
    risk: Optional[float]
    maintainability: Optional[float]
    performance_impact: Optional[str]
    effort_hours_low: Optional[float]
    effort_hours_high: Optional[float]
    pros: Optional[list[str]]
    cons: Optional[list[str]]
    assumptions: Optional[list[str]]
    affected_files: Optional[list[dict]]
    test_impact: Optional[list[str]]
    confidence: Optional[float]
    confidence_reason: Optional[str]
    source: str
    created_at: Optional[datetime]


class ScenarioBatchResponse(BaseModel):
    batch_id: str
    source: str
    is_demo: bool
    fewer_than_three_reason: Optional[str]
    scenarios: list[ScenarioResponse]


# ---- requirements & test cases
class RequirementCreate(_Req):
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=3, max_length=4000)
    acceptance_criteria: Optional[str] = Field(default=None, max_length=4000)
    priority: Literal["low", "medium", "high", "critical"] = "medium"


class TestCaseResponse(_Resp):
    id: int
    requirement_id: int
    title: str
    kind: str
    steps: Optional[str]
    expected_result: Optional[str]
    status: str
    source: str
    linked_test_id: Optional[str]
    last_result: Optional[str]
    last_run_id: Optional[int]

    @field_validator("status", mode="before")
    @classmethod
    def _enum(cls, v: Any) -> str:
        return getattr(v, "value", v)


class RequirementResponse(_Resp):
    id: int
    key: str
    title: str
    description: str
    acceptance_criteria: Optional[str]
    priority: str
    created_at: Optional[datetime]
    test_cases: list[TestCaseResponse] = []


class TestCaseCreate(_Req):
    title: str = Field(min_length=3, max_length=200)
    kind: Literal["positive", "negative", "boundary", "security"]
    steps: Optional[str] = Field(default=None, max_length=2000)
    expected_result: Optional[str] = Field(default=None, max_length=1000)


class TestCaseReview(_Req):
    status: Optional[Literal["approved", "rejected", "suggested"]] = None
    linked_test_id: Optional[str] = Field(default=None, max_length=300, pattern=r"^[A-Za-z0-9_./:\[\]\-]*$")
    title: Optional[str] = Field(default=None, min_length=3, max_length=200)
    steps: Optional[str] = Field(default=None, max_length=2000)
    expected_result: Optional[str] = Field(default=None, max_length=1000)


# ---- test runs
class TestRunCreate(_Req):
    framework: Literal["pytest", "node-test"]


class TestRunResponse(_Resp):
    id: int
    project_id: int
    status: str
    framework: str
    command_display: str
    plan: Optional[dict]
    runner: Optional[str]
    exit_code: Optional[int]
    stdout: Optional[str]
    stderr: Optional[str]
    output_truncated: bool
    duration_seconds: Optional[float]
    tests_total: Optional[int]
    tests_passed: Optional[int]
    tests_failed: Optional[int]
    tests_skipped: Optional[int]
    results: Optional[list[dict]]
    blocked_reason: Optional[str]
    approved_at: Optional[datetime]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: Optional[datetime]

    @field_validator("status", mode="before")
    @classmethod
    def _enum(cls, v: Any) -> str:
        return getattr(v, "value", v)


# ---- settings
class AISettingsUpdate(_Req):
    provider: Optional[Literal["auto", "openai", "anthropic", "ollama", "demo"]] = None
    model: Optional[str] = Field(default=None, max_length=100, pattern=r"^[A-Za-z0-9_.:/-]*$")
    send_source: Optional[bool] = None

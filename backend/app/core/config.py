"""
Application configuration, loaded from environment variables / .env.

Secrets (SECRET_KEY, provider API keys) are only ever read server-side and
are never returned by any API endpoint.
"""
import secrets
from functools import cached_property
from typing import Optional

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=True, extra="ignore")

    PROJECT_NAME: str = "PROJECT ORACLE"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = "development"  # development | test | production

    SECRET_KEY: str = ""
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 12
    ALGORITHM: str = "HS256"

    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    DATABASE_URL: str = "sqlite:///./oracle.db"
    AUTO_CREATE_TABLES: bool = False  # tests/dev convenience; production uses Alembic

    # AI providers (keys are optional; Local AI Engine is used when absent)
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"  # any OpenAI-compatible endpoint
    OPENAI_MODEL: str = "gpt-4o-mini"
    ANTHROPIC_API_KEY: Optional[str] = None
    ANTHROPIC_MODEL: str = "claude-3-5-haiku-latest"
    # Ollama Cloud (native API, not OpenAI-compatible)
    OLLAMA_API_KEY: Optional[str] = None
    OLLAMA_BASE_URL: str = "https://api.ollama.com"
    OLLAMA_MODEL: str = "gemma4:31b-cloud"
    DEFAULT_AI_PROVIDER: str = "auto"  # auto | openai | anthropic | ollama | local
    AI_TIMEOUT_SECONDS: float = 120.0
    AI_MAX_RETRIES: int = 2
    AI_MAX_OUTPUT_TOKENS: int = 2500
    AI_MAX_INPUT_CHARS: int = 24000

    GIT_INTEGRATION_ENABLED: bool = True
    GITHUB_SYNC_ENABLED: bool = True
    GITHUB_SYNC_INTERVAL_SECONDS: int = 60
    GITHUB_WEBHOOK_SECRET: Optional[str] = None

    # Sandbox. Disabled by default: must be explicitly enabled on a host where
    # Docker is available and the risk of a docker-socket-capable runner is accepted.
    SANDBOX_ENABLED: bool = False
    SANDBOX_CPU_LIMIT: str = "1.0"
    SANDBOX_MEMORY_LIMIT: str = "512m"
    SANDBOX_PIDS_LIMIT: int = 128
    SANDBOX_TIMEOUT_SECONDS: int = 120
    SANDBOX_MAX_OUTPUT_BYTES: int = 200_000
    SANDBOX_PYTHON_IMAGE: str = "oracle-sandbox-python:latest"
    SANDBOX_NODE_IMAGE: str = "node:20-alpine"
    MAX_CONCURRENT_TESTS_PER_USER: int = 1

    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024
    MAX_REQUEST_BODY: int = 1 * 1024 * 1024  # JSON bodies
    UPLOAD_STORAGE_PATH: str = "./storage/uploads"

    LOG_LEVEL: str = "INFO"
    ENABLE_API_DOCS: bool = True
    DEMO_MODE_ENABLED: bool = False

    @model_validator(mode="after")
    def _check(self) -> "Settings":
        if not self.SECRET_KEY:
            if self.ENVIRONMENT == "production":
                raise ValueError("SECRET_KEY must be set in production")
            # Ephemeral dev key: tokens are invalidated on restart.
            self.SECRET_KEY = secrets.token_urlsafe(48)
        if self.ENVIRONMENT == "production":
            if len(self.SECRET_KEY) < 32:
                raise ValueError("SECRET_KEY must be at least 32 characters in production")
            if "*" in self.CORS_ORIGINS:
                raise ValueError("Wildcard CORS is not allowed in production")
        if self.DATABASE_URL.startswith("postgres://"):
            # Render/Heroku style URLs
            self.DATABASE_URL = self.DATABASE_URL.replace("postgres://", "postgresql://", 1)
        return self

    @cached_property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT == "production"


settings = Settings()

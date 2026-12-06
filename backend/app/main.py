"""
PROJECT ORACLE — FastAPI application entry point.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.api.endpoints import analysis, auth, platform, projects, requirements, scenarios, test_runner
from app.core.config import settings
from app.core.database import Base, SessionLocal, engine
from app.core.security import redact_sensitive_data
from app.services.github_sync import start_github_sync_loop, stop_github_sync_loop


class RedactingFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return redact_sensitive_data(super().format(record))


_handler = logging.StreamHandler()
_handler.setFormatter(RedactingFormatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO), handlers=[_handler], force=True)
logger = logging.getLogger("oracle")

# create_all only adds missing tables (e.g. applied_fixes) and never alters existing ones.
if settings.AUTO_CREATE_TABLES or settings.DATABASE_URL.startswith("sqlite"):
    Base.metadata.create_all(bind=engine)

@asynccontextmanager
async def lifespan(_app: FastAPI):
    start_github_sync_loop(SessionLocal)
    try:
        yield
    finally:
        stop_github_sync_loop()


docs = settings.ENABLE_API_DOCS and not settings.is_production
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    docs_url="/docs" if docs else None,
    redoc_url=None,
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json" if docs else None,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=False,  # bearer tokens, no cookies → no CSRF surface
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def security_middleware(request: Request, call_next):
    # Body-size limit for non-upload requests (uploads are streamed and capped separately).
    cl = request.headers.get("content-length")
    is_upload = request.url.path.endswith("/upload") or "/apply-fix/" in request.url.path
    limit = settings.MAX_UPLOAD_SIZE + 1024 * 1024 if is_upload else settings.MAX_REQUEST_BODY
    if cl and cl.isdigit() and int(cl) > limit:
        return JSONResponse(status_code=413, content={"detail": "Request body too large"})
    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
    response.headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
    if not request.url.path.startswith("/docs"):
        response.headers.setdefault("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'")
    if settings.is_production:
        response.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
    response.headers.setdefault("Cache-Control", "no-store")
    return response


@app.exception_handler(RequestValidationError)
async def validation_handler(request: Request, exc: RequestValidationError):
    # Don't echo submitted values (could include passwords).
    errors = [{"loc": e.get("loc"), "msg": e.get("msg"), "type": e.get("type")} for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": "Validation error", "errors": errors})


@app.exception_handler(Exception)
async def unhandled(request: Request, exc: Exception):
    logger.exception("Unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "version": settings.VERSION}


@app.get("/ready", tags=["Health"])
def ready():
    try:
        with SessionLocal() as db:
            db.execute(text("SELECT 1"))
    except Exception:
        return JSONResponse(status_code=503, content={"status": "unavailable", "database": "down"})
    return {"status": "ready", "database": "ok"}


P = settings.API_V1_PREFIX
app.include_router(auth.router, prefix=f"{P}/auth", tags=["Auth"])
app.include_router(projects.router, prefix=f"{P}/projects", tags=["Projects"])
app.include_router(analysis.router, prefix=P, tags=["Analysis"])
app.include_router(scenarios.router, prefix=P, tags=["Scenarios"])
app.include_router(requirements.router, prefix=P, tags=["Requirements"])
app.include_router(test_runner.router, prefix=P, tags=["Test runner"])
app.include_router(platform.router, prefix=P, tags=["Platform"])
app.add_api_route(f"{P}/webhooks/github", projects.github_webhook, methods=["POST"], tags=["Webhooks"])

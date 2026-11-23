"""
Audit logging helper. Details are redacted before persisting.
"""
import json
import logging
from typing import Any, Optional

from sqlalchemy.orm import Session

from app.core.security import redact_sensitive_data
from app.models.audit import AuditEvent

logger = logging.getLogger("oracle.audit")


def audit(db: Session, user_id: Optional[int], action: str, project_id: Optional[int] = None, details: Any = None) -> None:
    safe_details = None
    if details is not None:
        safe_details = json.loads(redact_sensitive_data(json.dumps(details, default=str)))
    try:
        db.add(AuditEvent(user_id=user_id, action=action, project_id=project_id, details=safe_details))
        db.commit()
    except Exception:  # audit must never break the request
        db.rollback()
        logger.exception("Failed to write audit event %s", action)

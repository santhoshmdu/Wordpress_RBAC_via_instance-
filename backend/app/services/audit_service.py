"""
Audit Service - Log all system events for compliance
"""
from datetime import datetime
from typing import Optional, Any
from sqlalchemy.orm import Session
from ..models import AuditLog
from ..database import SessionLocal


class AuditService:
    """Service for logging audit events"""
    
    @staticmethod
    def log_event(
        db: Session,
        event_type: str,
        actor_user_id: Optional[str] = None,
        target_user_id: Optional[str] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        metadata: Optional[dict] = None
    ) -> AuditLog:
        """Log an audit event"""
        audit_log = AuditLog(
            event_type=event_type,
            actor_user_id=actor_user_id,
            target_user_id=target_user_id,
            resource_type=resource_type,
            resource_id=resource_id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata_info=metadata
        )
        db.add(audit_log)
        db.commit()
        db.refresh(audit_log)
        return audit_log
    
    @staticmethod
    def log_login_success(db: Session, user_id: str, ip_address: str = None, user_agent: str = None):
        return AuditService.log_event(
            db=db,
            event_type="LOGIN_SUCCESS",
            actor_user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent
        )
    
    @staticmethod
    def log_login_failed(db: Session, email: str, ip_address: str = None, reason: str = None):
        return AuditService.log_event(
            db=db,
            event_type="LOGIN_FAILED",
            ip_address=ip_address,
            metadata={"email": email, "reason": reason}
        )
    
    @staticmethod
    def log_password_reset_requested(db: Session, user_id: str, ip_address: str = None):
        return AuditService.log_event(
            db=db,
            event_type="PASSWORD_RESET_REQUESTED",
            actor_user_id=user_id,
            ip_address=ip_address
        )
    
    @staticmethod
    def log_password_changed(db: Session, user_id: str, ip_address: str = None):
        return AuditService.log_event(
            db=db,
            event_type="PASSWORD_CHANGED",
            actor_user_id=user_id,
            ip_address=ip_address
        )
    
    @staticmethod
    def log_user_created(db: Session, actor_id: str, target_id: str, metadata: dict = None):
        return AuditService.log_event(
            db=db,
            event_type="USER_CREATED",
            actor_user_id=actor_id,
            target_user_id=target_id,
            resource_type="USER",
            resource_id=target_id,
            metadata=metadata
        )
    
    @staticmethod
    def log_role_assigned(db: Session, actor_id: str, target_id: str, role_id: str):
        return AuditService.log_event(
            db=db,
            event_type="ROLE_ASSIGNED",
            actor_user_id=actor_id,
            target_user_id=target_id,
            resource_type="ROLE",
            resource_id=role_id,
            metadata={"role_id": role_id}
        )
    
    @staticmethod
    def log_workflow_transition(
        db: Session,
        actor_id: str,
        resource_type: str,
        resource_id: str,
        from_state: str,
        to_state: str
    ):
        return AuditService.log_event(
            db=db,
            event_type="WORKFLOW_TRANSITION",
            actor_user_id=actor_id,
            resource_type=resource_type,
            resource_id=resource_id,
            metadata={"from_state": from_state, "to_state": to_state}
        )


audit_service = AuditService()

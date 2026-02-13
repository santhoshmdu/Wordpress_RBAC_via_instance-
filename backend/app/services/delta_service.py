"""
Delta Service - Business logic for delta management
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from app.models import Delta, User, EntityType, ChangeType
from typing import List, Optional, Dict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


def get_deltas_with_filters(
    db: Session,
    status: Optional[str] = None,
    instance_id: Optional[str] = None,
    entity_type: Optional[str] = None,
    author_user_id: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
) -> tuple[List[Delta], int]:
    """Get deltas with filters and pagination"""
    query = db.query(Delta)
    
    # Apply filters
    if status:
        query = query.filter(Delta.status == status)
    if instance_id:
        query = query.filter(Delta.instance_id == instance_id)
    if entity_type:
        query = query.filter(Delta.entity_type == entity_type)
    if author_user_id:
        query = query.filter(Delta.author_user_id == author_user_id)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    deltas = query.order_by(Delta.created_at.desc()).limit(limit).offset(offset).all()
    
    return deltas, total


def get_delta_by_id(db: Session, delta_id: int) -> Optional[Delta]:
    """Get a single delta by ID"""
    return db.query(Delta).filter(Delta.id == delta_id).first()


def approve_delta(db: Session, delta_id: int, reviewer_id: str) -> Delta:
    """Approve a delta"""
    delta = get_delta_by_id(db, delta_id)
    if not delta:
        raise ValueError(f"Delta {delta_id} not found")
    
    if delta.status == "APPROVED":
        raise ValueError(f"Delta {delta_id} is already approved")
    
    delta.status = "APPROVED"
    delta.reviewed_by = reviewer_id
    delta.reviewed_at = datetime.utcnow()
    
    db.commit()
    db.refresh(delta)
    
    logger.info(f"Delta {delta_id} approved by {reviewer_id}")
    return delta


def reject_delta(db: Session, delta_id: int, reviewer_id: str, reason: Optional[str] = None) -> Delta:
    """Reject a delta"""
    delta = get_delta_by_id(db, delta_id)
    if not delta:
        raise ValueError(f"Delta {delta_id} not found")
    
    if delta.status == "REJECTED":
        raise ValueError(f"Delta {delta_id} is already rejected")
    
    delta.status = "REJECTED"
    delta.reviewed_by = reviewer_id
    delta.reviewed_at = datetime.utcnow()
    
    # Store rejection reason in diff_content if provided
    if reason:
        if not delta.diff_content:
            delta.diff_content = {}
        delta.diff_content['rejection_reason'] = reason
    
    db.commit()
    db.refresh(delta)
    
    logger.info(f"Delta {delta_id} rejected by {reviewer_id}")
    return delta


def bulk_approve_deltas(db: Session, delta_ids: List[int], reviewer_id: str) -> Dict[str, int]:
    """Bulk approve multiple deltas"""
    approved = 0
    failed = 0
    
    for delta_id in delta_ids:
        try:
            approve_delta(db, delta_id, reviewer_id)
            approved += 1
        except Exception as e:
            logger.error(f"Failed to approve delta {delta_id}: {e}")
            failed += 1
    
    return {"approved": approved, "failed": failed}


def update_delta(db: Session, delta_id: int, updates: dict) -> Delta:
    """Update delta fields"""
    delta = get_delta_by_id(db, delta_id)
    if not delta:
        raise ValueError(f"Delta {delta_id} not found")
    
    for key, value in updates.items():
        if hasattr(delta, key):
            setattr(delta, key, value)
    
    db.commit()
    db.refresh(delta)
    
    return delta


def delete_delta(db: Session, delta_id: int) -> bool:
    """Delete a delta (soft delete by setting status)"""
    delta = get_delta_by_id(db, delta_id)
    if not delta:
        raise ValueError(f"Delta {delta_id} not found")
    
    # Soft delete - mark as deleted
    delta.status = "DELETED"
    db.commit()
    
    logger.info(f"Delta {delta_id} deleted")
    return True


def get_delta_statistics(db: Session) -> Dict:
    """Get delta statistics"""
    stats = {
        "total": db.query(Delta).count(),
        "by_status": {},
        "by_instance": {},
        "by_entity_type": {},
        "recent_activity": []
    }
    
    # Count by status
    status_counts = db.query(
        Delta.status,
        func.count(Delta.id)
    ).group_by(Delta.status).all()
    
    for status, count in status_counts:
        stats["by_status"][status] = count
    
    # Count by instance
    instance_counts = db.query(
        Delta.instance_id,
        func.count(Delta.id)
    ).group_by(Delta.instance_id).limit(10).all()
    
    for instance, count in instance_counts:
        stats["by_instance"][instance] = count
    
    # Count by entity type
    entity_counts = db.query(
        Delta.entity_type,
        func.count(Delta.id)
    ).group_by(Delta.entity_type).all()
    
    for entity_type, count in entity_counts:
        stats["by_entity_type"][entity_type.value] = count
    
    # Recent activity (last 10)
    recent = db.query(Delta).order_by(Delta.created_at.desc()).limit(10).all()
    stats["recent_activity"] = [
        {
            "id": d.id,
            "instance_id": d.instance_id,
            "entity_type": d.entity_type.value,
            "change_type": d.change_type.value,
            "created_at": d.created_at.isoformat()
        }
        for d in recent
    ]
    
    return stats


def get_pending_review_queue(db: Session, limit: int = 50) -> List[Delta]:
    """Get deltas pending review"""
    return db.query(Delta).filter(
        Delta.status == "PENDING"
    ).order_by(Delta.created_at.asc()).limit(limit).all()


def get_user_deltas(db: Session, author_user_id: str, limit: int = 50) -> List[Delta]:
    """Get deltas for a specific user"""
    return db.query(Delta).filter(
        Delta.author_user_id == author_user_id
    ).order_by(Delta.created_at.desc()).limit(limit).all()

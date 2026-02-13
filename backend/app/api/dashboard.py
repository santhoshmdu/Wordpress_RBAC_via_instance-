"""
Dashboard API Router
Provides statistics and overview data for the admin dashboard.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.api.auth import get_current_active_user
from app.models import User
from typing import Dict

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get("/stats")
def get_dashboard_stats(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Dict:
    """Get overview statistics for the dashboard."""
    from app.services import delta_service, instance_service
    from app.models import Snapshot, SnapshotStatus, PromotionStatus
    
    # Check if user is admin
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    is_admin = "ELEVATED_ADMIN" in user_privileges
    
    if is_admin:
        # Admin sees all statistics
        delta_stats = delta_service.get_delta_statistics(db)
        instance_stats = instance_service.get_instance_statistics(db)
        
        # Add Snapshot statistics
        snapshot_counts = db.query(
            Snapshot.promotion_status,
            func.count(Snapshot.id)
        ).group_by(Snapshot.promotion_status).all()
        
        snapshot_stats = {
            "total": db.query(Snapshot).count(),
            "pending": 0,
            "approved": 0,
            "promoted": 0
        }
        for status, count in snapshot_counts:
            if status:
                snapshot_stats[status.value.lower()] = count

        return {
            "deltas": delta_stats,
            "instances": instance_stats,
            "snapshots": snapshot_stats,
            "user_role": "admin"
        }
    else:
        # Regular users see their own stats
        user_deltas = delta_service.get_user_deltas(db, current_user.id, limit=100)
        
        # Count by status
        status_counts = {}
        for delta in user_deltas:
            status = delta.status
            status_counts[status] = status_counts.get(status, 0) + 1
        
        return {
            "deltas": {
                "total": len(user_deltas),
                "by_status": status_counts,
                "recent_activity": [
                    {
                        "id": d.id,
                        "entity_type": d.entity_type.value,
                        "change_type": d.change_type.value,
                        "created_at": d.created_at.isoformat()
                    }
                    for d in user_deltas[:10]
                ]
            },
            "user_role": "user"
        }


@router.get("/pending-review")
def get_pending_review_queue(
    limit: int = 50,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get deltas pending review (admin only)."""
    from app.services import delta_service
    
    # Check admin permission
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    can_review = "ELEVATED_ADMIN" in user_privileges or "CONTENT_PUBLISH" in user_privileges
    
    if not can_review:
        raise HTTPException(status_code=403, detail="Review permission required")
    
    deltas = delta_service.get_pending_review_queue(db, limit=limit)
    
    return {
        "deltas": [
            {
                "id": d.id,
                "instance_id": d.instance_id,
                "entity_type": d.entity_type.value,
                "entity_id": d.entity_id,
                "entity_title": d.entity_title,
                "change_type": d.change_type.value,
                "author_user_id": d.author_user_id,
                "created_at": d.created_at.isoformat(),
                "status": d.status
            }
            for d in deltas
        ],
        "total": len(deltas)
    }


@router.get("/my-changes")
def get_my_changes(
    limit: int = 50,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get current user's deltas."""
    from app.services import delta_service
    
    deltas = delta_service.get_user_deltas(db, current_user.id, limit=limit)
    
    return {
        "deltas": [
            {
                "id": d.id,
                "instance_id": d.instance_id,
                "entity_type": d.entity_type.value,
                "entity_id": d.entity_id,
                "entity_title": d.entity_title,
                "change_type": d.change_type.value,
                "created_at": d.created_at.isoformat(),
                "status": d.status,
                "reviewed_by": d.reviewed_by,
                "reviewed_at": d.reviewed_at.isoformat() if d.reviewed_at else None
            }
            for d in deltas
        ],
        "total": len(deltas)
    }

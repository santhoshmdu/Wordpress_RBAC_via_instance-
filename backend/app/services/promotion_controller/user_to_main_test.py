"""
Promotion Controller: User to Main-Test
Handles promotion of snapshots from user workspaces to main-test staging.
"""
from sqlalchemy.orm import Session
from app.models import (
    Snapshot, Instance, InstanceType, SnapshotStatus, PromotionStatus, AuditLog
)
from app.services.snapshot_engine.validate_snapshot import validate_snapshot, check_conflicts
from app.services.snapshot_engine.apply_snapshot import apply_snapshot
from app.services.audit_service import AuditService
from datetime import datetime
from typing import Dict, Any, List, Optional


def get_user_snapshots_for_review(db: Session) -> List[Snapshot]:
    """
    Get all pending snapshots from user workspaces awaiting admin review.
    """
    return db.query(Snapshot).join(
        Instance, Snapshot.source_instance_id == Instance.id
    ).filter(
        Instance.instance_type == InstanceType.USER_WORKSPACE,
        Snapshot.promotion_status == PromotionStatus.PENDING,
        Snapshot.status == SnapshotStatus.CREATED
    ).order_by(Snapshot.created_at.desc()).all()


def review_snapshot(
    db: Session,
    snapshot_id: str,
    reviewer_user_id: str,
    action: str,  # "approve" or "reject"
    reason: Optional[str] = None
) -> Dict[str, Any]:
    """
    Review a snapshot for promotion to main-test.
    
    Args:
        db: Database session
        snapshot_id: Snapshot to review
        reviewer_user_id: Admin performing review
        action: "approve" or "reject"
        reason: Required for rejection, optional for approval
    
    Returns:
        Review result
    """
    snapshot = db.query(Snapshot).filter(Snapshot.id == snapshot_id).first()
    if not snapshot:
        return {"success": False, "error": "Snapshot not found"}
    
    if snapshot.promotion_status != PromotionStatus.PENDING:
        return {"success": False, "error": f"Snapshot is not pending (status: {snapshot.promotion_status.value})"}
    
    if action == "approve":
        snapshot.promotion_status = PromotionStatus.APPROVED
        snapshot.approved_by_user_id = reviewer_user_id
        snapshot.approved_at = datetime.utcnow()
        
        AuditService.log_event(
            db=db,
            event_type="SNAPSHOT_APPROVED",
            actor_user_id=reviewer_user_id,
            resource_type="SNAPSHOT",
            resource_id=snapshot_id,
            metadata={
                "source_instance": snapshot.source_instance_id,
                "delta_count": len(snapshot.items.get("delta_ids", [])) if snapshot.items else 0
            }
        )
        
        db.commit()
        return {"success": True, "status": "approved", "snapshot_id": snapshot_id}
    
    elif action == "reject":
        if not reason:
            return {"success": False, "error": "Rejection reason is required"}
        
        snapshot.promotion_status = PromotionStatus.REJECTED
        snapshot.rejection_reason = reason
        snapshot.approved_by_user_id = reviewer_user_id
        snapshot.approved_at = datetime.utcnow()
        
        AuditService.log_event(
            db=db,
            event_type="SNAPSHOT_REJECTED",
            actor_user_id=reviewer_user_id,
            resource_type="SNAPSHOT",
            resource_id=snapshot_id,
            metadata={
                "source_instance": snapshot.source_instance_id,
                "reason": reason
            }
        )
        
        db.commit()
        return {"success": True, "status": "rejected", "snapshot_id": snapshot_id, "reason": reason}
    
    else:
        return {"success": False, "error": f"Invalid action: {action}"}


def promote_user_to_main_test(
    db: Session,
    snapshot_id: str,
    promoter_user_id: str,
    force: bool = False
) -> Dict[str, Any]:
    """
    Promote an approved snapshot from user workspace to main-test.
    
    Args:
        db: Database session
        snapshot_id: Approved snapshot to promote
        promoter_user_id: Admin performing promotion
        force: Override conflict checks
    
    Returns:
        Promotion result
    """
    snapshot = db.query(Snapshot).filter(Snapshot.id == snapshot_id).first()
    if not snapshot:
        return {"success": False, "error": "Snapshot not found"}
    
    # Verify approval status
    if snapshot.promotion_status != PromotionStatus.APPROVED:
        return {
            "success": False,
            "error": f"Snapshot must be approved before promotion (current: {snapshot.promotion_status.value})"
        }
    
    # Get main-test instance
    main_test = db.query(Instance).filter(Instance.instance_type == InstanceType.MAIN_TEST).first()
    if not main_test:
        return {"success": False, "error": "Main-test instance not found"}
    
    # Validate snapshot
    validation = validate_snapshot(db, snapshot_id)
    if not validation["valid"]:
        return {"success": False, "error": "Snapshot validation failed", "details": validation}
    
    # Check conflicts
    if not force:
        conflicts = check_conflicts(db, snapshot_id, main_test.id)
        if conflicts["has_conflicts"]:
            return {
                "success": False,
                "error": "Conflicts detected with main-test",
                "conflicts": conflicts["conflicts"],
                "message": "Use force=True to override"
            }
    
    # Apply snapshot to main-test
    result = apply_snapshot(db, snapshot_id, main_test.id, promoter_user_id, force=force)
    
    if result["success"]:
        AuditService.log_event(
            db=db,
            event_type="SNAPSHOT_PROMOTED_TO_MAIN_TEST",
            actor_user_id=promoter_user_id,
            resource_type="SNAPSHOT",
            resource_id=snapshot_id,
            metadata={
                "source_instance": snapshot.source_instance_id,
                "target_instance": main_test.id,
                "success_count": result.get("success_count", 0),
                "error_count": result.get("error_count", 0)
            }
        )
    
    return result


def get_promotion_history(db: Session, limit: int = 50) -> List[Dict]:
    """Get history of promotions to main-test."""
    snapshots = db.query(Snapshot).filter(
        Snapshot.target_instance_id.isnot(None),
        Snapshot.status.in_([SnapshotStatus.DEPLOYED, SnapshotStatus.FAILED, SnapshotStatus.ROLLED_BACK])
    ).order_by(Snapshot.deployed_at.desc()).limit(limit).all()
    
    return [{
        "snapshot_id": s.id,
        "source_instance_id": s.source_instance_id,
        "target_instance_id": s.target_instance_id,
        "status": s.status.value,
        "created_by": s.created_by_user_id,
        "approved_by": s.approved_by_user_id,
        "deployed_by": s.deployed_by_user_id,
        "deployed_at": s.deployed_at.isoformat() if s.deployed_at else None
    } for s in snapshots]

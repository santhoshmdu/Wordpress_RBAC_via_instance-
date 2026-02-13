"""
Promotion Controller: Main-Test to Live
Handles promotion of snapshots from main-test to production (live).
Super Admin only.
"""
from sqlalchemy.orm import Session
from app.models import (
    Snapshot, Instance, InstanceType, SnapshotStatus, PromotionStatus, AuditLog
)
from app.services.snapshot_engine.validate_snapshot import validate_snapshot
from app.services.snapshot_engine.apply_snapshot import apply_snapshot, rollback_snapshot
from app.services.audit_service import AuditService
from datetime import datetime
from typing import Dict, Any, List, Optional


def get_snapshots_ready_for_live(db: Session) -> List[Snapshot]:
    """
    Get all snapshots in main-test that are ready for live promotion.
    """
    main_test = db.query(Instance).filter(Instance.instance_type == InstanceType.MAIN_TEST).first()
    if not main_test:
        return []
    
    return db.query(Snapshot).filter(
        Snapshot.target_instance_id == main_test.id,
        Snapshot.status == SnapshotStatus.DEPLOYED,
        Snapshot.promotion_status == PromotionStatus.PROMOTED
    ).order_by(Snapshot.deployed_at.desc()).all()


def promote_main_test_to_live(
    db: Session,
    snapshot_id: str,
    super_admin_user_id: str,
    confirmation_code: str
) -> Dict[str, Any]:
    """
    Promote a snapshot from main-test to live production.
    Requires super admin privileges and explicit confirmation.
    
    Args:
        db: Database session
        snapshot_id: Snapshot to promote to live
        super_admin_user_id: Super admin performing promotion
        confirmation_code: Required confirmation (e.g., "PROMOTE_TO_LIVE")
    
    Returns:
        Promotion result
    """
    # Require explicit confirmation
    if confirmation_code != "PROMOTE_TO_LIVE":
        return {
            "success": False,
            "error": "Invalid confirmation code",
            "required": "PROMOTE_TO_LIVE"
        }
    
    snapshot = db.query(Snapshot).filter(Snapshot.id == snapshot_id).first()
    if not snapshot:
        return {"success": False, "error": "Snapshot not found"}
    
    # Verify snapshot is deployed to main-test
    main_test = db.query(Instance).filter(Instance.instance_type == InstanceType.MAIN_TEST).first()
    if not main_test or snapshot.target_instance_id != main_test.id:
        return {"success": False, "error": "Snapshot must be deployed to main-test first"}
    
    if snapshot.status != SnapshotStatus.DEPLOYED:
        return {"success": False, "error": f"Snapshot is not deployed (status: {snapshot.status.value})"}
    
    # Get live instance
    live = db.query(Instance).filter(Instance.instance_type == InstanceType.LIVE).first()
    if not live:
        return {"success": False, "error": "Live instance not found"}
    
    # Validate snapshot integrity
    validation = validate_snapshot(db, snapshot_id)
    if not validation["valid"]:
        return {"success": False, "error": "Snapshot validation failed", "details": validation}
    
    # Create a new snapshot record for live deployment
    # (keeping the original intact for audit trail)
    live_deployment = Snapshot(
        id=f"{snapshot_id[:56]}_live_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
        storage_path=snapshot.storage_path,
        status=SnapshotStatus.DEPLOYING,
        source_instance_id=main_test.id,
        target_instance_id=live.id,
        parent_snapshot_id=snapshot.id,
        items=snapshot.items,
        created_by_user_id=super_admin_user_id,
        promotion_status=PromotionStatus.PENDING
    )
    db.add(live_deployment)
    db.commit()
    
    # Apply to live
    result = apply_snapshot(db, live_deployment.id, live.id, super_admin_user_id, force=True)
    
    if result["success"]:
        live_deployment.promotion_status = PromotionStatus.PROMOTED
        
        AuditService.log_event(
            db=db,
            event_type="SNAPSHOT_PROMOTED_TO_LIVE",
            actor_user_id=super_admin_user_id,
            resource_type="SNAPSHOT",
            resource_id=snapshot_id,
            metadata={
                "live_snapshot_id": live_deployment.id,
                "source_instance": main_test.id,
                "target_instance": live.id,
                "success_count": result.get("success_count", 0)
            }
        )
        db.commit()
    
    return {
        "success": result["success"],
        "snapshot_id": snapshot_id,
        "live_snapshot_id": live_deployment.id,
        "target_instance": live.id,
        "details": result
    }


def rollback_live(
    db: Session,
    target_snapshot_id: str,
    super_admin_user_id: str,
    confirmation_code: str
) -> Dict[str, Any]:
    """
    Rollback live to a previous snapshot.
    
    Args:
        db: Database session
        target_snapshot_id: Snapshot to rollback to
        super_admin_user_id: Super admin performing rollback
        confirmation_code: Required confirmation
    
    Returns:
        Rollback result
    """
    if confirmation_code != "CONFIRM_ROLLBACK":
        return {"success": False, "error": "Invalid confirmation code", "required": "CONFIRM_ROLLBACK"}
    
    live = db.query(Instance).filter(Instance.instance_type == InstanceType.LIVE).first()
    if not live:
        return {"success": False, "error": "Live instance not found"}
    
    target_snapshot = db.query(Snapshot).filter(Snapshot.id == target_snapshot_id).first()
    if not target_snapshot:
        return {"success": False, "error": "Target snapshot not found"}
    
    # Get current live snapshot
    current_live = db.query(Snapshot).filter(
        Snapshot.target_instance_id == live.id,
        Snapshot.status == SnapshotStatus.DEPLOYED
    ).order_by(Snapshot.deployed_at.desc()).first()
    
    # Mark current as rolled back
    if current_live:
        current_live.status = SnapshotStatus.ROLLED_BACK
    
    # Apply target snapshot
    result = apply_snapshot(db, target_snapshot_id, live.id, super_admin_user_id, force=True)
    
    if result["success"]:
        AuditService.log_event(
            db=db,
            event_type="LIVE_ROLLBACK",
            actor_user_id=super_admin_user_id,
            resource_type="SNAPSHOT",
            resource_id=target_snapshot_id,
            metadata={
                "rolled_back_from": current_live.id if current_live else None,
                "rolled_back_to": target_snapshot_id
            }
        )
        db.commit()
    
    return {
        "success": result["success"],
        "rolled_back_to": target_snapshot_id,
        "previous_snapshot": current_live.id if current_live else None,
        "details": result
    }


def get_live_deployment_history(db: Session, limit: int = 20) -> List[Dict]:
    """Get history of live deployments for rollback selection."""
    live = db.query(Instance).filter(Instance.instance_type == InstanceType.LIVE).first()
    if not live:
        return []
    
    snapshots = db.query(Snapshot).filter(
        Snapshot.target_instance_id == live.id
    ).order_by(Snapshot.deployed_at.desc()).limit(limit).all()
    
    return [{
        "snapshot_id": s.id,
        "status": s.status.value,
        "deployed_by": s.deployed_by_user_id,
        "deployed_at": s.deployed_at.isoformat() if s.deployed_at else None,
        "can_rollback": s.status in [SnapshotStatus.DEPLOYED, SnapshotStatus.ROLLED_BACK]
    } for s in snapshots]

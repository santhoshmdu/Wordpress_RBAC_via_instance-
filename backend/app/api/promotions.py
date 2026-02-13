"""
Promotion Management API Router
Handles snapshot promotion workflow between instances.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.auth import get_current_active_user
from app.models import Snapshot, Instance, User, InstanceType
from app.services.promotion_controller.user_to_main_test import (
    get_user_snapshots_for_review,
    review_snapshot,
    promote_user_to_main_test,
    get_promotion_history
)
from app.services.promotion_controller.main_test_to_live import (
    get_snapshots_ready_for_live,
    promote_main_test_to_live,
    rollback_live,
    get_live_deployment_history
)
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


router = APIRouter(
    prefix="/promotions",
    tags=["Promotions"]
)


class ReviewRequest(BaseModel):
    action: str  # "approve" or "reject"
    reason: Optional[str] = None


class PromoteRequest(BaseModel):
    force: bool = False


class LivePromoteRequest(BaseModel):
    confirmation_code: str


class RollbackRequest(BaseModel):
    target_snapshot_id: str
    confirmation_code: str


class PromotionHistoryItem(BaseModel):
    snapshot_id: str
    source_instance_id: Optional[str] = None
    target_instance_id: Optional[str] = None
    status: str
    created_by: str
    approved_by: Optional[str] = None
    deployed_by: Optional[str] = None
    deployed_at: Optional[datetime] = None


class SnapshotForReviewResponse(BaseModel):
    id: str
    source_instance_id: str
    created_by_user_id: str
    created_at: datetime
    delta_count: int


# ========== User → Main-Test Promotion ==========

@router.get("/pending-review", response_model=List[SnapshotForReviewResponse])
def list_pending_for_review(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List snapshots from user workspaces pending admin review."""
    # Check admin privileges
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    is_admin = "ELEVATED_ADMIN" in user_privileges or "CONTENT_APPROVE" in user_privileges
    
    if not is_admin:
        raise HTTPException(status_code=403, detail="Admin privileges required")
    
    snapshots = get_user_snapshots_for_review(db)
    
    return [SnapshotForReviewResponse(
        id=s.id,
        source_instance_id=s.source_instance_id,
        created_by_user_id=s.created_by_user_id,
        created_at=s.created_at,
        delta_count=len(s.items.get("delta_ids", [])) if s.items else 0
    ) for s in snapshots]


@router.post("/{snapshot_id}/review")
def review_snapshot_endpoint(
    snapshot_id: str,
    request: ReviewRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Review a snapshot (approve or reject)."""
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    is_admin = "ELEVATED_ADMIN" in user_privileges or "CONTENT_APPROVE" in user_privileges
    
    if not is_admin:
        raise HTTPException(status_code=403, detail="Admin privileges required")
    
    result = review_snapshot(
        db=db,
        snapshot_id=snapshot_id,
        reviewer_user_id=current_user.id,
        action=request.action,
        reason=request.reason
    )
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result["error"])
    
    return result


@router.post("/user-to-main-test/{snapshot_id}")
def promote_to_main_test(
    snapshot_id: str,
    request: PromoteRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Promote an approved snapshot from user workspace to main-test."""
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    is_admin = "ELEVATED_ADMIN" in user_privileges or "CONTENT_DEPLOY" in user_privileges
    
    if not is_admin:
        raise HTTPException(status_code=403, detail="Admin privileges required")
    
    result = promote_user_to_main_test(
        db=db,
        snapshot_id=snapshot_id,
        promoter_user_id=current_user.id,
        force=request.force
    )
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result)
    
    return result


# ========== Main-Test → Live Promotion ==========

@router.get("/ready-for-live", response_model=List[SnapshotForReviewResponse])
def list_ready_for_live(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List snapshots in main-test ready for promotion to live."""
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    if "ELEVATED_ADMIN" not in user_privileges:
        raise HTTPException(status_code=403, detail="Super admin required")
    
    snapshots = get_snapshots_ready_for_live(db)
    
    return [SnapshotForReviewResponse(
        id=s.id,
        source_instance_id=s.source_instance_id,
        created_by_user_id=s.created_by_user_id,
        created_at=s.created_at,
        delta_count=len(s.items.get("delta_ids", [])) if s.items else 0
    ) for s in snapshots]


@router.post("/main-test-to-live/{snapshot_id}")
def promote_to_live(
    snapshot_id: str,
    request: LivePromoteRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Promote a snapshot from main-test to live production."""
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    if "ELEVATED_ADMIN" not in user_privileges:
        raise HTTPException(status_code=403, detail="Super admin required")
    
    result = promote_main_test_to_live(
        db=db,
        snapshot_id=snapshot_id,
        super_admin_user_id=current_user.id,
        confirmation_code=request.confirmation_code
    )
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result)
    
    return result


@router.post("/rollback")
def rollback_live_deployment(
    request: RollbackRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Rollback live to a previous snapshot."""
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    if "ELEVATED_ADMIN" not in user_privileges:
        raise HTTPException(status_code=403, detail="Super admin required")
    
    result = rollback_live(
        db=db,
        target_snapshot_id=request.target_snapshot_id,
        super_admin_user_id=current_user.id,
        confirmation_code=request.confirmation_code
    )
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result)
    
    return result


# ========== History ==========

@router.get("/history", response_model=List[PromotionHistoryItem])
def get_promotion_history_endpoint(
    limit: int = 50,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get history of all promotions."""
    history = get_promotion_history(db, limit=limit)
    
    return [PromotionHistoryItem(**h) for h in history]


@router.get("/live-history", response_model=List[PromotionHistoryItem])
def get_live_history(
    limit: int = 20,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get history of live deployments."""
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    if "ELEVATED_ADMIN" not in user_privileges:
        raise HTTPException(status_code=403, detail="Super admin required")
    
    history = get_live_deployment_history(db, limit=limit)
    
    return [PromotionHistoryItem(
        snapshot_id=h["snapshot_id"],
        status=h["status"],
        created_by=h.get("deployed_by", ""),
        deployed_by=h.get("deployed_by"),
        deployed_at=datetime.fromisoformat(h["deployed_at"]) if h.get("deployed_at") else None
    ) for h in history]

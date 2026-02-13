"""
Snapshot Management API Router
Handles snapshot building, validation, and listing.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.auth import get_current_active_user
from app.models import Snapshot, Instance, User, SnapshotStatus, PromotionStatus
from app.services.snapshot_engine.build_snapshot import build_snapshot, build_partial_snapshot
from app.services.snapshot_engine.validate_snapshot import validate_snapshot, check_conflicts
from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime
import json


router = APIRouter(
    prefix="/snapshots",
    tags=["Snapshots"]
)


class SnapshotBuildRequest(BaseModel):
    delta_ids: Optional[List[int]] = None
    description: Optional[str] = None


class PartialSnapshotRequest(BaseModel):
    parent_snapshot_id: str
    delta_ids: List[int]


class SnapshotResponse(BaseModel):
    id: str
    source_instance_id: Optional[str] = None
    target_instance_id: Optional[str] = None
    status: str
    promotion_status: str
    created_by_user_id: str
    created_at: datetime
    approved_by_user_id: Optional[str] = None
    approved_at: Optional[datetime] = None
    deployed_at: Optional[datetime] = None
    delta_count: int = 0
    
    class Config:
        from_attributes = True


class SnapshotDetailResponse(SnapshotResponse):
    storage_path: str
    items: Optional[Any] = None
    rejection_reason: Optional[str] = None
    deploy_logs: Optional[str] = None


class SnapshotListResponse(BaseModel):
    snapshots: List[SnapshotResponse]
    total: int


class ValidationResponse(BaseModel):
    valid: bool
    snapshot_id: str
    issues: List[str] = []
    warnings: List[str] = []
    delta_count: int = 0


class ConflictCheckResponse(BaseModel):
    has_conflicts: bool
    conflicts: List[dict] = []
    conflict_count: int = 0


@router.get("/", response_model=SnapshotListResponse)
def list_snapshots(
    source_instance_id: Optional[str] = None,
    status: Optional[str] = None,
    promotion_status: Optional[str] = None,
    limit: int = 50,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List snapshots with optional filters."""
    query = db.query(Snapshot)
    
    if source_instance_id:
        query = query.filter(Snapshot.source_instance_id == source_instance_id)
    
    if status:
        query = query.filter(Snapshot.status == status)
    
    if promotion_status:
        query = query.filter(Snapshot.promotion_status == promotion_status)
    
    snapshots = query.order_by(Snapshot.created_at.desc()).limit(limit).all()
    
    return SnapshotListResponse(
        snapshots=[SnapshotResponse(
            id=s.id,
            source_instance_id=s.source_instance_id,
            target_instance_id=s.target_instance_id,
            status=s.status.value,
            promotion_status=s.promotion_status.value,
            created_by_user_id=s.created_by_user_id,
            created_at=s.created_at,
            approved_by_user_id=s.approved_by_user_id,
            approved_at=s.approved_at,
            deployed_at=s.deployed_at,
            delta_count=len(s.items.get("delta_ids", [])) if s.items else 0
        ) for s in snapshots],
        total=len(snapshots)
    )


@router.post("/{instance_id}/build", response_model=SnapshotResponse)
def build_instance_snapshot(
    instance_id: str,
    request: SnapshotBuildRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Build a snapshot from pending deltas in an instance."""
    try:
        snapshot = build_snapshot(
            db=db,
            instance_id=instance_id,
            user_id=current_user.id,
            delta_ids=request.delta_ids,
            description=request.description
        )
        
        return SnapshotResponse(
            id=snapshot.id,
            source_instance_id=snapshot.source_instance_id,
            target_instance_id=snapshot.target_instance_id,
            status=snapshot.status.value,
            promotion_status=snapshot.promotion_status.value,
            created_by_user_id=snapshot.created_by_user_id,
            created_at=snapshot.created_at,
            delta_count=len(snapshot.items.get("delta_ids", [])) if snapshot.items else 0
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/partial", response_model=SnapshotResponse)
def create_partial_snapshot(
    request: PartialSnapshotRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a partial snapshot from selected deltas in a parent snapshot."""
    try:
        snapshot = build_partial_snapshot(
            db=db,
            parent_snapshot_id=request.parent_snapshot_id,
            delta_ids=request.delta_ids,
            user_id=current_user.id
        )
        
        return SnapshotResponse(
            id=snapshot.id,
            source_instance_id=snapshot.source_instance_id,
            target_instance_id=snapshot.target_instance_id,
            status=snapshot.status.value,
            promotion_status=snapshot.promotion_status.value,
            created_by_user_id=snapshot.created_by_user_id,
            created_at=snapshot.created_at,
            delta_count=len(request.delta_ids)
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{snapshot_id}", response_model=SnapshotDetailResponse)
def get_snapshot(
    snapshot_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get detailed snapshot information."""
    snapshot = db.query(Snapshot).filter(Snapshot.id == snapshot_id).first()
    if not snapshot:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    
    return SnapshotDetailResponse(
        id=snapshot.id,
        source_instance_id=snapshot.source_instance_id,
        target_instance_id=snapshot.target_instance_id,
        status=snapshot.status.value,
        promotion_status=snapshot.promotion_status.value,
        created_by_user_id=snapshot.created_by_user_id,
        created_at=snapshot.created_at,
        approved_by_user_id=snapshot.approved_by_user_id,
        approved_at=snapshot.approved_at,
        deployed_at=snapshot.deployed_at,
        delta_count=len(snapshot.items.get("delta_ids", [])) if snapshot.items else 0,
        storage_path=snapshot.storage_path,
        items=snapshot.items,
        rejection_reason=snapshot.rejection_reason,
        deploy_logs=snapshot.deploy_logs
    )


@router.get("/{snapshot_id}/diff")
def get_snapshot_diff(
    snapshot_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get visual diff content for a snapshot."""
    snapshot = db.query(Snapshot).filter(Snapshot.id == snapshot_id).first()
    if not snapshot:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    
    try:
        with open(snapshot.storage_path, "r", encoding="utf-8") as f:
            content = json.load(f)
        
        return {
            "snapshot_id": snapshot_id,
            "source_instance_id": content.get("source_instance_id"),
            "created_at": content.get("created_at"),
            "deltas": content.get("deltas", [])
        }
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Snapshot file not found")


@router.post("/{snapshot_id}/validate", response_model=ValidationResponse)
def validate_snapshot_endpoint(
    snapshot_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Validate snapshot integrity."""
    result = validate_snapshot(db, snapshot_id)
    
    return ValidationResponse(
        valid=result.get("valid", False),
        snapshot_id=snapshot_id,
        issues=result.get("issues", []),
        warnings=result.get("warnings", []),
        delta_count=result.get("delta_count", 0)
    )


@router.post("/{snapshot_id}/check-conflicts/{target_instance_id}", response_model=ConflictCheckResponse)
def check_snapshot_conflicts(
    snapshot_id: str,
    target_instance_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Check for conflicts when applying snapshot to target."""
    result = check_conflicts(db, snapshot_id, target_instance_id)
    
    return ConflictCheckResponse(
        has_conflicts=result.get("has_conflicts", True),
        conflicts=result.get("conflicts", []),
        conflict_count=result.get("conflict_count", 0)
    )

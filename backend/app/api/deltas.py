"""
Delta Management API Router
Handles delta listing, tracking, and snapshot building.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.auth import get_current_active_user
from app.models import Delta, Instance, User, EntityType, ChangeType
from app.services.delta_tracker.content_diff import get_pending_deltas, get_delta_summary
from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/deltas",
    tags=["Deltas"]
)


class DeltaTrackRequest(BaseModel):
    """Request from WordPress to track a content change"""
    instance_id: str
    entity_type: str  # POST, PAGE, MEDIA, etc.
    entity_id: str
    entity_title: Optional[str] = None
    change_type: str  # CREATE, UPDATE, DELETE
    author_user_id: str
    delta_id: Optional[str] = None
    new_content: Optional[dict] = None
    timestamp: Optional[str] = None


class DeltaTrackResponse(BaseModel):
    status: str
    delta_id: int
    message: str


class DeltaResponse(BaseModel):
    id: int
    instance_id: str
    entity_type: str
    entity_id: str
    entity_title: Optional[str] = None
    change_type: str
    author_user_id: str
    created_at: datetime
    included_in_snapshot_id: Optional[str] = None
    status: str = "PENDING"
    reviewed_by: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class DeltaDetailResponse(DeltaResponse):
    diff_content: Optional[Any] = None
    file_patch: Optional[str] = None
    previous_checksum: Optional[str] = None
    new_checksum: Optional[str] = None


class DeltaSummaryResponse(BaseModel):
    instance_id: str
    pending_count: int
    by_type: dict


class DeltaListResponse(BaseModel):
    deltas: List[DeltaResponse]
    total: int


@router.get("/{instance_id}", response_model=DeltaListResponse)
def list_deltas(
    instance_id: str,
    status: Optional[str] = None,
    include_snapshotted: bool = False,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List deltas for an instance."""
    # Verify access to instance
    instance = db.query(Instance).filter(Instance.id == instance_id).first()
    if not instance:
        raise HTTPException(status_code=404, detail="Instance not found")
    
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    is_admin = "ELEVATED_ADMIN" in user_privileges
    
    if not is_admin and instance.owner_user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    query = db.query(Delta).filter(Delta.instance_id == instance_id)
    
    if status:
        query = query.filter(Delta.status == status)
        
    if not include_snapshotted:
        query = query.filter(Delta.included_in_snapshot_id.is_(None))
    
    deltas = query.order_by(Delta.created_at.desc()).all()
    
    return DeltaListResponse(
        deltas=[DeltaResponse(
            id=d.id,
            instance_id=d.instance_id,
            entity_type=d.entity_type.value,
            entity_id=d.entity_id,
            entity_title=d.entity_title,
            change_type=d.change_type.value,
            author_user_id=d.author_user_id,
            created_at=d.created_at,
            included_in_snapshot_id=d.included_in_snapshot_id,
            status=d.status,
            reviewed_by=d.reviewed_by,
            reviewed_at=d.reviewed_at
        ) for d in deltas],
        total=len(deltas)
    )


@router.get("/{instance_id}/summary", response_model=DeltaSummaryResponse)
def get_instance_delta_summary(
    instance_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get summary of pending deltas for an instance."""
    instance = db.query(Instance).filter(Instance.id == instance_id).first()
    if not instance:
        raise HTTPException(status_code=404, detail="Instance not found")
    
    summary = get_delta_summary(db, instance_id)
    total = sum(summary.values())
    
    return DeltaSummaryResponse(
        instance_id=instance_id,
        pending_count=total,
        by_type=summary
    )


@router.get("/{instance_id}/{delta_id}", response_model=DeltaDetailResponse)
def get_delta_detail(
    instance_id: str,
    delta_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get detailed delta information including diff."""
    delta = db.query(Delta).filter(
        Delta.id == delta_id,
        Delta.instance_id == instance_id
    ).first()
    
    if not delta:
        raise HTTPException(status_code=404, detail="Delta not found")
    
    return DeltaDetailResponse(
        id=delta.id,
        instance_id=delta.instance_id,
        entity_type=delta.entity_type.value,
        entity_id=delta.entity_id,
        entity_title=delta.entity_title,
        change_type=delta.change_type.value,
        author_user_id=delta.author_user_id,
        created_at=delta.created_at,
        included_in_snapshot_id=delta.included_in_snapshot_id,
        diff_content=delta.diff_content,
        file_patch=delta.file_patch,
        previous_checksum=delta.previous_checksum,
        new_checksum=delta.new_checksum,
        status=delta.status,
        reviewed_by=delta.reviewed_by,
        reviewed_at=delta.reviewed_at
    )


@router.post("/track", response_model=DeltaTrackResponse)
def track_delta(
    request: DeltaTrackRequest,
    x_rbac_instance: Optional[str] = Header(None, alias="X-RBAC-Instance"),
    db: Session = Depends(get_db)
):
    """
    Track a content change from WordPress.
    Called by WordPress mu-plugin when content is saved.
    No authentication required (internal service call).
    """
    try:
        # Map string entity type to enum
        entity_type_map = {
            'POST': EntityType.POST,
            'PAGE': EntityType.PAGE,
            'MEDIA': EntityType.MEDIA,
            'FILE': EntityType.FILE,
            'OPTION': EntityType.OPTION
        }
        
        change_type_map = {
            'CREATE': ChangeType.CREATE,
            'UPDATE': ChangeType.UPDATE,
            'DELETE': ChangeType.DELETE
        }
        
        entity_type = entity_type_map.get(request.entity_type.upper(), EntityType.POST)
        change_type = change_type_map.get(request.change_type.upper(), ChangeType.UPDATE)
        
        # Create delta record
        delta = Delta(
            instance_id=request.instance_id,
            entity_type=entity_type,
            entity_id=request.entity_id,
            entity_title=request.entity_title,
            change_type=change_type,
            author_user_id=request.author_user_id,
            diff_content=request.new_content,
            wp_delta_id=request.delta_id
        )
        
        db.add(delta)
        db.commit()
        db.refresh(delta)
        
        logger.info(f"Delta tracked: {delta.id} - {change_type.value} {entity_type.value} {request.entity_id} by {request.author_user_id}")
        
        return DeltaTrackResponse(
            status="tracked",
            delta_id=delta.id,
            message=f"Delta {delta.id} recorded for {request.entity_type} {request.entity_id}"
        )
    except Exception as e:
        logger.error(f"Failed to track delta: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/", response_model=DeltaListResponse)
def list_all_deltas(
    status: Optional[str] = None,
    instance_id: Optional[str] = None,
    entity_type: Optional[str] = None,
    author_user_id: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all deltas with filters and pagination."""
    from app.services import delta_service
    
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    is_admin = "ELEVATED_ADMIN" in user_privileges
    
    # Non-admins can only see their own deltas
    if not is_admin:
        author_user_id = current_user.id
    
    deltas, total = delta_service.get_deltas_with_filters(
        db=db,
        status=status,
        instance_id=instance_id,
        entity_type=entity_type,
        author_user_id=author_user_id,
        limit=limit,
        offset=offset
    )
    
    return DeltaListResponse(
        deltas=[DeltaResponse(
            id=d.id,
            instance_id=d.instance_id,
            entity_type=d.entity_type.value,
            entity_id=d.entity_id,
            entity_title=d.entity_title,
            change_type=d.change_type.value,
            author_user_id=d.author_user_id,
            created_at=d.created_at,
            included_in_snapshot_id=d.included_in_snapshot_id,
            status=d.status,
            reviewed_by=d.reviewed_by,
            reviewed_at=d.reviewed_at
        ) for d in deltas],
        total=total
    )


@router.get("/{delta_id}", response_model=DeltaDetailResponse)
def get_delta_detail(
    delta_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get detailed information about a specific delta."""
    from app.services import delta_service
    
    delta = delta_service.get_delta_by_id(db, delta_id)
    if not delta:
        raise HTTPException(status_code=404, detail="Delta not found")
    
    # Check permissions
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    is_admin = "ELEVATED_ADMIN" in user_privileges
    
    if not is_admin and delta.author_user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return DeltaDetailResponse(
        id=delta.id,
        instance_id=delta.instance_id,
        entity_type=delta.entity_type.value,
        entity_id=delta.entity_id,
        entity_title=delta.entity_title,
        change_type=delta.change_type.value,
        author_user_id=delta.author_user_id,
        created_at=delta.created_at,
        included_in_snapshot_id=delta.included_in_snapshot_id,
        diff_content=delta.diff_content,
        file_patch=delta.file_patch,
        previous_checksum=delta.previous_checksum,
        new_checksum=delta.new_checksum,
        status=delta.status,
        reviewed_by=delta.reviewed_by,
        reviewed_at=delta.reviewed_at
    )


class DeltaUpdateRequest(BaseModel):
    status: Optional[str] = None
    reviewed_by: Optional[str] = None


@router.put("/{delta_id}", response_model=DeltaDetailResponse)
def update_delta(
    delta_id: int,
    request: DeltaUpdateRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update delta fields (admin only)."""
    from app.services import delta_service
    
    # Check admin permission
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    if "ELEVATED_ADMIN" not in user_privileges:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    try:
        delta = delta_service.update_delta(db, delta_id, request.dict(exclude_unset=True))
        
        return DeltaDetailResponse(
            id=delta.id,
            instance_id=delta.instance_id,
            entity_type=delta.entity_type.value,
            entity_id=delta.entity_id,
            entity_title=delta.entity_title,
            change_type=delta.change_type.value,
            author_user_id=delta.author_user_id,
            created_at=delta.created_at,
            included_in_snapshot_id=delta.included_in_snapshot_id,
            diff_content=delta.diff_content,
            file_patch=delta.file_patch,
            previous_checksum=delta.previous_checksum,
            new_checksum=delta.new_checksum,
            status=delta.status,
            reviewed_by=delta.reviewed_by,
            reviewed_at=delta.reviewed_at
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{delta_id}")
def delete_delta(
    delta_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a delta (elevated admin only)."""
    from app.services import delta_service
    
    # Check elevated admin permission
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    if "ELEVATED_ADMIN" not in user_privileges:
        raise HTTPException(status_code=403, detail="Elevated admin access required")
    
    try:
        delta_service.delete_delta(db, delta_id)
        return {"status": "deleted", "delta_id": delta_id}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


class ApproveRequest(BaseModel):
    pass


@router.post("/{delta_id}/approve", response_model=DeltaDetailResponse)
def approve_delta(
    delta_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Approve a pending delta."""
    from app.services import delta_service
    
    # Check permission
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    can_approve = "ELEVATED_ADMIN" in user_privileges or "CONTENT_PUBLISH" in user_privileges
    
    if not can_approve:
        raise HTTPException(status_code=403, detail="Approval permission required")
    
    try:
        delta = delta_service.approve_delta(db, delta_id, current_user.id)
        
        return DeltaDetailResponse(
            id=delta.id,
            instance_id=delta.instance_id,
            entity_type=delta.entity_type.value,
            entity_id=delta.entity_id,
            entity_title=delta.entity_title,
            change_type=delta.change_type.value,
            author_user_id=delta.author_user_id,
            created_at=delta.created_at,
            included_in_snapshot_id=delta.included_in_snapshot_id,
            diff_content=delta.diff_content,
            file_patch=delta.file_patch,
            previous_checksum=delta.previous_checksum,
            new_checksum=delta.new_checksum,
            status=delta.status,
            reviewed_by=delta.reviewed_by,
            reviewed_at=delta.reviewed_at
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


class RejectRequest(BaseModel):
    reason: Optional[str] = None


@router.post("/{delta_id}/reject", response_model=DeltaDetailResponse)
def reject_delta(
    delta_id: int,
    request: RejectRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Reject a pending delta."""
    from app.services import delta_service
    
    # Check permission
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    can_reject = "ELEVATED_ADMIN" in user_privileges or "CONTENT_PUBLISH" in user_privileges
    
    if not can_reject:
        raise HTTPException(status_code=403, detail="Rejection permission required")
    
    try:
        delta = delta_service.reject_delta(db, delta_id, current_user.id, request.reason)
        
        return DeltaDetailResponse(
            id=delta.id,
            instance_id=delta.instance_id,
            entity_type=delta.entity_type.value,
            entity_id=delta.entity_id,
            entity_title=delta.entity_title,
            change_type=delta.change_type.value,
            author_user_id=delta.author_user_id,
            created_at=delta.created_at,
            included_in_snapshot_id=delta.included_in_snapshot_id,
            diff_content=delta.diff_content,
            file_patch=delta.file_patch,
            previous_checksum=delta.previous_checksum,
            new_checksum=delta.new_checksum,
            status=delta.status,
            reviewed_by=delta.reviewed_by,
            reviewed_at=delta.reviewed_at
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


class BulkApproveRequest(BaseModel):
    delta_ids: List[int]


@router.post("/bulk-approve")
def bulk_approve_deltas(
    request: BulkApproveRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Bulk approve multiple deltas."""
    from app.services import delta_service
    
    # Check permission
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    if "ELEVATED_ADMIN" not in user_privileges:
        raise HTTPException(status_code=403, detail="Admin access required for bulk operations")
    
    result = delta_service.bulk_approve_deltas(db, request.delta_ids, current_user.id)
    
    return {
        "status": "completed",
        "approved": result["approved"],
        "failed": result["failed"],
        "total": len(request.delta_ids)
    }



"""
Instance Management API Router
Handles CMS instance creation, listing, and management.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.auth import get_current_active_user
from app.models import Instance, InstanceType, InstanceStatus, User
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


router = APIRouter(
    prefix="/instances",
    tags=["Instances"]
)


class InstanceCreate(BaseModel):
    id: str
    instance_type: str  # USER_WORKSPACE, MAIN_TEST, LIVE
    base_url: str
    wp_database: str


class InstanceResponse(BaseModel):
    id: str
    instance_type: str
    owner_user_id: Optional[str] = None
    base_url: str
    wp_database: str
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class InstanceListResponse(BaseModel):
    instances: List[InstanceResponse]
    total: int


@router.get("/", response_model=InstanceListResponse)
def list_instances(
    instance_type: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List all instances. Admins see all, users see only their own."""
    query = db.query(Instance)
    
    # Check if user has admin privileges
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    is_admin = "ELEVATED_ADMIN" in user_privileges or any("ADMIN" in p for p in user_privileges)
    
    if not is_admin:
        # Users only see their own workspaces
        query = query.filter(Instance.owner_user_id == current_user.id)
    
    if instance_type:
        query = query.filter(Instance.instance_type == instance_type)
    
    instances = query.all()
    
    return InstanceListResponse(
        instances=[InstanceResponse(
            id=i.id,
            instance_type=i.instance_type.value,
            owner_user_id=i.owner_user_id,
            base_url=i.base_url,
            wp_database=i.wp_database,
            status=i.status.value,
            created_at=i.created_at,
            updated_at=i.updated_at
        ) for i in instances],
        total=len(instances)
    )


@router.post("/", response_model=InstanceResponse)
def create_instance(
    data: InstanceCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new instance. User workspaces auto-assign owner."""
    # Check if instance already exists
    existing = db.query(Instance).filter(Instance.id == data.id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Instance already exists")
    
    try:
        instance_type = InstanceType(data.instance_type)
    except ValueError:
        raise HTTPException(status_code=400, detail=f"Invalid instance type: {data.instance_type}")
    
    # Only admins can create MAIN_TEST or LIVE instances
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    is_admin = "ELEVATED_ADMIN" in user_privileges
    
    if instance_type in [InstanceType.MAIN_TEST, InstanceType.LIVE] and not is_admin:
        raise HTTPException(status_code=403, detail="Only admins can create main-test or live instances")
    
    instance = Instance(
        id=data.id,
        instance_type=instance_type,
        owner_user_id=current_user.id if instance_type == InstanceType.USER_WORKSPACE else None,
        base_url=data.base_url,
        wp_database=data.wp_database,
        status=InstanceStatus.ACTIVE
    )
    
    db.add(instance)
    db.commit()
    db.refresh(instance)
    
    return InstanceResponse(
        id=instance.id,
        instance_type=instance.instance_type.value,
        owner_user_id=instance.owner_user_id,
        base_url=instance.base_url,
        wp_database=instance.wp_database,
        status=instance.status.value,
        created_at=instance.created_at,
        updated_at=instance.updated_at
    )


@router.get("/{instance_id}", response_model=InstanceResponse)
def get_instance(
    instance_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get instance details."""
    instance = db.query(Instance).filter(Instance.id == instance_id).first()
    if not instance:
        raise HTTPException(status_code=404, detail="Instance not found")
    
    # Check access
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    is_admin = "ELEVATED_ADMIN" in user_privileges
    
    if not is_admin and instance.owner_user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return InstanceResponse(
        id=instance.id,
        instance_type=instance.instance_type.value,
        owner_user_id=instance.owner_user_id,
        base_url=instance.base_url,
        wp_database=instance.wp_database,
        status=instance.status.value,
        created_at=instance.created_at,
        updated_at=instance.updated_at
    )


@router.delete("/{instance_id}")
def archive_instance(
    instance_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Archive an instance (super admin only)."""
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    if "ELEVATED_ADMIN" not in user_privileges:
        raise HTTPException(status_code=403, detail="Super admin required")
    
    instance = db.query(Instance).filter(Instance.id == instance_id).first()
    if not instance:
        raise HTTPException(status_code=404, detail="Instance not found")
    
    if instance.instance_type == InstanceType.LIVE:
        raise HTTPException(status_code=400, detail="Cannot archive live instance")
    
    instance.status = InstanceStatus.ARCHIVED
    db.commit()
    
    return {"message": f"Instance {instance_id} archived"}


class InstanceUpdateRequest(BaseModel):
    status: Optional[str] = None
    base_url: Optional[str] = None


@router.put("/{instance_id}", response_model=InstanceResponse)
def update_instance(
    instance_id: str,
    request: InstanceUpdateRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update instance fields (admin only)."""
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    if "ELEVATED_ADMIN" not in user_privileges:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    instance = db.query(Instance).filter(Instance.id == instance_id).first()
    if not instance:
        raise HTTPException(status_code=404, detail="Instance not found")
    
    if request.status:
        try:
            instance.status = InstanceStatus[request.status]
        except KeyError:
            raise HTTPException(status_code=400, detail=f"Invalid status: {request.status}")
    
    if request.base_url:
        instance.base_url = request.base_url
    
    db.commit()
    db.refresh(instance)
    
    return InstanceResponse(
        id=instance.id,
        instance_type=instance.instance_type.value,
        owner_user_id=instance.owner_user_id,
        base_url=instance.base_url,
        wp_database=instance.wp_database,
        status=instance.status.value,
        created_at=instance.created_at,
        updated_at=instance.updated_at
    )


@router.get("/stats/overview")
def get_instance_statistics(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get instance statistics (admin only)."""
    from app.services import instance_service
    
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    if "ELEVATED_ADMIN" not in user_privileges:
        raise HTTPException(status_code=403, detail="Admin access required")
    
    return instance_service.get_instance_statistics(db)


@router.get("/{instance_id}/stats")
def get_instance_with_stats(
    instance_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get instance with delta statistics."""
    from app.services import instance_service
    
    instance_data = instance_service.get_instance_with_stats(db, instance_id)
    if not instance_data:
        raise HTTPException(status_code=404, detail="Instance not found")
    
    # Check permissions
    user_privileges = [p.code for r in current_user.roles for p in r.privileges]
    is_admin = "ELEVATED_ADMIN" in user_privileges
    
    if not is_admin and instance_data["owner_user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    return instance_data


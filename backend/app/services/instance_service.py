"""
Instance Service - Business logic for instance management
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Instance, Delta, InstanceType, InstanceStatus
from app.services.workspace_service import create_workspace
from typing import List, Optional, Dict
import logging

logger = logging.getLogger(__name__)


def get_all_instances(
    db: Session,
    instance_type: Optional[str] = None,
    status: Optional[str] = None,
    owner_user_id: Optional[str] = None
) -> List[Instance]:
    """Get all instances with optional filters"""
    query = db.query(Instance)
    
    if instance_type:
        query = query.filter(Instance.instance_type == instance_type)
    if status:
        query = query.filter(Instance.status == status)
    if owner_user_id:
        query = query.filter(Instance.owner_user_id == owner_user_id)
    
    return query.order_by(Instance.created_at.desc()).all()


def get_instance_by_id(db: Session, instance_id: str) -> Optional[Instance]:
    """Get a single instance by ID"""
    return db.query(Instance).filter(Instance.id == instance_id).first()


def get_instance_with_stats(db: Session, instance_id: str) -> Optional[Dict]:
    """Get instance with delta statistics"""
    instance = get_instance_by_id(db, instance_id)
    if not instance:
        return None
    
    # Get delta counts
    delta_counts = db.query(
        Delta.status,
        func.count(Delta.id)
    ).filter(
        Delta.instance_id == instance_id
    ).group_by(Delta.status).all()
    
    delta_stats = {
        "total": sum(count for _, count in delta_counts),
        "pending": 0,
        "approved": 0,
        "rejected": 0
    }
    
    for status, count in delta_counts:
        delta_stats[status.lower()] = count
    
    return {
        "id": instance.id,
        "instance_type": instance.instance_type.value,
        "owner_user_id": instance.owner_user_id,
        "base_url": instance.base_url,
        "wp_database": instance.wp_database,
        "status": instance.status.value,
        "created_at": instance.created_at,
        "updated_at": instance.updated_at,
        "delta_count": delta_stats
    }


def create_instance(
    db: Session,
    owner_user_id: str,
    instance_type: str = "USER_WORKSPACE"
) -> Instance:
    """Create a new instance"""
    # Use workspace service to provision
    result = create_workspace(owner_user_id)
    
    if result.get("status") != "ready":
        raise ValueError(f"Failed to create instance: {result.get('error')}")
    
    # Create instance record
    instance = Instance(
        id=owner_user_id,
        instance_type=InstanceType[instance_type],
        owner_user_id=owner_user_id,
        base_url=result.get("url"),
        wp_database=result.get("db_name"),
        status=InstanceStatus.ACTIVE
    )
    
    db.add(instance)
    db.commit()
    db.refresh(instance)
    
    logger.info(f"Instance {instance.id} created for user {owner_user_id}")
    return instance


def update_instance(db: Session, instance_id: str, updates: dict) -> Instance:
    """Update instance fields"""
    instance = get_instance_by_id(db, instance_id)
    if not instance:
        raise ValueError(f"Instance {instance_id} not found")
    
    for key, value in updates.items():
        if hasattr(instance, key):
            # Handle enum fields
            if key == "status":
                setattr(instance, key, InstanceStatus[value])
            elif key == "instance_type":
                setattr(instance, key, InstanceType[value])
            else:
                setattr(instance, key, value)
    
    db.commit()
    db.refresh(instance)
    
    logger.info(f"Instance {instance_id} updated")
    return instance


def archive_instance(db: Session, instance_id: str) -> Instance:
    """Archive an instance (soft delete)"""
    instance = get_instance_by_id(db, instance_id)
    if not instance:
        raise ValueError(f"Instance {instance_id} not found")
    
    instance.status = InstanceStatus.ARCHIVED
    db.commit()
    db.refresh(instance)
    
    logger.info(f"Instance {instance_id} archived")
    return instance


def get_instance_statistics(db: Session) -> Dict:
    """Get instance statistics"""
    stats = {
        "total": db.query(Instance).count(),
        "by_type": {},
        "by_status": {},
        "active_count": 0
    }
    
    # Count by type
    type_counts = db.query(
        Instance.instance_type,
        func.count(Instance.id)
    ).group_by(Instance.instance_type).all()
    
    for inst_type, count in type_counts:
        stats["by_type"][inst_type.value] = count
    
    # Count by status
    status_counts = db.query(
        Instance.status,
        func.count(Instance.id)
    ).group_by(Instance.status).all()
    
    for status, count in status_counts:
        stats["by_status"][status.value] = count
        if status == InstanceStatus.ACTIVE:
            stats["active_count"] = count
    
    return stats

"""
Snapshot Engine: Build Snapshot
Creates immutable snapshots from deltas in an instance.
"""
from sqlalchemy.orm import Session
from app.models import Delta, Snapshot, Instance, SnapshotStatus, PromotionStatus
from datetime import datetime
import json
import hashlib
import os
from typing import List, Optional


SNAPSHOT_DIR = os.getenv("SNAPSHOT_DIR", "c:/xampp/htdocs/RBAC/snapshots")


def build_snapshot(
    db: Session,
    instance_id: str,
    user_id: str,
    delta_ids: Optional[List[int]] = None,
    description: Optional[str] = None
) -> Snapshot:
    """
    Build an immutable snapshot from deltas in the specified instance.
    
    Args:
        db: Database session
        instance_id: Source instance ID
        user_id: User creating the snapshot
        delta_ids: Optional list of specific delta IDs to include (for partial snapshots)
        description: Optional description
    
    Returns:
        Created Snapshot object
    """
    # Verify instance exists
    instance = db.query(Instance).filter(Instance.id == instance_id).first()
    if not instance:
        raise ValueError(f"Instance {instance_id} not found")
    
    # Get deltas to include
    query = db.query(Delta).filter(
        Delta.instance_id == instance_id,
        Delta.included_in_snapshot_id.is_(None),  # Only unsnapshotted deltas
        Delta.status == "APPROVED"               # Only approved/safe deltas
    )
    
    if delta_ids:
        query = query.filter(Delta.id.in_(delta_ids))
    
    deltas = query.order_by(Delta.created_at).all()
    
    if not deltas:
        raise ValueError("No pending deltas found to include in snapshot")
    
    # Build snapshot content
    snapshot_content = {
        "source_instance_id": instance_id,
        "created_at": datetime.utcnow().isoformat(),
        "created_by": user_id,
        "description": description,
        "deltas": []
    }
    
    for delta in deltas:
        delta_data = {
            "id": delta.id,
            "entity_type": delta.entity_type.value,
            "entity_id": delta.entity_id,
            "entity_title": delta.entity_title,
            "change_type": delta.change_type.value,
            "diff_content": delta.diff_content,
            "file_patch": delta.file_patch,
            "previous_checksum": delta.previous_checksum,
            "new_checksum": delta.new_checksum,
            "author_user_id": delta.author_user_id,
            "created_at": delta.created_at.isoformat() if delta.created_at else None
        }
        snapshot_content["deltas"].append(delta_data)
    
    # Serialize and compute checksum
    json_content = json.dumps(snapshot_content, sort_keys=True, default=str)
    checksum = hashlib.sha256(json_content.encode('utf-8')).hexdigest()
    
    # Check if snapshot already exists
    existing = db.query(Snapshot).filter(Snapshot.id == checksum).first()
    if existing:
        return existing
    
    # Ensure snapshot directory exists
    if not os.path.exists(SNAPSHOT_DIR):
        os.makedirs(SNAPSHOT_DIR)
    
    # Save snapshot file
    file_path = os.path.join(SNAPSHOT_DIR, f"{checksum}.json")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(json_content)
    
    # Create snapshot record
    snapshot = Snapshot(
        id=checksum,
        storage_path=file_path,
        status=SnapshotStatus.CREATED,
        source_instance_id=instance_id,
        promotion_status=PromotionStatus.PENDING,
        items={"delta_ids": [d.id for d in deltas]},
        created_by_user_id=user_id
    )
    db.add(snapshot)
    
    # Mark deltas as included
    for delta in deltas:
        delta.included_in_snapshot_id = checksum
    
    db.commit()
    db.refresh(snapshot)
    
    return snapshot


def build_partial_snapshot(
    db: Session,
    parent_snapshot_id: str,
    delta_ids: List[int],
    user_id: str
) -> Snapshot:
    """
    Build a partial snapshot from a subset of deltas in a parent snapshot.
    Used for selective promotion.
    """
    parent = db.query(Snapshot).filter(Snapshot.id == parent_snapshot_id).first()
    if not parent:
        raise ValueError(f"Parent snapshot {parent_snapshot_id} not found")
    
    # Load parent snapshot content
    with open(parent.storage_path, "r", encoding="utf-8") as f:
        parent_content = json.load(f)
    
    # Filter deltas
    selected_deltas = [d for d in parent_content["deltas"] if d["id"] in delta_ids]
    
    if not selected_deltas:
        raise ValueError("No matching deltas found in parent snapshot")
    
    # Build partial snapshot content
    partial_content = {
        "source_instance_id": parent_content["source_instance_id"],
        "created_at": datetime.utcnow().isoformat(),
        "created_by": user_id,
        "parent_snapshot_id": parent_snapshot_id,
        "deltas": selected_deltas
    }
    
    json_content = json.dumps(partial_content, sort_keys=True, default=str)
    checksum = hashlib.sha256(json_content.encode('utf-8')).hexdigest()
    
    # Save and create record
    file_path = os.path.join(SNAPSHOT_DIR, f"{checksum}.json")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(json_content)
    
    snapshot = Snapshot(
        id=checksum,
        storage_path=file_path,
        status=SnapshotStatus.CREATED,
        source_instance_id=parent.source_instance_id,
        promotion_status=PromotionStatus.PENDING,
        parent_snapshot_id=parent_snapshot_id,
        items={"delta_ids": delta_ids},
        created_by_user_id=user_id
    )
    db.add(snapshot)
    db.commit()
    db.refresh(snapshot)
    
    return snapshot

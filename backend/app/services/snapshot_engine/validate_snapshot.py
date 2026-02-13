"""
Snapshot Engine: Validate Snapshot
Validates snapshot integrity and checks for conflicts.
"""
from sqlalchemy.orm import Session
from app.models import Snapshot, Instance, Delta
import json
import hashlib
from typing import Dict, List, Any


def validate_snapshot(db: Session, snapshot_id: str) -> Dict[str, Any]:
    """
    Validate snapshot integrity and check for potential conflicts.
    
    Args:
        db: Database session
        snapshot_id: Snapshot ID to validate
    
    Returns:
        Validation result with status and any issues found
    """
    snapshot = db.query(Snapshot).filter(Snapshot.id == snapshot_id).first()
    if not snapshot:
        return {"valid": False, "error": "Snapshot not found"}
    
    result = {
        "valid": True,
        "snapshot_id": snapshot_id,
        "issues": [],
        "warnings": []
    }
    
    # 1. Verify file exists
    try:
        with open(snapshot.storage_path, "r", encoding="utf-8") as f:
            content = f.read()
    except FileNotFoundError:
        result["valid"] = False
        result["issues"].append("Snapshot file not found on disk")
        return result
    except Exception as e:
        result["valid"] = False
        result["issues"].append(f"Error reading snapshot file: {str(e)}")
        return result
    
    # 2. Verify checksum
    computed_checksum = hashlib.sha256(content.encode('utf-8')).hexdigest()
    if computed_checksum != snapshot_id:
        result["valid"] = False
        result["issues"].append(f"Checksum mismatch: expected {snapshot_id[:16]}..., got {computed_checksum[:16]}...")
        return result
    
    # 3. Parse and validate content structure
    try:
        data = json.loads(content)
    except json.JSONDecodeError as e:
        result["valid"] = False
        result["issues"].append(f"Invalid JSON: {str(e)}")
        return result
    
    required_fields = ["source_instance_id", "created_at", "deltas"]
    for field in required_fields:
        if field not in data:
            result["valid"] = False
            result["issues"].append(f"Missing required field: {field}")
    
    if not result["valid"]:
        return result
    
    # 4. Validate deltas have required fields
    for i, delta in enumerate(data.get("deltas", [])):
        delta_fields = ["entity_type", "entity_id", "change_type"]
        for field in delta_fields:
            if field not in delta:
                result["warnings"].append(f"Delta {i}: missing field {field}")
    
    # 5. Check source instance exists
    source = db.query(Instance).filter(Instance.id == data["source_instance_id"]).first()
    if not source:
        result["warnings"].append(f"Source instance {data['source_instance_id']} not found in database")
    
    result["delta_count"] = len(data.get("deltas", []))
    result["source_instance_id"] = data.get("source_instance_id")
    result["created_at"] = data.get("created_at")
    
    return result


def check_conflicts(db: Session, snapshot_id: str, target_instance_id: str) -> Dict[str, Any]:
    """
    Check for potential conflicts when applying snapshot to target instance.
    
    Args:
        db: Database session
        snapshot_id: Snapshot to check
        target_instance_id: Target instance
    
    Returns:
        Conflict check results
    """
    snapshot = db.query(Snapshot).filter(Snapshot.id == snapshot_id).first()
    if not snapshot:
        return {"has_conflicts": True, "error": "Snapshot not found"}
    
    target = db.query(Instance).filter(Instance.id == target_instance_id).first()
    if not target:
        return {"has_conflicts": True, "error": "Target instance not found"}
    
    # Load snapshot content
    with open(snapshot.storage_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    conflicts = []
    
    # Check for conflicting pending deltas in target
    for delta_data in data.get("deltas", []):
        # Look for pending changes to the same entity in target
        conflicting = db.query(Delta).filter(
            Delta.instance_id == target_instance_id,
            Delta.entity_type == delta_data["entity_type"],
            Delta.entity_id == delta_data["entity_id"],
            Delta.included_in_snapshot_id.is_(None)  # Pending deltas
        ).first()
        
        if conflicting:
            conflicts.append({
                "entity_type": delta_data["entity_type"],
                "entity_id": delta_data["entity_id"],
                "snapshot_change": delta_data["change_type"],
                "target_pending_delta_id": conflicting.id
            })
    
    return {
        "has_conflicts": len(conflicts) > 0,
        "conflicts": conflicts,
        "conflict_count": len(conflicts)
    }

"""
Delta Tracker: Content Diff
Tracks and computes diffs for content changes (posts, pages, options).
"""
from sqlalchemy.orm import Session
from app.models import Delta, Instance, EntityType, ChangeType
from typing import Dict, Any, Optional
import json
import hashlib
from deepdiff import DeepDiff  # pip install deepdiff


def compute_content_diff(old_content: Dict, new_content: Dict) -> Dict[str, Any]:
    """
    Compute a structured diff between two content states.
    
    Args:
        old_content: Previous content state
        new_content: New content state
    
    Returns:
        Structured diff with changes, additions, and removals
    """
    if old_content is None:
        old_content = {}
    if new_content is None:
        new_content = {}
    
    # Use DeepDiff for comprehensive diffing
    diff = DeepDiff(old_content, new_content, ignore_order=True)
    
    structured_diff = {
        "values_changed": {},
        "items_added": {},
        "items_removed": {},
        "type_changes": {}
    }
    
    # Process values that changed
    if "values_changed" in diff:
        for path, change in diff["values_changed"].items():
            structured_diff["values_changed"][path] = {
                "old": change.get("old_value"),
                "new": change.get("new_value")
            }
    
    # Process items added
    if "dictionary_item_added" in diff:
        for path in diff["dictionary_item_added"]:
            structured_diff["items_added"][path] = _get_value_at_path(new_content, path)
    
    # Process items removed
    if "dictionary_item_removed" in diff:
        for path in diff["dictionary_item_removed"]:
            structured_diff["items_removed"][path] = _get_value_at_path(old_content, path)
    
    # Process type changes
    if "type_changes" in diff:
        for path, change in diff["type_changes"].items():
            structured_diff["type_changes"][path] = {
                "old_type": str(change.get("old_type")),
                "new_type": str(change.get("new_type")),
                "old_value": change.get("old_value"),
                "new_value": change.get("new_value")
            }
    
    return structured_diff


def _get_value_at_path(obj: Dict, path: str) -> Any:
    """Extract value from object using DeepDiff path format."""
    try:
        # DeepDiff paths look like "root['key1']['key2']"
        # We need to parse and traverse
        return str(obj.get(path.split("'")[1], ""))[:500]  # Truncate for storage
    except Exception:
        return str(path)


def compute_checksum(content: Any) -> str:
    """Compute SHA-256 checksum of content."""
    if content is None:
        return hashlib.sha256(b"").hexdigest()
    json_str = json.dumps(content, sort_keys=True, default=str)
    return hashlib.sha256(json_str.encode('utf-8')).hexdigest()


def track_content_change(
    db: Session,
    instance_id: str,
    entity_type: EntityType,
    entity_id: str,
    entity_title: str,
    old_content: Optional[Dict],
    new_content: Optional[Dict],
    author_user_id: str
) -> Delta:
    """
    Track a content change by creating a Delta record.
    
    Args:
        db: Database session
        instance_id: Source instance
        entity_type: Type of entity (POST, PAGE, etc.)
        entity_id: WordPress entity ID
        entity_title: Human-readable title
        old_content: Previous state (None for creates)
        new_content: New state (None for deletes)
        author_user_id: User making the change
    
    Returns:
        Created Delta record
    """
    # Determine change type
    if old_content is None and new_content is not None:
        change_type = ChangeType.CREATE
    elif old_content is not None and new_content is None:
        change_type = ChangeType.DELETE
    else:
        change_type = ChangeType.UPDATE
    
    # Compute diff
    diff_content = None
    if change_type == ChangeType.UPDATE:
        diff_content = compute_content_diff(old_content, new_content)
    elif change_type == ChangeType.CREATE:
        diff_content = {"full_content": new_content}
    elif change_type == ChangeType.DELETE:
        diff_content = {"deleted_content": old_content}
    
    # Compute checksums
    previous_checksum = compute_checksum(old_content) if old_content else None
    new_checksum = compute_checksum(new_content) if new_content else None
    
    # Create delta record
    delta = Delta(
        instance_id=instance_id,
        entity_type=entity_type,
        entity_id=str(entity_id),
        entity_title=entity_title,
        change_type=change_type,
        diff_content=diff_content,
        previous_checksum=previous_checksum,
        new_checksum=new_checksum,
        author_user_id=author_user_id
    )
    
    db.add(delta)
    db.commit()
    db.refresh(delta)
    
    return delta


def get_pending_deltas(db: Session, instance_id: str) -> list:
    """Get all pending (unsnapshotted) deltas for an instance."""
    return db.query(Delta).filter(
        Delta.instance_id == instance_id,
        Delta.included_in_snapshot_id.is_(None)
    ).order_by(Delta.created_at).all()


def get_delta_summary(db: Session, instance_id: str) -> Dict[str, int]:
    """Get summary counts of pending deltas by entity type."""
    from sqlalchemy import func
    
    results = db.query(
        Delta.entity_type,
        func.count(Delta.id)
    ).filter(
        Delta.instance_id == instance_id,
        Delta.included_in_snapshot_id.is_(None)
    ).group_by(Delta.entity_type).all()
    
    return {r[0].value: r[1] for r in results}

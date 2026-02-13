"""
Delta Tracker: File Diff
Tracks and computes diffs for file/media changes.
"""
from sqlalchemy.orm import Session
from app.models import Delta, EntityType, ChangeType
from typing import Dict, Any, Optional
import hashlib
import difflib
import base64
import os


def compute_file_diff(old_content: bytes, new_content: bytes) -> str:
    """
    Compute a unified diff between two file contents.
    
    For binary files, returns a base64 patch.
    For text files, returns unified diff format.
    
    Args:
        old_content: Previous file content
        new_content: New file content
    
    Returns:
        Patch string (unified diff or base64 for binary)
    """
    if old_content is None:
        old_content = b""
    if new_content is None:
        new_content = b""
    
    # Try to decode as text
    try:
        old_text = old_content.decode('utf-8')
        new_text = new_content.decode('utf-8')
        is_text = True
    except UnicodeDecodeError:
        is_text = False
    
    if is_text:
        # Generate unified diff for text files
        old_lines = old_text.splitlines(keepends=True)
        new_lines = new_text.splitlines(keepends=True)
        
        diff = difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile='old',
            tofile='new'
        )
        return ''.join(diff)
    else:
        # For binary files, store as base64
        # In production, consider storing binary diffs more efficiently
        return f"BINARY:{base64.b64encode(new_content).decode('ascii')}"


def compute_file_checksum(content: bytes) -> str:
    """Compute SHA-256 checksum of file content."""
    if content is None:
        return hashlib.sha256(b"").hexdigest()
    return hashlib.sha256(content).hexdigest()


def track_file_change(
    db: Session,
    instance_id: str,
    file_path: str,
    old_content: Optional[bytes],
    new_content: Optional[bytes],
    author_user_id: str,
    entity_type: EntityType = EntityType.FILE
) -> Delta:
    """
    Track a file change by creating a Delta record.
    
    Args:
        db: Database session
        instance_id: Source instance
        file_path: Path to the file (relative to WP root)
        old_content: Previous file content (None for creates)
        new_content: New file content (None for deletes)
        author_user_id: User making the change
        entity_type: FILE or MEDIA
    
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
    
    # Compute patch
    file_patch = None
    if change_type == ChangeType.UPDATE:
        file_patch = compute_file_diff(old_content, new_content)
    elif change_type == ChangeType.CREATE:
        # For new files, store the full content
        try:
            file_patch = f"NEW_FILE:{base64.b64encode(new_content).decode('ascii')}"
        except Exception:
            file_patch = "NEW_FILE:BINARY_CONTENT"
    elif change_type == ChangeType.DELETE:
        file_patch = "DELETED"
    
    # Compute checksums
    previous_checksum = compute_file_checksum(old_content) if old_content else None
    new_checksum = compute_file_checksum(new_content) if new_content else None
    
    # Extract filename for title
    file_name = os.path.basename(file_path)
    
    # Create delta record
    delta = Delta(
        instance_id=instance_id,
        entity_type=entity_type,
        entity_id=file_path,
        entity_title=file_name,
        change_type=change_type,
        file_patch=file_patch,
        previous_checksum=previous_checksum,
        new_checksum=new_checksum,
        author_user_id=author_user_id
    )
    
    db.add(delta)
    db.commit()
    db.refresh(delta)
    
    return delta


def apply_file_patch(old_content: bytes, patch: str) -> bytes:
    """
    Apply a file patch to restore content.
    
    Args:
        old_content: Original file content
        patch: Patch to apply
    
    Returns:
        Patched file content
    """
    if patch.startswith("BINARY:"):
        # Binary file - decode full content
        return base64.b64decode(patch[7:])
    elif patch.startswith("NEW_FILE:"):
        # New file - decode full content
        return base64.b64decode(patch[9:])
    elif patch == "DELETED":
        return None
    else:
        # Text unified diff - apply patch
        # In production, use a proper patch library
        # For now, this is a placeholder
        try:
            old_text = old_content.decode('utf-8') if old_content else ""
            # Apply unified diff (simplified - production would use patch library)
            return old_content  # Placeholder
        except Exception:
            return old_content


def get_file_deltas(db: Session, instance_id: str) -> list:
    """Get all pending file deltas for an instance."""
    return db.query(Delta).filter(
        Delta.instance_id == instance_id,
        Delta.entity_type.in_([EntityType.FILE, EntityType.MEDIA]),
        Delta.included_in_snapshot_id.is_(None)
    ).order_by(Delta.created_at).all()

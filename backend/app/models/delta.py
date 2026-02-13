"""
Delta Model - Tracks granular content/file changes within instances
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, JSON
from sqlalchemy.sql import func
from app.database import Base
import enum


class EntityType(str, enum.Enum):
    POST = "POST"
    PAGE = "PAGE"
    MEDIA = "MEDIA"
    FILE = "FILE"
    OPTION = "OPTION"  # WordPress options/settings


class ChangeType(str, enum.Enum):
    CREATE = "CREATE"
    UPDATE = "UPDATE"
    DELETE = "DELETE"


class Delta(Base):
    """
    Represents a single granular change within an instance.
    Deltas are collected into snapshots for promotion.
    NOTE: Foreign keys removed to allow WordPress to insert any author/instance IDs
    """
    __tablename__ = "deltas"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    # Source instance - stored as string, no FK constraint
    instance_id = Column(String(100), nullable=False, index=True)
    
    # What was changed
    entity_type = Column(Enum(EntityType), nullable=False, index=True)
    entity_id = Column(String(255), nullable=False)  # WP post ID, file path, etc.
    entity_title = Column(String(500), nullable=True)  # Human-readable title
    
    # Type of change
    change_type = Column(Enum(ChangeType), nullable=False)
    
    # The actual diff content
    diff_content = Column(JSON, nullable=True)  # Structured JSON diff
    
    # For file changes, store patch
    file_patch = Column(Text, nullable=True)  # Unified diff format
    
    # Previous state checksum (for validation)
    previous_checksum = Column(String(64), nullable=True)
    
    # New state checksum
    new_checksum = Column(String(64), nullable=True)
    
    # Who made the change - stored as string, no FK constraint
    author_user_id = Column(String(100), nullable=False, index=True)
    
    # WordPress-specific tracking
    wp_delta_id = Column(String(100), nullable=True)  # Delta ID from WordPress
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Snapshot inclusion (null = not yet included in any snapshot)
    included_in_snapshot_id = Column(String(64), nullable=True, index=True)
    
    # Approval status
    status = Column(String(20), default="PENDING")  # PENDING, APPROVED, REJECTED
    reviewed_by = Column(String(100), nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    
    def __repr__(self):
        return f"<Delta {self.id}: {self.change_type.value} {self.entity_type.value} {self.entity_id}>"

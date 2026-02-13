from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class SnapshotStatus(str, enum.Enum):
    CREATED = "CREATED"
    DEPLOYING = "DEPLOYING"
    DEPLOYED = "DEPLOYED"
    FAILED = "FAILED"
    ROLLED_BACK = "ROLLED_BACK"


class PromotionStatus(str, enum.Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    PROMOTED = "PROMOTED"


class Snapshot(Base):
    """
    Immutable snapshot of content for promotion between instances.
    Contains deltas collected from a source instance, ready for promotion to target.
    """
    __tablename__ = "snapshots"
    
    id = Column(String(64), primary_key=True)  # SHA-256 Checksum of the snapshot content
    
    storage_path = Column(String(500), nullable=False)  # Path to JSON export
    
    status = Column(Enum(SnapshotStatus), default=SnapshotStatus.CREATED, index=True)
    
    # Source and target instance tracking
    source_instance_id = Column(String(50), ForeignKey("instances.id"), nullable=True, index=True)
    target_instance_id = Column(String(50), ForeignKey("instances.id"), nullable=True, index=True)
    
    # Promotion workflow status
    promotion_status = Column(Enum(PromotionStatus), default=PromotionStatus.PENDING, index=True)
    
    # For partial snapshots, reference the parent
    parent_snapshot_id = Column(String(64), ForeignKey("snapshots.id"), nullable=True)
    
    # List of included delta/entity IDs (for partial snapshots)
    items = Column(JSON, nullable=True)  # {"deltas": [...], "entities": [...]}
    
    # Authorship
    created_by_user_id = Column(String(50), ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Approval tracking
    approved_by_user_id = Column(String(50), ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    rejection_reason = Column(Text, nullable=True)
    
    # Deployment tracking
    deployed_by_user_id = Column(String(50), ForeignKey("users.id"), nullable=True)
    deployed_at = Column(DateTime(timezone=True), nullable=True)
    deploy_logs = Column(Text, nullable=True)
    
    # Relationships
    created_by = relationship("User", foreign_keys=[created_by_user_id], backref="created_snapshots")
    approved_by = relationship("User", foreign_keys=[approved_by_user_id], backref="approved_snapshots")
    deployed_by = relationship("User", foreign_keys=[deployed_by_user_id], backref="deployed_snapshots")
    
    source_instance = relationship("Instance", foreign_keys=[source_instance_id], backref="source_snapshots")
    target_instance = relationship("Instance", foreign_keys=[target_instance_id], backref="target_snapshots")
    
    parent_snapshot = relationship("Snapshot", remote_side=[id], backref="child_snapshots")
    
    # Note: Delta model no longer uses foreign key to Snapshot for flexibility
    
    def __repr__(self):
        return f"<Snapshot {self.id[:8]}... ({self.status.value})>"


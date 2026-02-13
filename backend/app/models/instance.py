"""
Instance Model - Tracks CMS Instances (User Workspaces, Main-Test, Live)
"""
from sqlalchemy import Column, Integer, String, DateTime, Enum, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class InstanceType(str, enum.Enum):
    USER_WORKSPACE = "USER_WORKSPACE"
    MAIN_TEST = "MAIN_TEST"
    LIVE = "LIVE"


class InstanceStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    STOPPED = "STOPPED"
    SUSPENDED = "SUSPENDED"
    ARCHIVED = "ARCHIVED"


class Instance(Base):
    """
    Represents a CMS instance in the multi-instance architecture.
    - USER_WORKSPACE: Isolated per-user editing environment
    - MAIN_TEST: Staging/review environment for admins
    - LIVE: Production environment (read-only for most)
    """
    __tablename__ = "instances"
    
    id = Column(String(50), primary_key=True)  # e.g., "user_123", "main-test", "live"
    
    instance_type = Column(Enum(InstanceType), nullable=False, index=True)
    
    # Owner for USER_WORKSPACE instances
    owner_user_id = Column(String(50), ForeignKey("users.id"), nullable=True)
    
    # URL configuration
    base_url = Column(String(255), nullable=False)  # e.g., "/user_123/", "/main-test/", "/"
    
    # WordPress database for this instance
    wp_database = Column(String(100), nullable=False)  # e.g., "wp_user_123", "wp_main_test", "wp_live"
    
    # Instance status
    status = Column(Enum(InstanceStatus), default=InstanceStatus.ACTIVE, index=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    owner = relationship("User", backref="owned_instances", foreign_keys=[owner_user_id])
    # Note: Delta model no longer uses foreign key to Instance for flexibility
    
    def __repr__(self):
        return f"<Instance {self.id} ({self.instance_type.value})>"

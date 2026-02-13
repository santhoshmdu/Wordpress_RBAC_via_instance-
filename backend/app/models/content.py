from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum

class ContentState(str, enum.Enum):
    DRAFT = "DRAFT"
    REVIEW = "REVIEW"
    APPROVED = "APPROVED"
    ARCHIVED = "ARCHIVED"

class ApprovalAction(str, enum.Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    CHANGES_REQUESTED = "CHANGES_REQUESTED"

class ContentItem(Base):
    """
    Tracks content managed directly in DB.
    """
    __tablename__ = "content_items"
    
    id = Column(String(50), primary_key=True)
    title = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True, nullable=False, index=True)
    
    # storage
    body = Column(JSON, nullable=True) # Full content body (blocks, html, etc)
    frontmatter = Column(JSON, nullable=True) # Metadata
    
    # State tracking
    current_state = Column(Enum(ContentState), default=ContentState.DRAFT, index=True)
    
    # Author tracking
    author_user_id = Column(String(50), ForeignKey("users.id"), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # Relationships
    author = relationship("User", backref="content_items")
    approvals = relationship("ContentApproval", back_populates="content", order_by="ContentApproval.created_at.desc()")

class ContentApproval(Base):
    """
    Records approval chain.
    """
    __tablename__ = "content_approvals"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    content_id = Column(String(50), ForeignKey("content_items.id"), nullable=False, index=True)
    
    approver_user_id = Column(String(50), ForeignKey("users.id"), nullable=False)
    action = Column(Enum(ApprovalAction), nullable=False)
    comment = Column(Text, nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    content = relationship("ContentItem", back_populates="approvals")
    approver = relationship("User", backref="content_approvals")

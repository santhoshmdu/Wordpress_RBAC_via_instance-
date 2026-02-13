"""
Pydantic Schemas for Content Governance
"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class ContentState(str, Enum):
    DRAFT = "DRAFT"
    REVIEW = "REVIEW"
    APPROVED = "APPROVED"
    PUBLISHED = "PUBLISHED"
    ARCHIVED = "ARCHIVED"


class ChangeType(str, Enum):
    MINOR = "minor"
    MAJOR = "major"


class ApprovalAction(str, Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    CHANGES_REQUESTED = "CHANGES_REQUESTED"


class SyncStatus(str, Enum):
    PENDING = "PENDING"
    IN_PROGRESS = "IN_PROGRESS"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


# ==================
# Content Schemas
# ==================

class ContentBase(BaseModel):
    title: str
    slug: str
    change_type: ChangeType = ChangeType.MINOR
    frontmatter: Optional[Dict[str, Any]] = None


class ContentCreate(ContentBase):
    id: Optional[str] = None
    author_user_id: Optional[str] = None


class ContentUpdate(BaseModel):
    title: Optional[str] = None
    current_state: Optional[ContentState] = None
    change_type: Optional[ChangeType] = None
    frontmatter: Optional[Dict[str, Any]] = None


class ContentResponse(ContentBase):
    id: str
    current_state: ContentState
    wp_post_id: Optional[int] = None
    wp_sync_status: Optional[SyncStatus] = None 
    last_synced_at: Optional[datetime] = None
    author_user_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ContentListResponse(BaseModel):
    items: List[ContentResponse]
    total: int
    page: int
    page_size: int


class ContentWithApprovals(ContentResponse):
    approvals: List["ApprovalResponse"] = []
    # SyncResponse is defined in sync.py or locally? 
    # Usually it's better to avoid circular imports or redefining.
    # We will assume a simplified dict or specific schema if needed.
    # But for now, to keep it compiling:
    syncs: List[Dict[str, Any]] = []


# ==================
# Approval Schemas
# ==================

class ApprovalCreate(BaseModel):
    content_id: str
    action: ApprovalAction
    comment: Optional[str] = None


class ApprovalResponse(BaseModel):
    id: int
    content_id: str
    approver_user_id: str
    action: ApprovalAction
    comment: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ApprovalQueueItem(BaseModel):
    content_id: str
    content_title: str
    content_state: ContentState
    change_type: ChangeType
    author: Optional[str] = None
    submitted_at: datetime
    pending_approvals: int


# ==================
# Sync Schemas
# ==================
# (Simplified for internal DB sync)

class SyncRequest(BaseModel):
    force: bool = False


class SyncResponse(BaseModel):
    id: int
    content_id: str
    sync_status: SyncStatus
    wp_post_id: Optional[int] = None
    error_message: Optional[str] = None
    triggered_by_user_id: Optional[str] = None
    trigger_source: str
    synced_at: datetime
    
    class Config:
        from_attributes = True


class SyncResult(BaseModel):
    success: bool
    content_id: str
    wp_post_id: Optional[int] = None
    message: str


# Forward references
ContentWithApprovals.model_rebuild()

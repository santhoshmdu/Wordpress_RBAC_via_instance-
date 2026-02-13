from typing import List, Optional, Any
from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime

# Privilege Schemas
class PrivilegeBase(BaseModel):
    code: str
    resource: str
    action: str
    description: Optional[str] = None

class PrivilegeCreate(PrivilegeBase):
    pass

class Privilege(PrivilegeBase):
    class Config:
        from_attributes = True

# Role Schemas
class RoleBase(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    is_system_role: bool = False

class RoleCreate(RoleBase):
    privileges: List[str] = []

class RoleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    privileges: Optional[List[str]] = None

class Role(RoleBase):
    privileges: List[Privilege] = []
    class Config:
        from_attributes = True

# User Schemas
class UserBase(BaseModel):
    id: str
    email: str
    display_name: str
    status: str = "ACTIVE"

class UserCreate(BaseModel):
    id: Optional[str] = None
    email: str
    display_name: str
    status: str = "ACTIVE"
    password: str
    roles: List[str] = []

class UserUpdate(BaseModel):
    display_name: Optional[str] = None
    status: Optional[str] = None
    roles: Optional[List[str]] = None

class User(UserBase):
    created_at: datetime
    updated_at: Optional[datetime] = None
    last_login_at: Optional[datetime] = None
    mfa_enabled: bool = False # Computed field
    roles: List[Role] = []
    privileges: List[str] = []  # Flattened list of privilege codes
    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: str
    password: str
    captcha_token: Optional[str] = None

class UserRegister(BaseModel):
    email: str
    password: str
    display_name: str

class UserApprove(BaseModel):
    status: str = "ACTIVE"
    roles: List[str] = []

class UserInvite(BaseModel):
    """Invite a new user by email"""
    email: str
    display_name: str
    roles: List[str] = []

# Token Schema
class Token(BaseModel):
    access_token: str
    refresh_token: Optional[str] = None
    token_type: str
    user: User

class TokenData(BaseModel):
    email: Optional[str] = None
    user_id: Optional[str] = None
    privileges: List[str] = []

class RefreshTokenRequest(BaseModel):
    refresh_token: str

# Password Reset Schemas
class ForgotPasswordRequest(BaseModel):
    email: str

class ForgotPasswordResponse(BaseModel):
    message: str
    email_sent: bool = True

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str
    confirm_password: str
    
    @field_validator('confirm_password')
    @classmethod
    def passwords_match(cls, v, info):
        if 'new_password' in info.data and v != info.data['new_password']:
            raise ValueError('Passwords do not match')
        return v

class ResetPasswordResponse(BaseModel):
    message: str
    success: bool

# Account Activation Schemas
class ActivationRequest(BaseModel):
    token: str
    password: str
    confirm_password: str
    
    @field_validator('confirm_password')
    @classmethod
    def passwords_match(cls, v, info):
        if 'password' in info.data and v != info.data['password']:
            raise ValueError('Passwords do not match')
        return v

class ActivationResponse(BaseModel):
    message: str
    success: bool
    user_id: Optional[str] = None

# WordPress Validation Schemas
class WPValidationRequest(BaseModel):
    email: str
    password: str

class WPValidationResponse(BaseModel):
    valid: bool
    message: Optional[str] = None
    token: Optional[str] = None
    user_data: Optional[dict] = None

class WPPrivilegeCheckRequest(BaseModel):
    privilege: str

class WPPrivilegeCheckResponse(BaseModel):
    has_privilege: bool
    privilege: str

# Security Policy Schemas
class SecurityPolicyBase(BaseModel):
    password_min_length: int = 12
    password_complexity_regex: str = "^(?=.*[a-z])(?=.*[A-Z])(?=.*\\d)(?=.*[@$!%*?&])[A-Za-z\\d@$!%*?&]{8,}$"
    password_history_size: int = 3
    password_expiry_days: int = 90
    lockout_threshold: int = 5
    lockout_duration_minutes: int = 30
    mfa_required_for_admin: bool = False
    session_timeout_minutes: int = 60

class SecurityPolicyCreate(SecurityPolicyBase):
    pass

class SecurityPolicy(SecurityPolicyBase):
    id: int
    class Config:
        from_attributes = True

# IP Policy Schemas
class IPPolicyBase(BaseModel):
    mode: str
    cidr: str
    description: Optional[str] = None
    is_active: bool = True

class IPPolicyCreate(IPPolicyBase):
    pass

class IPPolicy(IPPolicyBase):
    id: int
    class Config:
        from_attributes = True

# API Rate Limit Schemas
class APIRateLimitBase(BaseModel):
    scope: str
    limit: int
    window_seconds: int

class APIRateLimitCreate(APIRateLimitBase):
    pass

class APIRateLimit(APIRateLimitBase):
    id: int
    class Config:
        from_attributes = True

# Workflow Schemas
class WorkflowBase(BaseModel):
    resource_type: str
    resource_id: str
    state: str

class WorkflowCreate(WorkflowBase):
    pass

class WorkflowTransitionRequest(BaseModel):
    """Request to transition a workflow state"""
    target_state: str
    comment: Optional[str] = None

class Workflow(WorkflowBase):
    id: int
    created_by: str
    updated_by: str
    updated_at: datetime
    class Config:
        from_attributes = True

class WorkflowTransition(BaseModel):
    id: int
    workflow_id: int
    from_state: Optional[str] = None
    to_state: str
    transitioned_by: str
    transitioned_at: datetime
    comment: Optional[str] = None
    class Config:
        from_attributes = True

# Audit Log Schemas
class AuditLogBase(BaseModel):
    event_type: str
    actor_user_id: Optional[str] = None
    target_user_id: Optional[str] = None
    resource_type: Optional[str] = None
    resource_id: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    metadata_info: Optional[Any] = None

class AuditLogCreate(AuditLogBase):
    pass

class AuditLog(AuditLogBase):
    id: int
    created_at: datetime
    class Config:
        from_attributes = True

# Super Admin Schemas
class SuperAdminBase(BaseModel):
    mfa_enforced: bool = True
    ip_restricted: bool = True
    allowed_ips: Optional[List[str]] = None
    is_active: bool = True

class SuperAdminCreate(SuperAdminBase):
    user_id: str

class SuperAdmin(SuperAdminBase):
    id: int
    user_id: str
    granted_at: datetime
    granted_by: Optional[str] = None
    last_accessed_at: Optional[datetime] = None
    class Config:
        from_attributes = True

# Email Log Schemas
class EmailLogBase(BaseModel):
    email_type: str
    recipient_email: str
    subject: Optional[str] = None
    status: str

class EmailLog(EmailLogBase):
    id: int
    sent_at: datetime
    error_message: Optional[str] = None
    class Config:
        from_attributes = True

# WP Sync Log Schemas
class WPSyncLog(BaseModel):
    id: int
    wp_post_id: Optional[int] = None
    wp_user_id: Optional[int] = None
    sync_type: str
    status: str
    error_message: Optional[str] = None
    synced_at: datetime
    metadata_info: Optional[Any] = None
    class Config:
        from_attributes = True

# Export Schemas
class PolicyExport(BaseModel):
    exported_at: datetime
    exported_by: str
    version: str = "1.0"
    roles: List[Role]
    privileges: List[Privilege]
    security_policies: Optional[SecurityPolicy] = None
    ip_policies: List[IPPolicy] = []
    rate_limits: List[APIRateLimit] = []

class AuditExportFilters(BaseModel):
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    event_types: Optional[List[str]] = None
    actor_email: Optional[str] = None

# MFA Schemas
class MFASetupResponse(BaseModel):
    secret: str
    otpauth_url: str

class MFAVerifyRequest(BaseModel):
    code: str

class MFAVerifyResponse(BaseModel):
    verified: bool
    message: str


# Content Governance Schemas
from .models.content import ContentState, ApprovalAction
from .models.snapshot import SnapshotStatus

class ContentCreate(BaseModel):
    title: str
    slug: str
    body: Optional[Any] = None
    frontmatter: Optional[Any] = None

class ContentUpdate(BaseModel):
    title: Optional[str] = None
    body: Optional[Any] = None
    frontmatter: Optional[Any] = None

class ContentResponse(BaseModel):
    id: str
    title: str
    slug: str
    current_state: ContentState
    updated_at: datetime
    body: Optional[Any] = None
    frontmatter: Optional[Any] = None
    author_user_id: Optional[str] = None
    class Config:
        from_attributes = True

class ApprovalRequest(BaseModel):
    action: ApprovalAction
    comment: Optional[str] = None

class SnapshotResponse(BaseModel):
    id: str
    status: SnapshotStatus
    created_at: datetime
    storage_path: str
    class Config:
        from_attributes = True

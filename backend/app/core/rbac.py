"""
RBAC Enforcement - Middleware and dependencies for privilege checking
"""
from typing import List, Optional
from functools import wraps
from fastapi import Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User, Role, Privilege, SuperAdmin
from ..api.auth import get_current_user


def get_user_privileges(user: User) -> List[str]:
    """Get all privilege codes for a user from their roles"""
    privileges = set()
    for role in user.roles:
        for privilege in role.privileges:
            privileges.add(privilege.code)
    return list(privileges)


def require_privileges(required: List[str]):
    """
    Dependency that checks if current user has required privileges.
    Usage: @router.get("/endpoint", dependencies=[Depends(require_privileges(["USER_READ"]))])
    """
    def dependency(current_user: User = Depends(get_current_user)):
        user_privileges = get_user_privileges(current_user)
        
        # Check if user has any of the required privileges
        has_privilege = any(priv in user_privileges for priv in required)
        
        if not has_privilege:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient privileges. Required: {required}"
            )
        
        return current_user
    
    return dependency


def require_any_privilege(required: List[str]):
    """Require at least one of the specified privileges"""
    return require_privileges(required)


def require_all_privileges(required: List[str]):
    """Require ALL of the specified privileges"""
    def dependency(current_user: User = Depends(get_current_user)):
        user_privileges = get_user_privileges(current_user)
        
        # Check if user has ALL required privileges
        has_all = all(priv in user_privileges for priv in required)
        
        if not has_all:
            missing = [p for p in required if p not in user_privileges]
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient privileges. Missing: {missing}"
            )
        
        return current_user
    
    return dependency


def require_super_admin():
    """
    Dependency that requires super admin access.
    Checks super_admins table and enforces MFA/IP restrictions.
    """
    def dependency(
        request: Request,
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        # Check if user is super admin
        super_admin = db.query(SuperAdmin).filter(
            SuperAdmin.user_id == current_user.id,
            SuperAdmin.is_active == True
        ).first()
        
        if not super_admin:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Super admin access required"
            )
        
        # Check IP restriction if enabled
        if super_admin.ip_restricted and super_admin.allowed_ips:
            client_ip = request.client.host if request.client else None
            if client_ip and client_ip not in super_admin.allowed_ips:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Access denied from this IP address"
                )
        
        # Check MFA enforcement
        if super_admin.mfa_enforced and not current_user.mfa_secret:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="MFA must be enabled for super admin access"
            )
        
        return current_user
    
    return dependency


def check_privilege(user: User, privilege: str) -> bool:
    """Check if a user has a specific privilege"""
    user_privileges = get_user_privileges(user)
    return privilege in user_privileges


def check_any_privilege(user: User, privileges: List[str]) -> bool:
    """Check if a user has any of the specified privileges"""
    user_privileges = get_user_privileges(user)
    return any(priv in user_privileges for priv in privileges)

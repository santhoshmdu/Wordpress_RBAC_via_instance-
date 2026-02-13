from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from .. import database, schemas, crud, models, utils
from .auth import get_current_user
from ..core.rbac import require_privileges, check_privilege, get_user_privileges
from ..services.audit_service import audit_service

router = APIRouter(prefix="/users", tags=["Users"])


@router.post("/", response_model=schemas.User)
def create_user(
    user: schemas.UserCreate, 
    db: Session = Depends(database.get_db), 
    current_user: models.User = Depends(require_privileges(["USER_CREATE"]))
):
    """Create a new user - requires USER_CREATE privilege"""
    # Password Policy Check
    policy = db.query(models.SecurityPolicy).first()
    if not policy:
        # Fallback defaults if no policy in DB
        policy = models.SecurityPolicy(
            password_min_length=8,
            password_complexity_regex=None
        )
    utils.validate_password_policy(user.password, policy)

    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_user(db=db, user=user)


@router.get("/", response_model=List[schemas.User])
def read_users(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(database.get_db), 
    current_user: models.User = Depends(require_privileges(["USER_READ"]))
):
    """List all users - requires USER_READ privilege"""
    users = db.query(models.User).offset(skip).limit(limit).all()
    
    # Build response with computed privileges
    result = []
    for user in users:
        user_privileges = get_user_privileges(user)
        result.append(schemas.User(
            id=user.id,
            email=user.email,
            display_name=user.display_name,
            status=user.status,
            created_at=user.created_at,
            updated_at=user.updated_at,
            last_login_at=user.last_login_at,
            mfa_enabled=bool(user.mfa_secret) if hasattr(user, 'mfa_secret') else False,
            roles=user.roles,
            privileges=user_privileges
        ))
    return result


@router.get("/me", response_model=schemas.User)
def read_users_me(current_user: models.User = Depends(get_current_user)):
    """Get current user info - no special privilege needed"""
    privileges = get_user_privileges(current_user)
    return schemas.User(
        id=current_user.id,
        email=current_user.email,
        display_name=current_user.display_name,
        status=current_user.status,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at,
        last_login_at=current_user.last_login_at,
        mfa_enabled=bool(current_user.mfa_secret),
        roles=current_user.roles,
        privileges=privileges
    )


@router.patch("/{user_id}/approve", response_model=schemas.User)
def approve_user(
    user_id: str, 
    approval: schemas.UserApprove, 
    db: Session = Depends(database.get_db), 
    current_user: models.User = Depends(require_privileges(["USER_EDIT"]))
):
    """Approve/edit user status - requires USER_EDIT privilege"""
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    old_status = db_user.status
    old_roles = [r.id for r in db_user.roles]
    
    db_user.status = approval.status
    
    # Update roles
    new_role_ids = []
    if approval.roles:
        new_roles = []
        for role_id in approval.roles:
            role = db.query(models.Role).filter(models.Role.id == role_id).first()
            if role:
                new_roles.append(role)
                new_role_ids.append(role_id)
        db_user.roles = new_roles
    
    db_user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_user)
    
    # Log status change audit
    if old_status != approval.status:
        audit_service.log_event(
            db=db,
            event_type="USER_STATUS_CHANGED",
            actor_user_id=current_user.id,
            target_user_id=user_id,
            resource_type="USER",
            resource_id=user_id,
            metadata={"old_status": old_status, "new_status": approval.status}
        )
    
    # Log role change audit
    if set(old_roles) != set(new_role_ids):
        audit_service.log_role_assigned(
            db=db,
            actor_id=current_user.id,
            target_id=user_id,
            role_id=",".join(new_role_ids)
        )
    
    return db_user


@router.delete("/{user_id}")
def delete_user(
    user_id: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_privileges(["USER_DELETE"]))
):
    """Delete a user - requires USER_DELETE privilege"""
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Prevent self-deletion
    if db_user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")
    
    db.delete(db_user)
    db.commit()
    return {"message": f"User {user_id} deleted successfully"}


@router.put("/{user_id}", response_model=schemas.User)
def update_user(
    user_id: str,
    user_update: schemas.UserUpdate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_privileges(["USER_EDIT"]))
):
    """Update user - requires USER_EDIT privilege"""
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user_update.display_name:
        db_user.display_name = user_update.display_name
    
    if user_update.status:
        db_user.status = user_update.status
        
    if user_update.roles is not None:
        db_roles = []
        for role_id in user_update.roles:
            role = db.query(models.Role).filter(models.Role.id == role_id).first()
            if role:
                db_roles.append(role)
        db_user.roles = db_roles
        
    db.commit()
    db.refresh(db_user)
    
    user_privileges = get_user_privileges(db_user)
    return schemas.User(
        id=db_user.id,
        email=db_user.email,
        display_name=db_user.display_name,
        status=db_user.status,
        created_at=db_user.created_at,
        updated_at=db_user.updated_at,
        last_login_at=db_user.last_login_at,
        mfa_enabled=bool(db_user.mfa_secret) if hasattr(db_user, 'mfa_secret') else False,
        roles=db_user.roles,
        privileges=user_privileges
    )


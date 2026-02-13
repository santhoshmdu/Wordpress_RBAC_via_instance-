from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import database, schemas, crud, models
from .auth import get_current_user
from ..core.rbac import require_privileges
from ..services.audit_service import audit_service

router = APIRouter(prefix="/roles", tags=["Roles"])


@router.post("/", response_model=schemas.Role)
def create_role(
    role: schemas.RoleCreate, 
    db: Session = Depends(database.get_db), 
    current_user: models.User = Depends(require_privileges(["ROLE_CREATE"]))
):
    """Create a new role - requires ROLE_CREATE privilege"""
    return crud.create_role(db, role)


@router.get("/", response_model=List[schemas.Role])
def read_roles(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(database.get_db), 
    current_user: models.User = Depends(require_privileges(["ROLE_READ"]))
):
    """List all roles - requires ROLE_READ privilege"""
    return crud.get_roles(db, skip=skip, limit=limit)


@router.get("/privileges", response_model=List[schemas.Privilege])
def read_privileges(
    db: Session = Depends(database.get_db), 
    current_user: models.User = Depends(require_privileges(["ROLE_READ"]))
):
    """List all privileges - requires ROLE_READ privilege"""
    return crud.get_privileges(db)


@router.post("/privileges", response_model=schemas.Privilege)
def create_privilege(
    privilege: schemas.PrivilegeCreate, 
    db: Session = Depends(database.get_db), 
    current_user: models.User = Depends(require_privileges(["ROLE_CREATE"]))
):
    """Create a new privilege - requires ROLE_CREATE privilege"""
    # Check if privilege already exists
    existing = db.query(models.Privilege).filter(models.Privilege.code == privilege.code).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Privilege '{privilege.code}' already exists")
    return crud.create_privilege(db, privilege)


@router.delete("/privileges/{privilege_code}")
def delete_privilege(
    privilege_code: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_privileges(["ROLE_DELETE"]))
):
    """Delete a privilege - requires ROLE_DELETE privilege"""
    privilege = db.query(models.Privilege).filter(models.Privilege.code == privilege_code).first()
    if not privilege:
        raise HTTPException(status_code=404, detail="Privilege not found")
    
    # Log audit event
    audit_service.log_event(
        db=db,
        event_type="PRIVILEGE_DELETED",
        actor_user_id=current_user.id,
        resource_type="PRIVILEGE",
        resource_id=privilege_code,
        metadata={"privilege_code": privilege_code, "resource": privilege.resource, "action": privilege.action}
    )
    
    db.delete(privilege)
    db.commit()
    return {"message": f"Privilege {privilege_code} deleted successfully"}


@router.put("/{role_id}/privileges", response_model=schemas.Role)
def update_role_privileges(
    role_id: str, 
    privilege_codes: List[str], 
    db: Session = Depends(database.get_db), 
    current_user: models.User = Depends(require_privileges(["ROLE_EDIT"]))
):
    """Update role privileges - requires ROLE_EDIT privilege"""
    role = db.query(models.Role).filter(models.Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    
    # Prevent editing system roles unless super admin
    if role.is_system_role:
        raise HTTPException(status_code=403, detail="Cannot modify system roles")
    
    # Track old privileges for audit
    old_privilege_codes = [p.code for p in role.privileges]
    
    # Resolve privileges
    new_privileges = []
    for code in privilege_codes:
        priv = db.query(models.Privilege).filter(models.Privilege.code == code).first()
        if priv:
            new_privileges.append(priv)
        else:
            raise HTTPException(status_code=400, detail=f"Privilege code '{code}' not found")
    
    role.privileges = new_privileges
    db.commit()
    db.refresh(role)
    
    # Log audit event
    audit_service.log_event(
        db=db,
        event_type="ROLE_PRIVILEGES_UPDATED",
        actor_user_id=current_user.id,
        resource_type="ROLE",
        resource_id=role_id,
        metadata={"old_privileges": old_privilege_codes, "new_privileges": privilege_codes}
    )
    
    return role


@router.delete("/{role_id}")
def delete_role(
    role_id: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_privileges(["ROLE_DELETE"]))
):
    """Delete a role - requires ROLE_DELETE privilege"""
    role = db.query(models.Role).filter(models.Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    
    if role.is_system_role:
        raise HTTPException(status_code=403, detail="Cannot delete system roles")
    
    role_name = role.name
    
    # Log audit event before deletion
    audit_service.log_event(
        db=db,
        event_type="ROLE_DELETED",
        actor_user_id=current_user.id,
        resource_type="ROLE",
        resource_id=role_id,
        metadata={"role_name": role_name}
    )
    
    db.delete(role)
    db.commit()
    return {"message": f"Role {role_id} deleted successfully"}


@router.get("/{role_id}", response_model=schemas.Role)
def read_role(
    role_id: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_privileges(["ROLE_READ"]))
):
    """Get single role - requires ROLE_READ privilege"""
    role = db.query(models.Role).filter(models.Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    return role


@router.put("/{role_id}", response_model=schemas.Role)
def update_role(
    role_id: str,
    role_update: schemas.RoleUpdate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(require_privileges(["ROLE_EDIT"]))
):
    """Update role details - requires ROLE_EDIT privilege"""
    role = db.query(models.Role).filter(models.Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    
    if role.is_system_role and (role_update.name or role_update.description):
        raise HTTPException(status_code=403, detail="Cannot change name/description of system roles")
        
    if role_update.name:
        role.name = role_update.name
    
    if role_update.description:
        role.description = role_update.description
        
    if role_update.privileges is not None:
        new_privileges = []
        for code in role_update.privileges:
            priv = db.query(models.Privilege).filter(models.Privilege.code == code).first()
            if priv:
                new_privileges.append(priv)
        role.privileges = new_privileges
        
    db.commit()
    db.refresh(role)
    return role



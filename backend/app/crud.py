from sqlalchemy.orm import Session
from . import models, schemas, utils

import uuid

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = utils.get_password_hash(user.password)
    # Ensure ID is generated if not provided
    user_id = user.id if user.id else f"u-{uuid.uuid4()}"
    
    db_user = models.User(
        id=user_id,
        email=user.email,
        display_name=user.display_name,
        hashed_password=hashed_password,
        status=user.status
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def get_roles(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Role).offset(skip).limit(limit).all()

def get_role_by_id(db: Session, role_id: str):
    return db.query(models.Role).filter(models.Role.id == role_id).first()

def create_role(db: Session, role: schemas.RoleCreate):
    db_role = models.Role(
        id=role.id,
        name=role.name,
        description=role.description,
        is_system_role=role.is_system_role
    )
    # Handle privileges mapping later
    db.add(db_role)
    db.commit()
    db.refresh(db_role)
    return db_role

def get_privileges(db: Session):
    return db.query(models.Privilege).all()

def create_privilege(db: Session, privilege: schemas.PrivilegeCreate):
    db_priv = models.Privilege(**privilege.dict())
    db.add(db_priv)
    db.commit()
    db.refresh(db_priv)
    return db_priv

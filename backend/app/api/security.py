from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from .. import database, models, schemas, utils
from .auth import get_current_user

router = APIRouter(prefix="/security", tags=["Security"])

# Security Policy
@router.get("/policies", response_model=schemas.SecurityPolicy)
def get_security_policy(db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    # Check privileges here (e.g., SECURITY_POLICY_VIEW)
    # TODO: Add specific permission check
    policy = db.query(models.SecurityPolicy).first()
    if not policy:
        # Create default policy if not exists
        policy = models.SecurityPolicy()
        db.add(policy)
        db.commit()
        db.refresh(policy)
    return policy

@router.put("/policies", response_model=schemas.SecurityPolicy)
def update_security_policy(policy_update: schemas.SecurityPolicyCreate, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    # Check privileges (SECURITY_POLICY_EDIT)
    # TODO: Add specific permission check
    policy = db.query(models.SecurityPolicy).first()
    if not policy:
        policy = models.SecurityPolicy()
        db.add(policy)
    
    # Update fields
    policy_data = policy_update.dict(exclude_unset=True)
    for key, value in policy_data.items():
        setattr(policy, key, value)
    
    db.commit()
    db.refresh(policy)
    
    # Audit Log placeholder
    # utils.log_audit_event(...) 
    return policy

# IP Policies
@router.get("/ip-policies", response_model=List[schemas.IPPolicy])
def read_ip_policies(db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    return db.query(models.IPPolicy).all()

@router.post("/ip-policies", response_model=schemas.IPPolicy)
def create_ip_policy(policy: schemas.IPPolicyCreate, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    db_policy = models.IPPolicy(**policy.dict())
    db.add(db_policy)
    db.commit()
    db.refresh(db_policy)
    return db_policy

@router.delete("/ip-policies/{policy_id}")
def delete_ip_policy(policy_id: int, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    policy = db.query(models.IPPolicy).filter(models.IPPolicy.id == policy_id).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    db.delete(policy)
    db.commit()
    return {"message": "Policy deleted"}

# API Rate Limits
@router.get("/rate-limits", response_model=List[schemas.APIRateLimit])
def read_rate_limits(db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    return db.query(models.APIRateLimit).all()

@router.post("/rate-limits", response_model=schemas.APIRateLimit)
def create_rate_limit(limit: schemas.APIRateLimitCreate, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    db_limit = models.APIRateLimit(**limit.dict())
    db.add(db_limit)
    db.commit()
    db.refresh(db_limit)
    return db_limit

@router.delete("/rate-limits/{limit_id}")
def delete_rate_limit(limit_id: int, db: Session = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    limit = db.query(models.APIRateLimit).filter(models.APIRateLimit.id == limit_id).first()
    if not limit:
        raise HTTPException(status_code=404, detail="Rate limit configuration not found")
    db.delete(limit)
    db.commit()
    return {"message": "Rate limit configuration deleted"}

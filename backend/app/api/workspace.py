from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db, SessionLocal
from app.api.auth import get_current_active_user
from app.models import User
import app.models as models
from app.services import workspace_service
from pydantic import BaseModel
from typing import Optional
import pymysql

router = APIRouter(
    prefix="/workspace",
    tags=["Workspace"]
)

class WorkspaceResponse(BaseModel):
    status: str
    url: Optional[str] = None
    db_name: Optional[str] = None
    container_id: Optional[str] = None
    is_new: bool = False
    error: Optional[str] = None

from app.core.config import settings

def check_instance_exists(user_id: str) -> bool:
    """Check if database for this user already exists"""
    safe_user_id = "".join([c for c in user_id if c.isalnum() or c=='_' or c=='-'])
    db_name = f"rbac_db_{safe_user_id}"
    db_config = settings.DB_CONNECTION_DETAILS
    
    try:
        connection = pymysql.connect(
            host=db_config["host"],
            user=db_config["user"],
            password=db_config["password"],
            port=db_config["port"],
            charset='utf8mb4'
        )
        with connection:
            with connection.cursor() as cursor:
                cursor.execute("SHOW DATABASES LIKE %s", (db_name,))
                result = cursor.fetchone()
                return result is not None
    except Exception as e:
        print(f"Error checking database: {e}")
        return False

@router.post("/launch", response_model=WorkspaceResponse)
def launch_workspace(
    current_user: User = Depends(get_current_active_user)
):
    """Create a new workspace (provisions database)"""
    try:
        result = workspace_service.create_workspace(current_user.id)
        return {**result, "is_new": True}
    except Exception as e:
        # Include detail in 500 error for debugging
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status", response_model=WorkspaceResponse)
def get_status(
    current_user: User = Depends(get_current_active_user)
):
    return workspace_service.get_workspace_status(current_user.id)

@router.post("/stop", response_model=WorkspaceResponse)
def stop_workspace(
    current_user: User = Depends(get_current_active_user)
):
    result = workspace_service.stop_workspace(current_user.id)
    safe_user_id = "".join([c for c in current_user.id if c.isalnum() or c=='_' or c=='-'])
    return {
        "status": "stopped",
        "url": f"http://localhost:8081/{safe_user_id}/",
        "db_name": f"rbac_db_{safe_user_id.replace('-', '_')}",
        "is_new": False
    }

@router.post("/auto-provision", response_model=WorkspaceResponse)
def auto_provision_workspace(
    current_user: User = Depends(get_current_active_user)
):
    """
    Check if user's workspace exists. If not, create it automatically.
    Returns the workspace URL for immediate access.
    """
    user_id = current_user.id
    
    # Check if instance already exists
    if check_instance_exists(user_id):
        # Instance exists, return its URL
        safe_user_id = "".join([c for c in user_id if c.isalnum() or c=='_' or c=='-'])
        db_name = f"rbac_db_{safe_user_id.replace('-', '_')}"
        
        # Ensure it's marked as active in DB
        db = SessionLocal()
        try:
            instance = db.query(models.Instance).filter(models.Instance.owner_user_id == user_id).first()
            if instance and instance.status != models.InstanceStatus.ACTIVE:
                instance.status = models.InstanceStatus.ACTIVE
                db.commit()
        finally:
            db.close()
        
        # Special URL mapping for superadmin - Docker WordPress on port 8081
        if safe_user_id == 'u-superadmin' or 'superadmin' in safe_user_id:
            instance_url = "http://localhost:8081/superadmin"
        else:
            instance_url = f"http://localhost:8081/{safe_user_id}"
        
        return {
            "status": "ready",
            "url": f"{instance_url}/",
            "db_name": db_name,
            "is_new": False
        }
    
    # Instance doesn't exist, create it
    try:
        result = workspace_service.create_workspace(user_id)
        return {**result, "is_new": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/commit")
def commit_changes(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Scan the user's workspace for changes and record them as deltas.
    This effectively 'commits' the work to the staging/review phase.
    """
    from app.services.delta_tracker.scanner import capture_workspace_deltas
    
    result = capture_workspace_deltas(db, current_user.id)
    if not result.get("success"):
        raise HTTPException(status_code=500, detail=result.get("error", "Scan failed"))
        
    return result

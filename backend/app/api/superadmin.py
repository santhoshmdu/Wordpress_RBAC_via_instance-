from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.auth import get_current_active_user
from app.schemas import SnapshotResponse
from app.services import snapshot_builder, deploy_trigger
from app.models import User

router = APIRouter(
    prefix="/superadmin",
    tags=["SuperAdmin"]
)

@router.post("/snapshots", response_model=SnapshotResponse)
def create_snapshot(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # Verify Super Admin
    return snapshot_builder.create_snapshot(db, current_user)

@router.post("/snapshots/{snapshot_id}/deploy", response_model=SnapshotResponse)
def deploy_snapshot(
    snapshot_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # Verify Super Admin
    return deploy_trigger.trigger_deploy(db, snapshot_id)

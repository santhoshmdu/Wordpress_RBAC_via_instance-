from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.auth import get_current_active_user
from app.schemas import ContentResponse, ApprovalRequest
from app.services import workflow
from app.models import User

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

@router.post("/content/{content_id}/approve", response_model=ContentResponse)
def approve_content(
    content_id: str,
    request: ApprovalRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # In real app: verify user has ADMIN or APPROVER role
    return workflow.approve_content(db, current_user, content_id, request.action, request.comment)

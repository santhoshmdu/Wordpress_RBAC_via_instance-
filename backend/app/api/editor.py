from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.auth import get_current_active_user, check_privilege
from app.schemas import ContentCreate, ContentUpdate, ContentResponse
from app.services import workflow
from app.models import User


router = APIRouter(
    prefix="/editor",
    tags=["Editor"]
)

@router.get("/content", response_model=list[ContentResponse])
def list_content(
    state: str = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    return workflow.list_content(db, current_user, state=state)

@router.post("/content", response_model=ContentResponse)
def create_content(
    data: ContentCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # check_privilege(current_user, "CONTENT_CREATE") # Assuming this exists or similar
    return workflow.create_draft(db, current_user, data)

@router.put("/content/{content_id}", response_model=ContentResponse)
def update_content(
    content_id: str,
    data: ContentUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    # check_privilege(current_user, "CONTENT_EDIT")
    return workflow.update_draft(db, current_user, content_id, data)

@router.post("/content/{content_id}/submit", response_model=ContentResponse)
def submit_content(
    content_id: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    return workflow.submit_for_review(db, current_user, content_id)

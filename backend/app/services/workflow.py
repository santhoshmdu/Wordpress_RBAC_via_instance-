from sqlalchemy.orm import Session
from app.models.content import ContentItem, ContentState, ContentApproval, ApprovalAction
from app.schemas import ContentCreate, ContentUpdate
from fastapi import HTTPException
import uuid

def create_draft(db: Session, user: any, data: ContentCreate):
    content_id = str(uuid.uuid4())
    db_content = ContentItem(
        id=content_id,
        title=data.title,
        slug=data.slug,
        body=data.body,
        frontmatter=data.frontmatter,
        current_state=ContentState.DRAFT,
        author_user_id=user.id
    )
    db.add(db_content)
    db.commit()
    db.refresh(db_content)
    return db_content

def update_draft(db: Session, user: any, content_id: str, data: ContentUpdate):
    content = db.query(ContentItem).filter(ContentItem.id == content_id).first()
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    if content.current_state != ContentState.DRAFT and content.current_state != ContentState.REVIEW:
         # Simplified: Allow edits in Draft/Review, but maybe restrict in Review.
         pass
         
    if data.title:
        content.title = data.title
    if data.body:
        content.body = data.body
    if data.frontmatter:
        content.frontmatter = data.frontmatter
    
    db.commit()
    db.refresh(content)
    return content

def list_content(db: Session, user: any, skip: int = 0, limit: int = 100, state: str = None):
    query = db.query(ContentItem)
    if state:
        query = query.filter(ContentItem.current_state == state)
    return query.offset(skip).limit(limit).all()

def submit_for_review(db: Session, user: any, content_id: str):
    content = db.query(ContentItem).filter(ContentItem.id == content_id).first()
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
    
    content.current_state = ContentState.REVIEW
    db.commit()
    return content

def approve_content(db: Session, user: any, content_id: str, action: ApprovalAction, comment: str):
    content = db.query(ContentItem).filter(ContentItem.id == content_id).first()
    if not content:
        raise HTTPException(status_code=404, detail="Content not found")
        
    approval = ContentApproval(
        content_id=content_id,
        approver_user_id=user.id,
        action=action,
        comment=comment
    )
    db.add(approval)
    
    if action == ApprovalAction.APPROVED:
        content.current_state = ContentState.APPROVED
    elif action == ApprovalAction.REJECTED:
        content.current_state = ContentState.DRAFT
    elif action == ApprovalAction.CHANGES_REQUESTED:
        content.current_state = ContentState.DRAFT
        
    db.commit()
    db.refresh(content)
    return content

"""
Content Sync API - Endpoints for triggering content synchronization
"""
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel

from app.database import get_db
from app.api.auth import get_current_active_user
from app.models import User
from app.services import sync_service

router = APIRouter(
    prefix="/sync",
    tags=["Content Sync"]
)


class SyncRequest(BaseModel):
    post_id: Optional[int] = None


class SyncResponse(BaseModel):
    status: str
    message: str
    details: Optional[dict] = None


@router.post("/all", response_model=SyncResponse)
def sync_all_content(
    current_user: User = Depends(get_current_active_user)
):
    """
    Sync all content from main instance to all user workspaces.
    Requires ELEVATED_ADMIN or CONTENT_PUBLISH privilege.
    """
    # Check privileges
    user_privileges = []
    for role in current_user.roles:
        for priv in role.privileges:
            user_privileges.append(priv.code)
    
    if 'ELEVATED_ADMIN' not in user_privileges and 'CONTENT_PUBLISH' not in user_privileges:
        raise HTTPException(status_code=403, detail="Insufficient privileges for content sync")
    
    results = sync_service.sync_to_all_workspaces()
    
    success_count = sum(1 for v in results.values() if v == "success")
    fail_count = sum(1 for v in results.values() if v == "failed")
    
    return {
        "status": "completed",
        "message": f"Synced to {success_count} workspaces, {fail_count} failed",
        "details": results
    }


@router.post("/post/{post_id}", response_model=SyncResponse)
def sync_single_post(
    post_id: int,
    current_user: User = Depends(get_current_active_user)
):
    """
    Sync a single post to all user workspaces.
    Called automatically when a post is saved in the main instance.
    """
    # Check privileges
    user_privileges = []
    for role in current_user.roles:
        for priv in role.privileges:
            user_privileges.append(priv.code)
    
    if 'ELEVATED_ADMIN' not in user_privileges and 'CONTENT_PUBLISH' not in user_privileges and 'POST_EDIT' not in user_privileges:
        raise HTTPException(status_code=403, detail="Insufficient privileges for content sync")
    
    results = sync_service.sync_post_to_all_workspaces(post_id)
    
    success_count = sum(1 for v in results.values() if v == "success")
    
    return {
        "status": "completed",
        "message": f"Post {post_id} synced to {success_count} workspaces",
        "details": results
    }


@router.delete("/post/{post_id}", response_model=SyncResponse)
def delete_post_sync(
    post_id: int,
    current_user: User = Depends(get_current_active_user)
):
    """
    Delete a post from all user workspaces.
    Called when a post is deleted in the main instance.
    """
    # Check privileges
    user_privileges = []
    for role in current_user.roles:
        for priv in role.privileges:
            user_privileges.append(priv.code)
    
    if 'ELEVATED_ADMIN' not in user_privileges and 'POST_DELETE' not in user_privileges:
        raise HTTPException(status_code=403, detail="Insufficient privileges for content deletion")
    
    result = sync_service.delete_post_from_all_workspaces(post_id)
    
    return {
        "status": result.get("status", "unknown"),
        "message": f"Post {post_id} deleted from workspaces",
        "details": result
    }


# Webhook endpoint for WordPress to call (no auth, uses API key)
@router.post("/webhook/post-saved")
def webhook_post_saved(
    request: SyncRequest,
    x_api_key: Optional[str] = Header(None, alias="X-API-Key")
):
    """
    Webhook called by WordPress when a post is saved.
    Automatically syncs the post to all user workspaces.
    """
    # Simple API key validation (in production, use proper key management)
    expected_key = "rbac-sync-webhook-key"  # TODO: Move to env variable
    
    if x_api_key != expected_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    if not request.post_id:
        raise HTTPException(status_code=400, detail="post_id is required")
    
    results = sync_service.sync_post_to_all_workspaces(request.post_id)
    
    return {
        "status": "synced",
        "post_id": request.post_id,
        "workspaces": len(results)
    }


@router.post("/webhook/post-deleted")
def webhook_post_deleted(
    request: SyncRequest,
    x_api_key: Optional[str] = Header(None, alias="X-API-Key")
):
    """
    Webhook called by WordPress when a post is deleted.
    Automatically removes the post from all user workspaces.
    """
    expected_key = "rbac-sync-webhook-key"
    
    if x_api_key != expected_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    if not request.post_id:
        raise HTTPException(status_code=400, detail="post_id is required")
    
    result = sync_service.delete_post_from_all_workspaces(request.post_id)
    
    return {
        "status": "deleted",
        "post_id": request.post_id,
        "result": result
    }


class MainUpdateRequest(BaseModel):
    post_id: int
    post_title: Optional[str] = None
    version: str
    modified_at: Optional[str] = None


@router.post("/main-updated")
def main_content_updated(
    request: MainUpdateRequest,
    db: Session = Depends(get_db)
):
    """
    Called when main instance saves a post.
    Records the update so user instances can be notified.
    Does NOT auto-sync - just notifies.
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        # Store in a main_updates tracking table or just log
        logger.info(f"Main updated: Post {request.post_id} ({request.post_title}) - version {request.version[:8]}...")
        
        # Notify all user workspace databases about the update
        # This updates their wp_rbac_sync_status table
        result = sync_service.notify_main_update(
            post_id=request.post_id,
            version=request.version,
            title=request.post_title
        )
        
        return {
            "status": "notified",
            "post_id": request.post_id,
            "notified_instances": result.get("count", 0)
        }
    except Exception as e:
        logger.error(f"Failed to process main update: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


class PushRequest(BaseModel):
    force: bool = False


@router.post("/push-to-all")
def push_to_all_workspaces(
    request: PushRequest = None
):
    """
    Push all content from main to all workspaces.
    Called from main instance admin page.
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        results = sync_service.sync_to_all_workspaces()
        
        success_count = sum(1 for v in results.values() if v == "success")
        fail_count = sum(1 for v in results.values() if v == "failed")
        
        return {
            "status": "completed",
            "message": f"Synced to {success_count} workspaces, {fail_count} failed",
            "details": results
        }
    except Exception as e:
        logger.error(f"Push to all failed: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


@router.post("/push-post/{post_id}")
def push_single_post(
    post_id: int
):
    """
    Push a single post to all workspaces.
    Called from main instance when syncing individual posts.
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        results = sync_service.sync_post_to_all_workspaces(post_id)
        
        success_count = sum(1 for v in results.values() if v == "success")
        
        return {
            "status": "completed",
            "message": f"Post {post_id} synced to {success_count} workspaces",
            "details": results
        }
    except Exception as e:
        logger.error(f"Push post {post_id} failed: {e}")
        return {
            "status": "error",
            "message": str(e)
        }


class PullRequest(BaseModel):
    target_instance: str


@router.post("/pull-post/{post_id}")
def pull_post_to_workspace(
    post_id: int,
    request: PullRequest,
    x_rbac_instance: Optional[str] = Header(None, alias="X-RBAC-Instance")
):
    """
    Pull a specific post from main to a user workspace.
    Called when user clicks "Accept Main" in their workspace.
    """
    import logging
    logger = logging.getLogger(__name__)
    
    target_instance = request.target_instance or x_rbac_instance
    
    if not target_instance:
        return {"status": "error", "message": "No target instance specified"}
    
    try:
        # Find the target database
        target_db = f"rbac_db_{target_instance}"
        
        # Sync the post
        success = sync_service.sync_single_post_to_workspace(target_db, post_id)
        
        if success:
            return {
                "status": "synced",
                "message": f"Post {post_id} synced to {target_instance}",
                "post_id": post_id
            }
        else:
            return {
                "status": "error",
                "message": f"Failed to sync post {post_id}"
            }
    except Exception as e:
        logger.error(f"Pull post {post_id} to {target_instance} failed: {e}")
        return {
            "status": "error",
            "message": str(e)
        }



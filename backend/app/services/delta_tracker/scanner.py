from sqlalchemy.orm import Session
import pymysql
import logging
from typing import List, Dict, Any
from app.core.config import settings
from app.models import Delta, Instance, EntityType, ChangeType
from app.services.delta_tracker.content_diff import track_content_change

logger = logging.getLogger(__name__)

def capture_workspace_deltas(db: Session, user_id: str) -> Dict[str, Any]:
    """
    Scan a user's workspace database and capture differences as Deltas.
    Compares against the rbac_db_main_test database.
    """
    instance = db.query(Instance).filter(Instance.owner_user_id == user_id).first()
    if not instance:
        return {"success": False, "error": "No workspace found for user"}
    
    workspace_db = instance.wp_database
    # Base for comparison - usually main-test
    base_db = "rbac_db_main_test" 
    
    db_config = settings.DB_CONNECTION_DETAILS
    
    try:
        connection = pymysql.connect(
            host=db_config["host"],
            user=db_config["user"],
            password=db_config["password"],
            port=db_config["port"],
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        
        captured_count = 0
        
        with connection:
            with connection.cursor() as cursor:
                # 1. Fetch posts from both
                cursor.execute(f"SELECT * FROM `{workspace_db}`.wp_posts")
                ws_posts = {p['ID']: p for p in cursor.fetchall()}
                
                cursor.execute(f"SELECT * FROM `{base_db}`.wp_posts")
                base_posts = {p['ID']: p for p in cursor.fetchall()}
                
                # Identify changes
                ws_ids = set(ws_posts.keys())
                base_ids = set(base_posts.keys())
                
                # New posts (CREATE)
                new_ids = ws_ids - base_ids
                for pid in new_ids:
                    post = ws_posts[pid]
                    # Create Delta
                    track_content_change(
                        db=db,
                        instance_id=instance.id,
                        entity_type=EntityType.POST if post['post_type'] == 'post' else EntityType.PAGE,
                        entity_id=str(pid),
                        entity_title=post['post_title'],
                        old_content=None,
                        new_content=post,
                        author_user_id=user_id
                    )
                    captured_count += 1
                
                # Deleted posts (DELETE)
                deleted_ids = base_ids - ws_ids
                for pid in deleted_ids:
                    post = base_posts[pid]
                    track_content_change(
                        db=db,
                        instance_id=instance.id,
                        entity_type=EntityType.POST if post['post_type'] == 'post' else EntityType.PAGE,
                        entity_id=str(pid),
                        entity_title=post['post_title'],
                        old_content=post,
                        new_content=None,
                        author_user_id=user_id
                    )
                    captured_count += 1
                
                # Modified posts (UPDATE)
                common_ids = ws_ids & base_ids
                for pid in common_ids:
                    ws_p = ws_posts[pid]
                    base_p = base_posts[pid]
                    
                    # Simple comparison of content and title for now
                    # In production, compare checksums or all fields
                    if ws_p['post_content'] != base_p['post_content'] or \
                       ws_p['post_title'] != base_p['post_title'] or \
                       ws_p['post_status'] != base_p['post_status']:
                        
                        track_content_change(
                            db=db,
                            instance_id=instance.id,
                            entity_type=EntityType.POST if ws_p['post_type'] == 'post' else EntityType.PAGE,
                            entity_id=str(pid),
                            entity_title=ws_p['post_title'],
                            old_content=base_p,
                            new_content=ws_p,
                            author_user_id=user_id
                        )
                        captured_count += 1
        
        return {
            "success": True, 
            "captured": captured_count, 
            "message": f"Successfully captured {captured_count} deltas from workspace"
        }
        
    except Exception as e:
        logger.error(f"Failed to scan workspace deltas: {e}")
        return {"success": False, "error": str(e)}

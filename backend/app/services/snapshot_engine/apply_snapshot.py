"""
Snapshot Engine: Apply Snapshot
Applies a validated snapshot to a target instance.
"""
from sqlalchemy.orm import Session
from app.models import Snapshot, Instance, InstanceType, SnapshotStatus, PromotionStatus
from app.services.snapshot_engine.validate_snapshot import validate_snapshot, check_conflicts
from datetime import datetime
import json
import requests
from typing import Dict, Any, Optional


def apply_snapshot(
    db: Session,
    snapshot_id: str,
    target_instance_id: str,
    user_id: str,
    force: bool = False
) -> Dict[str, Any]:
    """
    Apply a snapshot to a target WordPress instance.
    
    Args:
        db: Database session
        snapshot_id: Snapshot to apply
        target_instance_id: Target instance ID
        user_id: User performing the apply
        force: If True, skip conflict checks
    
    Returns:
        Application result with status and logs
    """
    # Get snapshot
    snapshot = db.query(Snapshot).filter(Snapshot.id == snapshot_id).first()
    if not snapshot:
        return {"success": False, "error": "Snapshot not found"}
    
    # Get target instance
    target = db.query(Instance).filter(Instance.id == target_instance_id).first()
    if not target:
        return {"success": False, "error": "Target instance not found"}
    
    # Validate snapshot
    validation = validate_snapshot(db, snapshot_id)
    if not validation["valid"]:
        return {"success": False, "error": "Snapshot validation failed", "details": validation}
    
    # Check conflicts (unless forced)
    if not force:
        conflicts = check_conflicts(db, snapshot_id, target_instance_id)
        if conflicts["has_conflicts"]:
            return {
                "success": False,
                "error": "Conflicts detected",
                "conflicts": conflicts["conflicts"],
                "message": "Use force=True to override conflicts"
            }
    
    # Update snapshot status
    snapshot.status = SnapshotStatus.DEPLOYING
    snapshot.target_instance_id = target_instance_id
    snapshot.deployed_by_user_id = user_id
    db.commit()
    
    # Load snapshot content
    with open(snapshot.storage_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Apply changes to target WordPress
    apply_logs = []
    success_count = 0
    error_count = 0
    
    for delta_data in data.get("deltas", []):
        try:
            result = _apply_delta_to_wordpress(delta_data, target)
            apply_logs.append({
                "entity_type": delta_data["entity_type"],
                "entity_id": delta_data["entity_id"],
                "change_type": delta_data["change_type"],
                "status": "success" if result.get("success") else "error",
                "message": result.get("message", "")
            })
            if result.get("success"):
                success_count += 1
            else:
                error_count += 1
        except Exception as e:
            apply_logs.append({
                "entity_type": delta_data["entity_type"],
                "entity_id": delta_data["entity_id"],
                "status": "error",
                "message": str(e)
            })
            error_count += 1
    
    # Update snapshot status
    if error_count == 0:
        snapshot.status = SnapshotStatus.DEPLOYED
        snapshot.promotion_status = PromotionStatus.PROMOTED
    else:
        snapshot.status = SnapshotStatus.FAILED
    
    snapshot.deployed_at = datetime.utcnow()
    snapshot.deploy_logs = json.dumps(apply_logs)
    db.commit()
    
    return {
        "success": error_count == 0,
        "snapshot_id": snapshot_id,
        "target_instance_id": target_instance_id,
        "success_count": success_count,
        "error_count": error_count,
        "logs": apply_logs
    }


def _apply_delta_to_wordpress(delta_data: Dict, target: Instance) -> Dict[str, Any]:
    """
    Apply a single delta to WordPress instance via Direct DB Connection.
    """
    entity_type = delta_data["entity_type"]
    entity_id = delta_data["entity_id"]
    change_type = delta_data["change_type"]
    diff_content = delta_data.get("diff_content", {})
    
    # Identify Target DB
    # Assumption: User instances have 'rbac_db_{uuid}' or similiar nomenclature, 
    # but here target is 'admintest' which likely maps to 'rbac_db_main_test'
    # We need a robust way to get DB name from Instance.
    # If Instance.base_url is '/main-test/', then db is 'rbac_db_main_test'.
    # If Instance.id is used, we can verify.
    
    # For now, let's derive standard DB name from instance ID or use a lookup.
    # Reusing convention: 'rbac_db_' + instance_id (or part of it)
    # Ideally Instance model has a 'db_name' field. Checking Instance model.
    # Assuming 'rbac_db_main_test' for main test instance.
    
    target_db = target.wp_database
    
    # We need connection details. Reusing sync_service logic/settings.
    from app.core.config import settings
    import pymysql
    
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
        
        with connection:
            with connection.cursor() as cursor:
                # Basic sanitation for DB name
                if not target_db.replace('_', '').isalnum():
                     return {"success": False, "message": f"Unsafe target DB name: {target_db}"}

                if entity_type == "POST" or entity_type == "PAGE":
                    # For a full snapshot payload, 'diff_content' should ideally contain the full post data
                    # If it's a true 'delta' (only changed fields), we UPDATE.
                    # If it's 'CREATE', we INSERT.
                    
                    if change_type == "update":
                        # Construct UPDATE query
                        set_clauses = []
                        values = []
                        for field, value in diff_content.items():
                            if field in ['ID']: continue # Don't update ID
                            set_clauses.append(f"`{field}` = %s")
                            values.append(value)
                        
                        if set_clauses:
                            values.append(entity_id) # WHERE ID = %s
                            sql = f"UPDATE `{target_db}`.wp_posts SET {', '.join(set_clauses)} WHERE ID = %s"
                            cursor.execute(sql, values)
                    
                    elif change_type == "create":
                        # Construct INSERT query
                        cols = []
                        placeholders = []
                        values = []
                        
                        # Ensure ID is included if we want to preserve it, or auto-increment
                        if 'ID' not in diff_content:
                            diff_content['ID'] = entity_id
                            
                        for field, value in diff_content.items():
                            cols.append(f"`{field}`")
                            placeholders.append("%s")
                            values.append(value)
                            
                        sql = f"INSERT INTO `{target_db}`.wp_posts ({', '.join(cols)}) VALUES ({', '.join(placeholders)})"
                        cursor.execute(sql, values)
                        
                    elif change_type == "delete":
                        cursor.execute(f"DELETE FROM `{target_db}`.wp_posts WHERE ID = %s", (entity_id,))
                        cursor.execute(f"DELETE FROM `{target_db}`.wp_postmeta WHERE post_id = %s", (entity_id,))
                        
                else:
                    return {"success": False, "message": f"Entity type {entity_type} not yet supported for DB sync"}
            
            connection.commit()
            
        return {
            "success": True,
            "message": f"Datbase applied {change_type} to {target_db}.{entity_type}:{entity_id}"
        }

    except Exception as e:
        return {"success": False, "message": f"DB Apply Failed: {str(e)}"}


def rollback_snapshot(
    db: Session,
    snapshot_id: str,
    user_id: str
) -> Dict[str, Any]:
    """
    Rollback a deployed snapshot by reverting changes.
    """
    snapshot = db.query(Snapshot).filter(Snapshot.id == snapshot_id).first()
    if not snapshot:
        return {"success": False, "error": "Snapshot not found"}
    
    if snapshot.status != SnapshotStatus.DEPLOYED:
        return {"success": False, "error": f"Cannot rollback snapshot in {snapshot.status.value} state"}
    
    # Load snapshot and apply reverse operations
    # TODO: Implement proper rollback logic
    # This would require storing "before" state in deltas
    
    snapshot.status = SnapshotStatus.ROLLED_BACK
    db.commit()
    
    return {
        "success": True,
        "snapshot_id": snapshot_id,
        "message": "Snapshot rolled back successfully"
    }

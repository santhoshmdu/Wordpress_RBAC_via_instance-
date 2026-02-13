"""
Content Sync Service - Synchronizes content from main instance to all user workspaces
"""
import logging
import pymysql
from typing import List
from app.core.config import settings

logger = logging.getLogger(__name__)

# Load from settings
db_config = settings.DB_CONNECTION_DETAILS
DB_HOST = db_config["host"]
DB_USER = db_config["user"]
DB_PASSWORD = db_config["password"]
DB_PORT = db_config["port"]

SOURCE_DB = "rbac_db"  # Main instance database

def validate_identifier(name: str):
    """Ensure a string is a safe MySQL identifier (alphanumeric + underscore)"""
    if not name or not name.replace('_', '').isalnum():
        raise ValueError(f"Invalid identifier: {name}")
    return name

def get_db_connection(as_dict=True):
    return pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        port=DB_PORT,
        charset='utf8mb4',
        cursorclass=pymysql.cursors.DictCursor if as_dict else pymysql.cursors.Cursor
    )

def get_all_user_databases() -> List[str]:
    """Get list of all user workspace databases"""
    try:
        connection = get_db_connection(as_dict=False)
        with connection:
            with connection.cursor() as cursor:
                cursor.execute("SHOW DATABASES LIKE 'rbac_db_%'")
                rows = cursor.fetchall()
                # Filter out main db and main_test
                user_dbs = [
                    row[0] for row in rows 
                    if row[0] not in [SOURCE_DB, 'rbac_db_main_test']
                ]
                # Validate them just in case
                return [db for db in user_dbs if db.replace('_', '').isalnum()]
    except Exception as e:
        logger.error(f"Failed to get user databases: {e}")
        return []


def sync_posts_to_workspace(target_db: str):
    """Sync all posts from main instance to a user workspace"""
    validate_identifier(target_db)
    validate_identifier(SOURCE_DB)
    
    try:
        connection = get_db_connection()
        with connection:
            with connection.cursor() as cursor:
                # Disable foreign key checks
                cursor.execute("SET FOREIGN_KEY_CHECKS=0")
                
                # Tables to sync (content tables only)
                content_tables = [
                    'wp_posts',
                    'wp_postmeta',
                    'wp_terms',
                    'wp_term_taxonomy',
                    'wp_term_relationships',
                    'wp_comments',
                    'wp_commentmeta',
                ]
                
                for table in content_tables:
                    validate_identifier(table)
                    try:
                        # Clear target table
                        cursor.execute(f"DELETE FROM `{target_db}`.`{table}`")
                        # Copy from source
                        cursor.execute(f"INSERT INTO `{target_db}`.`{table}` SELECT * FROM `{SOURCE_DB}`.`{table}`")
                        logger.info(f"Synced {table} to {target_db}")
                    except Exception as table_e:
                        logger.error(f"Failed to sync {table} to {target_db}: {table_e}")
                
                # Re-enable foreign key checks
                cursor.execute("SET FOREIGN_KEY_CHECKS=1")
            
            connection.commit()
        
        logger.info(f"Successfully synced content to {target_db}")
        return True
    except Exception as e:
        logger.error(f"Failed to sync to {target_db}: {e}")
        return False


def sync_single_post_to_workspace(target_db: str, post_id: int):
    """Sync a single post and its metadata from main to workspace"""
    validate_identifier(target_db)
    
    try:
        connection = get_db_connection()
        with connection:
            with connection.cursor() as cursor:
                # Get the post from source
                cursor.execute(f"SELECT * FROM `{SOURCE_DB}`.wp_posts WHERE ID = %s", (post_id,))
                post = cursor.fetchone()
                
                if not post:
                    logger.warning(f"Post {post_id} not found in source database")
                    return False
                
                # Check if post exists in target
                cursor.execute(f"SELECT ID FROM `{target_db}`.wp_posts WHERE ID = %s", (post_id,))
                exists = cursor.fetchone()
                
                if exists:
                    # Update existing post
                    # Safe because keys come from DB schema, but values are parameterized
                    set_clause = []
                    values = []
                    for k, v in post.items():
                        if k != 'ID':
                            validate_identifier(k) # Paranoia check for column name
                            set_clause.append(f"`{k}` = %s")
                            values.append(v)
                    
                    values.append(post_id)
                    sql = f"UPDATE `{target_db}`.wp_posts SET {', '.join(set_clause)} WHERE ID = %s"
                    cursor.execute(sql, values)
                else:
                    # Insert new post
                    columns = []
                    placeholders = []
                    values = []
                    for k, v in post.items():
                        validate_identifier(k)
                        columns.append(f"`{k}`")
                        placeholders.append('%s')
                        values.append(v)
                        
                    sql = f"INSERT INTO `{target_db}`.wp_posts ({', '.join(columns)}) VALUES ({', '.join(placeholders)})"
                    cursor.execute(sql, values)
                
                # Sync post meta
                cursor.execute(f"DELETE FROM `{target_db}`.wp_postmeta WHERE post_id = %s", (post_id,))
                cursor.execute(f"SELECT * FROM `{SOURCE_DB}`.wp_postmeta WHERE post_id = %s", (post_id,))
                meta_rows = cursor.fetchall()
                
                if meta_rows:
                    # Batch insert? No, row by row is safer for now or construct bulk
                    # But let's stick to the previous pattern for consistency
                     for meta in meta_rows:
                        columns = []
                        placeholders = []
                        values = []
                        for k, v in meta.items():
                            validate_identifier(k)
                            columns.append(f"`{k}`")
                            placeholders.append('%s')
                            values.append(v)
                        
                        sql = f"INSERT INTO `{target_db}`.wp_postmeta ({', '.join(columns)}) VALUES ({', '.join(placeholders)})"
                        cursor.execute(sql, values)
            
            connection.commit()
        
        logger.info(f"Synced post {post_id} to {target_db}")
        return True
    except Exception as e:
        logger.error(f"Failed to sync post {post_id} to {target_db}: {e}")
        return False


def sync_to_all_workspaces():
    """Sync all content from main instance to all user workspaces"""
    user_dbs = get_all_user_databases()
    logger.info(f"Found {len(user_dbs)} user workspace databases to sync")
    
    results = {}
    for db in user_dbs:
        success = sync_posts_to_workspace(db)
        results[db] = "success" if success else "failed"
    
    return results


def sync_post_to_all_workspaces(post_id: int):
    """Sync a single post to all user workspaces (for real-time sync on save)"""
    user_dbs = get_all_user_databases()
    
    results = {}
    for db in user_dbs:
        success = sync_single_post_to_workspace(db, post_id)
        results[db] = "success" if success else "failed"
    
    return results


def delete_post_from_all_workspaces(post_id: int):
    """Delete a post from all user workspaces"""
    user_dbs = get_all_user_databases()
    
    try:
        connection = get_db_connection(as_dict=False)
        with connection:
            with connection.cursor() as cursor:
                for db in user_dbs:
                    try:
                        validate_identifier(db)
                        cursor.execute(f"DELETE FROM `{db}`.wp_postmeta WHERE post_id = %s", (post_id,))
                        cursor.execute(f"DELETE FROM `{db}`.wp_posts WHERE ID = %s", (post_id,))
                        logger.info(f"Deleted post {post_id} from {db}")
                    except Exception as e:
                        logger.error(f"Failed to delete post {post_id} from {db}: {e}")
            
            connection.commit()
        
        return {"status": "success", "deleted_from": len(user_dbs)}
    except Exception as e:
        logger.error(f"Failed to delete post {post_id}: {e}")
        return {"status": "failed", "error": str(e)}


def notify_main_update(post_id: int, version: str, title: str = None):
    """
    Notify all user workspaces that main has updated a post.
    Updates their wp_rbac_sync_status table to show MAIN_AHEAD.
    Also logs the event in wp_rbac_sync_log for audit history.
    """
    user_dbs = get_all_user_databases()
    
    count = 0
    try:
        connection = get_db_connection()
        with connection:
            with connection.cursor() as cursor:
                for db in user_dbs:
                    try:
                        validate_identifier(db)
                        
                        # 1. Ensure Status Table Exists
                        cursor.execute(f"SHOW TABLES FROM `{db}` LIKE 'wp_rbac_sync_status'")
                        if not cursor.fetchone():
                            cursor.execute(f"""
                                CREATE TABLE IF NOT EXISTS `{db}`.wp_rbac_sync_status (
                                    id INT AUTO_INCREMENT PRIMARY KEY,
                                    post_id BIGINT NOT NULL,
                                    main_version VARCHAR(50),
                                    local_version VARCHAR(50),
                                    is_modified_locally TINYINT(1) DEFAULT 0,
                                    last_sync_from_main DATETIME,
                                    last_local_change DATETIME,
                                    sync_status ENUM('SYNCED', 'MAIN_AHEAD', 'LOCAL_AHEAD', 'CONFLICT') DEFAULT 'SYNCED',
                                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                                    UNIQUE KEY idx_post (post_id)
                                )
                            """)
                            
                        # 2. Ensure Log Table Exists
                        cursor.execute(f"SHOW TABLES FROM `{db}` LIKE 'wp_rbac_sync_log'")
                        if not cursor.fetchone():
                            cursor.execute(f"""
                                CREATE TABLE IF NOT EXISTS `{db}`.wp_rbac_sync_log (
                                    id INT AUTO_INCREMENT PRIMARY KEY,
                                    post_id BIGINT NOT NULL,
                                    event_type VARCHAR(50) NOT NULL,
                                    version VARCHAR(50),
                                    message TEXT,
                                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                                )
                            """)

                        # 3. Update Status
                        cursor.execute(f"SELECT * FROM `{db}`.wp_rbac_sync_status WHERE post_id = %s", (post_id,))
                        existing = cursor.fetchone()
                        
                        if existing:
                            local_modified = existing.get('is_modified_locally', 0)
                            new_status = 'CONFLICT' if local_modified else 'MAIN_AHEAD'
                            
                            cursor.execute(f"""
                                UPDATE `{db}`.wp_rbac_sync_status 
                                SET main_version = %s, sync_status = %s, updated_at = NOW()
                                WHERE post_id = %s
                            """, (version, new_status, post_id))
                        else:
                            cursor.execute(f"""
                                INSERT INTO `{db}`.wp_rbac_sync_status 
                                (post_id, main_version, sync_status) 
                                VALUES (%s, %s, 'MAIN_AHEAD')
                            """, (post_id, version))
                            
                        # 4. Insert Audit Log
                        log_msg = f"Main instance updated '{title or 'Post ' + str(post_id)}' to version {version}"
                        cursor.execute(f"""
                            INSERT INTO `{db}`.wp_rbac_sync_log
                            (post_id, event_type, version, message)
                            VALUES (%s, 'MAIN_UPDATE_NOTIFIED', %s, %s)
                        """, (post_id, version, log_msg))
                        
                        count += 1
                        logger.info(f"Notified {db} about main update for post {post_id}")
                    except Exception as e:
                        logger.error(f"Failed to notify {db}: {e}")
            
            connection.commit()
        
        return {"status": "success", "count": count}
    except Exception as e:
        logger.error(f"Failed to notify workspaces: {e}")
        return {"status": "failed", "error": str(e), "count": 0}


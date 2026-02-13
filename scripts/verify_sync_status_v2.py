import pymysql
import sys
import os

# Ensure we can import from backend
sys.path.append(os.path.join(os.getcwd(), 'backend'))
from app.core.config import settings

def check_sync_status():
    print("=== Checking Content Synchronization (Main -> User Instances) ===")
    
    db_config = settings.DB_CONNECTION_DETAILS
    print(f"Connecting to MySQL at {db_config['host']}:{db_config['port']}...")
    
    try:
        conn = pymysql.connect(
            host=db_config["host"],
            user=db_config["user"],
            password=db_config["password"],
            port=db_config["port"],
            charset='utf8mb4'
        )
    except Exception as e:
        print(f"CRITICAL: Failed to connect to DB: {e}")
        return

    source_db = "rbac_db"
    
    with conn:
        with conn.cursor() as cursor:
            # 1. Get Source Info
            try:
                # Check wp_posts count
                cursor.execute(f"SELECT COUNT(*), MAX(post_modified) FROM `{source_db}`.wp_posts WHERE post_type='post' AND post_status='publish'")
                row = cursor.fetchone()
                source_count = row[0]
                source_last_mod = row[1]
                print(f"-> Source DB ({source_db}) has {source_count} published posts.")
                print(f"   Last Modified: {source_last_mod}")
            except Exception as e:
                print(f"CRITICAL: Could not read Source DB '{source_db}': {e}")
                return

            # 2. Find User Databases
            # Filter standard system DBs and the main_test one
            cursor.execute("SHOW DATABASES LIKE 'rbac_db_%'")
            dbs = [row[0] for row in cursor.fetchall() if row[0] not in [source_db, 'rbac_db_main_test']]
            
            if not dbs:
                print("-> No User Workspace Databases found to check.")
                return

            print(f"-> Found {len(dbs)} User Workspaces: {dbs}")
            print("-" * 100)
            print(f"{'Workspace DB':<30} | {'Count Match':<12} | {'Sync Log':<20} | {'Status'}")
            print("-" * 100)

            for db in dbs:
                status = "UNKNOWN"
                logs = "No Log Table"
                match_str = "ERR"
                
                try:
                    # Check Count
                    cursor.execute(f"SELECT COUNT(*) FROM `{db}`.wp_posts WHERE post_type='post' AND post_status='publish'")
                    target_count = cursor.fetchone()[0]
                    
                    if target_count == source_count:
                        match_str = "MATCH"
                        status = "SYNCED"
                    else:
                        match_str = f"DIFF ({target_count})"
                        status = "OUT_OF_SYNC"
                    
                    # Check Audit Log
                    cursor.execute(f"SHOW TABLES FROM `{db}` LIKE 'wp_rbac_sync_log'")
                    if cursor.fetchone():
                        cursor.execute(f"SELECT event_type, created_at FROM `{db}`.wp_rbac_sync_log ORDER BY created_at DESC LIMIT 1")
                        log_row = cursor.fetchone()
                        if log_row:
                            logs = f"{log_row[0]} ({log_row[1]})"
                            
                            # If log says NOTIFIED but content implies DIFF, it means Pending Pull
                            if status == "OUT_OF_SYNC" and "NOTIFIED" in log_row[0]:
                                status = "PENDING PULL"
                        else:
                            logs = "Empty Log"
                    
                except Exception as e:
                    match_str = "ERROR"
                    logs = str(e)[:20]

                print(f"{db:<30} | {match_str:<12} | {logs:<20} | {status}")
            print("-" * 100)

if __name__ == "__main__":
    check_sync_status()

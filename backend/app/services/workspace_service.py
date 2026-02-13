import logging
import pymysql
from sqlalchemy.orm import Session
from app.core.config import settings
from app.database import SessionLocal
from app.models.instance import Instance, InstanceStatus

# Remove Docker client - we are using Shared Container Architecture
# client = docker.from_env() 
logger = logging.getLogger(__name__)

# Constants
# Load from settings instead of hardcoding
db_config = settings.DB_CONNECTION_DETAILS
DB_HOST = db_config["host"]
DB_USER = db_config["user"]
DB_PASSWORD = db_config["password"]
DB_PORT = db_config["port"]

def validate_identifier(name: str):
    """Ensure a string is a safe MySQL identifier (alphanumeric + underscore)"""
    if not name or not name.replace('_', '').isalnum():
        raise ValueError(f"Invalid identifier: {name}")
    return name

def create_workspace(user_id: str):
    """
    Provision a workspace for the user.
    In the Multi-Instance / Single-Container architecture, this means:
    1. Creating a specific database `rbac_db_{user_id}`
    2. Cloning tables from `rbac_db_main_test` or `rbac_db` (seed)
    """
    # Sanitize but keep structure (allow hyphens and underscores)
    safe_user_id = "".join([c for c in user_id if c.isalnum() or c=='_' or c=='-'])
    
    # Ensure the constructed db_name is safe
    db_name = f"rbac_db_{safe_user_id.replace('-', '_')}"
    validate_identifier(db_name)
    
    logger.info(f"Provisioning workspace database: {db_name}")
    
    try:
        # Determine URL for WP options - Docker WordPress on port 8081
        if safe_user_id == 'u-superadmin':
             target_url = "http://localhost:8081/superadmin"
        else:
             target_url = f"http://localhost:8081/{safe_user_id}"
        
        create_workspace_db(db_name, target_url)
        
        # Ensure it's marked as active in DB
        db = SessionLocal()
        try:
            instance = db.query(Instance).filter(Instance.owner_user_id == user_id).first()
            if instance and instance.status != InstanceStatus.ACTIVE:
                instance.status = InstanceStatus.ACTIVE
                db.commit()
        finally:
            db.close()
        
        return {
            "status": "active", 
            "url": f"{target_url}/", 
            "db_name": db_name
        }
    except Exception as e:
        logger.error(f"Failed to provision workspace {db_name}: {e}")
        # DEBUG PRINT
        print(f"DEBUG Provision Error: {e}")
        return {"status": "error", "error": str(e)}

def create_workspace_db(db_name: str, target_url: str):
    # Double check validation
    validate_identifier(db_name)
    
    try:
        connection = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        with connection:
            with connection.cursor() as cursor:
                # Create Database safely
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
                
                # Clone Logic - use rbac_db_superadmin which has all WordPress tables
                source_db = "rbac_db_superadmin"
                validate_identifier(source_db)
                
                # permissive session
                cursor.execute("SET SESSION sql_mode = ''")
                cursor.execute("SET FOREIGN_KEY_CHECKS=0")

                # Select only WP tables to clone
                # Use parameterized query for SHOW TABLES is not standard for LIKE pattern sometimes, 
                # but identifier `source_db` is validated.
                cursor.execute(f"SHOW TABLES FROM `{source_db}` LIKE 'wp_%'")
                
                rows = cursor.fetchall()
                tables = []
                if rows:
                    tables = [list(row.values())[0] for row in rows]

                for table in tables:
                    try:
                        validate_identifier(table)
                        # Drop existing table if any (fresh clone)
                        cursor.execute(f"DROP TABLE IF EXISTS `{db_name}`.`{table}`")
                        # Create Table
                        cursor.execute(f"CREATE TABLE `{db_name}`.`{table}` LIKE `{source_db}`.`{table}`")
                        # Copy Data
                        cursor.execute(f"INSERT INTO `{db_name}`.`{table}` SELECT * FROM `{source_db}`.`{table}`")
                        logger.info(f"Cloned table {table}")
                    except Exception as table_e:
                         logger.error(f"Failed to clone table {table}: {table_e}")
                         pass
                    
                # Update options for new URL - USE PARAMETERS if table exists
                try:
                    cursor.execute(
                        f"UPDATE `{db_name}`.wp_options SET option_value=%s WHERE option_name='siteurl'", 
                        (target_url,)
                    )
                    cursor.execute(
                        f"UPDATE `{db_name}`.wp_options SET option_value=%s WHERE option_name='home'", 
                        (target_url,)
                    )
                    
                    # Enable RBAC integration for this instance
                    rbac_opts = [
                        ('wp_rbac_enabled', '1'),
                        ('wp_rbac_react_url', 'http://localhost:5173'),
                        ('wp_rbac_fastapi_url', 'http://backend:8000')
                    ]
                    
                    for name, value in rbac_opts:
                        cursor.execute(
                            f"INSERT INTO `{db_name}`.wp_options (option_name, option_value, autoload) VALUES (%s, %s, 'yes') ON DUPLICATE KEY UPDATE option_value=%s",
                            (name, value, value)
                        )
                except Exception as opt_e:
                    logger.warning(f"Could not update wp_options (might be missing): {opt_e}")
                
                cursor.execute("SET FOREIGN_KEY_CHECKS=1")
            
            # Commit the transaction
            connection.commit()
                
        logger.info(f"Database {db_name} created and seeded from {source_db}.")
    except Exception as e:
        logger.error(f"Failed to create/seed database {db_name}: {e}")
        raise e

def stop_workspace(user_id: str):
    db = SessionLocal()
    try:
        instance = db.query(Instance).filter(Instance.owner_user_id == user_id).first()
        if instance:
            instance.status = InstanceStatus.STOPPED
            db.commit()
            return {"status": "stopped", "message": "Workspace marked as stopped"}
        return {"status": "error", "message": "No workspace found"}
    finally:
        db.close()

def get_workspace_status(user_id: str):
    # Check if DB exists
    safe_user_id = "".join([c for c in user_id if c.isalnum() or c=='_' or c=='-'])
    db_name = f"rbac_db_{safe_user_id.replace('-', '_')}"
    
    db = SessionLocal()
    status = "inactive" # Change default to inactive
    try:
        instance = db.query(Instance).filter(Instance.owner_user_id == user_id).first()
        if instance:
            status = instance.status.value.lower()
        else:
            # Maybe check if database exists but record is missing?
            # For now, stay with inactive.
            pass
    finally:
        db.close()
    
    # URL for access via host browser
    # Special mapping for superadmin to match credentials.txt
    if safe_user_id == 'u-superadmin' or 'superadmin' in safe_user_id:
        instance_url = "http://localhost:8081/superadmin"
    else:
        instance_url = f"http://localhost:8081/{safe_user_id}"
        
    return {"status": status, "url": f"{instance_url}/", "db_name": db_name}

